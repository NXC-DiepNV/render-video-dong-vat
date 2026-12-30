"""Baseline MySQL 8.4. Retain historical DDL under db/."""

from alembic import op
from app.config import ROOT

revision = "001_core"
down_revision = None


def upgrade() -> None:
    for statement in (ROOT / "db/001_core.sql").read_text("utf8").split(";"):
        if statement.strip():
            op.get_bind().exec_driver_sql(statement)


def downgrade() -> None:
    raise RuntimeError("Khôi phục bản sao lưu trên volume riêng để giữ lịch sử.")
