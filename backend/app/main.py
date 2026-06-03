from __future__ import annotations

import json
import threading
from datetime import timedelta
from io import BytesIO
from pathlib import Path
from time import sleep
from uuid import uuid4

from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
from sqlalchemy import delete, func, select, update
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session, joinedload, selectinload
from starlette.concurrency import run_in_threadpool

from app.config import get_settings
from app.database import Base, SessionLocal, engine, get_db
from app.deps import get_current_user
from app.migrate import run_migrations
from app.evaluator import Box, detect_red_boxes
from app.minio_client import ensure_bucket, presigned_get_url, presigned_put_url, put_object, read_object
from app.models import (
    Annotation,
    AnnotationSource,
    EvaluationTask,
    ImageAsset,
    ImageRole,
    Judgment,
    PairStatus,
    TaskPair,
    TaskScore,
    TaskStatus,
    TaskType,
    User,
    UserRole,
    Vendor,
    ViolationCategory,
    Scenario,
)
from app.schemas import (
    AnnotationSaveIn,
    ConfirmUploadIn,
    ImageOut,
    OptionOut,
    PairBulkCreate,
    PairCreate,
    PairOut,
    PairReviewIn,
    PairUpdate,
    PresignUploadIn,
    PresignUploadOut,
    ScoreOut,
    TargetDetectionOut,
    TargetDetectionRoleOut,
    TargetFrameIn,
    TaskCreate,
    TaskOut,
    TaskSummaryOut,
    TaskUpdate,
    TimestampOcrOut,
    VendorCreate,
    VendorOut,
    VendorUpdate,
    LoginIn,
    ProfileUpdate,
    UserCreate,
    UserOut,
    UserUpdate,
)
from app.timestamp_extractor import easyocr_available, extract_timestamp_result, warmup_easyocr
from app.security import hash_password, verify_password
from app.seed import seed_reference_data
from app.target_detector import TargetDetection, detect_violation_target
from worker.tasks import evaluate_pair, evaluate_pair_sync, recompute_task_score


settings = get_settings()
app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    for attempt in range(30):
        try:
            Base.metadata.create_all(bind=engine)
            run_migrations()
            db = SessionLocal()
            try:
                seed_reference_data(db)
            finally:
                db.close()
            break
        except OperationalError:
            if attempt == 29:
                raise
            sleep(2)
    try:
        ensure_bucket()
    except RuntimeError as exc:
        print(exc)
    threading.Thread(target=warmup_easyocr, daemon=True, name="easyocr-warmup").start()


def _task_query(db: Session):
    return db.query(EvaluationTask).options(
        selectinload(EvaluationTask.user),
        selectinload(EvaluationTask.vendor),
        selectinload(EvaluationTask.scenario),
        selectinload(EvaluationTask.category),
        selectinload(EvaluationTask.score),
        selectinload(EvaluationTask.pairs).selectinload(TaskPair.images),
        selectinload(EvaluationTask.pairs).selectinload(TaskPair.annotations),
        selectinload(EvaluationTask.pairs).selectinload(TaskPair.matches),
    )


def _score_out(task: EvaluationTask) -> ScoreOut:
    if task.score is None:
        return ScoreOut()
    return ScoreOut(
        tp=task.score.tp,
        fp=task.score.fp,
        fn=task.score.fn,
        precision=task.score.precision,
        recall=task.score.recall,
        f1=task.score.f1,
        evaluated_pairs=task.score.evaluated_pairs,
    )


def _option(item, include_color: bool = False) -> OptionOut | None:
    if item is None:
        return None
    return OptionOut(id=item.id, name=item.name, color=getattr(item, "color", None) if include_color else None)


def _image_out(image: ImageAsset) -> ImageOut:
    try:
        url = presigned_get_url(image.object_key)
    except Exception:
        url = None
    return ImageOut(
        id=image.id,
        role=image.role.value,
        file_name=image.file_name,
        content_type=image.content_type,
        width=image.width,
        height=image.height,
        size_bytes=image.size_bytes,
        url=url,
    )


def _pair_out(pair: TaskPair) -> PairOut:
    return PairOut(
        id=pair.id,
        time_key=pair.time_key,
        timestamp_text=pair.timestamp_text,
        sort_order=pair.sort_order,
        status=pair.status.value,
        iou=pair.iou,
        auto_result=pair.auto_result.value,
        manual_result=pair.manual_result.value if pair.manual_result else None,
        reason=pair.reason,
        tp=pair.tp,
        fp=pair.fp,
        fn=pair.fn,
        gt_target_x=pair.gt_target_x,
        gt_target_y=pair.gt_target_y,
        gt_target_width=pair.gt_target_width,
        gt_target_height=pair.gt_target_height,
        vendor_target_x=pair.vendor_target_x,
        vendor_target_y=pair.vendor_target_y,
        vendor_target_width=pair.vendor_target_width,
        vendor_target_height=pair.vendor_target_height,
        images=[_image_out(image) for image in pair.images],
        annotations=[
            {
                "id": item.id,
                "image_id": item.image_id,
                "role": item.role.value,
                "source": item.source.value,
                "x": item.x,
                "y": item.y,
                "width": item.width,
                "height": item.height,
            }
            for item in pair.annotations
        ],
        matches=[
            {
                "id": item.id,
                "result": item.result.value,
                "iou": item.iou,
                "gt_annotation_id": item.gt_annotation_id,
                "vendor_annotation_id": item.vendor_annotation_id,
                "reason": item.reason,
            }
            for item in pair.matches
        ],
    )


def _user_name(task: EvaluationTask) -> str | None:
    if task.user is None:
        return None
    return task.user.display_name or task.user.username


def _task_out(task: EvaluationTask) -> TaskOut:
    return TaskOut(
        id=task.id,
        name=task.name,
        task_type=task.task_type.value,
        status=task.status.value,
        user_id=task.user_id,
        user_name=_user_name(task),
        vendor=_option(task.vendor, include_color=True),
        scenario=_option(task.scenario),
        category=_option(task.category),
        camera_point=task.camera_point,
        reference_frame=task.reference_frame,
        iou_threshold=task.iou_threshold,
        created_at=task.created_at,
        updated_at=task.updated_at,
        score=_score_out(task),
        pairs=[_pair_out(pair) for pair in task.pairs],
    )


def _summary_out(task: EvaluationTask) -> TaskSummaryOut:
    score = _score_out(task)
    return TaskSummaryOut(
        id=task.id,
        name=task.name,
        task_type=task.task_type.value,
        status=task.status.value,
        user_id=task.user_id,
        user_name=_user_name(task),
        vendor=task.vendor.name if task.vendor else None,
        scenario=task.scenario.name if task.scenario else None,
        category=task.category.name if task.category else None,
        camera_point=task.camera_point,
        iou_threshold=task.iou_threshold,
        f1=score.f1,
        precision=score.precision,
        recall=score.recall,
        tp=score.tp,
        fp=score.fp,
        fn=score.fn,
        pair_count=len(task.pairs),
        created_at=task.created_at,
        updated_at=task.updated_at,
    )


def _get_task_or_404(db: Session, task_id: int, user: User | None = None) -> EvaluationTask:
    query = _task_query(db).filter(EvaluationTask.id == task_id)
    if user is not None:
        query = query.filter(EvaluationTask.user_id == user.id)
    task = query.first()
    if task is None:
        raise HTTPException(status_code=404, detail="任务不存在")
    return task


def _ensure_task_editable(task: EvaluationTask) -> None:
    if task.status in (TaskStatus.completed, TaskStatus.failed):
        raise HTTPException(status_code=403, detail="任务已完成或失败，不可编辑")


def _after_image_upload(task: EvaluationTask, pair: TaskPair) -> None:
    _ensure_task_editable(task)
    if task.status == TaskStatus.draft:
        task.status = TaskStatus.draft
        pair.status = PairStatus.draft


def _get_pair_or_404(db: Session, pair_id: int) -> TaskPair:
    pair = (
        db.query(TaskPair)
        .options(selectinload(TaskPair.images), selectinload(TaskPair.annotations), selectinload(TaskPair.matches))
        .filter(TaskPair.id == pair_id)
        .first()
    )
    if pair is None:
        raise HTTPException(status_code=404, detail="图片对不存在")
    return pair


def _ensure_pair(db: Session, task: EvaluationTask, pair_id: int | None = None, time_key: str | None = None) -> TaskPair:
    if pair_id:
        pair = db.get(TaskPair, pair_id)
        if pair is None or pair.task_id != task.id:
            raise HTTPException(status_code=404, detail="图片对不存在")
        return pair

    if task.task_type == TaskType.single and task.pairs:
        return task.pairs[0]

    pair = TaskPair(task_id=task.id, time_key=time_key, sort_order=len(task.pairs) + 1)
    db.add(pair)
    db.flush()
    return pair


def _safe_object_key(task_id: int, pair_id: int, role: str, file_name: str) -> str:
    suffix = Path(file_name).suffix.lower() or ".png"
    return f"tasks/{task_id}/pairs/{pair_id}/{role}/{uuid4().hex}{suffix}"


def _set_image_size(image: ImageAsset, data: bytes | None = None, width: int | None = None, height: int | None = None) -> None:
    if width and height:
        image.width = width
        image.height = height
        return
    if data is None:
        return
    try:
        with Image.open(BytesIO(data)) as img:
            image.width = img.width
            image.height = img.height
    except Exception:
        pass


def _frame_in_from_box(box: Box) -> TargetFrameIn:
    return TargetFrameIn(x=box.x, y=box.y, width=box.width, height=box.height)


def _target_detection_role_out(role: ImageRole, detection: TargetDetection | None) -> TargetDetectionRoleOut:
    if detection is None:
        return TargetDetectionRoleOut(role=role.value)
    return TargetDetectionRoleOut(
        role=role.value,
        target_frame=_frame_in_from_box(detection.frame),
        label=detection.label,
        confidence=round(detection.confidence, 4),
        model=detection.model,
        prompts=detection.prompts,
    )


def _parse_boxes_json(raw: str | None) -> list[Box]:
    if not raw:
        return []
    try:
        rows = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=400, detail="标识框数据不是合法 JSON") from exc
    if not isinstance(rows, list):
        raise HTTPException(status_code=400, detail="标识框数据必须是数组")
    boxes: list[Box] = []
    for item in rows:
        if not isinstance(item, dict):
            continue
        try:
            boxes.append(
                Box(
                    float(item["x"]),
                    float(item["y"]),
                    float(item["width"]),
                    float(item["height"]),
                )
            )
        except (KeyError, TypeError, ValueError):
            continue
    return boxes


def _boxes_from_pair_annotations(pair: TaskPair, role: ImageRole, image_id: int | None = None) -> list[Box]:
    return [
        Box(item.x, item.y, item.width, item.height)
        for item in pair.annotations
        if item.role == role and (image_id is None or item.image_id == image_id)
    ]


def _store_target_detection(pair: TaskPair, role: ImageRole, detection: TargetDetection | None) -> None:
    if detection is None:
        center_x = center_y = width = height = None
    else:
        width = detection.frame.width
        height = detection.frame.height
        center_x = detection.frame.x + detection.frame.width / 2
        center_y = detection.frame.y + detection.frame.height / 2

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


def _detect_target_from_bytes(
    image_bytes: bytes,
    annotations: list[Box],
    scenario_name: str | None,
    category_name: str | None,
) -> TargetDetection | None:
    boxes = annotations
    if not boxes:
        boxes, _ = detect_red_boxes(image_bytes)
    return detect_violation_target(image_bytes, boxes, scenario_name, category_name)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get(f"{settings.api_prefix}/vendors", response_model=list[VendorOut])
def list_vendors(db: Session = Depends(get_db)):
    vendors = db.scalars(
        select(Vendor).options(joinedload(Vendor.updated_by)).order_by(Vendor.id)
    ).unique().all()
    counts = {
        vendor_id: count
        for vendor_id, count in db.execute(
            select(EvaluationTask.vendor_id, func.count()).where(EvaluationTask.vendor_id.is_not(None)).group_by(
                EvaluationTask.vendor_id
            )
        ).all()
    }
    return [_vendor_out(item, int(counts.get(item.id, 0))) for item in vendors]


def _vendor_out(vendor: Vendor, task_count: int = 0) -> VendorOut:
    updater = vendor.updated_by.display_name if vendor.updated_by else None
    return VendorOut(
        id=vendor.id,
        name=vendor.name,
        color=vendor.color,
        task_count=task_count,
        created_at=vendor.created_at,
        updated_at=vendor.updated_at,
        updated_by=updater,
    )


@app.post(f"{settings.api_prefix}/vendors", response_model=VendorOut)
def create_vendor(
    payload: VendorCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    name = payload.name.strip()
    exists = db.scalar(select(Vendor).where(Vendor.name == name))
    if exists:
        raise HTTPException(status_code=409, detail="厂商名称已存在")
    vendor = Vendor(
        name=name,
        color=payload.color.strip() or "#1890ff",
        updated_by_id=current_user.id,
    )
    db.add(vendor)
    db.commit()
    created = db.scalar(select(Vendor).options(joinedload(Vendor.updated_by)).where(Vendor.id == vendor.id))
    return _vendor_out(created, 0)


@app.patch(f"{settings.api_prefix}/vendors/{{vendor_id}}", response_model=VendorOut)
def update_vendor(
    vendor_id: int,
    payload: VendorUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    vendor = db.get(Vendor, vendor_id)
    if vendor is None:
        raise HTTPException(status_code=404, detail="厂商不存在")
    data = payload.model_dump(exclude_unset=True)
    if "name" in data and data["name"] is not None:
        name = data["name"].strip()
        duplicate = db.scalar(select(Vendor).where(Vendor.name == name, Vendor.id != vendor_id))
        if duplicate:
            raise HTTPException(status_code=409, detail="厂商名称已存在")
        vendor.name = name
    if "color" in data and data["color"] is not None:
        vendor.color = data["color"].strip() or vendor.color
    vendor.updated_by_id = current_user.id
    db.commit()
    updated = db.scalar(select(Vendor).options(joinedload(Vendor.updated_by)).where(Vendor.id == vendor_id))
    count = db.scalar(select(func.count()).where(EvaluationTask.vendor_id == vendor.id)) or 0
    return _vendor_out(updated, int(count))


@app.delete(f"{settings.api_prefix}/vendors/{{vendor_id}}")
def delete_vendor(
    vendor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    del current_user
    vendor = db.get(Vendor, vendor_id)
    if vendor is None:
        raise HTTPException(status_code=404, detail="厂商不存在")
    count = db.scalar(select(func.count()).where(EvaluationTask.vendor_id == vendor.id)) or 0
    if count:
        raise HTTPException(status_code=409, detail="该厂商已有评测任务，无法删除")
    db.delete(vendor)
    db.commit()
    return {"ok": True}


@app.get(f"{settings.api_prefix}/scenarios", response_model=list[OptionOut])
def list_scenarios(db: Session = Depends(get_db)):
    from app.seed import SCENARIO_ORDER

    rows = {item.name: item for item in db.scalars(select(Scenario)).all()}
    ordered = [rows[name] for name in SCENARIO_ORDER if name in rows]
    extras = [item for name, item in rows.items() if name not in SCENARIO_ORDER]
    return [OptionOut(id=item.id, name=item.name) for item in ordered + extras]


@app.get(f"{settings.api_prefix}/categories", response_model=list[OptionOut])
def list_categories(scenario_id: int | None = None, db: Session = Depends(get_db)):
    from app.seed import SCENARIOS

    if scenario_id is None:
        return []

    scenario = db.get(Scenario, scenario_id)
    if not scenario:
        return []

    query = select(ViolationCategory).where(ViolationCategory.scenario_id == scenario_id)
    rows = {item.name: item for item in db.scalars(query).all()}
    order = SCENARIOS.get(scenario.name, [])
    ordered = [rows[name] for name in order if name in rows]
    extras = [item for name, item in rows.items() if name not in order]
    return [OptionOut(id=item.id, name=item.name) for item in ordered + extras]


def _updater_label(user: User) -> str | None:
    if user.updated_by is None:
        return None
    return user.updated_by.display_name or user.updated_by.username


def _avatar_url(user: User) -> str | None:
    if not user.avatar_key:
        return None
    try:
        return presigned_get_url(user.avatar_key, expires=timedelta(days=7))
    except Exception:
        return None


def _avatar_object_key(user_id: int, file_name: str) -> str:
    suffix = Path(file_name or "avatar.png").suffix.lower()
    if suffix not in {".png", ".jpg", ".jpeg", ".webp", ".gif"}:
        suffix = ".png"
    return f"avatars/{user_id}/{uuid4().hex}{suffix}"


def _user_out(user: User, task_count: int = 0) -> UserOut:
    return UserOut(
        id=user.id,
        username=user.username,
        display_name=user.display_name,
        avatar_url=_avatar_url(user),
        role=user.role.value,
        is_active=user.is_active,
        created_at=user.created_at,
        updated_at=user.updated_at,
        updated_by=_updater_label(user),
        task_count=task_count,
    )


@app.post(f"{settings.api_prefix}/auth/login", response_model=UserOut)
def login(payload: LoginIn, db: Session = Depends(get_db)):
    username = payload.username.strip()
    user = db.scalar(select(User).where(User.username == username))
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="账号已禁用")
    return _user_out(user, 0)


@app.get(f"{settings.api_prefix}/auth/me", response_model=UserOut)
def auth_me(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user = db.scalar(select(User).options(joinedload(User.updated_by)).where(User.id == current_user.id))
    if user is None:
        raise HTTPException(status_code=401, detail="无效用户")
    count = db.scalar(select(func.count()).where(EvaluationTask.user_id == user.id)) or 0
    return _user_out(user, int(count))


@app.patch(f"{settings.api_prefix}/auth/me", response_model=UserOut)
def update_profile(
    payload: ProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user = db.get(User, current_user.id)
    if user is None:
        raise HTTPException(status_code=401, detail="无效用户")
    data = payload.model_dump(exclude_unset=True)
    if "display_name" in data and data["display_name"] is not None:
        user.display_name = data["display_name"].strip()
    user.updated_by_id = current_user.id
    db.commit()
    updated = db.scalar(select(User).options(joinedload(User.updated_by)).where(User.id == user.id))
    count = db.scalar(select(func.count()).where(EvaluationTask.user_id == user.id)) or 0
    return _user_out(updated, int(count))


ALLOWED_AVATAR_TYPES = {"image/png", "image/jpeg", "image/jpg", "image/webp", "image/gif"}
MAX_AVATAR_BYTES = 2 * 1024 * 1024


@app.post(f"{settings.api_prefix}/auth/me/avatar", response_model=UserOut)
async def upload_avatar(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user = db.get(User, current_user.id)
    if user is None:
        raise HTTPException(status_code=401, detail="无效用户")

    content_type = (file.content_type or "image/png").lower()
    if content_type not in ALLOWED_AVATAR_TYPES:
        raise HTTPException(status_code=400, detail="仅支持 PNG、JPG、WEBP、GIF 图片")

    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="头像文件为空")
    if len(data) > MAX_AVATAR_BYTES:
        raise HTTPException(status_code=400, detail="头像不能超过 2MB")

    object_key = _avatar_object_key(user.id, file.filename or "avatar.png")
    put_object(object_key, data, content_type)
    user.avatar_key = object_key
    user.updated_by_id = current_user.id
    db.commit()
    updated = db.scalar(select(User).options(joinedload(User.updated_by)).where(User.id == user.id))
    count = db.scalar(select(func.count()).where(EvaluationTask.user_id == user.id)) or 0
    return _user_out(updated, int(count))


@app.get(f"{settings.api_prefix}/users", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db)):
    users = db.scalars(
        select(User).options(joinedload(User.updated_by)).order_by(User.id.desc())
    ).unique().all()
    counts = {
        user_id: count
        for user_id, count in db.execute(
            select(EvaluationTask.user_id, func.count()).group_by(EvaluationTask.user_id)
        ).all()
    }
    return [_user_out(user, counts.get(user.id, 0)) for user in users]


@app.post(f"{settings.api_prefix}/users", response_model=UserOut)
def create_user(
    payload: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    exists = db.scalar(select(User).where(User.username == payload.username))
    if exists:
        raise HTTPException(status_code=409, detail="用户名已存在")
    display_name = (payload.display_name or payload.username).strip()
    user = User(
        username=payload.username.strip(),
        display_name=display_name,
        password_hash=hash_password(payload.password),
        role=UserRole(payload.role),
        is_active=payload.is_active,
        updated_by_id=current_user.id,
    )
    db.add(user)
    db.commit()
    created = db.scalar(select(User).options(joinedload(User.updated_by)).where(User.id == user.id))
    return _user_out(created, 0)


@app.patch(f"{settings.api_prefix}/users/{{user_id}}", response_model=UserOut)
def update_user(
    user_id: int,
    payload: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if db.get(User, user_id) is None:
        raise HTTPException(status_code=404, detail="用户不存在")
    data = payload.model_dump(exclude_unset=True)
    if "role" in data and data["role"] is not None:
        data["role"] = UserRole(data["role"])
    values = {**data, "updated_by_id": current_user.id}
    db.execute(update(User).where(User.id == user_id).values(**values))
    db.commit()
    user = db.scalar(select(User).options(joinedload(User.updated_by)).where(User.id == user_id))
    count = db.scalar(select(func.count()).where(EvaluationTask.user_id == user.id)) or 0
    return _user_out(user, int(count))


@app.get(f"{settings.api_prefix}/tasks", response_model=list[TaskSummaryOut])
def list_tasks(
    task_type: TaskType | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = _task_query(db).filter(EvaluationTask.user_id == current_user.id)
    if task_type:
        query = query.filter(EvaluationTask.task_type == task_type)
    tasks = query.order_by(EvaluationTask.updated_at.desc(), EvaluationTask.id.desc()).all()
    return [_summary_out(task) for task in tasks]


@app.post(f"{settings.api_prefix}/tasks", response_model=TaskOut)
def create_task(
    payload: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = EvaluationTask(
        name=payload.name,
        task_type=TaskType(payload.task_type),
        user_id=current_user.id,
        vendor_id=payload.vendor_id,
        scenario_id=payload.scenario_id,
        category_id=payload.category_id,
        camera_point=payload.camera_point,
        reference_frame=payload.reference_frame,
        iou_threshold=payload.iou_threshold,
    )
    db.add(task)
    db.flush()
    if task.task_type == TaskType.single:
        db.add(TaskPair(task_id=task.id, sort_order=1))
    db.add(TaskScore(task_id=task.id))
    db.commit()
    return _task_out(_get_task_or_404(db, task.id, current_user))


@app.get(f"{settings.api_prefix}/tasks/{{task_id}}", response_model=TaskOut)
def get_task(task_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return _task_out(_get_task_or_404(db, task_id, current_user))


@app.patch(f"{settings.api_prefix}/tasks/{{task_id}}", response_model=TaskOut)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = _get_task_or_404(db, task_id, current_user)
    _ensure_task_editable(task)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    db.commit()
    return _task_out(_get_task_or_404(db, task.id, current_user))


@app.delete(f"{settings.api_prefix}/tasks/{{task_id}}")
def delete_task(task_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = _get_task_or_404(db, task_id, current_user)
    db.delete(task)
    db.commit()
    return {"ok": True}


@app.post(f"{settings.api_prefix}/tasks/{{task_id}}/pairs", response_model=PairOut)
def create_pair(
    task_id: int,
    payload: PairCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = _get_task_or_404(db, task_id, current_user)
    _ensure_task_editable(task)
    pair = TaskPair(
        task_id=task.id,
        time_key=payload.time_key,
        timestamp_text=payload.timestamp_text,
        sort_order=payload.sort_order if payload.sort_order is not None else len(task.pairs) + 1,
    )
    db.add(pair)
    db.commit()
    return _pair_out(_get_pair_or_404(db, pair.id))


@app.post(f"{settings.api_prefix}/tasks/{{task_id}}/pairs/bulk", response_model=list[PairOut])
def create_pairs_bulk(
    task_id: int,
    payload: PairBulkCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = _get_task_or_404(db, task_id, current_user)
    _ensure_task_editable(task)
    if not payload.pairs:
        return []

    created: list[TaskPair] = []
    base_order = len(task.pairs)
    for index, item in enumerate(payload.pairs, start=1):
        pair = TaskPair(
            task_id=task.id,
            time_key=item.time_key,
            timestamp_text=item.timestamp_text,
            sort_order=item.sort_order if item.sort_order is not None else base_order + index,
        )
        db.add(pair)
        created.append(pair)
    db.flush()
    created_ids = [pair.id for pair in created]
    db.commit()

    pairs = (
        db.query(TaskPair)
        .options(
            selectinload(TaskPair.images),
            selectinload(TaskPair.annotations),
            selectinload(TaskPair.matches),
        )
        .filter(TaskPair.id.in_(created_ids))
        .order_by(TaskPair.sort_order)
        .all()
    )
    return [_pair_out(pair) for pair in pairs]


@app.patch(f"{settings.api_prefix}/pairs/{{pair_id}}", response_model=PairOut)
def update_pair(
    pair_id: int,
    payload: PairUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    pair = _get_pair_or_404(db, pair_id)
    task = db.get(EvaluationTask, pair.task_id)
    if task is None or task.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="图片对不存在")
    _ensure_task_editable(task)

    data = payload.model_dump(exclude_unset=True)
    for field, value in data.items():
        setattr(pair, field, value)
    db.commit()
    return _pair_out(_get_pair_or_404(db, pair.id))


@app.post(f"{settings.api_prefix}/uploads/presign", response_model=PresignUploadOut)
def presign_upload(
    payload: PresignUploadIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = _get_task_or_404(db, payload.task_id, current_user)
    pair = _ensure_pair(db, task, payload.pair_id, payload.time_key)
    object_key = _safe_object_key(task.id, pair.id, payload.role, payload.file_name)
    image = ImageAsset(
        task_id=task.id,
        pair_id=pair.id,
        role=ImageRole(payload.role),
        object_key=object_key,
        file_name=payload.file_name,
        content_type=payload.content_type,
        size_bytes=payload.size_bytes,
    )
    db.add(image)
    _after_image_upload(task, pair)
    db.commit()
    return PresignUploadOut(
        image_id=image.id,
        pair_id=pair.id,
        object_key=object_key,
        upload_url=presigned_put_url(object_key),
    )


@app.post(f"{settings.api_prefix}/uploads/confirm", response_model=ImageOut)
def confirm_upload(
    payload: ConfirmUploadIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    image = db.get(ImageAsset, payload.image_id)
    if image is None:
        raise HTTPException(status_code=404, detail="图片不存在")
    task = db.get(EvaluationTask, image.task_id)
    if task is None or task.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="图片不存在")
    _set_image_size(image, width=payload.width, height=payload.height)
    db.commit()
    return _image_out(image)


@app.post(f"{settings.api_prefix}/uploads/file", response_model=ImageOut)
async def upload_file(
    task_id: int = Form(...),
    role: ImageRole = Form(...),
    pair_id: int | None = Form(None),
    time_key: str | None = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = _get_task_or_404(db, task_id, current_user)
    pair = _ensure_pair(db, task, pair_id, time_key)
    data = await file.read()
    object_key = _safe_object_key(task.id, pair.id, role.value, file.filename or "image.png")
    put_object(object_key, data, file.content_type or "image/png")

    db.execute(delete(Annotation).where(Annotation.pair_id == pair.id, Annotation.role == role))
    for old_image in [image for image in pair.images if image.role == role]:
        db.delete(old_image)
    _store_target_detection(pair, role, None)
    db.flush()

    image = ImageAsset(
        task_id=task.id,
        pair_id=pair.id,
        role=role,
        object_key=object_key,
        file_name=file.filename or "image.png",
        content_type=file.content_type or "image/png",
        size_bytes=len(data),
    )
    _set_image_size(image, data=data)
    db.add(image)
    _after_image_upload(task, pair)
    db.commit()
    return _image_out(image)


@app.get(f"{settings.api_prefix}/ocr/status")
def ocr_status(current_user: User = Depends(get_current_user)):
    del current_user
    if easyocr_available():
        return {"ready": True, "engine": "easyocr", "message": None}
    return {
        "ready": False,
        "engine": "none",
        "message": "EasyOCR 未就绪，请执行 docker compose build api && docker compose up -d api",
    }


@app.post(f"{settings.api_prefix}/ocr/timestamp", response_model=TimestampOcrOut)
async def ocr_timestamp(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    del current_user
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="请上传图片文件")
    result = await run_in_threadpool(extract_timestamp_result, data)
    return TimestampOcrOut(**result)


@app.post(f"{settings.api_prefix}/debug/target-detection", response_model=TargetDetectionOut)
async def detect_debug_targets(
    gt_file: UploadFile = File(...),
    vendor_file: UploadFile = File(...),
    scenario_name: str | None = Form(None),
    category_name: str | None = Form(None),
    gt_boxes: str = Form("[]"),
    vendor_boxes: str = Form("[]"),
    current_user: User = Depends(get_current_user),
):
    del current_user
    gt_data = await gt_file.read()
    vendor_data = await vendor_file.read()
    gt_detection = _detect_target_from_bytes(gt_data, _parse_boxes_json(gt_boxes), scenario_name, category_name)
    vendor_detection = _detect_target_from_bytes(vendor_data, _parse_boxes_json(vendor_boxes), scenario_name, category_name)
    return TargetDetectionOut(
        gt=_target_detection_role_out(ImageRole.gt, gt_detection),
        vendor=_target_detection_role_out(ImageRole.vendor, vendor_detection),
    )


@app.post(f"{settings.api_prefix}/pairs/{{pair_id}}/target-detection", response_model=TargetDetectionOut)
def detect_pair_targets(
    pair_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    pair = _get_pair_or_404(db, pair_id)
    task = db.get(EvaluationTask, pair.task_id)
    if task is None or task.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="图片对不存在")
    _ensure_task_editable(task)

    detections: dict[ImageRole, TargetDetection | None] = {}
    for role in (ImageRole.gt, ImageRole.vendor):
        image = next((item for item in pair.images if item.role == role), None)
        if image is None:
            detections[role] = None
            _store_target_detection(pair, role, None)
            continue
        image_data = read_object(image.object_key)
        annotations = _boxes_from_pair_annotations(pair, role, image.id)
        if not annotations:
            red_boxes, size = detect_red_boxes(image_data)
            image.width = image.width or size[0]
            image.height = image.height or size[1]
            db.add_all(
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
                for box in red_boxes
            )
            db.flush()
            annotations = red_boxes
        detection = detect_violation_target(
            image_data,
            annotations,
            task.scenario.name if task.scenario else None,
            task.category.name if task.category else None,
        )
        detections[role] = detection
        _store_target_detection(pair, role, detection)

    db.commit()
    return TargetDetectionOut(
        gt=_target_detection_role_out(ImageRole.gt, detections.get(ImageRole.gt)),
        vendor=_target_detection_role_out(ImageRole.vendor, detections.get(ImageRole.vendor)),
    )


@app.post(f"{settings.api_prefix}/tasks/{{task_id}}/annotations", response_model=TaskOut)
def save_annotations(
    task_id: int,
    payload: AnnotationSaveIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = _get_task_or_404(db, task_id, current_user)
    _ensure_task_editable(task)
    image = db.get(ImageAsset, payload.image_id)
    if image is None or image.task_id != task.id:
        raise HTTPException(status_code=404, detail="图片不存在")

    pair = db.get(TaskPair, image.pair_id)
    if pair is None:
        raise HTTPException(status_code=404, detail="图片组不存在")
    if payload.target_frame is not None:
        center_x = payload.target_frame.x + payload.target_frame.width / 2
        center_y = payload.target_frame.y + payload.target_frame.height / 2
        if payload.role == "gt":
            pair.gt_target_x = center_x
            pair.gt_target_y = center_y
            pair.gt_target_width = payload.target_frame.width
            pair.gt_target_height = payload.target_frame.height
        else:
            pair.vendor_target_x = center_x
            pair.vendor_target_y = center_y
            pair.vendor_target_width = payload.target_frame.width
            pair.vendor_target_height = payload.target_frame.height
    elif payload.target_center is not None:
        if payload.role == "gt":
            pair.gt_target_x = payload.target_center.x
            pair.gt_target_y = payload.target_center.y
            pair.gt_target_width = None
            pair.gt_target_height = None
        else:
            pair.vendor_target_x = payload.target_center.x
            pair.vendor_target_y = payload.target_center.y
            pair.vendor_target_width = None
            pair.vendor_target_height = None
    else:
        if payload.role == "gt":
            pair.gt_target_x = None
            pair.gt_target_y = None
            pair.gt_target_width = None
            pair.gt_target_height = None
        else:
            pair.vendor_target_x = None
            pair.vendor_target_y = None
            pair.vendor_target_width = None
            pair.vendor_target_height = None

    db.execute(delete(Annotation).where(Annotation.image_id == image.id))
    for box in payload.boxes:
        db.add(
            Annotation(
                pair_id=image.pair_id,
                image_id=image.id,
                role=ImageRole(payload.role),
                source=AnnotationSource(payload.source),
                x=box.x,
                y=box.y,
                width=box.width,
                height=box.height,
            )
        )
    db.commit()
    return _task_out(_get_task_or_404(db, task.id, current_user))


@app.post(f"{settings.api_prefix}/tasks/{{task_id}}/submit", response_model=TaskOut)
def submit_task(task_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = _get_task_or_404(db, task_id, current_user)
    _ensure_task_editable(task)
    if not task.pairs:
        raise HTTPException(status_code=400, detail="任务还没有图片对")

    for pair in task.pairs:
        roles = {image.role for image in pair.images}
        if ImageRole.gt not in roles or ImageRole.vendor not in roles:
            continue
        pair.status = PairStatus.processing
        try:
            evaluate_pair.delay(pair.id)
        except Exception:
            evaluate_pair_sync(pair.id)

    task.status = TaskStatus.processing
    db.commit()
    return _task_out(_get_task_or_404(db, task.id, current_user))


@app.post(f"{settings.api_prefix}/pairs/{{pair_id}}/evaluate", response_model=PairOut)
def evaluate_pair_now(pair_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    pair = _get_pair_or_404(db, pair_id)
    task = db.get(EvaluationTask, pair.task_id)
    if task is None or task.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="图片对不存在")
    if task.status == TaskStatus.completed:
        raise HTTPException(status_code=403, detail="任务已完成，不可重新评测")
    if task.status == TaskStatus.failed and pair.status != PairStatus.failed:
        raise HTTPException(status_code=403, detail="任务已失败，仅允许重试失败的图片对")

    roles = {image.role for image in pair.images}
    if ImageRole.gt not in roles or ImageRole.vendor not in roles:
        raise HTTPException(status_code=400, detail="请先上传标准答案图片和厂商告警图片")

    evaluate_pair_sync(pair.id)
    db.rollback()
    db.expire_all()
    return _pair_out(_get_pair_or_404(db, pair.id))


@app.post(f"{settings.api_prefix}/pairs/{{pair_id}}/review", response_model=PairOut)
def review_pair(
    pair_id: int,
    payload: PairReviewIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    pair = _get_pair_or_404(db, pair_id)
    task = db.get(EvaluationTask, pair.task_id)
    if task is None or task.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="图片对不存在")
    _ensure_task_editable(task)
    pair.manual_result = None if payload.manual_result == "pending" else Judgment(payload.manual_result)
    pair.reason = payload.reason
    recompute_task_score(db, pair.task_id)
    db.commit()
    return _pair_out(_get_pair_or_404(db, pair.id))


@app.get(f"{settings.api_prefix}/images/{{image_id}}/url")
def get_image_url(image_id: int, db: Session = Depends(get_db)):
    image = db.get(ImageAsset, image_id)
    if image is None:
        raise HTTPException(status_code=404, detail="图片不存在")
    return {"url": presigned_get_url(image.object_key)}
