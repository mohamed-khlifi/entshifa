"""Bedside vestibular exam columns and positional_test (P6-02).

Revision ID: 20261207_0034
Revises: 20261207_0033
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import mysql

from alembic import op

revision: str = "20261207_0034"
down_revision: str | Sequence[str] | None = "20261207_0033"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_ULID = sa.CHAR(26, collation="utf8mb4_0900_as_cs")


def upgrade() -> None:
    columns: tuple[tuple[str, sa.types.TypeEngine[object]], ...] = (
        ("spontaneous_nystagmus_present", sa.String(10)),
        ("spontaneous_nystagmus_direction", sa.String(20)),
        ("spontaneous_beating_direction", sa.String(10)),
        ("fixation_removed", sa.String(20)),
        ("nystagmus_degree", sa.String(10)),
        ("hit_right", sa.String(20)),
        ("hit_left", sa.String(20)),
        ("skew", sa.String(20)),
        ("head_shaking", sa.String(30)),
        ("romberg_eyes_open", sa.String(20)),
        ("romberg_eyes_closed", sa.String(20)),
        ("romberg_sharpened", sa.String(20)),
        ("gait_tandem", sa.String(20)),
        ("fukuda", sa.String(20)),
        ("unterberger", sa.String(20)),
        ("fistula_test", sa.String(20)),
    )
    for name, type_ in columns:
        op.add_column(
            "vestibular_assessment",
            sa.Column(name, type_, nullable=True),
        )
    op.add_column(
        "vestibular_assessment",
        sa.Column("gaze_nystagmus", mysql.JSON(), nullable=True),
    )
    op.add_column(
        "vestibular_assessment",
        sa.Column("cerebellar_signs", mysql.JSON(), nullable=True),
    )
    op.add_column(
        "vestibular_assessment",
        sa.Column("orthostatic_bp", mysql.JSON(), nullable=True),
    )
    op.add_column(
        "vestibular_assessment",
        sa.Column("dix_hallpike_neck_contraindication", sa.Boolean(), nullable=True),
    )
    op.create_check_constraint(
        "ck_vestibular_assessment__spontaneous_present",
        "vestibular_assessment",
        "`spontaneous_nystagmus_present` IS NULL OR "
        "`spontaneous_nystagmus_present` IN ('present','absent')",
    )
    op.create_check_constraint(
        "ck_vestibular_assessment__spontaneous_direction",
        "vestibular_assessment",
        "`spontaneous_nystagmus_direction` IS NULL OR "
        "`spontaneous_nystagmus_direction` IN "
        "('horizontal','vertical','torsional','mixed')",
    )
    op.create_check_constraint(
        "ck_vestibular_assessment__fixation_removed",
        "vestibular_assessment",
        "`fixation_removed` IS NULL OR `fixation_removed` IN ('none','frenzel','video')",
    )
    op.create_check_constraint(
        "ck_vestibular_assessment__nystagmus_degree",
        "vestibular_assessment",
        "`nystagmus_degree` IS NULL OR `nystagmus_degree` IN ('first','second','third')",
    )
    op.create_check_constraint(
        "ck_vestibular_assessment__hit_right",
        "vestibular_assessment",
        "`hit_right` IS NULL OR `hit_right` IN ('no_saccade','overt','covert')",
    )
    op.create_check_constraint(
        "ck_vestibular_assessment__hit_left",
        "vestibular_assessment",
        "`hit_left` IS NULL OR `hit_left` IN ('no_saccade','overt','covert')",
    )
    op.create_check_constraint(
        "ck_vestibular_assessment__skew",
        "vestibular_assessment",
        "`skew` IS NULL OR `skew` IN ('absent','present')",
    )
    op.create_check_constraint(
        "ck_vestibular_assessment__head_shaking",
        "vestibular_assessment",
        "`head_shaking` IS NULL OR `head_shaking` IN ('absent','horizontal','vertical')",
    )
    op.create_check_constraint(
        "ck_vestibular_assessment__fistula",
        "vestibular_assessment",
        "`fistula_test` IS NULL OR `fistula_test` IN ('absent','present')",
    )
    op.create_table(
        "positional_test",
        sa.Column(
            "id", mysql.BIGINT(unsigned=True), autoincrement=True, nullable=False
        ),
        sa.Column("public_id", _ULID, nullable=False),
        sa.Column("clinic_id", mysql.BIGINT(unsigned=True), nullable=False),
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
        sa.Column(
            "vestibular_assessment_id",
            mysql.BIGINT(unsigned=True),
            nullable=False,
        ),
        sa.Column("test", sa.String(30), nullable=False),
        sa.Column("side_tested", sa.String(10), nullable=False),
        sa.Column("nystagmus_present", sa.Boolean(), nullable=False),
        sa.Column("direction", sa.String(40), nullable=True),
        sa.Column("latency_s", sa.SmallInteger(), nullable=True),
        sa.Column("duration_s", sa.SmallInteger(), nullable=True),
        sa.Column("fatigable", sa.Boolean(), nullable=True),
        sa.Column("reversal_on_sitting", sa.Boolean(), nullable=True),
        sa.Column("symptoms", sa.String(40), nullable=True),
        sa.CheckConstraint(
            "test IN ('dix_hallpike','roll','side_lying')",
            name="ck_positional_test__test",
        ),
        sa.CheckConstraint(
            "side_tested IN ('right','left')",
            name="ck_positional_test__side",
        ),
        sa.CheckConstraint(
            "direction IS NULL OR direction IN ("
            "'upbeating_torsional','downbeating',"
            "'horizontal_geotropic','horizontal_apogeotropic')",
            name="ck_positional_test__direction",
        ),
        sa.CheckConstraint(
            "symptoms IS NULL OR symptoms IN ('none','vertigo','nausea')",
            name="ck_positional_test__symptoms",
        ),
        sa.ForeignKeyConstraint(
            ["clinic_id"],
            ["clinic.id"],
            name="fk_positional_test__clinic",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["vestibular_assessment_id"],
            ["vestibular_assessment.id"],
            name="fk_positional_test__assessment",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_positional_test"),
        sa.UniqueConstraint("public_id", name="uq_positional_test__public_id"),
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_0900_ai_ci",
        mysql_engine="InnoDB",
    )
    op.create_index(
        "ix_positional_test__clinic_assessment",
        "positional_test",
        ["clinic_id", "vestibular_assessment_id"],
    )


def downgrade() -> None:
    op.drop_table("positional_test")
    for name in (
        "ck_vestibular_assessment__fistula",
        "ck_vestibular_assessment__head_shaking",
        "ck_vestibular_assessment__skew",
        "ck_vestibular_assessment__hit_left",
        "ck_vestibular_assessment__hit_right",
        "ck_vestibular_assessment__nystagmus_degree",
        "ck_vestibular_assessment__fixation_removed",
        "ck_vestibular_assessment__spontaneous_direction",
        "ck_vestibular_assessment__spontaneous_present",
    ):
        op.drop_constraint(name, "vestibular_assessment", type_="check")
    for name in (
        "dix_hallpike_neck_contraindication",
        "orthostatic_bp",
        "cerebellar_signs",
        "gaze_nystagmus",
        "fistula_test",
        "unterberger",
        "fukuda",
        "gait_tandem",
        "romberg_sharpened",
        "romberg_eyes_closed",
        "romberg_eyes_open",
        "head_shaking",
        "skew",
        "hit_left",
        "hit_right",
        "nystagmus_degree",
        "fixation_removed",
        "spontaneous_beating_direction",
        "spontaneous_nystagmus_direction",
        "spontaneous_nystagmus_present",
    ):
        op.drop_column("vestibular_assessment", name)
