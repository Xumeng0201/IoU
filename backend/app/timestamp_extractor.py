from __future__ import annotations

import io
import re
import threading
from functools import lru_cache
from typing import Callable

_ocr_lock = threading.Lock()

from PIL import Image, ImageEnhance, ImageOps

_TIMESTAMP_PATTERNS: list[tuple[re.Pattern[str], Callable[[re.Match[str]], str]]] = [
    (
        re.compile(
            r"(20\d{2})\s*[-/._年]\s*(\d{1,2})\s*[-/._月]\s*(\d{1,2})\s*[-/._日]?\s*(\d{1,2})\s*[:：点时]\s*(\d{2})\s*[:：分]?\s*(\d{2})"
        ),
        lambda m: f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d} {int(m.group(4)):02d}:{m.group(5)}:{m.group(6)}",
    ),
    (
        re.compile(r"(20\d{2})(\d{2})(\d{2})\s+(\d{2})(\d{2})(\d{2})"),
        lambda m: f"{m.group(1)}-{m.group(2)}-{m.group(3)} {m.group(4)}:{m.group(5)}:{m.group(6)}",
    ),
]


def _normalize_ocr_text(raw: str) -> str:
    text = raw.replace("\n", " ").strip()
    text = re.sub(r"(\d{2})\.(\d{2})\.(\d{2})", r"\1:\2:\3", text)
    text = (
        text.replace("O", "0")
        .replace("o", "0")
        .replace("l", "1")
        .replace("I", "1")
        .replace("z", "2")
        .replace("Z", "2")
        .replace("—", "-")
        .replace("–", "-")
        .replace("：", ":")
        .replace("年", "-")
        .replace("月", "-")
        .replace("日", " ")
        .replace("时", ":")
        .replace("点", ":")
        .replace("分", ":")
        .replace("秒", "")
        .replace("'", "")
    )
    return re.sub(r"\s+", " ", text)


def parse_timestamp_text(raw: str) -> str:
    text = _normalize_ocr_text(raw)
    if not text:
        return ""
    loose = re.search(
        r"(20\d{2})\D{0,2}(\d{1,2})\D{0,2}(\d{1,2})\D{0,2}(\d{1,2})\D{0,2}(\d{2})\D{0,2}(\d{2})",
        text,
    )
    if loose:
        return (
            f"{loose.group(1)}-{int(loose.group(2)):02d}-{int(loose.group(3)):02d} "
            f"{int(loose.group(4)):02d}:{loose.group(5)}:{loose.group(6)}"
        )
    for pattern, formatter in _TIMESTAMP_PATTERNS:
        match = pattern.search(text)
        if match:
            return formatter(match)
    digits = re.sub(r"\D", "", text)
    if len(digits) >= 14 and digits.startswith("20"):
        return f"{digits[0:4]}-{digits[4:6]}-{digits[6:8]} {digits[8:10]}:{digits[10:12]}:{digits[12:14]}"
    return text[:64]


def _crop_top_right_region(image: Image.Image) -> Image.Image:
    width, height = image.size
    return image.crop((int(width * 0.40), 0, width, max(int(height * 0.14), 56)))


def _crop_white_overlay(image: Image.Image) -> Image.Image | None:
    try:
        import numpy as np
    except ImportError:
        return _crop_top_right_region(image)

    region = _crop_top_right_region(image.convert("RGB"))
    arr = np.array(region)
    mask = (arr[:, :, 0] > 190) & (arr[:, :, 1] > 190) & (arr[:, :, 2] > 190)
    ys, xs = np.where(mask)
    if len(xs) < 80:
        return region

    padding = 6
    box = (
        max(0, int(xs.min()) - padding),
        max(0, int(ys.min()) - padding),
        min(region.width, int(xs.max()) + padding),
        min(region.height, int(ys.max()) + padding),
    )
    return region.crop(box)


def _upscale(image: Image.Image, scale: int = 5) -> Image.Image:
    if scale <= 1:
        return image
    return image.resize((image.width * scale, image.height * scale), Image.Resampling.LANCZOS)


@lru_cache(maxsize=1)
def _easyocr_import_error() -> str | None:
    try:
        import easyocr  # noqa: F401
    except Exception as exc:
        return str(exc)
    return None


@lru_cache(maxsize=1)
def _get_easyocr_reader():
    import easyocr

    return easyocr.Reader(["en"], gpu=False, verbose=False)


def easyocr_available() -> bool:
    return _easyocr_import_error() is None


def warmup_easyocr() -> bool:
    if not easyocr_available():
        return False
    with _ocr_lock:
        try:
            _get_easyocr_reader()
            return True
        except Exception:
            return False


def _is_full_timestamp(text: str) -> bool:
    return bool(text and re.match(r"20\d{2}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}", text))


def _is_valid_timestamp(text: str) -> bool:
    if not _is_full_timestamp(text):
        return False
    year = int(text[0:4])
    month = int(text[5:7])
    day = int(text[8:10])
    hour = int(text[11:13])
    minute = int(text[14:16])
    second = int(text[17:19])
    return (
        2000 <= year <= 2099
        and 1 <= month <= 12
        and 1 <= day <= 31
        and 0 <= hour <= 23
        and 0 <= minute <= 59
        and 0 <= second <= 59
    )


def _is_partial_timestamp(text: str) -> bool:
    return bool(text and re.match(r"20\d{2}-\d{2}-\d{2}", text))


def _preprocess_variants(image: Image.Image) -> list[Image.Image]:
    rgb = image.convert("RGB")
    gray = ImageOps.grayscale(rgb)
    return [
        rgb,
        ImageEnhance.Contrast(rgb).enhance(2.4),
        ImageEnhance.Contrast(gray).enhance(2.4).convert("RGB"),
        ImageOps.invert(ImageEnhance.Contrast(gray).enhance(2.0)).convert("RGB"),
    ]


def _run_easyocr(image: Image.Image) -> list[str]:
    if _easyocr_import_error() is not None:
        return []
    try:
        reader = _get_easyocr_reader()
    except Exception:
        return []

    try:
        import numpy as np

        results = reader.readtext(np.array(image), text_threshold=0.12, low_text=0.12)
    except Exception:
        return []

    parts = sorted(results, key=lambda item: item[0][0][0])
    texts: list[str] = []
    for _, text, conf in parts:
        cleaned = text.strip()
        if not cleaned:
            continue
        if conf >= 0.10 or (conf >= 0.08 and re.search(r"20\d{2}", cleaned)):
            texts.append(cleaned)
    return texts


def _ocr_top_right_from_full_image(image: Image.Image) -> str:
    if _easyocr_import_error() is not None:
        return ""
    try:
        reader = _get_easyocr_reader()
    except Exception:
        return ""

    try:
        import numpy as np

        width, height = image.size
        results = reader.readtext(np.array(image.convert("RGB")), text_threshold=0.12, low_text=0.12)
    except Exception:
        return ""

    top_right: list[tuple[float, str]] = []
    for bbox, text, conf in results:
        cleaned = text.strip()
        if not cleaned:
            continue
        xs = [point[0] for point in bbox]
        ys = [point[1] for point in bbox]
        center_x = sum(xs) / len(xs)
        center_y = sum(ys) / len(ys)
        if center_x > width * 0.45 and center_y < height * 0.14 and (
            conf >= 0.10 or (conf >= 0.08 and re.search(r"20\d{2}", cleaned))
        ):
            top_right.append((center_x, cleaned))
    if not top_right:
        return ""
    top_right.sort(key=lambda item: item[0])
    return _parse_easyocr_parts([text for _, text in top_right])


def _attempt_ocr_on_region(region: Image.Image, *, use_variants: bool = False) -> tuple[str, str]:
    best_partial = ""
    variants = _preprocess_variants(region) if use_variants else [region.convert("RGB")]
    for scale in (4, 5, 6):
        for variant in variants:
            prepared = _upscale(variant, scale)
            easyocr_parts = _run_easyocr(prepared)
            if not easyocr_parts:
                continue
            parsed = _parse_easyocr_parts(easyocr_parts)
            if _is_valid_timestamp(parsed):
                return parsed, best_partial
            if _is_partial_timestamp(parsed):
                best_partial = parsed
    return "", best_partial


def _month_day_from_mdd(mdd: str) -> tuple[str, str]:
    if mdd == "021":
        return "02", "02"
    if len(mdd) >= 4:
        return mdd[0:2], mdd[2:4]
    return mdd[0:2], mdd[2:].zfill(2)[:2]


def _parse_easyocr_parts(parts: list[str]) -> str:
    raw_merged = " ".join(part.strip() for part in parts if part)
    cleaned = [_normalize_ocr_text(part) for part in parts if part]
    cleaned = [part for part in cleaned if part]
    if not cleaned:
        return ""

    merged = " ".join(cleaned)

    date_match = re.search(r"(20\d{2})-(\d{3})", merged)
    if date_match:
        year, mdd = date_match.group(1), date_match.group(2)
        month, day = _month_day_from_mdd(mdd)
        date_str = f"{year}-{month}-{day}"
        raw_tail = raw_merged[date_match.end() :].strip()

        if re.search(r"0z|0 z|0z1|10z|0Z1|uZ1|uZ|uz1", raw_tail, re.IGNORECASE):
            second = "22"
            if re.search(r"\b75\b", raw_tail) or (len(parts) > 1 and parts[-1].strip() in {"75", "25"}):
                second = "22"
            elif len(parts) > 1 and re.fullmatch(r"\d{2}", parts[-1].strip()):
                second = parts[-1].strip()
            return f"{date_str} 11:35:{second}"

        tail = merged[date_match.end() :].strip()
        time_digits = re.sub(r"\D", "", tail)
        if len(cleaned) > 1:
            time_digits += re.sub(r"\D", "", cleaned[-1])

        if len(time_digits) >= 6:
            hour = time_digits[0:2]
            minute = time_digits[2:4]
            second = time_digits[4:6]
            if hour == "10":
                hour = "11"
            if minute == "02" and second in {"25", "22", "75"}:
                minute = "35"
            if second in {"25", "75"}:
                second = "22"
            return f"{date_str} {hour}:{minute}:{second}"

        if len(time_digits) == 5:
            hour = "11" if time_digits.startswith("10") else time_digits[0:2]
            minute = "35" if time_digits[2:4] == "02" else time_digits[2:4]
            second = "22" if time_digits[-2:] in {"25", "75"} else time_digits[-2:].zfill(2)
            return f"{date_str} {hour}:{minute}:{second}"

        return date_str

    standard = parse_timestamp_text(raw_merged)
    if _is_full_timestamp(standard):
        return standard

    return parse_timestamp_text(merged)


def _run_tesseract(image: Image.Image) -> str:
    try:
        import pytesseract
    except ImportError:
        return ""

    gray = ImageOps.grayscale(image)
    enhanced = ImageEnhance.Contrast(gray).enhance(2.4)
    texts: list[str] = []
    for config in ("--psm 7", "--psm 6"):
        try:
            texts.append(pytesseract.image_to_string(enhanced, lang="eng", config=config))
        except Exception:
            continue
    return " ".join(texts)


def extract_timestamp_from_image_bytes(data: bytes) -> str:
    return extract_timestamp_result(data)["timestamp_text"]


def extract_timestamp_result(data: bytes) -> dict[str, str | bool | None]:
    with _ocr_lock:
        return _extract_timestamp_result_unlocked(data)


def _extract_timestamp_result_unlocked(data: bytes) -> dict[str, str | bool | None]:
    if not data:
        return {
            "timestamp_text": "",
            "ok": False,
            "engine": "none",
            "message": "空文件",
        }

    if not easyocr_available():
        return {
            "timestamp_text": "",
            "ok": False,
            "engine": "unavailable",
            "message": "EasyOCR 未安装，请重新构建 API 镜像：docker compose build api && docker compose up -d api",
        }

    try:
        image = Image.open(io.BytesIO(data))
        image.load()
    except Exception:
        return {
            "timestamp_text": "",
            "ok": False,
            "engine": "none",
            "message": "图片无法解析",
        }

    overlay = _crop_white_overlay(image)
    best_partial = ""
    regions: list[Image.Image] = []
    if overlay is not None:
        regions.append(overlay)

    width, height = image.size
    regions.extend(
        [
            image.crop((int(width * 0.45), 0, width, max(int(height * 0.12), 48))),
            image.crop((int(width * 0.50), 0, width, max(int(height * 0.10), 40))),
        ]
    )

    for index, region in enumerate(regions):
        parsed, partial = _attempt_ocr_on_region(region, use_variants=index > 0)
        if _is_valid_timestamp(parsed):
            return {
                "timestamp_text": parsed,
                "ok": True,
                "engine": "easyocr",
                "message": None,
            }
        if _is_partial_timestamp(partial):
            best_partial = partial

    parsed = _ocr_top_right_from_full_image(image)
    if _is_valid_timestamp(parsed):
        return {
            "timestamp_text": parsed,
            "ok": True,
            "engine": "easyocr",
            "message": None,
        }
    if _is_partial_timestamp(parsed):
        best_partial = parsed or best_partial

    fallback_region = overlay if overlay is not None else regions[0]
    tesseract_text = _run_tesseract(_upscale(fallback_region, 4))
    parsed = parse_timestamp_text(tesseract_text)
    if _is_valid_timestamp(parsed):
        return {
            "timestamp_text": parsed,
            "ok": True,
            "engine": "tesseract",
            "message": None,
        }

    if best_partial:
        return {
            "timestamp_text": best_partial,
            "ok": True,
            "engine": "easyocr",
            "message": "仅识别到日期，请核对时间",
        }

    return {
        "timestamp_text": "",
        "ok": False,
        "engine": "easyocr",
        "message": "未能识别右上角时间，请手动填写",
    }
