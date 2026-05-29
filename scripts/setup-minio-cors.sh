#!/usr/bin/env bash
# 本地 MinIO 已运行时，为浏览器直传配置 CORS
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
mc alias set iou-local http://127.0.0.1:9000 minioadmin minioadmin
mc mb -p iou-local/iou-images 2>/dev/null || true
mc cors set iou-local/iou-images "$ROOT/scripts/minio-cors.json"
echo "CORS configured for bucket iou-images"
