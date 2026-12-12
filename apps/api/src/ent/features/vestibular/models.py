"""Vestibular assessment ORM (architecture §25.9, P6-01 history scope)."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    ForeignKey,
    Index,
    SmallInteger,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from ent.core.db.base import Base
from ent.core.db.mixins import ClinicalRecordMixin, SurrogatePkMixin, TimestampMixin
from ent.core.db.mysql_types import datetime6, mysql_json, unsigned_bigint
from ent.core.db.types import ULIDType
from ent.features.vestibular.constants import (
    CANAL_PATTERNS,
    CHARACTERS,
    EPISODE_DURATIONS,
    FISTULA,
    FIXATION_REMOVED,
    HEAD_IMPULSE,
    HEAD_SHAKING,
    NYSTAGMUS_DEGREES,
    NYSTAGMUS_DIRECTIONS,
    POSITIONAL_DIRECTIONS,
    POSITIONAL_SIDES,
    POSITIONAL_SYMPTOMS,
    POSITIONAL_TESTS,
    PRESENT_ABSENT,
    ROLL_STRONGER_SIDES,
    SKEW,
    TIMING_PATTERNS,
)


def _in(column: str, values: tuple[str, ...]) -> str:
    rendered = ",".join(f"'{value}'" for value in values)
    return f"`{column}` IN ({rendered})"


def _in_or_null(column: str, values: tuple[str, ...]) -> str:
    rendered = ",".join(f"'{value}'" for value in values)
    return f"`{column}` IS NULL OR `{column}` IN ({rendered})"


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
        CheckConstraint(
            _in_or_null("spontaneous_nystagmus_present", PRESENT_ABSENT),
            name="ck_vestibular_assessment__spontaneous_present",
        ),
        CheckConstraint(
            _in_or_null("spontaneous_nystagmus_direction", NYSTAGMUS_DIRECTIONS),
            name="ck_vestibular_assessment__spontaneous_direction",
        ),
        CheckConstraint(
            _in_or_null("fixation_removed", FIXATION_REMOVED),
            name="ck_vestibular_assessment__fixation_removed",
        ),
        CheckConstraint(
            _in_or_null("nystagmus_degree", NYSTAGMUS_DEGREES),
            name="ck_vestibular_assessment__nystagmus_degree",
        ),
        CheckConstraint(
            _in_or_null("hit_right", HEAD_IMPULSE),
            name="ck_vestibular_assessment__hit_right",
        ),
        CheckConstraint(
            _in_or_null("hit_left", HEAD_IMPULSE),
            name="ck_vestibular_assessment__hit_left",
        ),
        CheckConstraint(
            _in_or_null("skew", SKEW),
            name="ck_vestibular_assessment__skew",
        ),
        CheckConstraint(
            _in_or_null("head_shaking", HEAD_SHAKING),
            name="ck_vestibular_assessment__head_shaking",
        ),
        CheckConstraint(
            _in_or_null("fistula_test", FISTULA),
            name="ck_vestibular_assessment__fistula",
        ),
        CheckConstraint(
            _in_or_null("roll_stronger_side", ROLL_STRONGER_SIDES),
            name="ck_vestibular_assessment__roll_stronger",
        ),
        CheckConstraint(
            _in_or_null("suggested_pattern", CANAL_PATTERNS),
            name="ck_vestibular_assessment__suggested_pattern",
        ),
        CheckConstraint(
            _in_or_null("confirmed_pattern", CANAL_PATTERNS),
            name="ck_vestibular_assessment__confirmed_pattern",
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
    spontaneous_nystagmus_present: Mapped[str | None] = mapped_column(
        String(10),
        nullable=True,
    )
    spontaneous_nystagmus_direction: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )
    spontaneous_beating_direction: Mapped[str | None] = mapped_column(
        String(10),
        nullable=True,
    )
    fixation_removed: Mapped[str | None] = mapped_column(String(20), nullable=True)
    nystagmus_degree: Mapped[str | None] = mapped_column(String(10), nullable=True)
    gaze_nystagmus: Mapped[list[Any] | None] = mapped_column(
        mysql_json(), nullable=True
    )
    hit_right: Mapped[str | None] = mapped_column(String(20), nullable=True)
    hit_left: Mapped[str | None] = mapped_column(String(20), nullable=True)
    skew: Mapped[str | None] = mapped_column(String(20), nullable=True)
    head_shaking: Mapped[str | None] = mapped_column(String(30), nullable=True)
    romberg_eyes_open: Mapped[str | None] = mapped_column(String(20), nullable=True)
    romberg_eyes_closed: Mapped[str | None] = mapped_column(String(20), nullable=True)
    romberg_sharpened: Mapped[str | None] = mapped_column(String(20), nullable=True)
    gait_tandem: Mapped[str | None] = mapped_column(String(20), nullable=True)
    fukuda: Mapped[str | None] = mapped_column(String(20), nullable=True)
    unterberger: Mapped[str | None] = mapped_column(String(20), nullable=True)
    cerebellar_signs: Mapped[list[Any] | None] = mapped_column(
        mysql_json(),
        nullable=True,
    )
    dix_hallpike_neck_contraindication: Mapped[bool | None] = mapped_column(
        Boolean,
        nullable=True,
    )
    fistula_test: Mapped[str | None] = mapped_column(String(20), nullable=True)
    orthostatic_bp: Mapped[dict[str, Any] | None] = mapped_column(
        mysql_json(),
        nullable=True,
    )
    roll_stronger_side: Mapped[str | None] = mapped_column(String(10), nullable=True)
    suggested_pattern: Mapped[str | None] = mapped_column(String(60), nullable=True)
    confirmed_pattern: Mapped[str | None] = mapped_column(String(60), nullable=True)
    pattern_confirmed_by_id: Mapped[int | None] = mapped_column(
        unsigned_bigint(),
        ForeignKey("user.id", ondelete="RESTRICT", onupdate="RESTRICT"),
        nullable=True,
    )
    pattern_confirmed_at: Mapped[datetime | None] = mapped_column(
        datetime6(),
        nullable=True,
    )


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


class PositionalTest(ClinicalRecordMixin, Base):
    """One positional maneuver result (Dix-Hallpike, roll, or side-lying)."""

    __tablename__ = "positional_test"
    __audit_writes__ = True
    __table_args__ = (
        CheckConstraint(
            _in("test", POSITIONAL_TESTS),
            name="ck_positional_test__test",
        ),
        CheckConstraint(
            _in("side_tested", POSITIONAL_SIDES),
            name="ck_positional_test__side",
        ),
        CheckConstraint(
            _in_or_null("direction", POSITIONAL_DIRECTIONS),
            name="ck_positional_test__direction",
        ),
        CheckConstraint(
            _in_or_null("symptoms", POSITIONAL_SYMPTOMS),
            name="ck_positional_test__symptoms",
        ),
        Index(
            "ix_positional_test__clinic_assessment",
            "clinic_id",
            "vestibular_assessment_id",
        ),
    )

    vestibular_assessment_id: Mapped[int] = mapped_column(
        unsigned_bigint(),
        ForeignKey(
            "vestibular_assessment.id",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        nullable=False,
    )
    test: Mapped[str] = mapped_column(String(30), nullable=False)
    side_tested: Mapped[str] = mapped_column(String(10), nullable=False)
    nystagmus_present: Mapped[bool] = mapped_column(Boolean, nullable=False)
    direction: Mapped[str | None] = mapped_column(String(40), nullable=True)
    latency_s: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    duration_s: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    fatigable: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    reversal_on_sitting: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    symptoms: Mapped[str | None] = mapped_column(String(40), nullable=True)
