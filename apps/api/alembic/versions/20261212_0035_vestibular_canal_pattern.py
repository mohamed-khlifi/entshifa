"""Canal pattern columns on vestibular_assessment (P6-03).

Revision ID: 20261212_0035
Revises: 20261207_0034
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import mysql

from alembic import op

revision: str = "20261212_0035"
down_revision: str | Sequence[str] | None = "20261207_0034"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_CANAL = ",".join(
    f"'{code}'"
    for code in (
        "no_positional_tests",
        "no_positional_nystagmus",
        "posterior_right",
        "posterior_left",
        "posterior_bilateral",
        "horizontal_geotropic_right",
        "horizontal_geotropic_left",
        "horizontal_geotropic_indeterminate",
        "horizontal_apogeotropic_right",
        "horizontal_apogeotropic_left",
        "horizontal_apogeotropic_indeterminate",
        "anterior_downbeating",
        "multicanal",
        "indeterminate",
    )
)


def upgrade() -> None:
    op.add_column(
        "vestibular_assessment",
        sa.Column("roll_stronger_side", sa.String(10), nullable=True),
    )
    op.add_column(
        "vestibular_assessment",
        sa.Column("suggested_pattern", sa.String(60), nullable=True),
    )
    op.add_column(
        "vestibular_assessment",
        sa.Column("confirmed_pattern", sa.String(60), nullable=True),
    )
    op.add_column(
        "vestibular_assessment",
        sa.Column(
            "pattern_confirmed_by_id",
            mysql.BIGINT(unsigned=True),
            nullable=True,
        ),
    )
    op.add_column(
        "vestibular_assessment",
        sa.Column("pattern_confirmed_at", mysql.DATETIME(fsp=6), nullable=True),
    )
    op.create_foreign_key(
        "fk_vestibular_assessment__pattern_confirmed_by",
        "vestibular_assessment",
        "user",
        ["pattern_confirmed_by_id"],
        ["id"],
        ondelete="RESTRICT",
        onupdate="RESTRICT",
    )
    op.create_check_constraint(
        "ck_vestibular_assessment__roll_stronger",
        "vestibular_assessment",
        "`roll_stronger_side` IS NULL OR "
        "`roll_stronger_side` IN ('right','left','equal')",
    )
    op.create_check_constraint(
        "ck_vestibular_assessment__suggested_pattern",
        "vestibular_assessment",
        f"`suggested_pattern` IS NULL OR `suggested_pattern` IN ({_CANAL})",
    )
    op.create_check_constraint(
        "ck_vestibular_assessment__confirmed_pattern",
        "vestibular_assessment",
        f"`confirmed_pattern` IS NULL OR `confirmed_pattern` IN ({_CANAL})",
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_vestibular_assessment__confirmed_pattern",
        "vestibular_assessment",
        type_="check",
    )
    op.drop_constraint(
        "ck_vestibular_assessment__suggested_pattern",
        "vestibular_assessment",
        type_="check",
    )
    op.drop_constraint(
        "ck_vestibular_assessment__roll_stronger",
        "vestibular_assessment",
        type_="check",
    )
    op.drop_constraint(
        "fk_vestibular_assessment__pattern_confirmed_by",
        "vestibular_assessment",
        type_="foreignkey",
    )
    op.drop_column("vestibular_assessment", "pattern_confirmed_at")
    op.drop_column("vestibular_assessment", "pattern_confirmed_by_id")
    op.drop_column("vestibular_assessment", "confirmed_pattern")
    op.drop_column("vestibular_assessment", "suggested_pattern")
    op.drop_column("vestibular_assessment", "roll_stronger_side")