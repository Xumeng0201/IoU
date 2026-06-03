from __future__ import annotations

from datetime import datetime
from enum import Enum

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class TaskType(str, Enum):
    single = "single"
    batch = "batch"


class TaskStatus(str, Enum):
    draft = "draft"
    processing = "processing"
    completed = "completed"
    failed = "failed"


class PairStatus(str, Enum):
    draft = "draft"
    processing = "processing"
    completed = "completed"
    failed = "failed"


class ImageRole(str, Enum):
    gt = "gt"
    vendor = "vendor"


class AnnotationSource(str, Enum):
    auto = "auto"
    manual = "manual"


class Judgment(str, Enum):
    TP = "TP"
    FP = "FP"
    FN = "FN"
    pending = "pending"


class UserRole(str, Enum):
    admin = "admin"
    member = "member"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    display_name: Mapped[str] = mapped_column(String(64), nullable=False)
    avatar_key: Mapped[str | None] = mapped_column(String(512), nullable=True)
    password_hash: Mapped[str | None] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(SAEnum(UserRole, native_enum=False), default=UserRole.member, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )
    updated_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)

    tasks: Mapped[list["EvaluationTask"]] = relationship(back_populates="user")
    updated_by: Mapped["User | None"] = relationship(
        "User",
        foreign_keys=[updated_by_id],
        remote_side="User.id",
        post_update=True,
    )


class Vendor(Base):
    __tablename__ = "vendors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    color: Mapped[str] = mapped_column(String(16), default="#1f7f78", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )
    updated_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)

    tasks: Mapped[list["EvaluationTask"]] = relationship(back_populates="vendor")
    updated_by: Mapped["User | None"] = relationship("User", foreign_keys=[updated_by_id])


class Scenario(Base):
    __tablename__ = "scenarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)

    categories: Mapped[list["ViolationCategory"]] = relationship(back_populates="scenario")
    tasks: Mapped[list["EvaluationTask"]] = relationship(back_populates="scenario")


class ViolationCategory(Base):
    __tablename__ = "violation_categories"
    __table_args__ = (UniqueConstraint("scenario_id", "name", name="uq_category_scenario_name"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    scenario_id: Mapped[int] = mapped_column(ForeignKey("scenarios.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(96), nullable=False)

    scenario: Mapped[Scenario] = relationship(back_populates="categories")
    tasks: Mapped[list["EvaluationTask"]] = relationship(back_populates="category")


class EvaluationTask(Base):
    __tablename__ = "evaluation_tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    task_type: Mapped[TaskType] = mapped_column(SAEnum(TaskType, native_enum=False), default=TaskType.single)
    status: Mapped[TaskStatus] = mapped_column(SAEnum(TaskStatus, native_enum=False), default=TaskStatus.draft)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), index=True)
    vendor_id: Mapped[int | None] = mapped_column(ForeignKey("vendors.id"))
    scenario_id: Mapped[int | None] = mapped_column(ForeignKey("scenarios.id"))
    category_id: Mapped[int | None] = mapped_column(ForeignKey("violation_categories.id"))
    camera_point: Mapped[str | None] = mapped_column(String(128))
    reference_frame: Mapped[str] = mapped_column(String(32), default="target", nullable=False)
    iou_threshold: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    user: Mapped[User | None] = relationship(back_populates="tasks")
    vendor: Mapped[Vendor | None] = relationship(back_populates="tasks")
    scenario: Mapped[Scenario | None] = relationship(back_populates="tasks")
    category: Mapped[ViolationCategory | None] = relationship(back_populates="tasks")
    pairs: Mapped[list["TaskPair"]] = relationship(
        back_populates="task", cascade="all, delete-orphan", order_by="TaskPair.sort_order"
    )
    score: Mapped["TaskScore | None"] = relationship(back_populates="task", cascade="all, delete-orphan")


class TaskPair(Base):
    __tablename__ = "task_pairs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("evaluation_tasks.id"), nullable=False)
    time_key: Mapped[str | None] = mapped_column(String(64))
    timestamp_text: Mapped[str | None] = mapped_column(String(64))
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[PairStatus] = mapped_column(SAEnum(PairStatus, native_enum=False), default=PairStatus.draft)
    iou: Mapped[float | None] = mapped_column(Float)
    auto_result: Mapped[Judgment] = mapped_column(SAEnum(Judgment, native_enum=False), default=Judgment.pending)
    manual_result: Mapped[Judgment | None] = mapped_column(SAEnum(Judgment, native_enum=False))
    reason: Mapped[str | None] = mapped_column(Text)
    gt_target_x: Mapped[float | None] = mapped_column(Float)
    gt_target_y: Mapped[float | None] = mapped_column(Float)
    gt_target_width: Mapped[float | None] = mapped_column(Float)
    gt_target_height: Mapped[float | None] = mapped_column(Float)
    vendor_target_x: Mapped[float | None] = mapped_column(Float)
    vendor_target_y: Mapped[float | None] = mapped_column(Float)
    vendor_target_width: Mapped[float | None] = mapped_column(Float)
    vendor_target_height: Mapped[float | None] = mapped_column(Float)
    tp: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    fp: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    fn: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    task: Mapped[EvaluationTask] = relationship(back_populates="pairs")
    images: Mapped[list["ImageAsset"]] = relationship(back_populates="pair", cascade="all, delete-orphan")
    annotations: Mapped[list["Annotation"]] = relationship(back_populates="pair", cascade="all, delete-orphan")
    matches: Mapped[list["PairMatchResult"]] = relationship(back_populates="pair", cascade="all, delete-orphan")


class ImageAsset(Base):
    __tablename__ = "image_assets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("evaluation_tasks.id"), nullable=False)
    pair_id: Mapped[int] = mapped_column(ForeignKey("task_pairs.id"), nullable=False)
    role: Mapped[ImageRole] = mapped_column(SAEnum(ImageRole, native_enum=False), nullable=False)
    object_key: Mapped[str] = mapped_column(String(512), unique=True, nullable=False)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    content_type: Mapped[str] = mapped_column(String(128), default="image/png", nullable=False)
    width: Mapped[int | None] = mapped_column(Integer)
    height: Mapped[int | None] = mapped_column(Integer)
    size_bytes: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    pair: Mapped[TaskPair] = relationship(back_populates="images")
    annotations: Mapped[list["Annotation"]] = relationship(back_populates="image", cascade="all, delete-orphan")


class Annotation(Base):
    __tablename__ = "annotations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pair_id: Mapped[int] = mapped_column(ForeignKey("task_pairs.id"), nullable=False)
    image_id: Mapped[int] = mapped_column(ForeignKey("image_assets.id"), nullable=False)
    role: Mapped[ImageRole] = mapped_column(SAEnum(ImageRole, native_enum=False), nullable=False)
    source: Mapped[AnnotationSource] = mapped_column(
        SAEnum(AnnotationSource, native_enum=False), default=AnnotationSource.auto
    )
    x: Mapped[float] = mapped_column(Float, nullable=False)
    y: Mapped[float] = mapped_column(Float, nullable=False)
    width: Mapped[float] = mapped_column(Float, nullable=False)
    height: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    pair: Mapped[TaskPair] = relationship(back_populates="annotations")
    image: Mapped[ImageAsset] = relationship(back_populates="annotations")


class PairMatchResult(Base):
    __tablename__ = "pair_match_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pair_id: Mapped[int] = mapped_column(ForeignKey("task_pairs.id"), nullable=False)
    gt_annotation_id: Mapped[int | None] = mapped_column(ForeignKey("annotations.id"))
    vendor_annotation_id: Mapped[int | None] = mapped_column(ForeignKey("annotations.id"))
    result: Mapped[Judgment] = mapped_column(SAEnum(Judgment, native_enum=False), nullable=False)
    iou: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    reason: Mapped[str | None] = mapped_column(Text)

    pair: Mapped[TaskPair] = relationship(back_populates="matches")


class TaskScore(Base):
    __tablename__ = "task_scores"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("evaluation_tasks.id"), unique=True, nullable=False)
    tp: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    fp: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    fn: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    precision: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    recall: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    f1: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    evaluated_pairs: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    task: Mapped[EvaluationTask] = relationship(back_populates="score")
