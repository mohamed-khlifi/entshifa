"""Vestibular assessment write payloads."""

from __future__ import annotations

from datetime import date, datetime
from typing import Annotated

from pydantic import Field, model_validator

from ent.core.schemas.base import CamelModel
from ent.features.vestibular.rules import validate_history_payload
from ent.features.vestibular.schemas.shared import AuditorySymptomWrite


class VestibularHistoryFields(CamelModel):
    character: str = Field(min_length=1, max_length=30)
    timing_pattern: str = Field(min_length=1, max_length=30)
    episode_duration: str = Field(min_length=1, max_length=30)
    first_episode_onset_date: date | None = None
    current_episode_onset_date: date | None = None
    triggers: Annotated[list[str], Field(min_length=1, max_length=8)]
    auditory_symptoms: list[AuditorySymptomWrite] = Field(default_factory=list)
    neuro_symptoms: list[str] = Field(default_factory=list)
    migraine_features: list[str] = Field(default_factory=list)
    associated_features: list[str] = Field(default_factory=list)
    cardiovascular_history: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _validate_history(self) -> VestibularHistoryFields:
        validate_history_payload(self)
        return self


class VestibularAssessmentCreate(VestibularHistoryFields):
    patient_public_id: str = Field(min_length=26, max_length=26)
    encounter_public_id: str | None = Field(default=None, min_length=26, max_length=26)
    dhi_response_public_id: str | None = Field(
        default=None,
        min_length=26,
        max_length=26,
    )
    performed_at: datetime


class VestibularAssessmentUpdate(VestibularHistoryFields):
    version: int = Field(ge=1)
    dhi_response_public_id: str | None = Field(
        default=None,
        min_length=26,
        max_length=26,
    )
    performed_at: datetime | None = None
