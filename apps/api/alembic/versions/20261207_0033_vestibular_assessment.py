"""Vestibular structured history (P6-01).

Revision ID: 20261207_0033
Revises: 20261107_0032
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import mysql

from alembic import op

revision: str = "20261207_0033"
down_revision: str | Sequence[str] | None = "20261107_0032"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_ULID = sa.CHAR(26, collation="utf8mb4_0900_as_cs")
_CHARACTERS = (
    "'spinning','swaying','lightheadedness','imbalance','presyncope',"
    "'visual_disturbance'"
)
_TIMING = "'single_episode','recurrent','continuous'"
_DURATION = (
    "'seconds','under_minute','minutes','under_hour','hours','days'"
)
_LOCALES = "'en','fr','ar'"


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
        "vestibular_assessment",
        *_clinical_columns(),
        sa.Column("patient_id", mysql.BIGINT(unsigned=True), nullable=False),
        sa.Column("encounter_id", mysql.BIGINT(unsigned=True), nullable=True),
        sa.Column("performed_at", mysql.DATETIME(fsp=6), nullable=False),
        sa.Column("performed_by_id", mysql.BIGINT(unsigned=True), nullable=False),
        sa.Column("character", sa.String(30), nullable=False),
        sa.Column("timing_pattern", sa.String(30), nullable=False),
        sa.Column("episode_duration", sa.String(30), nullable=False),
        sa.Column("first_episode_onset_date", sa.Date(), nullable=True),
        sa.Column("current_episode_onset_date", sa.Date(), nullable=True),
        sa.Column("triggers", mysql.JSON(), nullable=False),
        sa.Column("auditory_symptoms", mysql.JSON(), nullable=False),
        sa.Column("neuro_symptoms", mysql.JSON(), nullable=False),
        sa.Column("migraine_features", mysql.JSON(), nullable=False),
        sa.Column("associated_features", mysql.JSON(), nullable=False),
        sa.Column("cardiovascular_history", mysql.JSON(), nullable=False),
        sa.Column("dhi_response_id", mysql.BIGINT(unsigned=True), nullable=True),
        sa.Column("summary_text", sa.Text(), nullable=True),
        sa.Column("summary_locale", sa.String(10), nullable=True),
        sa.CheckConstraint(
            f"`character` IN ({_CHARACTERS})",
            name="ck_vestibular_assessment__character",
        ),
        sa.CheckConstraint(
            f"timing_pattern IN ({_TIMING})",
            name="ck_vestibular_assessment__timing_pattern",
        ),
        sa.CheckConstraint(
            f"episode_duration IN ({_DURATION})",
            name="ck_vestibular_assessment__episode_duration",
        ),
        sa.CheckConstraint(
            f"summary_locale IS NULL OR summary_locale IN ({_LOCALES})",
            name="ck_vestibular_assessment__summary_locale",
        ),
        sa.ForeignKeyConstraint(
            ["clinic_id"],
            ["clinic.id"],
            name="fk_vestibular_assessment__clinic",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["patient_id"],
            ["patient.id"],
            name="fk_vestibular_assessment__patient",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["encounter_id"],
            ["encounter.id"],
            name="fk_vestibular_assessment__encounter",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["performed_by_id"],
            ["user.id"],
            name="fk_vestibular_assessment__performed_by",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["dhi_response_id"],
            ["questionnaire_response.id"],
            name="fk_vestibular_assessment__dhi_response",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_vestibular_assessment"),
        sa.UniqueConstraint("public_id", name="uq_vestibular_assessment__public_id"),
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_0900_ai_ci",
        mysql_engine="InnoDB",
    )
    op.create_index(
        "ix_vestibular_assessment__clinic_patient_performed",
        "vestibular_assessment",
        ["clinic_id", "patient_id", "performed_at"],
    )
    op.create_index(
        "ix_vestibular_assessment__clinic_encounter",
        "vestibular_assessment",
        ["clinic_id", "encounter_id"],
    )
    op.create_table(
        "vestibular_request_idempotency",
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
        sa.Column("idempotency_key", sa.String(80, collation="utf8mb4_0900_as_cs")),
        sa.Column("request_hash", sa.CHAR(64, collation="utf8mb4_0900_as_cs")),
        sa.Column("resource_public_id", _ULID, nullable=False),
        sa.ForeignKeyConstraint(
            ["clinic_id"],
            ["clinic.id"],
            name="fk_vestibular_request_idempotency__clinic",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_vestibular_request_idempotency"),
        sa.UniqueConstraint(
            "public_id",
            name="uq_vestibular_request_idempotency__public_id",
        ),
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_0900_ai_ci",
        mysql_engine="InnoDB",
    )
    op.create_index(
        "uq_vestibular_idempotency__clinic_id__idempotency_key",
        "vestibular_request_idempotency",
        ["clinic_id", "idempotency_key"],
        unique=True,
    )


def downgrade() -> None:
    # InnoDB backs FK constraints with composite indexes; DROP INDEX fails with
    # 1553 while the constraint exists. DROP TABLE removes both.
    op.drop_table("vestibular_request_idempotency")
    op.drop_table("vestibular_assessment")