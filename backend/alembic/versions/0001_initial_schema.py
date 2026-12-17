"""Initial PhysioTrack schema creating all normalized longitudinal tables.

Revision ID: 0001_initial_schema
Revises: None
Create Date: 2026-11-27 21:00:00
"""
from __future__ import annotations

from alembic import op

from app.database.base import Base
import app.models  # noqa: F401

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind, checkfirst=True)


def downgrade() -> None:
    bind = op.get_bind()
    Base.metadata.drop_all(bind=bind, checkfirst=True)
