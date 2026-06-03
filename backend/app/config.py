from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "视觉大模型场景验证效果评测平台"
    api_prefix: str = "/api/v1"

    mysql_host: str = "127.0.0.1"
    mysql_port: int = 3307
    mysql_user: str = "iou"
    mysql_password: str = "iou_secret"
    mysql_database: str = "iou_eval"

    minio_endpoint: str = "127.0.0.1:9002"
    minio_public_endpoint: str = "127.0.0.1:9002"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_bucket: str = "iou-images"
    minio_secure: bool = False
    minio_region: str = "us-east-1"

    redis_url: str = "redis://127.0.0.1:6380/0"
    cors_origins: str = "http://127.0.0.1:1234,http://localhost:1234"
    target_model_name: str = "yolov8s-world.pt"
    target_fallback_model_name: str = "yolov8s.pt"
    target_model_conf: float = 0.18
    target_fallback_model_conf: float = 0.12
    target_model_imgsz: int = 1280

    @property
    def database_url(self) -> str:
        return (
            f"mysql+pymysql://{self.mysql_user}:{self.mysql_password}"
            f"@{self.mysql_host}:{self.mysql_port}/{self.mysql_database}?charset=utf8mb4"
        )

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
