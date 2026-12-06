"""Vestibular assessment API responses."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from ent.core.schemas.base import CamelModel
from ent.features.vestibular.schemas.shared import AuditorySymptomWrite


class SummaryFlagRead(CamelModel):
    code: str
    detail: dict[str, str]


class VertigoSummaryRead(CamelModel):
    text: str
    locale: str
    engine_version: str
    flags: list[SummaryFlagRead]


class DhiSummaryRead(CamelModel):
    response_id: str
    total_score: Decimal
    subscale_scores: dict[str, Decimal]
    severity_band: str | None
    completed_at: datetime


class VestibularAssessmentRead(CamelModel):
    public_id: str
    patient_id: str
    encounter_id: str | None
    performed_at: datetime
    performed_by_id: str
    character: str
    timing_pattern: str
    episode_duration: str
    first_episode_onset_date: date | None
    current_episode_onset_date: date | None
    triggers: list[str]
    auditory_symptoms: list[AuditorySymptomWrite]
    neuro_symptoms: list[str]
    migraine_features: list[str]
    associated_features: list[str]
    cardiovascular_history: list[str]
    dhi: DhiSummaryRead | None
    summary: VertigoSummaryRead
    version: int
    created_at: datetime
    updated_at: datetime
