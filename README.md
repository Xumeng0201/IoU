# 视觉大模型场景验证效果评测平台

用于视觉大模型 POC 场景验证效果评测。平台支持上传人工标准答案图片和厂商告警图片，自动识别图片中已经绘制好的红色标识框，并结合违规目标检测、时间戳匹配和 IoU 计算，统计 TP、FP、FN、Precision、Recall、F1，最终支撑多厂商效果排名与人工复核。

## 当前架构

本项目已经改造为前后端分离架构：

```text
frontend/ Vue 3 + Vite
    |
    | HTTP API
    v
backend/ FastAPI + SQLAlchemy
    |
    +-- MySQL 8.0       保存任务、图片元数据、标识框、目标框、评测结果
    +-- MinIO           保存标准答案图片和厂商告警图片原文件
    +-- Redis           Celery 消息队列
    +-- Celery Worker   执行单图/批量图片对评测
```

默认通过 `docker-compose.yml` 启动完整环境。

## 核心功能

- 首页：展示厂商综合 F1、Precision、Recall、TP、FP、FN，以及分场景 F1 和错误原因。
- 单组图片调试：上传一张标准答案图片和一张厂商告警图片，识别红框、识别违规目标、计算 IoU，并支持保存、查看、编辑、删除任务。
- 批量图片集评估：按违规场景、违规类别、摄像头点位、厂商维度批量上传标准答案集和厂商告警集，支持每侧一次最多 100 张图片。
- 图片持久化：图片原文件保存到 MinIO，任务、图片、标注框、违规目标、评测明细保存到 MySQL。
- 后台评测：批量任务保存后由 Celery Worker 异步评测，避免接口长时间阻塞。
- 人工复核：每组图片可在评测结果基础上人工确认 TP、FP、FN。
- 系统配置：支持厂商、用户等基础配置管理。

## 目录结构

```text
.
├── backend/
│   ├── app/
│   │   ├── main.py                # FastAPI 入口和 API 路由
│   │   ├── database.py            # 数据库连接和 Session
│   │   ├── models.py              # SQLAlchemy 数据模型
│   │   ├── schemas.py             # 请求/响应 Schema
│   │   ├── evaluator.py           # 红框识别、IoU、TP/FP/FN 计算
│   │   ├── target_detector.py     # 违规目标检测
│   │   ├── timestamp_extractor.py # 图片时间戳 OCR
│   │   ├── minio_client.py        # MinIO 图片读写
│   │   ├── migrate.py             # 启动时轻量迁移
│   │   └── seed.py                # 初始化账号、厂商、场景、类别
│   └── worker/
│       ├── celery_app.py          # Celery 配置
│       └── tasks.py               # Celery 评测任务
├── frontend/
│   ├── src/
│   │   ├── App.vue                # Vue 页面与交互
│   │   ├── LoginPage.vue          # 登录页
│   │   ├── api.js                 # API 调用、超时、上传逻辑
│   │   ├── auth.js                # 登录态管理
│   │   ├── datetime.js            # 时间格式化
│   │   ├── main.js                # 前端入口
│   │   └── styles.css             # 当前应用样式
│   ├── package.json
│   └── vite.config.js
├── docker-compose.yml
├── scripts/
└── README.md
```

## 快速启动

### 1. 启动完整环境

```bash
cd /Users/xumeng/Documents/IoU
docker compose up --build
```

启动后访问：

- 前端页面：http://127.0.0.1:1234
- 后端接口：http://127.0.0.1:8000
- 健康检查：http://127.0.0.1:8000/health
- MinIO 控制台：http://127.0.0.1:9003

默认账号：

```text
用户名：admin
密码：admin
```

MinIO 默认账号：

```text
用户名：minioadmin
密码：minioadmin
```

### 2. 常用开发命令

前端本地开发：

```bash
cd /Users/xumeng/Documents/IoU/frontend
npm install
npm run dev
```

前端构建检查：

```bash
cd /Users/xumeng/Documents/IoU/frontend
npm run build
```

查看后端和 Worker 日志：

```bash
cd /Users/xumeng/Documents/IoU
docker compose logs -f api worker
```

重置数据库和对象存储：

```bash
cd /Users/xumeng/Documents/IoU
docker compose down -v
docker compose up --build
```

## 默认端口和服务

| 服务 | 地址 | 说明 |
| --- | --- | --- |
| frontend | `127.0.0.1:1234` | Vue 页面 |
| api | `127.0.0.1:8000` | FastAPI 接口 |
| mysql | `127.0.0.1:3307` | MySQL 8.0 |
| redis | `127.0.0.1:6380` | Celery Broker |
| minio api | `127.0.0.1:9002` | 图片对象存储 |
| minio console | `127.0.0.1:9003` | MinIO 管理页面 |

## 配置说明

主要配置位于 `backend/app/config.py` 和 `docker-compose.yml`。

常用环境变量：

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `DATABASE_URL` | `mysql+pymysql://iou:iou_secret@mysql:3306/iou_eval` | 数据库连接 |
| `REDIS_URL` | `redis://redis:6379/0` | Celery/Redis 地址 |
| `MINIO_ENDPOINT` | `minio:9000` | MinIO 服务地址 |
| `MINIO_ACCESS_KEY` | `minioadmin` | MinIO Access Key |
| `MINIO_SECRET_KEY` | `minioadmin` | MinIO Secret Key |
| `MINIO_BUCKET` | `iou-images` | 图片 Bucket |
| `TARGET_MODEL_NAME` | `yolov8s-world.pt` | 违规目标检测主模型 |
| `TARGET_FALLBACK_MODEL_NAME` | `yolov8s.pt` | 目标检测备用模型 |
| `CORS_ORIGINS` | `http://127.0.0.1:1234,...` | 前端跨域来源 |

后端本地运行时也会读取 `.env` 文件，但仓库不强制提供 `.env`。

## 评测逻辑

### 红框识别

系统默认假设上传图片已经带有人工或厂商绘制的红色标识框。后端通过图像处理识别红色边框，而不是重新让用户手动画框。

红框识别位于：

```text
backend/app/evaluator.py
```

识别流程大致为：

1. 读取原始图片。
2. 提取红色像素区域。
3. 对红色连通区域进行轮廓和矩形候选过滤。
4. 输出标准答案框和厂商告警框。

### 违规目标参考系

当标准答案截图和厂商告警截图存在尺寸、方向、截图位置偏移时，不能简单按整张图片坐标直接比较。当前系统支持以违规目标为参考系：

1. 先检测标准答案图片中的违规目标。
2. 再检测厂商告警图片中的违规目标。
3. 以各自图片中的违规目标中心作为对齐参考。
4. 将标准答案框和厂商框转换到目标参考坐标系后计算 IoU。

目标检测位于：

```text
backend/app/target_detector.py
```

当前目标检测采用 YOLO World 作为主模型，`yolov8s.pt` 作为 fallback。不同违规类别会使用不同候选提示词，例如公交车、渣土车、快递骑手、电动车、摊位、晾晒衣物等。

### IoU

IoU 计算公式：

```text
IoU = intersection_area / union_area
```

如果 IoU 大于等于任务设置的阈值，默认阈值为 `0.50`，则认为该厂商框命中标准答案框。

### TP / FP / FN

单张图片对的判定逻辑：

- TP：厂商告警框与标准答案框一对一匹配成功，且 IoU 达标。
- FP：厂商告警框未匹配到任何标准答案框，属于误报。
- FN：标准答案框未被任何厂商告警框匹配，属于漏报。

平台会进一步计算：

```text
Precision = TP / (TP + FP)
Recall    = TP / (TP + FN)
F1        = 2 * Precision * Recall / (Precision + Recall)
```

前端展示时使用小数格式，例如 `0.90`，不是百分比格式。

## 单组图片调试流程

1. 进入「单组图片调试」。
2. 点击「新建任务」。
3. 上传标准答案图片和厂商告警图片。
4. 系统自动识别红框，也可以点击「自动识别红框」重新识别。
5. 点击「识别违规目标」检测目标参考点。
6. 点击「计算 IoU」生成 TP、FP、FN 和 IoU 结果。
7. 点击「保存」后，任务、图片、框、目标和评测结果会写入 MySQL/MinIO。
8. 返回列表后，可通过「查看」或「编辑」重新进入详情页，读取之前保存的图片和结果。

## 批量图片集评估流程

1. 进入「批量图片集评估」。
2. 点击「新建批量图片集评估任务」。
3. 选择违规场景、违规类别、厂商、摄像头点位和 IoU 阈值。
4. 上传标准答案图片集和厂商告警图片集。
5. 每侧一次最多支持 100 张图片。
6. 前端会尽量基于文件名和 OCR 时间戳生成配对关系。
7. 点击「批量计算并保存」后，任务先落库，随后 Worker 后台逐组评测。
8. 评测完成后，列表和详情页会展示每组图片的 IoU、自动判定和汇总 F1。

批量任务不会把所有图片评测逻辑放在一个 HTTP 请求里同步完成。保存任务后由 Celery Worker 后台执行，这样可以避免 100 组图片评测时接口超时。

## 批量性能策略

- 前端上传使用并发控制，避免一次性 100 张图片把浏览器或后端压垮。
- 后端支持批量创建图片对，单批最多 100 组。
- Worker 默认并发数为 `2`，可在 `docker-compose.yml` 中调整：

```yaml
command: celery -A worker.celery_app.celery_app worker --loglevel=info --concurrency=2
```

- 时间戳 OCR 在后端线程池中执行，避免阻塞 FastAPI 主事件循环。
- 图片原文件保存到 MinIO，不直接塞进 MySQL。

## 主要 API

基础接口：

```text
GET    /health
POST   /api/v1/auth/login
GET    /api/v1/auth/me
PATCH  /api/v1/auth/me
```

任务接口：

```text
GET    /api/v1/tasks
POST   /api/v1/tasks
GET    /api/v1/tasks/{task_id}
PATCH  /api/v1/tasks/{task_id}
DELETE /api/v1/tasks/{task_id}
POST   /api/v1/tasks/{task_id}/pairs
POST   /api/v1/tasks/{task_id}/pairs/bulk
```

图片和评测接口：

```text
POST   /api/v1/uploads/file
POST   /api/v1/uploads/presign
POST   /api/v1/uploads/confirm
GET    /api/v1/images/{image_id}/url
POST   /api/v1/pairs/{pair_id}/evaluate
POST   /api/v1/pairs/{pair_id}/target-detection
POST   /api/v1/pairs/{pair_id}/review
PATCH  /api/v1/pairs/{pair_id}
```

辅助接口：

```text
POST   /api/v1/ocr/timestamp
GET    /api/v1/ocr/status
POST   /api/v1/debug/target-detection
GET    /api/v1/vendors
POST   /api/v1/vendors
PATCH  /api/v1/vendors/{vendor_id}
DELETE /api/v1/vendors/{vendor_id}
GET    /api/v1/users
POST   /api/v1/users
PATCH  /api/v1/users/{user_id}
```

## 注意事项

### 首次模型下载

首次执行违规目标检测时，YOLO 模型可能需要下载，耗时会明显变长。下载完成后会走本地缓存。

### 红框识别边界

系统识别的是图片里的红色标识框。如果截图中还有红色 UI 控件、红色播放条、红色水印、浏览器标记等，可能会被误识别为标识框。建议上传原始告警截图或尽量干净的业务截图。

### 时间戳匹配

批量评测会尽量从图片右上角 OCR 时间戳，也会结合文件名生成配对键。如果图片无法识别时间戳，可以在详情页中人工修正时间戳或检查文件命名规则。

### 批量任务状态

批量任务保存后如果显示「处理中」，请查看 Worker 是否正常：

```bash
cd /Users/xumeng/Documents/IoU
docker compose ps
docker compose logs -f worker
```

### 接口超时

大批量上传或模型首次推理时，如果前端出现请求超时，通常需要确认：

1. `api` 和 `worker` 容器是否都在运行。
2. MinIO 是否可用。
3. Worker 是否正在下载模型或执行推理。
4. 图片数量是否超过单侧 100 张限制。

## 质量检查

提交前建议运行：

```bash
cd /Users/xumeng/Documents/IoU/frontend
npm run build
```

```bash
cd /Users/xumeng/Documents/IoU
python3 -m py_compile backend/app/main.py backend/worker/tasks.py
```

## 当前默认数据

初始化脚本会创建：

- 默认用户：admin / admin
- 默认厂商：厂商 A、厂商 B、厂商 C、厂商 D
- 默认违规场景和类别：
  - 占道经营
  - 沿街晾晒
  - 渣土车：未苫盖、车身脏污、遮挡号牌
  - 车身广告：公交车、互联网车辆、社会车辆
  - 快递即配车辆违法：逆行、闯红灯、越线停车、机动车占非机动车道、非机动车占机动车道
