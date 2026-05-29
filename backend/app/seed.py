from sqlalchemy.orm import Session

from app.models import EvaluationTask, Scenario, User, UserRole, Vendor, ViolationCategory
from app.security import hash_password


ADMIN_PASSWORD = "admin"

DEFAULT_USERS = [
    ("admin", "管理员", UserRole.admin),
]


VENDORS = [
    ("厂商 A", "#1f7f78"),
    ("厂商 B", "#3f78b5"),
    ("厂商 C", "#c07614"),
    ("厂商 D", "#6d61a4"),
]

# 违规场景 -> 可选违规类别
SCENARIOS = {
    "占道经营": ["占道经营"],
    "沿街晾晒": ["沿街晾晒"],
    "渣土车": ["未苫盖", "车身脏污", "遮挡号牌"],
    "车身广告": ["车身广告-公交车", "车身广告-互联网车辆", "车身广告-社会车辆"],
    "快递即配车辆违法": ["逆行", "闯红灯", "越线停车", "机动车占非机动车道", "非机动车占机动车道"],
}

SCENARIO_ORDER = list(SCENARIOS.keys())

SCENARIO_RENAMES = {
    "快递即配违法": "快递即配车辆违法",
}

CATEGORY_RENAMES = {
    "公交车车身广告": "车身广告-公交车",
    "出租车车身广告": "车身广告-互联网车辆",
    "互联网车辆车身广告": "车身广告-互联网车辆",
    "社会车辆车身广告": "车身广告-社会车辆",
    "渣土车-未苫盖": "未苫盖",
    "渣土车-车身脏污": "车身脏污",
    "渣土车-号牌问题": "遮挡号牌",
    "快递即配-逆行": "逆行",
    "快递即配-闯红灯": "闯红灯",
    "快递即配-越线停车": "越线停车",
    "快递即配-非机动车占机动车道": "非机动车占机动车道",
    "快递即配-三轮车占用非机动车道": "机动车占非机动车道",
}


def _apply_category_renames(db: Session) -> None:
    for old_name, new_name in CATEGORY_RENAMES.items():
        rows = db.query(ViolationCategory).filter(ViolationCategory.name == old_name).all()
        for row in rows:
            duplicate = (
                db.query(ViolationCategory)
                .filter(
                    ViolationCategory.scenario_id == row.scenario_id,
                    ViolationCategory.name == new_name,
                    ViolationCategory.id != row.id,
                )
                .first()
            )
            if duplicate:
                db.delete(row)
            else:
                row.name = new_name


def _seed_users(db: Session) -> User:
    default_user: User | None = None
    for username, display_name, role in DEFAULT_USERS:
        user = db.query(User).filter(User.username == username).first()
        if user is None:
            user = User(
                username=username,
                display_name=display_name,
                role=role,
                password_hash=hash_password(ADMIN_PASSWORD),
            )
            db.add(user)
            db.flush()
        else:
            user.role = role
            if username == "admin":
                user.password_hash = hash_password(ADMIN_PASSWORD)
            elif not user.password_hash:
                user.password_hash = hash_password(ADMIN_PASSWORD)
        if user.updated_by_id is None:
            user.updated_by_id = user.id
        default_user = user

    if default_user is None:
        raise RuntimeError("未创建默认用户")

    for task in db.query(EvaluationTask).filter(EvaluationTask.user_id.is_(None)).all():
        task.user_id = default_user.id

    return default_user


def seed_reference_data(db: Session) -> None:
    _seed_users(db)

    for name, color in VENDORS:
        if not db.query(Vendor).filter(Vendor.name == name).first():
            db.add(Vendor(name=name, color=color))

    db.flush()

    _apply_category_renames(db)
    db.flush()

    for old_name, new_name in SCENARIO_RENAMES.items():
        row = db.query(Scenario).filter(Scenario.name == old_name).first()
        if row and not db.query(Scenario).filter(Scenario.name == new_name).first():
            row.name = new_name

    db.flush()

    for scenario_name, category_names in SCENARIOS.items():
        scenario = db.query(Scenario).filter(Scenario.name == scenario_name).first()
        if scenario is None:
            scenario = Scenario(name=scenario_name)
            db.add(scenario)
            db.flush()

        for category_name in category_names:
            exists = (
                db.query(ViolationCategory)
                .filter(ViolationCategory.scenario_id == scenario.id, ViolationCategory.name == category_name)
                .first()
            )
            if exists is None:
                db.add(ViolationCategory(scenario_id=scenario.id, name=category_name))

    db.commit()
