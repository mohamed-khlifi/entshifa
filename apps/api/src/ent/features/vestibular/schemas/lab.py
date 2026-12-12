"""Vestibular laboratory result API schemas (P6-05)."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import Field, model_validator

from ent.core.schemas.base import CamelModel
from ent.features.vestibular.constants import (
    CONTENT_LOCALES,
    LAB_TEST_TYPES,
    VHIT_CANALS,
)

LabTestType = Literal[
    "vhit",
    "caloric",
    "cvemp",
    "ovemp",
    "posturography",
    "rotary",
]

VhitCanalCode = Literal[
    "right_lateral",
    "left_lateral",
    "right_anterior",
    "left_anterior",
    "right_posterior",
    "left_posterior",
]


class LabMetricFlagRead(CamelModel):
    code: str
    detail: dict[str, str] = Field(default_factory=dict)


class VhitCanalPayload(CamelModel):
    canal: VhitCanalCode
    gain: Decimal = Field(ge=Decimal("0"), le=Decimal("2"))
    saccade_present: bool | None = None


class VempSidePayload(CamelModel):
    present: bool
    amplitude_uv: Decimal | None = Field(default=None, ge=Decimal("0"))
    latency_ms: Decimal | None = Field(default=None, ge=Decimal("0"), le=Decimal("200"))


class VestibularLabResultCreate(CamelModel):
    patient_public_id: str = Field(min_length=26, max_length=26)
    encounter_public_id: str | None = Field(default=None, min_length=26, max_length=26)
    vestibular_assessment_public_id: str | None = Field(
        default=None,
        min_length=26,
        max_length=26,
    )
    performed_at: datetime | None = None
    performed_by_public_id: str | None = Field(
        default=None,
        min_length=26,
        max_length=26,
    )
    test_type: LabTestType
    payload: dict[str, Any] = Field(
        ...,
        json_schema_extra={"type": "object", "additionalProperties": True},
    )
    audiogram_public_id: str | None = Field(default=None, min_length=26, max_length=26)
    link_latest_audiogram: bool = True
    imaging_attachment_public_id: str | None = Field(
        default=None,
        min_length=26,
        max_length=26,
    )
    interpretation: str | None = Field(default=None, max_length=8000)
    interpretation_locale: str | None = Field(default=None, max_length=10)

    @model_validator(mode="after")
    def validate_locale(self) -> VestibularLabResultCreate:
        if self.interpretation_locale is not None:
            if self.interpretation_locale not in CONTENT_LOCALES:
                msg = "interpretation_locale"
                raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def validate_test_type_allowed(self) -> VestibularLabResultCreate:
        if self.test_type not in LAB_TEST_TYPES:
            msg = "test_type"
            raise ValueError(msg)
        return self


class VestibularLabResultUpdate(CamelModel):
    version: int = Field(ge=1)
    encounter_public_id: str | None = Field(default=None, min_length=26, max_length=26)
    vestibular_assessment_public_id: str | None = Field(
        default=None,
        min_length=26,
        max_length=26,
    )
    performed_at: datetime | None = None
    performed_by_public_id: str | None = Field(
        default=None,
        min_length=26,
        max_length=26,
    )
    payload: dict[str, Any] | None = Field(
        default=None,
        json_schema_extra={"type": "object", "additionalProperties": True},
    )
    audiogram_public_id: str | None = Field(default=None, min_length=26, max_length=26)
    imaging_attachment_public_id: str | None = Field(
        default=None,
        min_length=26,
        max_length=26,
    )
    interpretation: str | None = Field(default=None, max_length=8000)
    interpretation_locale: str | None = Field(default=None, max_length=10)

    @model_validator(mode="after")
    def validate_locale(self) -> VestibularLabResultUpdate:
        if self.interpretation_locale is not None:
            if self.interpretation_locale not in CONTENT_LOCALES:
                msg = "interpretation_locale"
                raise ValueError(msg)
        return self


class VestibularLabResultRead(CamelModel):
    public_id: str
    patient_public_id: str
    encounter_public_id: str | None
    vestibular_assessment_public_id: str | None
    performed_at: datetime
    performed_by_public_id: str
    test_type: LabTestType
    payload: dict[str, Any] = Field(
        ...,
        json_schema_extra={"type": "object", "additionalProperties": True},
    )
    unilateral_weakness_pct: Decimal | None
    directional_preponderance_pct: Decimal | None
    vemp_asymmetry_ratio_pct: Decimal | None
    significance_threshold_pct: Decimal | None
    engine_version: str | None
    audiogram_public_id: str | None
    imaging_attachment_public_id: str | None
    interpretation: str | None
    interpretation_locale: str | None
    metrics_flags: list[LabMetricFlagRead]
    version: int


class CaloricPayloadSchema(CamelModel):
    right_warm_spv: Decimal = Field(ge=Decimal("0"), le=Decimal("200"))
    right_cool_spv: Decimal = Field(ge=Decimal("0"), le=Decimal("200"))
    left_warm_spv: Decimal = Field(ge=Decimal("0"), le=Decimal("200"))
    left_cool_spv: Decimal = Field(ge=Decimal("0"), le=Decimal("200"))


class VhitPayloadSchema(CamelModel):
    canals: list[VhitCanalPayload] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_canals_unique(self) -> VhitPayloadSchema:
        codes = [item.canal for item in self.canals]
        if len(codes) != len(set(codes)):
            msg = "canals"
            raise ValueError(msg)
        for canal in codes:
            if canal not in VHIT_CANALS:
                msg = "canal"
                raise ValueError(msg)
        return self


class VempPayloadSchema(CamelModel):
    right: VempSidePayload
    left: VempSidePayload


class PosturographyPayloadSchema(CamelModel):
    composite_score: Decimal = Field(ge=Decimal("0"), le=Decimal("100"))
    somatosensory_pct: Decimal | None = Field(
        default=None, ge=Decimal("0"), le=Decimal("100")
    )
    visual_pct: Decimal | None = Field(default=None, ge=Decimal("0"), le=Decimal("100"))
    vestibular_pct: Decimal | None = Field(
        default=None, ge=Decimal("0"), le=Decimal("100")
    )
    notes: str | None = Field(default=None, max_length=2000)


class RotaryPayloadSchema(CamelModel):
    gain: Decimal | None = Field(default=None, ge=Decimal("0"), le=Decimal("2"))
    phase_deg: Decimal | None = Field(
        default=None, ge=Decimal("-180"), le=Decimal("180")
    )
    asymmetry_pct: Decimal | None = Field(
        default=None, ge=Decimal("0"), le=Decimal("100")
    )
    notes: str | None = Field(default=None, max_length=2000)
