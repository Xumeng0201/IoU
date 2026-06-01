# 视觉大模型场景验证效果评测平台

用于视觉大模型 POC 效果评测。平台支持上传人工标准答案图片和厂商告警图片，自动识别图片中已有的红色标识框，再结合违规目标识别结果计算 IoU、TP、FP、FN、Precision、Recall 和 F1，最终用于多厂商效果排名。

## 当前架构

本项目已经改为前后端分离架构：

- 前端：Vue 3 + Vite
- 后端：FastAPI + SQLAlchemy
- 数据库：MySQL 8.0
- 图片存储：MinIO
- 异步评测：Celery Worker + Redis
- 红框识别：OpenCV 风格的颜色和线框规则，基于 Pillow + NumPy 实现
- 违规目标识别：YOLO-World 主模型 + YOLOv8s 兜底模型

## 核心能力

- 用户登录、任务列表、单组图片调试、批量图片集评估、规则展示、用户管理。
- 支持按厂商、违规场景、违规类别、摄像头点位创建评测任务。
- 支持上传已经画好红色标识框的标准答案图片和厂商告警图片。
- 自动识别图片中的红色标识框，生成标准答案框和厂商告警框。
- 自动识别违规目标，例如公交车、快递骑手、渣土车、占道摊位、晾晒衣物等。
- 支持目标参考系 IoU：以标准答案图和厂商图中的违规目标中心为原点，只做中心平移对齐，再计算两个标识框的交并比。
- 支持图片坐标系 IoU：直接在原图坐标或尺寸映射坐标下计算 IoU。
- 支持单组图片保存、读取、编辑回显。
- 支持批量图片集按时间键配对后逐组评测。
- 支持人工复核 TP、FP、FN。
- 支持按 F1、Precision、Recall、TP、FP、FN 汇总厂商效果。

## 目录结构

```text
.
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI 入口和接口
│   │   ├── models.py            # SQLAlchemy 数据模型
│   │   ├── schemas.py           # Pydantic 入参和出参
│   │   ├── evaluator.py         # 红框识别、IoU、TP/FP/FN 匹配
│   │   ├── target_detector.py   # YOLO-World / YOLOv8s 违规目标识别
│   │   ├── minio_client.py      # MinIO 图片读写
│   │   ├── migrate.py           # 启动时轻量迁移
│   │   └── seed.py              # 默认账号、厂商、场景、类别初始化
│   ├── worker/
│   │   ├── celery_app.py        # Celery 配置
│   │   └── tasks.py             # 异步评测任务
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.vue              # 主业务界面
│   │   ├── LoginPage.vue        # 登录页
│   │   ├── api.js               # 前端 API 封装
│   │   └── styles.css           # 页面样式
│   ├── package.json
│   └── vite.config.js
├── scripts/
│   └── setup-minio-cors.sh      # MinIO CORS 配置脚本
└── docker-compose.yml
```

## 快速启动

首次启动会下载 Python 依赖、CPU 版 PyTorch、YOLO-World、YOLOv8s 和 CLIP 权重，耗时会比较久。

```bash
docker compose up -d --build
```

启动后访问：

- 前端：http://127.0.0.1:1234/
- 后端 API 文档：http://127.0.0.1:8000/docs
- 健康检查：http://127.0.0.1:8000/health
- MinIO 控制台：http://127.0.0.1:9003/

默认账号：

```text
用户名：admin
密码：admin
```

## 常用命令

```bash
# 查看服务状态
docker compose ps

# 查看后端日志
docker compose logs -f api

# 查看 Worker 日志
docker compose logs -f worker

# 重建 API 和 Worker
docker compose up -d --build api worker

# 停止服务
docker compose down

# 停止并清空 MySQL / MinIO 数据卷
docker compose down -v
```

前端本地开发也可以单独运行：

```bash
cd frontend
npm install
npm run dev
```

后端本地开发需要先准备 MySQL、Redis、MinIO，并参考 `.env.example` 配置 `.env`。

## 单组图片调试流程

1. 登录平台，进入“单组图片调试”。
2. 点击“新建任务”。
3. 上传标准答案图片和厂商告警图片。
4. 系统自动识别图片中已有的红色标识框。
5. 点击“识别违规目标”，系统使用 YOLO-World / YOLOv8s 识别违规目标。
6. 点击“计算 IoU”，平台按当前参考系计算 IoU 并判定 TP、FP、FN。
7. 点击“保存”，任务会写入 MySQL，图片会写入 MinIO。
8. 回到列表后可再次点击“编辑”，读取已保存图片、红框、目标识别结果和评测结果。

## 批量图片集评估流程

1. 进入“批量图片集评估”。
2. 点击“新建任务”。
3. 填写厂商、违规场景、违规类别、摄像头点位等信息。
4. 分别上传标准答案图片集和厂商告警图片集。
5. 系统按时间键或文件名顺序配对图片。
6. Worker 逐组识别红框、识别违规目标、计算 IoU，并统计 TP、FP、FN。
7. 每组图片可人工复核为 TP、FP 或 FN。
8. 平台汇总 Precision、Recall、F1，并用于厂商排名。

## IoU 计算口径

### 目标参考系

默认使用目标参考系。它适合标准答案截图和厂商截图存在尺寸、画面位置或方向轻微差异的情况。

计算方式：

1. 分别在标准答案图和厂商告警图中识别违规目标。
2. 取两个违规目标的中心点作为各自坐标系原点。
3. 不压缩图片，不强行统一图片长宽，不按目标框宽高缩放。
4. 只把两个违规目标中心平移到同一个原点。
5. 在平移后的坐标系中计算标准答案标识框和厂商标识框的 IoU。

这个口径避免把“标识框中心”强行重合。标识框是否一致仍然由它们相对违规目标的位置和覆盖范围决定。

### 图片坐标系

图片坐标系适合两张图片来自同一分辨率、同一画面位置的情况。厂商框会按图片宽高映射到标准答案图片坐标后计算 IoU。

## TP / FP / FN 判定

- TP：厂商框与标准答案框类别一致、车牌字段满足规则、IoU 达到阈值。
- FP：厂商多报、误报、类别错误、车牌错误，或 IoU 未达阈值的厂商框。
- FN：标准答案中存在违规目标，但厂商没有合格告警框匹配。

匹配采用一对一原则：一个标准答案框最多匹配一个厂商框，一个厂商框也最多匹配一个标准答案框。

## 主要接口

接口前缀为 `/api/v1`。

```text
POST   /auth/login
GET    /auth/me
GET    /vendors
GET    /scenarios
GET    /categories?scenario_id=...
GET    /tasks
POST   /tasks
GET    /tasks/{task_id}
PATCH  /tasks/{task_id}
DELETE /tasks/{task_id}
POST   /tasks/{task_id}/pairs
POST   /uploads/file
POST   /debug/target-detection
POST   /pairs/{pair_id}/target-detection
POST   /tasks/{task_id}/annotations
POST   /tasks/{task_id}/submit
POST   /pairs/{pair_id}/review
GET    /images/{image_id}/url
```

## 模型说明

当前使用两级目标识别：

- `yolov8s-world.pt`：主模型，支持开放词表目标识别，可根据违规场景设置候选目标词。
- `yolov8s.pt`：兜底模型，用于人、摩托车、自行车、公交车、汽车、货车等常见小目标。

场景和目标词在 `backend/app/target_detector.py` 中维护，例如：

- 车身广告：bus、advertisement on bus、vehicle
- 渣土车：dump truck、truck、vehicle
- 快递即配车辆违法：delivery rider、electric scooter、motorcycle、bicycle、person
- 占道经营：street stall、vendor stall、cart、table、umbrella、person
- 沿街晾晒：drying clothes、clothes rack、clothes、hanger

## 数据存储

- MySQL 保存用户、任务、图片元数据、红框坐标、违规目标坐标、匹配结果和汇总分数。
- MinIO 保存原始上传图片。
- Redis 作为 Celery Broker。
- Worker 负责批量或提交后的异步评测。

## 注意事项

- 上传图片应尽量保留原始截图，不要二次压缩或裁切。
- 标准答案和厂商告警图片中的标识框应使用明显红色线框。
- 如果图片中存在播放器控制条、浏览器浮层或其他红色干扰元素，可能影响红框识别。
- 对小目标、遮挡目标、低清晰度目标，YOLO 识别可能失败；此时系统会保留红框结果，但目标参考系 IoU 可能无法计算。
- 生产环境建议替换默认账号密码，并配置稳定的 MySQL、MinIO 和 Redis 服务。
