from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from io import BytesIO
from typing import Iterable

import numpy as np
from PIL import Image

from app.config import get_settings
from app.evaluator import Box, box_iou


@dataclass
class TargetDetection:
    frame: Box
    label: str
    confidence: float
    model: str
    prompts: list[str]


@dataclass
class ModelBox:
    box: Box
    label: str
    confidence: float


BASE_PROMPTS = [
    "bus",
    "car",
    "truck",
    "dump truck",
    "motorcycle",
    "bicycle",
    "electric scooter",
    "delivery rider",
    "person",
    "street stall",
    "vendor stall",
    "cart",
    "clothes rack",
    "drying clothes",
    "advertisement",
]

TARGET_MODEL_MAX_PIXELS = 3_000_000


def _prompt_candidates(scenario_name: str | None, category_name: str | None) -> list[str]:
    text = f"{scenario_name or ''} {category_name or ''}"
    prompts: list[str]
    if "车身广告" in text:
        if "公交车" in text:
            prompts = ["bus", "advertisement on bus", "vehicle"]
        else:
            prompts = ["car", "vehicle", "advertisement on vehicle"]
    elif "渣土车" in text or "苫盖" in text or "脏污" in text or "遮挡号牌" in text:
        prompts = ["dump truck", "truck", "vehicle"]
    elif "快递" in text or "逆行" in text or "闯红灯" in text or "越线" in text or "非机动车" in text:
        prompts = ["delivery rider", "electric scooter", "motorcycle", "bicycle", "person"]
    elif "占道经营" in text:
        prompts = ["street stall", "vendor stall", "cart", "table", "umbrella", "person"]
    elif "沿街晾晒" in text:
        prompts = ["drying clothes", "clothes rack", "clothes", "hanger"]
    else:
        prompts = []

    if prompts:
        return prompts[:24]
    return BASE_PROMPTS[:24]


def _context_label(label: str, prompts: list[str]) -> str:
    if not prompts:
        return label
    if label in prompts:
        return label
    if "+" in label and all(part in prompts for part in label.split("+")):
        return label
    return prompts[0]


@lru_cache(maxsize=1)
def _load_model():
    from ultralytics import YOLO

    settings = get_settings()
    return YOLO(settings.target_model_name)


@lru_cache(maxsize=1)
def _load_fallback_model():
    from ultralytics import YOLO

    settings = get_settings()
    return YOLO(settings.target_fallback_model_name)


def _image_from_bytes(image_bytes: bytes) -> Image.Image:
    return Image.open(BytesIO(image_bytes)).convert("RGB")


def _union_box(boxes: Iterable[Box]) -> Box | None:
    rows = list(boxes)
    if not rows:
        return None
    x1 = min(item.x for item in rows)
    y1 = min(item.y for item in rows)
    x2 = max(item.x2 for item in rows)
    y2 = max(item.y2 for item in rows)
    return Box(x1, y1, x2 - x1, y2 - y1)


def _annotation_fallback_target(annotations: list[Box], prompts: list[str]) -> TargetDetection | None:
    frame = _union_box(annotations)
    if frame is None:
        return None
    return TargetDetection(
        frame=frame,
        label=_context_label("annotation fallback", prompts),
        confidence=0.0,
        model="annotation-fallback",
        prompts=prompts,
    )


def _expand_box(box: Box, image_width: int, image_height: int, factor: float = 1.65) -> Box:
    center_x = box.x + box.width / 2
    center_y = box.y + box.height / 2
    width = min(float(image_width), max(box.width * factor, box.width + 80))
    height = min(float(image_height), max(box.height * factor, box.height + 80))
    x = max(0.0, center_x - width / 2)
    y = max(0.0, center_y - height / 2)
    if x + width > image_width:
        x = max(0.0, image_width - width)
    if y + height > image_height:
        y = max(0.0, image_height - height)
    return Box(x, y, width, height)


def _intersection_area(first: Box, second: Box) -> float:
    x1 = max(first.x, second.x)
    y1 = max(first.y, second.y)
    x2 = min(first.x2, second.x2)
    y2 = min(first.y2, second.y2)
    return max(0.0, x2 - x1) * max(0.0, y2 - y1)


def _center_distance_score(first: Box, second: Box) -> float:
    first_x = first.x + first.width / 2
    first_y = first.y + first.height / 2
    second_x = second.x + second.width / 2
    second_y = second.y + second.height / 2
    diagonal = max(1.0, (second.width**2 + second.height**2) ** 0.5)
    distance = ((first_x - second_x) ** 2 + (first_y - second_y) ** 2) ** 0.5
    return max(0.0, 1.0 - distance / diagonal)


def _model_boxes(image: Image.Image, prompts: list[str]) -> list[ModelBox]:
    settings = get_settings()
    model = _load_model()
    if hasattr(model, "set_classes"):
        model.set_classes(prompts)

    result = model.predict(
        source=np.asarray(image),
        conf=settings.target_model_conf,
        imgsz=settings.target_model_imgsz,
        verbose=False,
        device="cpu",
    )[0]
    names = result.names or {}
    rows: list[ModelBox] = []
    if result.boxes is None:
        return rows

    xyxy = result.boxes.xyxy.cpu().numpy()
    conf = result.boxes.conf.cpu().numpy()
    cls = result.boxes.cls.cpu().numpy().astype(int)
    for coords, confidence, class_id in zip(xyxy, conf, cls, strict=False):
        x1, y1, x2, y2 = [float(item) for item in coords.tolist()]
        if x2 <= x1 or y2 <= y1:
            continue
        if isinstance(names, dict):
            label_value = names.get(int(class_id), prompts[int(class_id)] if int(class_id) < len(prompts) else class_id)
        elif isinstance(names, list) and int(class_id) < len(names):
            label_value = names[int(class_id)]
        else:
            label_value = prompts[int(class_id)] if int(class_id) < len(prompts) else class_id
        label = str(label_value)
        rows.append(ModelBox(Box(x1, y1, x2 - x1, y2 - y1), label, float(confidence)))
    return rows


def _fallback_model_boxes(image: Image.Image) -> list[ModelBox]:
    settings = get_settings()
    model = _load_fallback_model()
    result = model.predict(
        source=np.asarray(image),
        conf=settings.target_fallback_model_conf,
        imgsz=settings.target_model_imgsz,
        verbose=False,
        device="cpu",
    )[0]
    names = result.names or {}
    rows: list[ModelBox] = []
    if result.boxes is None:
        return rows

    xyxy = result.boxes.xyxy.cpu().numpy()
    conf = result.boxes.conf.cpu().numpy()
    cls = result.boxes.cls.cpu().numpy().astype(int)
    for coords, confidence, class_id in zip(xyxy, conf, cls, strict=False):
        if isinstance(names, dict):
            label_value = names.get(int(class_id), class_id)
        elif isinstance(names, list) and int(class_id) < len(names):
            label_value = names[int(class_id)]
        else:
            label_value = class_id
        label = str(label_value)
        if label not in {"person", "bicycle", "motorcycle", "car", "bus", "truck"}:
            continue
        x1, y1, x2, y2 = [float(item) for item in coords.tolist()]
        if x2 <= x1 or y2 <= y1:
            continue
        rows.append(ModelBox(Box(x1, y1, x2 - x1, y2 - y1), label, float(confidence)))
    return rows


def _offset_detections(detections: list[ModelBox], offset_x: float, offset_y: float) -> list[ModelBox]:
    return [
        ModelBox(
            Box(item.box.x + offset_x, item.box.y + offset_y, item.box.width, item.box.height),
            item.label,
            item.confidence,
        )
        for item in detections
    ]


def _model_boxes_near_annotations(image: Image.Image, annotations: list[Box], prompts: list[str]) -> list[ModelBox]:
    annotation_union = _union_box(annotations)
    if annotation_union is None:
        return []
    search_region = _expand_box(annotation_union, image.width, image.height, factor=2.8)
    left = max(0, int(search_region.x))
    top = max(0, int(search_region.y))
    right = min(image.width, int(search_region.x2))
    bottom = min(image.height, int(search_region.y2))
    if right <= left or bottom <= top:
        return []
    crop = image.crop((left, top, right, bottom))
    crop_detections = _model_boxes(crop, prompts) + _fallback_model_boxes(crop)
    return _offset_detections(crop_detections, float(left), float(top))


def _choose_target(
    detections: list[ModelBox],
    annotations: list[Box],
    image_width: int,
    image_height: int,
    scenario_name: str | None,
    category_name: str | None,
) -> ModelBox | None:
    if not detections:
        return None
    annotation_union = _union_box(annotations)
    if annotation_union is None:
        return None

    search_region = _expand_box(annotation_union, image_width, image_height)
    text = f"{scenario_name or ''} {category_name or ''}"
    is_rider_case = any(keyword in text for keyword in ("快递", "逆行", "闯红灯", "越线", "非机动车"))
    related: list[tuple[float, ModelBox]] = []
    for detection in detections:
        intersection = _intersection_area(detection.box, search_region)
        if intersection <= 0:
            continue
        annotation_cover = _intersection_area(detection.box, annotation_union) / max(1.0, annotation_union.area)
        detection_cover = _intersection_area(detection.box, annotation_union) / max(1.0, detection.box.area)
        iou = box_iou(detection.box, annotation_union, mode="image")
        distance_score = _center_distance_score(detection.box, annotation_union)
        area_balance = min(detection.box.area, annotation_union.area) / max(detection.box.area, annotation_union.area, 1.0)
        score = detection.confidence * 2.0 + iou * 2.2 + annotation_cover * 1.6 + detection_cover + distance_score + area_balance * 0.3
        related.append((score, detection))

    if not related:
        return None

    related.sort(key=lambda item: item[0], reverse=True)
    if is_rider_case:
        top_score = related[0][0]
        mergeable = [
            item
            for score, item in related[:5]
            if score >= top_score * 0.55 and item.label in {"person", "motorcycle", "bicycle", "electric scooter", "delivery rider"}
        ]
        merged = _union_box(item.box for item in mergeable)
        if merged is not None:
            confidence = max(item.confidence for item in mergeable)
            labels = "+".join(dict.fromkeys(item.label for item in mergeable))
            return ModelBox(merged, labels, confidence)

    return related[0][1]


def detect_violation_target(
    image_bytes: bytes,
    annotations: list[Box],
    scenario_name: str | None,
    category_name: str | None,
) -> TargetDetection | None:
    image = _image_from_bytes(image_bytes)
    prompts = _prompt_candidates(scenario_name, category_name)
    if annotations and image.width * image.height > TARGET_MODEL_MAX_PIXELS:
        return _annotation_fallback_target(annotations, prompts)
    detections = (
        _model_boxes_near_annotations(image, annotations, prompts)
        + _model_boxes(image, prompts)
        + _fallback_model_boxes(image)
    )
    target = _choose_target(detections, annotations, image.width, image.height, scenario_name, category_name)
    if target is None:
        return _annotation_fallback_target(annotations, prompts)
    return TargetDetection(
        frame=target.box,
        label=_context_label(target.label, prompts),
        confidence=target.confidence,
        model=get_settings().target_model_name,
        prompts=prompts,
    )
