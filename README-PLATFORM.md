# 视觉大模型场景验证效果评测平台

前端使用 **Vue 3 / Vite**，后端使用 **FastAPI + MySQL + MinIO + Celery Worker**。

## 架构

- `frontend/`：首页排名、单组图片调试列表、批量图片集评估列表、任务详情页。
- `backend/app/`：FastAPI CRUD、图片上传/读取、任务提交、人工复核。
- `backend/worker/`：Worker 单对图片评测，自动识别红色标识框、计算 IoU、写入 TP/FP/FN。
- `mysql`：任务、图片元数据、标识框、匹配结果、F1 分数。
- `minio`：标准答案图片和厂商告警图片对象存储。
- `redis`：Worker 消息队列。

## 快速启动

```bash
cd /Users/xumeng/Documents/IoU
docker compose up -d --build
```

服务地址：

| 服务 | 地址 |
| --- | --- |
| 前端 | http://127.0.0.1:1234 |
| API 文档 | http://127.0.0.1:8000/docs |
| MinIO 控制台 | http://127.0.0.1:9003 |
| MySQL | 127.0.0.1:3307 |
| Redis | 127.0.0.1:6380 |

MinIO 登录：`minioadmin / minioadmin`。

## 评测流程

1. 在“单组图片调试”或“批量图片集评估”列表中新建任务。
2. 保存任务后上传标准答案图片和厂商告警图片，图片文件进入 MinIO，元数据进入 MySQL。
3. 点击“提交 Worker 评测”，系统按图片对异步计算 IoU。
4. 刷新任务详情查看每组图片的 TP、FP、FN，并可人工复核为 TP、FP、FN。
5. 首页按 MySQL 中的任务汇总厂商 Precision、Recall、F1。

## API 主入口

- `GET /api/v1/tasks?task_type=single|batch`
- `POST /api/v1/tasks`
- `GET /api/v1/tasks/{task_id}`
- `PATCH /api/v1/tasks/{task_id}`
- `DELETE /api/v1/tasks/{task_id}`
- `POST /api/v1/tasks/{task_id}/pairs`
- `POST /api/v1/uploads/file`
- `POST /api/v1/tasks/{task_id}/submit`
- `POST /api/v1/pairs/{pair_id}/review`

根目录 `index.html` / `app.js` / `styles.css` 仍保留为静态原型；新架构入口是 `frontend/` 与 `backend/`。
