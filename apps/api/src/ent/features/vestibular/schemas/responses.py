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


class GazeNystagmusRead(CamelModel):
    direction: str
    present: bool


class OrthostaticBpRead(CamelModel):
    systolic_supine_mmhg: int | None = None
    diastolic_supine_mmhg: int | None = None
    systolic_standing_mmhg: int | None = None
    diastolic_standing_mmhg: int | None = None


class PositionalTestRead(CamelModel):
    public_id: str
    test: str
    side_tested: str
    nystagmus_present: bool
    direction: str | None
    latency_s: int | None
    duration_s: int | None
    fatigable: bool | None
    reversal_on_sitting: bool | None
    symptoms: str | None


class HintsDisplayRead(CamelModel):
    text: str
    locale: str
    engine_version: str


class CanalPatternFlagRead(CamelModel):
    code: str
    detail: dict[str, str]


class CanalPatternRead(CamelModel):
    suggested_pattern: str | None
    suggested_text: str | None
    confirmed_pattern: str | None
    confirmed_text: str | None
    confirmed_by_id: str | None
    confirmed_at: datetime | None
    is_overridden: bool
    locale: str
    engine_version: str
    reference: str
    flags: list[CanalPatternFlagRead]


class CriteriaChecklistItemRead(CamelModel):
    item_code: str
    position: int
    text: str
    status: str
    missing_hint: str | None


class CriteriaChecklistRead(CamelModel):
    code: str
    title: str
    criteria_version: str
    publication_year: int
    citation: str
    documented_count: int
    missing_count: int
    clinician_review_count: int
    items: list[CriteriaChecklistItemRead]


class CriteriaChecklistsResponse(CamelModel):
    assessment_id: str
    locale: str
    engine_version: str
    reference: str
    checklists: list[CriteriaChecklistRead]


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
    hints: HintsDisplayRead
    spontaneous_nystagmus_present: str | None
    spontaneous_nystagmus_direction: str | None
    spontaneous_beating_direction: str | None
    fixation_removed: str | None
    nystagmus_degree: str | None
    gaze_nystagmus: list[GazeNystagmusRead]
    hit_right: str | None
    hit_left: str | None
    skew: str | None
    head_shaking: str | None
    romberg_eyes_open: str | None
    romberg_eyes_closed: str | None
    romberg_sharpened: str | None
    gait_tandem: str | None
    fukuda: str | None
    unterberger: str | None
    cerebellar_signs: list[str]
    dix_hallpike_neck_contraindication: bool | None
    fistula_test: str | None
    orthostatic_bp: OrthostaticBpRead | None
    positional_tests: list[PositionalTestRead]
    roll_stronger_side: str | None
    canal_pattern: CanalPatternRead
    version: int
    created_at: datetime
    updated_at: datetime
