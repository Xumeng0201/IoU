#!/usr/bin/env python3
import base64
import json
import mimetypes
import re
import subprocess
import tempfile
from http.server import SimpleHTTPRequestHandler
from pathlib import Path
from socketserver import TCPServer
from urllib.parse import urlparse

from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parent


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path != "/api/ocr-time":
            self.send_error(404)
            return

        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length) or b"{}")
        image_data = payload.get("image", "")
        time_key = ocr_time_key(image_data)
        body = json.dumps({"timeKey": time_key}, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def guess_type(self, path):
        if path.endswith(".js"):
            return "text/javascript"
        return mimetypes.guess_type(path)[0] or "application/octet-stream"


def ocr_time_key(data_url):
    if "," not in data_url:
        return ""
    _, raw = data_url.split(",", 1)
    try:
        image_bytes = base64.b64decode(raw)
    except Exception:
        return ""

    with tempfile.TemporaryDirectory() as tmpdir:
        input_path = Path(tmpdir) / "crop.png"
        output_base = Path(tmpdir) / "ocr"
        input_path.write_bytes(image_bytes)

        try:
            image = Image.open(input_path).convert("L")
            image = ImageOps.autocontrast(image)
            image = image.point(lambda value: 255 if value > 155 else 0)
            image.save(input_path)
            subprocess.run(
                [
                    "tesseract",
                    str(input_path),
                    str(output_base),
                    "--psm",
                    "6",
                    "-l",
                    "eng",
                    "-c",
                    "tessedit_char_whitelist=0123456789:-_ /",
                ],
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            text = (output_base.with_suffix(".txt")).read_text(errors="ignore")
        except Exception:
            return ""

    return normalize_time_key(text)


def normalize_time_key(text):
    compact = re.sub(r"\s+", " ", text)
    full = re.search(
        r"(20\d{2})\D{0,3}(\d{1,2})\D{0,3}(\d{1,2})\D{0,6}(\d{1,2})\D{0,3}(\d{2})\D{0,3}(\d{2})",
        compact,
    )
    if full:
        year, month, day, hour, minute, second = full.groups()
        return f"{year}-{int(month):02d}-{int(day):02d} {int(hour):02d}:{minute}:{second}"

    clock = re.search(r"(\d{1,2})\D{1,3}(\d{2})\D{1,3}(\d{2})", compact)
    if clock:
        hour, minute, second = clock.groups()
        return f"{int(hour):02d}:{minute}:{second}"

    return ""


if __name__ == "__main__":
    with TCPServer(("127.0.0.1", 4174), Handler) as httpd:
        print("Serving POC site with OCR on http://127.0.0.1:4174/index.html")
        httpd.serve_forever()
