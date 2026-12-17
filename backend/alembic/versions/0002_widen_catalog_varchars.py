"""Widen VARCHAR columns on alert_rules and scientific_references for PostgreSQL.

Revision ID: 0002_widen_catalog_varchars
Revises: 0001_initial_schema
Create Date: 2026-11-27 23:59:00
"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0002_widen_catalog_varchars"
down_revision = "0001_initial_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.alter_column(
            "alert_rules",
            "evidence_level",
            existing_type=sa.String(length=64),
            type_=sa.String(length=160),
            existing_nullable=False,
        )
        op.alter_column(
            "alert_rules",
            "population",
            existing_type=sa.String(length=120),
            type_=sa.String(length=200),
            existing_nullable=False,
        )
        op.alter_column(
            "alert_rules",
            "threshold_source",
            existing_type=sa.String(length=160),
            type_=sa.String(length=255),
            existing_nullable=False,
        )
        op.alter_column(
            "scientific_references",
            "evidence_level",
            existing_type=sa.String(length=64),
            type_=sa.String(length=160),
            existing_nullable=False,
        )


def downgrade() -> None:
    pass
