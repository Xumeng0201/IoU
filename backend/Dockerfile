FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    YOLO_CONFIG_DIR=/tmp

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends default-libmysqlclient-dev gcc git libglib2.0-0 libgl1 tesseract-ocr tesseract-ocr-chi-sim \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu torch==2.5.1 torchvision==0.20.1
RUN pip install --no-cache-dir -r requirements.txt
RUN python - <<'PY'
from ultralytics import YOLO

model = YOLO("yolov8s-world.pt")
model.set_classes(["bus"])
YOLO("yolov8s.pt")
PY

COPY app ./app
COPY worker ./worker

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
