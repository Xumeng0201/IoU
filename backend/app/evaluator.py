from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO

import numpy as np
from PIL import Image


@dataclass
class Box:
    x: float
    y: float
    width: float
    height: float

    @property
    def x2(self) -> float:
        return self.x + self.width

    @property
    def y2(self) -> float:
        return self.y + self.height

    @property
    def area(self) -> float:
        return max(0.0, self.width) * max(0.0, self.height)

    def as_dict(self) -> dict[str, float]:
        return {"x": self.x, "y": self.y, "width": self.width, "height": self.height}


def red_mask(image: Image.Image) -> np.ndarray:
    arr = np.asarray(image.convert("RGB")).astype(np.int16)
    red = arr[:, :, 0]
    green = arr[:, :, 1]
    blue = arr[:, :, 2]
    return (red > 150) & ((red - green) > 45) & ((red - blue) > 45) & (red > green * 1.18) & (red > blue * 1.18)


def _component_boxes(mask: np.ndarray) -> list[Box]:
    height, width = mask.shape
    visited = np.zeros_like(mask, dtype=bool)
    ys, xs = np.where(mask)
    boxes: list[Box] = []

    for start_y, start_x in zip(ys.tolist(), xs.tolist(), strict=False):
        if visited[start_y, start_x]:
            continue
        stack = [(start_y, start_x)]
        visited[start_y, start_x] = True
        min_x = max_x = start_x
        min_y = max_y = start_y
        area = 0

        while stack:
            y, x = stack.pop()
            area += 1
            min_x = min(min_x, x)
            max_x = max(max_x, x)
            min_y = min(min_y, y)
            max_y = max(max_y, y)
            for ny in (y - 1, y, y + 1):
                if ny < 0 or ny >= height:
                    continue
                for nx in (x - 1, x, x + 1):
                    if nx < 0 or nx >= width or visited[ny, nx] or not mask[ny, nx]:
                        continue
                    visited[ny, nx] = True
                    stack.append((ny, nx))

        box_w = max_x - min_x + 1
        box_h = max_y - min_y + 1
        if area < 16 or box_w < 8 or box_h < 8:
            continue
        boxes.append(Box(float(min_x), float(min_y), float(box_w), float(box_h)))

    return boxes


def _line_score(mask: np.ndarray, box: Box) -> float:
    x1 = max(0, int(box.x))
    y1 = max(0, int(box.y))
    x2 = min(mask.shape[1], int(box.x2))
    y2 = min(mask.shape[0], int(box.y2))
    region = mask[y1:y2, x1:x2]
    if region.size == 0:
        return 0.0

    h, w = region.shape
    band = max(2, min(8, int(min(w, h) * 0.08)))
    edge = np.zeros_like(region, dtype=bool)
    edge[:band, :] = True
    edge[-band:, :] = True
    edge[:, :band] = True
    edge[:, -band:] = True

    red_count = int(region.sum())
    if red_count == 0:
        return 0.0
    edge_count = int((region & edge).sum())
    fill_ratio = red_count / float(max(1, w * h))
    edge_ratio = edge_count / float(red_count)
    return edge_ratio * (1.0 - min(fill_ratio * 8, 0.8))


def _coverage_ratio(values: np.ndarray) -> float:
    return float(values.sum()) / float(max(1, values.size))


def _annotation_metrics(mask: np.ndarray, box: Box) -> dict[str, float]:
    image_height, image_width = mask.shape
    x1 = max(0, int(round(box.x)))
    y1 = max(0, int(round(box.y)))
    x2 = min(image_width, int(round(box.x2)))
    y2 = min(image_height, int(round(box.y2)))
    region = mask[y1:y2, x1:x2]
    if region.size == 0:
        return {"red_count": 0.0, "fill_ratio": 0.0, "edge_ratio": 0.0, "edge_average": 0.0, "edge_min": 0.0}

    height, width = region.shape
    band = max(2, min(10, round(min(width, height) * 0.025)))
    top_columns = region[:band, :].any(axis=0)
    bottom_columns = region[-band:, :].any(axis=0)
    left_rows = region[:, :band].any(axis=1)
    right_rows = region[:, -band:].any(axis=1)
    edge = np.zeros_like(region, dtype=bool)
    edge[:band, :] = True
    edge[-band:, :] = True
    edge[:, :band] = True
    edge[:, -band:] = True
    red_count = int(region.sum())
    edge_count = int((region & edge).sum())
    coverages = [
        _coverage_ratio(top_columns),
        _coverage_ratio(bottom_columns),
        _coverage_ratio(left_rows),
        _coverage_ratio(right_rows),
    ]
    return {
        "red_count": float(red_count),
        "fill_ratio": red_count / float(max(1, width * height)),
        "edge_ratio": edge_count / float(max(1, red_count)),
        "strong_sides": float(sum(1 for item in coverages if item >= 0.62)),
        "edge_average": sum(coverages) / 4.0,
        "edge_min": min(coverages),
    }


def _passes_box_size(box: Box, image_width: int, image_height: int) -> bool:
    image_area = image_width * image_height
    return (
        box.width >= 10
        and box.height >= 10
        and box.width / image_width >= 0.006
        and box.height / image_height >= 0.008
        and box.area / image_area >= 0.00008
        and box.area / image_area <= 0.65
    )


def _choose_outer_line_pair(bands: list[tuple[int, int, int]], span: int) -> tuple[tuple[int, int, int], tuple[int, int, int]] | None:
    if len(bands) < 2:
        return None
    best: tuple[tuple[int, int, int], tuple[int, int, int]] | None = None
    best_score = -1.0
    for start_index, first in enumerate(bands):
        for second in bands[start_index + 1 :]:
            distance = second[1] - first[0] + 1
            if distance / max(1, span) < 0.18:
                continue
            score = distance * (first[2] + second[2])
            if score > best_score:
                best_score = float(score)
                best = (first, second)
    return best


def _refine_annotation_candidate(mask: np.ndarray, box: Box) -> Box | None:
    image_height, image_width = mask.shape
    x1 = max(0, int(round(box.x)))
    y1 = max(0, int(round(box.y)))
    x2 = min(image_width, int(round(box.x2)))
    y2 = min(image_height, int(round(box.y2)))
    region = mask[y1:y2, x1:x2]
    if region.size == 0:
        return None

    height, width = region.shape
    horizontal_bands = _line_bands(region.sum(axis=1), max(10, round(width * 0.35)))
    vertical_bands = _line_bands(region.sum(axis=0), max(10, round(height * 0.35)))
    horizontal_pair = _choose_outer_line_pair(horizontal_bands, height)
    vertical_pair = _choose_outer_line_pair(vertical_bands, width)
    if horizontal_pair is None or vertical_pair is None:
        return None

    top, bottom = horizontal_pair
    left, right = vertical_pair
    top_center = round((top[0] + top[1]) / 2)
    bottom_center = round((bottom[0] + bottom[1]) / 2)
    left_center = round((left[0] + left[1]) / 2)
    right_center = round((right[0] + right[1]) / 2)
    refined = Box(
        float(x1 + left_center),
        float(y1 + top_center),
        float(right_center - left_center + 1),
        float(bottom_center - top_center + 1),
    )
    return refined if _passes_box_size(refined, image_width, image_height) else None


def _candidate_score(mask: np.ndarray, box: Box) -> float | None:
    image_height, image_width = mask.shape
    if not _passes_box_size(box, image_width, image_height):
        return None
    aspect_ratio = box.width / max(1.0, box.height)
    if aspect_ratio > 12 or aspect_ratio < 0.08:
        return None
    metrics = _annotation_metrics(mask, box)
    perimeter_estimate = 2 * (box.width + box.height)
    if metrics["red_count"] < max(24.0, perimeter_estimate * 0.12):
        return None
    if metrics["fill_ratio"] < 0.0015 or metrics["fill_ratio"] > 0.35:
        return None
    if metrics["strong_sides"] < 3 or metrics["edge_average"] < 0.62:
        return None
    fill_penalty = 1 - min(metrics["fill_ratio"] / 0.35, 1) * 0.35
    edge_strength = max(metrics["edge_min"], metrics["edge_average"] * (metrics["strong_sides"] / 4.0))
    return metrics["edge_average"] * edge_strength * fill_penalty * box.area


def _line_bands(counts: np.ndarray, threshold: int) -> list[tuple[int, int, int]]:
    bands: list[tuple[int, int, int]] = []
    start: int | None = None
    peak = 0
    for index in range(len(counts) + 1):
        active = index < len(counts) and int(counts[index]) >= threshold
        if active and start is None:
            start = index
            peak = int(counts[index])
        elif active:
            peak = max(peak, int(counts[index]))
        elif not active and start is not None:
            bands.append((start, index - 1, peak))
            start = None
            peak = 0
    return bands


def _horizontal_strip_coverage(mask: np.ndarray, band: tuple[int, int, int], x1: int, x2: int) -> float:
    y1 = max(0, band[0] - 2)
    y2 = min(mask.shape[0] - 1, band[1] + 2)
    region = mask[y1 : y2 + 1, x1 : x2 + 1]
    return _coverage_ratio(region.any(axis=0))


def _vertical_strip_coverage(mask: np.ndarray, band: tuple[int, int, int], y1: int, y2: int) -> float:
    x1 = max(0, band[0] - 2)
    x2 = min(mask.shape[1] - 1, band[1] + 2)
    region = mask[y1 : y2 + 1, x1 : x2 + 1]
    return _coverage_ratio(region.any(axis=1))


def _nms_scored(candidates: list[tuple[float, Box]], threshold: float) -> list[tuple[float, Box]]:
    kept: list[tuple[float, Box]] = []
    for score, box in sorted(candidates, key=lambda item: item[0], reverse=True):
        if any(box_iou(box, other, mode="image") > threshold for _, other in kept):
            continue
        kept.append((score, box))
    return kept


def _filter_candidates_by_scale(candidates: list[tuple[float, Box]], image_width: int, image_height: int) -> list[tuple[float, Box]]:
    if len(candidates) <= 1:
        return candidates
    image_area = image_width * image_height
    max_area = max(box.area for _, box in candidates)
    if max_area / image_area < 0.01:
        return candidates
    return [(score, box) for score, box in candidates if box.area / max_area >= 0.12]


def _strict_rectangles_from_mask(mask: np.ndarray) -> list[Box]:
    image_height, image_width = mask.shape
    horizontal_bands = _line_bands(mask.sum(axis=1), max(8, round(image_width * 0.008)))
    vertical_bands = _line_bands(mask.sum(axis=0), max(8, round(image_height * 0.008)))
    candidates: list[tuple[float, Box]] = []

    for top_index, top in enumerate(horizontal_bands):
        for bottom in horizontal_bands[top_index + 1 :]:
            for left_index, left in enumerate(vertical_bands):
                for right in vertical_bands[left_index + 1 :]:
                    box = Box(float(left[0]), float(top[0]), float(right[1] - left[0] + 1), float(bottom[1] - top[0] + 1))
                    if not _passes_box_size(box, image_width, image_height):
                        continue
                    top_coverage = _horizontal_strip_coverage(mask, top, left[0], right[1])
                    bottom_coverage = _horizontal_strip_coverage(mask, bottom, left[0], right[1])
                    left_coverage = _vertical_strip_coverage(mask, left, top[0], bottom[1])
                    right_coverage = _vertical_strip_coverage(mask, right, top[0], bottom[1])
                    edge_average = (top_coverage + bottom_coverage + left_coverage + right_coverage) / 4.0
                    edge_min = min(top_coverage, bottom_coverage, left_coverage, right_coverage)
                    strong_sides = sum(1 for value in (top_coverage, bottom_coverage, left_coverage, right_coverage) if value >= 0.62)
                    if strong_sides < 3 or edge_average < 0.68:
                        continue
                    score = _candidate_score(mask, box)
                    if score is None:
                        continue
                    candidates.append((score, box))

    return [box for _, box in _nms_scored(candidates, 0.2)]


def _merge_overlapping(boxes: list[Box], gap: int = 6) -> list[Box]:
    merged = boxes[:]
    changed = True
    while changed:
        changed = False
        next_boxes: list[Box] = []
        used = [False] * len(merged)
        for i, first in enumerate(merged):
            if used[i]:
                continue
            current = first
            used[i] = True
            for j in range(i + 1, len(merged)):
                if used[j]:
                    continue
                other = merged[j]
                near_x = current.x <= other.x2 + gap and other.x <= current.x2 + gap
                near_y = current.y <= other.y2 + gap and other.y <= current.y2 + gap
                if near_x and near_y:
                    x1 = min(current.x, other.x)
                    y1 = min(current.y, other.y)
                    x2 = max(current.x2, other.x2)
                    y2 = max(current.y2, other.y2)
                    current = Box(x1, y1, x2 - x1, y2 - y1)
                    used[j] = True
                    changed = True
            next_boxes.append(current)
        merged = next_boxes
    return merged


def _dedupe_boxes(boxes: list[Box]) -> list[Box]:
    boxes = sorted(boxes, key=lambda item: item.area, reverse=True)
    kept: list[Box] = []
    for box in boxes:
        if any(box_iou(box, other, mode="image") > 0.35 for other in kept):
            continue
        kept.append(box)
    return sorted(kept, key=lambda item: (item.y, item.x))


def detect_red_boxes(image_bytes: bytes) -> tuple[list[Box], tuple[int, int]]:
    image = Image.open(BytesIO(image_bytes)).convert("RGB")
    mask = red_mask(image)
    candidates: list[tuple[float, Box]] = []

    for box in [*_component_boxes(mask), *_strict_rectangles_from_mask(mask)]:
        candidate = _refine_annotation_candidate(mask, box) or box
        score = _candidate_score(mask, candidate)
        if score is not None:
            candidates.append((score, candidate))

    scored = _filter_candidates_by_scale(_nms_scored(candidates, 0.35), image.width, image.height)
    boxes = [box for _, box in scored[:8]]
    return _dedupe_boxes(boxes), (image.width, image.height)


def box_iou(first: Box, second: Box, mode: str = "target") -> float:
    if mode == "target":
        intersection = min(first.width, second.width) * min(first.height, second.height)
        union = first.area + second.area - intersection
        return 0.0 if union <= 0 else intersection / union

    x1 = max(first.x, second.x)
    y1 = max(first.y, second.y)
    x2 = min(first.x2, second.x2)
    y2 = min(first.y2, second.y2)
    intersection = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    union = first.area + second.area - intersection
    return 0.0 if union <= 0 else intersection / union


def match_boxes(
    gt_boxes: list[Box],
    vendor_boxes: list[Box],
    threshold: float,
    mode: str = "target",
) -> tuple[list[dict], dict[str, int | float]]:
    candidates: list[tuple[float, int, int]] = []
    for gt_index, gt_box in enumerate(gt_boxes):
        for vendor_index, vendor_box in enumerate(vendor_boxes):
            candidates.append((box_iou(gt_box, vendor_box, mode=mode), gt_index, vendor_index))
    candidates.sort(reverse=True, key=lambda item: item[0])

    matched_gt: set[int] = set()
    matched_vendor: set[int] = set()
    results: list[dict] = []

    for iou, gt_index, vendor_index in candidates:
        if iou < threshold or gt_index in matched_gt or vendor_index in matched_vendor:
            continue
        matched_gt.add(gt_index)
        matched_vendor.add(vendor_index)
        results.append({"result": "TP", "iou": iou, "gt_index": gt_index, "vendor_index": vendor_index})

    for vendor_index in range(len(vendor_boxes)):
        if vendor_index not in matched_vendor:
            best_iou = max((box_iou(gt, vendor_boxes[vendor_index], mode=mode) for gt in gt_boxes), default=0.0)
            results.append({"result": "FP", "iou": best_iou, "gt_index": None, "vendor_index": vendor_index})

    for gt_index in range(len(gt_boxes)):
        if gt_index not in matched_gt:
            best_iou = max((box_iou(gt_boxes[gt_index], vendor, mode=mode) for vendor in vendor_boxes), default=0.0)
            results.append({"result": "FN", "iou": best_iou, "gt_index": gt_index, "vendor_index": None})

    tp = sum(1 for item in results if item["result"] == "TP")
    fp = sum(1 for item in results if item["result"] == "FP")
    fn = sum(1 for item in results if item["result"] == "FN")
    max_iou = max((float(item["iou"]) for item in results), default=0.0)
    return results, {"tp": tp, "fp": fp, "fn": fn, "max_iou": max_iou}


def score_counts(tp: int, fp: int, fn: int) -> dict[str, float]:
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"precision": precision, "recall": recall, "f1": f1}
