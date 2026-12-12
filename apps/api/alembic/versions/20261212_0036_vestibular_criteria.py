"""Bárány vestibular criteria reference tables (P6-04).

Revision ID: 20261212_0036
Revises: 20261212_0035
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import mysql

from alembic import op

revision: str = "20261212_0036"
down_revision: str | Sequence[str] | None = "20261212_0035"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_ULID = sa.CHAR(26, collation="utf8mb4_0900_as_cs")
_LOCALES = "'en','fr','ar'"


def _global_columns() -> list[sa.Column[object]]:
    return [
        sa.Column(
            "id", mysql.BIGINT(unsigned=True), autoincrement=True, nullable=False
        ),
        sa.Column("public_id", _ULID, nullable=False),
        sa.Column(
            "created_at",
            mysql.DATETIME(fsp=6),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP(6)"),
        ),
        sa.Column(
            "updated_at",
            mysql.DATETIME(fsp=6),
            nullable=False,
            server_default=sa.text(
                "CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6)"
            ),
        ),
        sa.Column("created_by_id", mysql.BIGINT(unsigned=True), nullable=True),
        sa.Column("updated_by_id", mysql.BIGINT(unsigned=True), nullable=True),
        sa.Column("deleted_at", mysql.DATETIME(fsp=6), nullable=True),
        sa.Column("deleted_by_id", mysql.BIGINT(unsigned=True), nullable=True),
        sa.Column(
            "version",
            mysql.INTEGER(unsigned=True),
            nullable=False,
            server_default="1",
        ),
    ]


def upgrade() -> None:
    op.create_table(
        "vestibular_criteria_set",
        *_global_columns(),
        sa.Column("clinic_id", mysql.BIGINT(unsigned=True), nullable=True),
        sa.Column(
            "scope_clinic_id",
            mysql.BIGINT(unsigned=True),
            sa.Computed("ifnull(clinic_id, 0)", persisted=True),
            nullable=False,
        ),
        sa.Column(
            "code",
            sa.String(50, collation="utf8mb4_0900_as_cs"),
            nullable=False,
        ),
        sa.Column("criteria_version", sa.String(20), nullable=False),
        sa.Column("publication_year", sa.SmallInteger(), nullable=False),
        sa.Column("citation", sa.String(300), nullable=False),
        sa.Column(
            "is_current",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("1"),
        ),
        sa.Column("display_order", sa.SmallInteger(), nullable=False),
        sa.ForeignKeyConstraint(
            ["clinic_id"],
            ["clinic.id"],
            name="fk_vestibular_criteria_set__clinic",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("public_id", name="uq_vestibular_criteria_set__public_id"),
        sa.UniqueConstraint(
            "scope_clinic_id",
            "code",
            name="uq_vestibular_criteria_set__scope_code",
        ),
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_0900_ai_ci",
        mysql_engine="InnoDB",
    )
    op.create_index(
        "ix_vestibular_criteria_set__code",
        "vestibular_criteria_set",
        ["code"],
    )
    op.create_index(
        "ix_vestibular_criteria_set__clinic_current",
        "vestibular_criteria_set",
        ["clinic_id", "is_current"],
    )

    op.create_table(
        "vestibular_criteria_item",
        *_global_columns(),
        sa.Column("criteria_set_id", mysql.BIGINT(unsigned=True), nullable=False),
        sa.Column("item_code", sa.String(60), nullable=False),
        sa.Column("position", sa.SmallInteger(), nullable=False),
        sa.Column("evidence_rule", mysql.JSON(), nullable=False),
        sa.ForeignKeyConstraint(
            ["criteria_set_id"],
            ["vestibular_criteria_set.id"],
            name="fk_vestibular_criteria_item__set",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "public_id", name="uq_vestibular_criteria_item__public_id"
        ),
        sa.UniqueConstraint(
            "criteria_set_id",
            "item_code",
            name="uq_vestibular_criteria_item__set_code",
        ),
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_0900_ai_ci",
        mysql_engine="InnoDB",
    )
    op.create_index(
        "ix_vestibular_criteria_item__set",
        "vestibular_criteria_item",
        ["criteria_set_id"],
    )

    op.create_table(
        "vestibular_criteria_translation",
        *_global_columns(),
        sa.Column("criteria_set_id", mysql.BIGINT(unsigned=True), nullable=False),
        sa.Column("criteria_item_id", mysql.BIGINT(unsigned=True), nullable=True),
        sa.Column("locale", sa.String(10), nullable=False),
        sa.Column("text", sa.String(500), nullable=False),
        sa.CheckConstraint(
            f"locale IN ({_LOCALES})",
            name="ck_vestibular_criteria_tr__locale",
        ),
        sa.ForeignKeyConstraint(
            ["criteria_set_id"],
            ["vestibular_criteria_set.id"],
            name="fk_vestibular_criteria_tr__set",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["criteria_item_id"],
            ["vestibular_criteria_item.id"],
            name="fk_vestibular_criteria_tr__item",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "public_id", name="uq_vestibular_criteria_tr__public_id"
        ),
        sa.UniqueConstraint(
            "criteria_set_id",
            "criteria_item_id",
            "locale",
            name="uq_vestibular_criteria_tr__set_item_locale",
        ),
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_0900_ai_ci",
        mysql_engine="InnoDB",
    )
    op.create_index(
        "ix_vestibular_criteria_tr__set",
        "vestibular_criteria_translation",
        ["criteria_set_id"],
    )


def downgrade() -> None:
    op.drop_table("vestibular_criteria_translation")
    op.drop_table("vestibular_criteria_item")
    op.drop_table("vestibular_criteria_set")