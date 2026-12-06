"""Vestibular assessment presenters."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from ent.core.repository.pagination import Page
from ent.core.schemas.base import PageMeta, PageSchema, PaginationParams
from ent.core.schemas.common import Laterality
from ent.engines.vestibular.summary import VERSION as SUMMARY_VERSION
from ent.engines.vestibular.types import VertigoHistorySummaryInput
from ent.features.questionnaires.models import QuestionnaireResponse
from ent.features.vestibular.models import VestibularAssessment
from ent.features.vestibular.schemas.responses import (
    DhiSummaryRead,
    SummaryFlagRead,
    VertigoSummaryRead,
    VestibularAssessmentRead,
)
from ent.features.vestibular.schemas.shared import AuditorySymptomWrite


def auditory_to_json(items: list[AuditorySymptomWrite]) -> dict[str, Any]:
    return {
        "items": [
            {
                "symptom": item.symptom,
                "laterality": item.laterality.value if item.laterality else None,
            }
            for item in items
        ],
    }


def auditory_from_json(payload: dict[str, Any]) -> list[AuditorySymptomWrite]:
    raw_items = payload.get("items", [])
    result: list[AuditorySymptomWrite] = []
    for entry in raw_items:
        if not isinstance(entry, dict):
            continue
        laterality_raw = entry.get("laterality")
        laterality = Laterality(laterality_raw) if laterality_raw else None
        result.append(
            AuditorySymptomWrite(
                symptom=str(entry["symptom"]),
                laterality=laterality,
            ),
        )
    return result


def summary_input_from_row(
    row: VestibularAssessment,
    *,
    dhi: QuestionnaireResponse | None,
) -> VertigoHistorySummaryInput:
    auditory_items = tuple(
        item.symptom for item in auditory_from_json(row.auditory_symptoms)
    )
    neuro_items = tuple(str(code) for code in row.neuro_symptoms)
    triggers = tuple(str(code) for code in row.triggers)
    dhi_total = dhi.total_score if dhi is not None else None
    dhi_band = dhi.severity_band if dhi is not None else None
    return VertigoHistorySummaryInput(
        character=row.character,
        timing_pattern=row.timing_pattern,
        episode_duration=row.episode_duration,
        triggers=triggers,
        auditory_symptoms=auditory_items,
        neuro_symptoms=neuro_items,
        dhi_total=dhi_total,
        dhi_severity_band=dhi_band,
    )


def dhi_summary(response: QuestionnaireResponse | None) -> DhiSummaryRead | None:
    if response is None:
        return None
    subscales = {
        key: Decimal(str(value))
        for key, value in response.subscale_scores.items()
        if isinstance(value, (int, float, str, Decimal))
    }
    return DhiSummaryRead(
        response_id=response.public_id,
        total_score=response.total_score,
        subscale_scores=subscales,
        severity_band=response.severity_band,
        completed_at=response.completed_at,
    )


def to_assessment_read(
    row: VestibularAssessment,
    *,
    patient_public_id: str,
    encounter_public_id: str | None,
    performed_by_public_id: str,
    summary: VertigoSummaryRead,
    dhi: DhiSummaryRead | None,
) -> VestibularAssessmentRead:
    return VestibularAssessmentRead(
        public_id=row.public_id,
        patient_id=patient_public_id,
        encounter_id=encounter_public_id,
        performed_at=row.performed_at,
        performed_by_id=performed_by_public_id,
        character=row.character,
        timing_pattern=row.timing_pattern,
        episode_duration=row.episode_duration,
        first_episode_onset_date=row.first_episode_onset_date,
        current_episode_onset_date=row.current_episode_onset_date,
        triggers=[str(code) for code in row.triggers],
        auditory_symptoms=auditory_from_json(row.auditory_symptoms),
        neuro_symptoms=[str(code) for code in row.neuro_symptoms],
        migraine_features=[str(code) for code in row.migraine_features],
        associated_features=[str(code) for code in row.associated_features],
        cardiovascular_history=[str(code) for code in row.cardiovascular_history],
        dhi=dhi,
        summary=summary,
        version=row.version,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


def summary_read(result: Any, *, locale: str) -> VertigoSummaryRead:
    return VertigoSummaryRead(
        text=result.value,
        locale=locale,
        engine_version=SUMMARY_VERSION,
        flags=[
            SummaryFlagRead(code=flag.code, detail=dict(flag.detail))
            for flag in result.flags
        ],
    )


def to_page(
    rows: Page[VestibularAssessment],
    *,
    page: PaginationParams,
    items: list[VestibularAssessmentRead],
) -> PageSchema[VestibularAssessmentRead]:
    return PageSchema(
        items=items,
        page=PageMeta(
            total=rows.total,
            limit=rows.limit,
            offset=rows.offset,
            next_cursor=None,
        ),
    )
