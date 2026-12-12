"""Vestibular laboratory results (P6-05).

Revision ID: 20261212_0037
Revises: 20261212_0036
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from datetime import UTC, datetime

import sqlalchemy as sa
from sqlalchemy.dialects import mysql

from alembic import op

revision: str = "20261212_0037"
down_revision: str | Sequence[str] | None = "20261212_0036"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_ULID = sa.CHAR(26, collation="utf8mb4_0900_as_cs")
_TEST_TYPES = (
    "'vhit','caloric','cvemp','ovemp','posturography','rotary'"
)
_LOCALES = "interpretation_locale IS NULL OR interpretation_locale IN ('en','fr','ar')"


def _clinical_columns() -> list[sa.Column[object]]:
    return [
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
    ]


def upgrade() -> None:
    op.create_table(
        "vestibular_lab_result",
        *_clinical_columns(),
        sa.Column("patient_id", mysql.BIGINT(unsigned=True), nullable=False),
        sa.Column("encounter_id", mysql.BIGINT(unsigned=True), nullable=True),
        sa.Column(
            "vestibular_assessment_id",
            mysql.BIGINT(unsigned=True),
            nullable=True,
        ),
        sa.Column("performed_at", mysql.DATETIME(fsp=6), nullable=False),
        sa.Column("performed_by_id", mysql.BIGINT(unsigned=True), nullable=False),
        sa.Column("test_type", sa.String(30), nullable=False),
        sa.Column("payload", mysql.JSON(), nullable=False),
        sa.Column(
            "unilateral_weakness_pct",
            sa.Numeric(5, 2),
            nullable=True,
        ),
        sa.Column(
            "directional_preponderance_pct",
            sa.Numeric(5, 2),
            nullable=True,
        ),
        sa.Column(
            "vemp_asymmetry_ratio_pct",
            sa.Numeric(5, 2),
            nullable=True,
        ),
        sa.Column(
            "significance_threshold_pct",
            sa.Numeric(5, 2),
            nullable=True,
        ),
        sa.Column("engine_version", sa.String(20), nullable=True),
        sa.Column("audiogram_id", mysql.BIGINT(unsigned=True), nullable=True),
        sa.Column(
            "imaging_attachment_id",
            mysql.BIGINT(unsigned=True),
            nullable=True,
        ),
        sa.Column("interpretation", sa.Text(), nullable=True),
        sa.Column("interpretation_locale", sa.String(10), nullable=True),
        sa.Column("metrics_flags", mysql.JSON(), nullable=True),
        sa.CheckConstraint(
            f"test_type IN ({_TEST_TYPES})",
            name="ck_vestibular_lab_result__test_type",
        ),
        sa.CheckConstraint(
            _LOCALES,
            name="ck_vestibular_lab_result__interp_locale",
        ),
        sa.ForeignKeyConstraint(
            ["clinic_id"],
            ["clinic.id"],
            name="fk_vestibular_lab_result__clinic",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["patient_id"],
            ["patient.id"],
            name="fk_vestibular_lab_result__patient",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["encounter_id"],
            ["encounter.id"],
            name="fk_vestibular_lab_result__encounter",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["vestibular_assessment_id"],
            ["vestibular_assessment.id"],
            name="fk_vestibular_lab_result__assessment",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["performed_by_id"],
            ["user.id"],
            name="fk_vestibular_lab_result__performed_by",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["audiogram_id"],
            ["audiogram.id"],
            name="fk_vestibular_lab_result__audiogram",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["imaging_attachment_id"],
            ["attachment.id"],
            name="fk_vestibular_lab_result__imaging",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "public_id",
            name="uq_vestibular_lab_result__public_id",
        ),
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_0900_ai_ci",
        mysql_engine="InnoDB",
    )
    op.create_index(
        "ix_vestibular_lab_result__clinic_patient_performed",
        "vestibular_lab_result",
        ["clinic_id", "patient_id", "performed_at"],
    )
    op.create_index(
        "ix_vestibular_lab_result__clinic_assessment",
        "vestibular_lab_result",
        ["clinic_id", "vestibular_assessment_id"],
    )

    now = datetime.now(UTC).replace(tzinfo=None)
    op.get_bind().execute(
        sa.text(
            "INSERT INTO setting "
            "(public_id, clinic_id, user_id, `key`, value, created_at, updated_at, version) "
            "VALUES (:public_id, NULL, NULL, :key, CAST(:value AS JSON), "
            ":created_at, :updated_at, 1)"
        ),
        {
            "public_id": "01JP1A00000000000000000009",
            "key": "caloric_significance_threshold_pct",
            "value": json.dumps({"threshold_pct": 25}),
            "created_at": now,
            "updated_at": now,
        },
    )


def downgrade() -> None:
    op.execute(
        sa.text("DELETE FROM setting WHERE public_id = '01JP1A00000000000000000009'")
    )
    op.drop_table("vestibular_lab_result")