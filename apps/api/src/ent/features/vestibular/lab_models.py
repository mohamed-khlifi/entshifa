"""Vestibular laboratory result ORM (architecture §25.9, P6-05)."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Any

from sqlalchemy import CheckConstraint, ForeignKey, Index, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ent.core.db.base import Base
from ent.core.db.mixins import ClinicalRecordMixin
from ent.core.db.mysql_types import datetime6, mysql_json, unsigned_bigint
from ent.features.vestibular.constants import LAB_TEST_TYPES

if TYPE_CHECKING:
    from ent.features.attachments.models import Attachment
    from ent.features.audiology.models import Audiogram
    from ent.features.encounters.models import Encounter
    from ent.features.patients.models import Patient
    from ent.features.users.models import User
    from ent.features.vestibular.models import VestibularAssessment

_TEST_TYPE_SQL = ",".join(f"'{code}'" for code in LAB_TEST_TYPES)
_LOCALE_SQL = (
    "interpretation_locale IS NULL OR interpretation_locale IN ('en','fr','ar')"
)


class VestibularLabResult(ClinicalRecordMixin, Base):
    __tablename__ = "vestibular_lab_result"
    __audit_writes__ = True
    __table_args__ = (
        CheckConstraint(
            f"test_type IN ({_TEST_TYPE_SQL})",
            name="ck_vestibular_lab_result__test_type",
        ),
        CheckConstraint(_LOCALE_SQL, name="ck_vestibular_lab_result__interp_locale"),
        Index(
            "ix_vestibular_lab_result__clinic_patient_performed",
            "clinic_id",
            "patient_id",
            "performed_at",
        ),
        Index(
            "ix_vestibular_lab_result__clinic_assessment",
            "clinic_id",
            "vestibular_assessment_id",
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
    vestibular_assessment_id: Mapped[int | None] = mapped_column(
        unsigned_bigint(),
        ForeignKey(
            "vestibular_assessment.id", ondelete="RESTRICT", onupdate="RESTRICT"
        ),
        nullable=True,
    )
    performed_at: Mapped[datetime] = mapped_column(datetime6(), nullable=False)
    performed_by_id: Mapped[int] = mapped_column(
        unsigned_bigint(),
        ForeignKey("user.id", ondelete="RESTRICT", onupdate="RESTRICT"),
        nullable=False,
    )
    test_type: Mapped[str] = mapped_column(String(30), nullable=False)
    payload: Mapped[dict[str, Any]] = mapped_column(mysql_json(), nullable=False)
    unilateral_weakness_pct: Mapped[Decimal | None] = mapped_column(
        Numeric(5, 2),
        nullable=True,
    )
    directional_preponderance_pct: Mapped[Decimal | None] = mapped_column(
        Numeric(5, 2),
        nullable=True,
    )
    vemp_asymmetry_ratio_pct: Mapped[Decimal | None] = mapped_column(
        Numeric(5, 2),
        nullable=True,
    )
    significance_threshold_pct: Mapped[Decimal | None] = mapped_column(
        Numeric(5, 2),
        nullable=True,
    )
    engine_version: Mapped[str | None] = mapped_column(String(20), nullable=True)
    audiogram_id: Mapped[int | None] = mapped_column(
        unsigned_bigint(),
        ForeignKey("audiogram.id", ondelete="RESTRICT", onupdate="RESTRICT"),
        nullable=True,
    )
    imaging_attachment_id: Mapped[int | None] = mapped_column(
        unsigned_bigint(),
        ForeignKey("attachment.id", ondelete="RESTRICT", onupdate="RESTRICT"),
        nullable=True,
    )
    interpretation: Mapped[str | None] = mapped_column(Text, nullable=True)
    interpretation_locale: Mapped[str | None] = mapped_column(String(10), nullable=True)
    metrics_flags: Mapped[list[Any] | None] = mapped_column(mysql_json(), nullable=True)

    patient: Mapped[Patient] = relationship(foreign_keys=[patient_id])
    encounter: Mapped[Encounter | None] = relationship(foreign_keys=[encounter_id])
    vestibular_assessment: Mapped[VestibularAssessment | None] = relationship(
        foreign_keys=[vestibular_assessment_id],
    )
    performed_by: Mapped[User] = relationship(foreign_keys=[performed_by_id])
    audiogram: Mapped[Audiogram | None] = relationship(foreign_keys=[audiogram_id])
    imaging_attachment: Mapped[Attachment | None] = relationship(
        foreign_keys=[imaging_attachment_id],
    )
