from __future__ import annotations

from sqlalchemy import inspect, text

from app.database import engine


def run_migrations() -> None:
    inspector = inspect(engine)
    tables = inspector.get_table_names()

    if "evaluation_tasks" in tables:
        columns = {column["name"] for column in inspector.get_columns("evaluation_tasks")}
        if "user_id" not in columns:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE evaluation_tasks ADD COLUMN user_id INT NULL"))
                conn.execute(text("CREATE INDEX ix_evaluation_tasks_user_id ON evaluation_tasks (user_id)"))

    if "users" in tables:
        columns = {column["name"] for column in inspector.get_columns("users")}
        if "role" not in columns:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE users ADD COLUMN role VARCHAR(16) NOT NULL DEFAULT 'member'"))
                conn.execute(text("UPDATE users SET role = 'admin' WHERE username = 'admin'"))
        if "password_hash" not in columns:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE users ADD COLUMN password_hash VARCHAR(255) NULL"))
        if "updated_at" not in columns:
            with engine.begin() as conn:
                conn.execute(
                    text("ALTER TABLE users ADD COLUMN updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP")
                )
                conn.execute(text("UPDATE users SET updated_at = created_at"))
        if "updated_by_id" not in columns:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE users ADD COLUMN updated_by_id INT NULL"))
                conn.execute(text("UPDATE users SET updated_by_id = id WHERE updated_by_id IS NULL"))
        if "avatar_key" not in columns:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE users ADD COLUMN avatar_key VARCHAR(512) NULL"))

    if "evaluation_tasks" in tables:
        with engine.begin() as conn:
            conn.execute(text("UPDATE evaluation_tasks SET status = 'draft' WHERE status = 'uploaded'"))
    if "task_pairs" in tables:
        columns = {column["name"] for column in inspector.get_columns("task_pairs")}
        if "timestamp_text" not in columns:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE task_pairs ADD COLUMN timestamp_text VARCHAR(64) NULL"))
                conn.execute(
                    text(
                        "UPDATE task_pairs "
                        "SET timestamp_text = time_key "
                        "WHERE time_key REGEXP '^(20[0-9]{2}|[0-9]{2}):|^20[0-9]{2}[-_./年]'"
                    )
                )
            columns.add("timestamp_text")
        with engine.begin() as conn:
            for column_name in (
                "gt_target_x",
                "gt_target_y",
                "gt_target_width",
                "gt_target_height",
                "vendor_target_x",
                "vendor_target_y",
                "vendor_target_width",
                "vendor_target_height",
            ):
                if column_name not in columns:
                    conn.execute(text(f"ALTER TABLE task_pairs ADD COLUMN {column_name} FLOAT NULL"))
        with engine.begin() as conn:
            conn.execute(text("UPDATE task_pairs SET status = 'draft' WHERE status = 'uploaded'"))

    if "vendors" in tables:
        columns = {column["name"] for column in inspector.get_columns("vendors")}
        if "created_at" not in columns:
            with engine.begin() as conn:
                conn.execute(
                    text("ALTER TABLE vendors ADD COLUMN created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP")
                )
        if "updated_at" not in columns:
            with engine.begin() as conn:
                conn.execute(
                    text(
                        "ALTER TABLE vendors ADD COLUMN updated_at DATETIME NOT NULL "
                        "DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"
                    )
                )
                conn.execute(text("UPDATE vendors SET updated_at = created_at"))
        if "updated_by_id" not in columns:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE vendors ADD COLUMN updated_by_id INT NULL"))
