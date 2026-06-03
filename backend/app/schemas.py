from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_serializer, field_validator

from app.datetime_util import to_beijing


class BeijingDatetimeModel(BaseModel):
    @field_serializer("created_at", "updated_at", check_fields=False)
    def serialize_datetimes(self, value: datetime) -> datetime:
        converted = to_beijing(value)
        return converted if converted is not None else value


def normalize_iou_threshold(value: float) -> float:
    return round(min(1.0, max(0.0, float(value))), 2)


class OptionOut(BaseModel):
    id: int
    name: str
    color: str | None = None


class VendorCreate(BaseModel):
    name: str = Field(min_length=1, max_length=64)
    color: str = Field(default="#1890ff", max_length=16)


class VendorUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=64)
    color: str | None = Field(default=None, max_length=16)


class VendorOut(BeijingDatetimeModel):
    id: int
    name: str
    color: str
    task_count: int = 0
    created_at: datetime
    updated_at: datetime
    updated_by: str | None = None


class LoginIn(BaseModel):
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)


class UserCreate(BaseModel):
    username: str = Field(min_length=2, max_length=64)
    display_name: str | None = Field(default=None, max_length=64)
    password: str = Field(min_length=6, max_length=128)
    role: Literal["admin", "member"] = "member"
    is_active: bool = True


class UserUpdate(BaseModel):
    display_name: str | None = Field(default=None, min_length=1, max_length=64)
    role: Literal["admin", "member"] | None = None
    is_active: bool | None = None


class ProfileUpdate(BaseModel):
    display_name: str | None = Field(default=None, min_length=1, max_length=64)


class UserOut(BeijingDatetimeModel):
    id: int
    username: str
    display_name: str
    avatar_url: str | None = None
    role: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    updated_by: str | None = None
    task_count: int = 0


class TaskCreate(BaseModel):
    name: str
    task_type: Literal["single", "batch"] = "single"
    vendor_id: int | None = None
    scenario_id: int | None = None
    category_id: int | None = None
    camera_point: str | None = None
    reference_frame: Literal["target", "image"] = "target"
    iou_threshold: float = Field(default=0.5, ge=0, le=1)

    @field_validator("iou_threshold")
    @classmethod
    def validate_iou_threshold(cls, value: float) -> float:
        return normalize_iou_threshold(value)


class TaskUpdate(BaseModel):
    name: str | None = None
    vendor_id: int | None = None
    scenario_id: int | None = None
    category_id: int | None = None
    camera_point: str | None = None
    reference_frame: Literal["target", "image"] | None = None
    iou_threshold: float | None = Field(default=None, ge=0, le=1)

    @field_validator("iou_threshold")
    @classmethod
    def validate_iou_threshold(cls, value: float | None) -> float | None:
        if value is None:
            return None
        return normalize_iou_threshold(value)


class PairCreate(BaseModel):
    time_key: str | None = Field(default=None, max_length=64)
    timestamp_text: str | None = Field(default=None, max_length=64)
    sort_order: int | None = None


class PairUpdate(BaseModel):
    time_key: str | None = Field(default=None, max_length=64)
    timestamp_text: str | None = Field(default=None, max_length=64)
    sort_order: int | None = None


class PairBulkCreate(BaseModel):
    pairs: list[PairCreate] = Field(default_factory=list, max_length=100)


class PresignUploadIn(BaseModel):
    task_id: int
    role: Literal["gt", "vendor"]
    file_name: str
    content_type: str = "image/png"
    size_bytes: int | None = None
    pair_id: int | None = None
    time_key: str | None = None


class PresignUploadOut(BaseModel):
    image_id: int
    pair_id: int
    object_key: str
    upload_url: str
    method: str = "PUT"


class ConfirmUploadIn(BaseModel):
    image_id: int
    width: int | None = None
    height: int | None = None


class BoxIn(BaseModel):
    x: float
    y: float
    width: float
    height: float


class TargetCenterIn(BaseModel):
    x: float
    y: float


class TargetFrameIn(BaseModel):
    x: float
    y: float
    width: float
    height: float


class AnnotationSaveIn(BaseModel):
    image_id: int
    role: Literal["gt", "vendor"]
    boxes: list[BoxIn]
    target_center: TargetCenterIn | None = None
    target_frame: TargetFrameIn | None = None
    source: Literal["manual", "auto"] = "manual"


class TargetDetectionRoleOut(BaseModel):
    role: Literal["gt", "vendor"]
    target_frame: TargetFrameIn | None = None
    label: str | None = None
    confidence: float | None = None
    model: str | None = None
    prompts: list[str] = []


class TargetDetectionOut(BaseModel):
    gt: TargetDetectionRoleOut
    vendor: TargetDetectionRoleOut


class PairReviewIn(BaseModel):
    manual_result: Literal["TP", "FP", "FN", "pending"]
    reason: str | None = None


class ImageOut(BaseModel):
    id: int
    role: str
    file_name: str
    content_type: str
    width: int | None
    height: int | None
    size_bytes: int | None
    url: str | None


class AnnotationOut(BaseModel):
    id: int
    image_id: int
    role: str
    source: str
    x: float
    y: float
    width: float
    height: float


class MatchOut(BaseModel):
    id: int
    result: str
    iou: float
    gt_annotation_id: int | None
    vendor_annotation_id: int | None
    reason: str | None


class PairOut(BaseModel):
    id: int
    time_key: str | None
    timestamp_text: str | None = None
    sort_order: int
    status: str
    iou: float | None
    auto_result: str
    manual_result: str | None
    reason: str | None
    tp: int
    fp: int
    fn: int
    gt_target_x: float | None = None
    gt_target_y: float | None = None
    gt_target_width: float | None = None
    gt_target_height: float | None = None
    vendor_target_x: float | None = None
    vendor_target_y: float | None = None
    vendor_target_width: float | None = None
    vendor_target_height: float | None = None
    images: list[ImageOut]
    annotations: list[AnnotationOut]
    matches: list[MatchOut]


class ScoreOut(BaseModel):
    tp: int = 0
    fp: int = 0
    fn: int = 0
    precision: float = 0
    recall: float = 0
    f1: float = 0
    evaluated_pairs: int = 0


class TaskOut(BeijingDatetimeModel):
    id: int
    name: str
    task_type: str
    status: str
    user_id: int
    user_name: str | None = None
    vendor: OptionOut | None
    scenario: OptionOut | None
    category: OptionOut | None
    camera_point: str | None
    reference_frame: str
    iou_threshold: float
    created_at: datetime
    updated_at: datetime
    score: ScoreOut
    pairs: list[PairOut] = []


class TaskSummaryOut(BeijingDatetimeModel):
    id: int
    name: str
    task_type: str
    status: str
    user_id: int
    user_name: str | None = None
    vendor: str | None
    scenario: str | None
    category: str | None
    camera_point: str | None
    iou_threshold: float
    f1: float
    precision: float
    recall: float
    tp: int
    fp: int
    fn: int
    pair_count: int
    created_at: datetime
    updated_at: datetime


class TimestampOcrOut(BaseModel):
    timestamp_text: str = ""
    ok: bool = False
    engine: str = "none"
    message: str | None = None
