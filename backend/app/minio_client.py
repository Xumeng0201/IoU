from datetime import timedelta
from io import BytesIO

from minio import Minio
from minio.error import S3Error

from app.config import get_settings


settings = get_settings()


def _client(endpoint: str) -> Minio:
    return Minio(
        endpoint,
        access_key=settings.minio_access_key,
        secret_key=settings.minio_secret_key,
        secure=settings.minio_secure,
        region=settings.minio_region,
    )


internal_client = _client(settings.minio_endpoint)
public_client = _client(settings.minio_public_endpoint)


def ensure_bucket() -> None:
    try:
        if not internal_client.bucket_exists(settings.minio_bucket):
            internal_client.make_bucket(settings.minio_bucket)
    except S3Error as exc:
        raise RuntimeError(f"MinIO bucket init failed: {exc}") from exc


def presigned_put_url(object_key: str) -> str:
    return public_client.presigned_put_object(
        settings.minio_bucket,
        object_key,
        expires=timedelta(hours=2),
    )


def presigned_get_url(object_key: str, *, expires: timedelta = timedelta(hours=2)) -> str:
    return public_client.presigned_get_object(
        settings.minio_bucket,
        object_key,
        expires=expires,
    )


def read_object(object_key: str) -> bytes:
    response = internal_client.get_object(settings.minio_bucket, object_key)
    try:
        return response.read()
    finally:
        response.close()
        response.release_conn()


def put_object(object_key: str, data: bytes, content_type: str = "image/png") -> None:
    internal_client.put_object(
        settings.minio_bucket,
        object_key,
        BytesIO(data),
        length=len(data),
        content_type=content_type,
    )
