from __future__ import annotations

from time import sleep

from sqlalchemy import delete
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.evaluator import Box, detect_red_boxes, match_boxes, score_counts
from app.minio_client import read_object
from app.models import (
    Annotation,
    AnnotationSource,
    EvaluationTask,
    ImageAsset,
    ImageRole,
    Judgment,
    PairMatchResult,
    PairStatus,
    TaskPair,
    TaskScore,
    TaskStatus,
)
from app.target_detector import detect_violation_target
from worker.celery_app import celery_app

RETRYABLE_MYSQL_ERRORS = {1205, 1213}
MAX_EVALUATION_ATTEMPTS = 3


def _boxes_from_annotations(annotations: list[Annotation]) -> list[Box]:
    return [Box(item.x, item.y, item.width, item.height) for item in annotations]


def _target_reference_boxes(
    annotations: list[Annotation],
    target_x: float | None,
    target_y: float | None,
    target_width: float | None,
    target_height: float | None,
) -> list[Box]:
    if not _has_complete_target_frame(target_x, target_y, target_width, target_height):
        return []

    center_x = float(target_x)
    center_y = float(target_y)
    boxes = []
    for item in annotations:
        boxes.append(
            Box(
                item.x - center_x,
                item.y - center_y,
                item.width,
                item.height,
            )
        )
    return boxes


def _has_complete_target_frame(
    target_x: float | None,
    target_y: float | None,
    target_width: float | None,
    target_height: float | None,
) -> bool:
    return target_x is not None and target_y is not None and bool(target_width) and bool(target_height)


def _can_use_global_target_reference(
    gt_annotations: list[Annotation],
    vendor_annotations: list[Annotation],
    pair: TaskPair,
) -> bool:
    return (
        len(gt_annotations) == 1
        and len(vendor_annotations) == 1
        and _has_complete_target_frame(
            pair.gt_target_x,
            pair.gt_target_y,
            pair.gt_target_width,
            pair.gt_target_height,
        )
        and _has_complete_target_frame(
            pair.vendor_target_x,
            pair.vendor_target_y,
            pair.vendor_target_width,
            pair.vendor_target_height,
        )
    )


def _store_target_frame(pair: TaskPair, role: ImageRole, frame: Box | None) -> None:
    if frame is None:
        center_x = center_y = width = height = None
    else:
        center_x = frame.x + frame.width / 2
        center_y = frame.y + frame.height / 2
        width = frame.width
        height = frame.height

    if role == ImageRole.gt:
        pair.gt_target_x = center_x
        pair.gt_target_y = center_y
        pair.gt_target_width = width
        pair.gt_target_height = height
    else:
        pair.vendor_target_x = center_x
        pair.vendor_target_y = center_y
        pair.vendor_target_width = width
        pair.vendor_target_height = height


def _maybe_detect_target(pair: TaskPair, role: ImageRole, annotations: list[Annotation]) -> None:
    if role == ImageRole.gt and _has_complete_target_frame(
        pair.gt_target_x,
        pair.gt_target_y,
        pair.gt_target_width,
        pair.gt_target_height,
    ):
        return
    if role == ImageRole.vendor and _has_complete_target_frame(
        pair.vendor_target_x,
        pair.vendor_target_y,
        pair.vendor_target_width,
        pair.vendor_target_height,
    ):
        return

    image = _image_for_role(pair, role)
    if image is None:
        _store_target_frame(pair, role, None)
        return

    try:
        detection = detect_violation_target(
            read_object(image.object_key),
            _boxes_from_annotations(annotations),
            pair.task.scenario.name if pair.task.scenario else None,
            pair.task.category.name if pair.task.category else None,
        )
    except Exception:
        detection = None
    _store_target_frame(pair, role, detection.frame if detection else None)


def _image_for_role(pair: TaskPair, role: ImageRole) -> ImageAsset | None:
    return next((image for image in pair.images if image.role == role), None)


def _ensure_annotations(db: Session, pair: TaskPair, role: ImageRole) -> list[Annotation]:
    existing = [item for item in pair.annotations if item.role == role]
    if existing:
        return existing

    image = _image_for_role(pair, role)
    if image is None:
        return []

    boxes, size = detect_red_boxes(read_object(image.object_key))
    image.width = image.width or size[0]
    image.height = image.height or size[1]

    annotations = [
        Annotation(
            pair_id=pair.id,
            image_id=image.id,
            role=role,
            source=AnnotationSource.auto,
            x=box.x,
            y=box.y,
            width=box.width,
            height=box.height,
        )
        for box in boxes
    ]
    db.add_all(annotations)
    db.flush()
    return annotations


def recompute_task_score(db: Session, task_id: int) -> None:
    task = db.get(EvaluationTask, task_id)
    if task is None:
        return

    db.flush()
    pairs = db.query(TaskPair).filter(TaskPair.task_id == task_id).all()

    tp = sum(pair.tp for pair in pairs)
    fp = sum(pair.fp for pair in pairs)
    fn = sum(pair.fn for pair in pairs)
    metrics = score_counts(tp, fp, fn)
    score = task.score
    if score is None:
        score = TaskScore(task_id=task.id)
        db.add(score)

    score.tp = tp
    score.fp = fp
    score.fn = fn
    score.precision = metrics["precision"]
    score.recall = metrics["recall"]
    score.f1 = metrics["f1"]
    score.evaluated_pairs = sum(1 for pair in pairs if pair.status == PairStatus.completed)

    if pairs and all(pair.status == PairStatus.completed for pair in pairs):
        task.status = TaskStatus.completed
    elif any(pair.status == PairStatus.processing for pair in pairs):
        task.status = TaskStatus.processing
    elif any(pair.status == PairStatus.failed for pair in pairs):
        task.status = TaskStatus.failed
    elif pairs:
        task.status = TaskStatus.draft


def _is_retryable_db_error(exc: OperationalError) -> bool:
    args = getattr(getattr(exc, "orig", None), "args", ())
    code = args[0] if args else None
    return code in RETRYABLE_MYSQL_ERRORS


def _mark_pair_failed(pair_id: int) -> None:
    db = SessionLocal()
    try:
        pair = db.get(TaskPair, pair_id)
        if pair is None:
            return
        pair.status = PairStatus.failed
        recompute_task_score(db, pair.task_id)
        db.commit()
    finally:
        db.close()


def _evaluate_pair_once(pair_id: int) -> dict[str, int | float | str]:
    db = SessionLocal()
    try:
        pair = db.get(TaskPair, pair_id)
        if pair is None:
            return {"status": "missing", "pair_id": pair_id}

        pair.status = PairStatus.processing
        pair.task.status = TaskStatus.processing
        db.flush()

        db.execute(delete(PairMatchResult).where(PairMatchResult.pair_id == pair.id))
        gt_annotations = _ensure_annotations(db, pair, ImageRole.gt)
        vendor_annotations = _ensure_annotations(db, pair, ImageRole.vendor)
        db.flush()

        if pair.task.reference_frame == "target":
            _maybe_detect_target(pair, ImageRole.gt, gt_annotations)
            _maybe_detect_target(pair, ImageRole.vendor, vendor_annotations)
            db.flush()
            if _can_use_global_target_reference(gt_annotations, vendor_annotations, pair):
                gt_boxes = _target_reference_boxes(
                    gt_annotations,
                    pair.gt_target_x,
                    pair.gt_target_y,
                    pair.gt_target_width,
                    pair.gt_target_height,
                )
                vendor_boxes = _target_reference_boxes(
                    vendor_annotations,
                    pair.vendor_target_x,
                    pair.vendor_target_y,
                    pair.vendor_target_width,
                    pair.vendor_target_height,
                )
                match_mode = "image"
            else:
                # Multi-target frames must be compared per candidate; one global union center
                # would drag unrelated annotations into the same reference frame.
                gt_boxes = _boxes_from_annotations(gt_annotations)
                vendor_boxes = _boxes_from_annotations(vendor_annotations)
                match_mode = "target"
        else:
            gt_boxes = _boxes_from_annotations(gt_annotations)
            vendor_boxes = _boxes_from_annotations(vendor_annotations)
            match_mode = pair.task.reference_frame

        matches, counts = match_boxes(
            gt_boxes,
            vendor_boxes,
            threshold=pair.task.iou_threshold,
            mode=match_mode,
        )

        for item in matches:
            gt_annotation = None
            vendor_annotation = None
            if item["gt_index"] is not None:
                gt_annotation = gt_annotations[int(item["gt_index"])]
            if item["vendor_index"] is not None:
                vendor_annotation = vendor_annotations[int(item["vendor_index"])]
            db.add(
                PairMatchResult(
                    pair_id=pair.id,
                    gt_annotation_id=gt_annotation.id if gt_annotation else None,
                    vendor_annotation_id=vendor_annotation.id if vendor_annotation else None,
                    result=Judgment(item["result"]),
                    iou=float(item["iou"]),
                )
            )

        pair.tp = int(counts["tp"])
        pair.fp = int(counts["fp"])
        pair.fn = int(counts["fn"])
        pair.iou = float(counts["max_iou"])
        if pair.tp > 0 and pair.fp == 0 and pair.fn == 0:
            pair.auto_result = Judgment.TP
        elif pair.fp > 0 and pair.tp == 0:
            pair.auto_result = Judgment.FP
        elif pair.fn > 0 and pair.tp == 0:
            pair.auto_result = Judgment.FN
        else:
            pair.auto_result = Judgment.TP if pair.tp else Judgment.pending
        pair.status = PairStatus.completed

        recompute_task_score(db, pair.task_id)
        db.commit()
        return {"status": "completed", "pair_id": pair.id, "tp": pair.tp, "fp": pair.fp, "fn": pair.fn, "iou": pair.iou or 0.0}
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def evaluate_pair_sync(pair_id: int) -> dict[str, int | float | str]:
    last_error: Exception | None = None
    for attempt in range(1, MAX_EVALUATION_ATTEMPTS + 1):
        try:
            return _evaluate_pair_once(pair_id)
        except OperationalError as exc:
            last_error = exc
            if attempt < MAX_EVALUATION_ATTEMPTS and _is_retryable_db_error(exc):
                sleep(0.4 * attempt)
                continue
            break
        except Exception as exc:
            last_error = exc
            break

    _mark_pair_failed(pair_id)
    if last_error is not None:
        raise last_error
    raise RuntimeError(f"评测任务失败: pair_id={pair_id}")


@celery_app.task(name="evaluate_pair")
def evaluate_pair(pair_id: int) -> dict[str, int | float | str]:
    return evaluate_pair_sync(pair_id)
