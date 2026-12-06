"""Vestibular assessment ORM (architecture §25.9, P6-01 history scope)."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from sqlalchemy import (
    CheckConstraint,
    Date,
    ForeignKey,
    Index,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from ent.core.db.base import Base
from ent.core.db.mixins import ClinicalRecordMixin, SurrogatePkMixin, TimestampMixin
from ent.core.db.mysql_types import datetime6, mysql_json, unsigned_bigint
from ent.core.db.types import ULIDType
from ent.features.vestibular.constants import (
    CHARACTERS,
    EPISODE_DURATIONS,
    TIMING_PATTERNS,
)


def _in(column: str, values: tuple[str, ...]) -> str:
    rendered = ",".join(f"'{value}'" for value in values)
    return f"`{column}` IN ({rendered})"


class VestibularAssessment(ClinicalRecordMixin, Base):
    """Structured vertigo history for one visit or standalone review."""

    __tablename__ = "vestibular_assessment"
    __audit_writes__ = True
    __table_args__ = (
        CheckConstraint(
            _in("character", CHARACTERS),
            name="ck_vestibular_assessment__character",
        ),
        CheckConstraint(
            _in("timing_pattern", TIMING_PATTERNS),
            name="ck_vestibular_assessment__timing_pattern",
        ),
        CheckConstraint(
            _in("episode_duration", EPISODE_DURATIONS),
            name="ck_vestibular_assessment__episode_duration",
        ),
        CheckConstraint(
            "summary_locale IS NULL OR summary_locale IN ('en','fr','ar')",
            name="ck_vestibular_assessment__summary_locale",
        ),
        Index(
            "ix_vestibular_assessment__clinic_patient_performed",
            "clinic_id",
            "patient_id",
            "performed_at",
        ),
        Index(
            "ix_vestibular_assessment__clinic_encounter",
            "clinic_id",
            "encounter_id",
        ),
    )

    patient_id: Mapped[int] = mapped_column(
        unsigned_bigint(),
        ForeignKey("patient.id", ondelete="RESTRICT", onupdate="RESTRICT"),
        nullable=False,
    )
    encounter_id: Mapped[int | None] = mapped_column(
        unsigned_bigint(),
        ForeignKey("encounter.id", ondelete="RESTRICT", onupdate="RESTRICT"),
        nullable=True,
    )
    performed_at: Mapped[datetime] = mapped_column(datetime6(), nullable=False)
    performed_by_id: Mapped[int] = mapped_column(
        unsigned_bigint(),
        ForeignKey("user.id", ondelete="RESTRICT", onupdate="RESTRICT"),
        nullable=False,
    )
    character: Mapped[str] = mapped_column(String(30), nullable=False)
    timing_pattern: Mapped[str] = mapped_column(String(30), nullable=False)
    episode_duration: Mapped[str] = mapped_column(String(30), nullable=False)
    first_episode_onset_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    current_episode_onset_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )
    triggers: Mapped[list[Any]] = mapped_column(mysql_json(), nullable=False)
    auditory_symptoms: Mapped[dict[str, Any]] = mapped_column(
        mysql_json(),
        nullable=False,
    )
    neuro_symptoms: Mapped[list[Any]] = mapped_column(mysql_json(), nullable=False)
    migraine_features: Mapped[list[Any]] = mapped_column(mysql_json(), nullable=False)
    associated_features: Mapped[list[Any]] = mapped_column(
        mysql_json(),
        nullable=False,
    )
    cardiovascular_history: Mapped[list[Any]] = mapped_column(
        mysql_json(),
        nullable=False,
    )
    dhi_response_id: Mapped[int | None] = mapped_column(
        unsigned_bigint(),
        ForeignKey(
            "questionnaire_response.id",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        nullable=True,
    )
    summary_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    summary_locale: Mapped[str | None] = mapped_column(String(10), nullable=True)


class VestibularRequestIdempotency(SurrogatePkMixin, TimestampMixin, Base):
    """Idempotency-Key memory for vestibular assessment creates."""

    __tablename__ = "vestibular_request_idempotency"
    __table_args__ = (
        Index(
            "uq_vestibular_idempotency__clinic_id__idempotency_key",
            "clinic_id",
            "idempotency_key",
            unique=True,
        ),
    )

    public_id: Mapped[str] = mapped_column(ULIDType(), nullable=False, unique=True)
    clinic_id: Mapped[int] = mapped_column(
        unsigned_bigint(),
        ForeignKey("clinic.id", ondelete="RESTRICT", onupdate="RESTRICT"),
        nullable=False,
    )
    idempotency_key: Mapped[str] = mapped_column(
        String(80, collation="utf8mb4_0900_as_cs"),
        nullable=False,
    )
    request_hash: Mapped[str] = mapped_column(
        String(64, collation="utf8mb4_0900_as_cs"),
        nullable=False,
    )
    resource_public_id: Mapped[str] = mapped_column(ULIDType(), nullable=False)
