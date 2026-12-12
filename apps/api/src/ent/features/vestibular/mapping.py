"""Vestibular assessment presenters."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from ent.core.repository.pagination import Page
from ent.core.schemas.base import PageMeta, PageSchema, PaginationParams
from ent.core.schemas.common import Laterality
from ent.engines.vestibular.canal_pattern import REFERENCE as CANAL_PATTERN_REFERENCE
from ent.engines.vestibular.canal_pattern import (
    VERSION as CANAL_PATTERN_VERSION,
)
from ent.engines.vestibular.canal_pattern import (
    CanalPatternInput,
    PositionalFindingInput,
    format_canal_pattern,
    match_canal_pattern,
)
from ent.engines.vestibular.criteria import (
    REFERENCE as CRITERIA_REFERENCE,
)
from ent.engines.vestibular.criteria import (
    VERSION as CRITERIA_VERSION,
)
from ent.engines.vestibular.criteria import (
    CriteriaItemSpec,
    CriteriaSetSpec,
    EvaluatedChecklist,
    VestibularEvidenceInput,
    evaluate_all_criteria_sets,
)
from ent.engines.vestibular.hints import VERSION as HINTS_VERSION
from ent.engines.vestibular.hints import HintsDisplayInput
from ent.engines.vestibular.summary import VERSION as SUMMARY_VERSION
from ent.engines.vestibular.types import VertigoHistorySummaryInput
from ent.features.questionnaires.models import QuestionnaireResponse
from ent.features.vestibular.criteria_models import VestibularCriteriaSet
from ent.features.vestibular.models import PositionalTest, VestibularAssessment
from ent.features.vestibular.schemas.responses import (
    CanalPatternFlagRead,
    CanalPatternRead,
    CriteriaChecklistItemRead,
    CriteriaChecklistRead,
    CriteriaChecklistsResponse,
    DhiSummaryRead,
    GazeNystagmusRead,
    HintsDisplayRead,
    OrthostaticBpRead,
    PositionalTestRead,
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
    hints: HintsDisplayRead,
    positional_tests: list[PositionalTestRead],
    canal_pattern: CanalPatternRead,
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
        hints=hints,
        spontaneous_nystagmus_present=row.spontaneous_nystagmus_present,
        spontaneous_nystagmus_direction=row.spontaneous_nystagmus_direction,
        spontaneous_beating_direction=row.spontaneous_beating_direction,
        fixation_removed=row.fixation_removed,
        nystagmus_degree=row.nystagmus_degree,
        gaze_nystagmus=_gaze(row.gaze_nystagmus),
        hit_right=row.hit_right,
        hit_left=row.hit_left,
        skew=row.skew,
        head_shaking=row.head_shaking,
        romberg_eyes_open=row.romberg_eyes_open,
        romberg_eyes_closed=row.romberg_eyes_closed,
        romberg_sharpened=row.romberg_sharpened,
        gait_tandem=row.gait_tandem,
        fukuda=row.fukuda,
        unterberger=row.unterberger,
        cerebellar_signs=[str(code) for code in (row.cerebellar_signs or [])],
        dix_hallpike_neck_contraindication=row.dix_hallpike_neck_contraindication,
        fistula_test=row.fistula_test,
        orthostatic_bp=_orthostatic(row.orthostatic_bp),
        positional_tests=positional_tests,
        roll_stronger_side=row.roll_stronger_side,
        canal_pattern=canal_pattern,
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


def hints_input_from_row(row: VestibularAssessment) -> HintsDisplayInput:
    gaze = row.gaze_nystagmus or []
    return HintsDisplayInput(
        hit_right=row.hit_right,
        hit_left=row.hit_left,
        skew=row.skew,
        spontaneous_present=row.spontaneous_nystagmus_present,
        spontaneous_direction=row.spontaneous_nystagmus_direction,
        gaze_recorded=bool(gaze),
    )


def hints_read(result: Any, *, locale: str) -> HintsDisplayRead:
    return HintsDisplayRead(
        text=result.value,
        locale=locale,
        engine_version=HINTS_VERSION,
    )


def canal_pattern_input_from_rows(
    rows: list[PositionalTest],
    *,
    roll_stronger_side: str | None,
) -> CanalPatternInput:
    findings = tuple(
        PositionalFindingInput(
            test=row.test,
            side_tested=row.side_tested,
            nystagmus_present=row.nystagmus_present,
            direction=row.direction,
            latency_s=row.latency_s,
            duration_s=row.duration_s,
            fatigable=row.fatigable,
            reversal_on_sitting=row.reversal_on_sitting,
        )
        for row in rows
    )
    return CanalPatternInput(
        findings=findings,
        roll_stronger_side=roll_stronger_side,
    )


def canal_pattern_read(
    row: VestibularAssessment,
    *,
    positional: list[PositionalTest],
    locale: str,
    confirmed_by_public_id: str | None,
) -> CanalPatternRead:
    if row.suggested_pattern is None and not positional:
        return CanalPatternRead(
            suggested_pattern=None,
            suggested_text=None,
            confirmed_pattern=row.confirmed_pattern,
            confirmed_text=(
                format_canal_pattern(row.confirmed_pattern, locale=locale)
                if row.confirmed_pattern
                else None
            ),
            confirmed_by_id=confirmed_by_public_id,
            confirmed_at=row.pattern_confirmed_at,
            is_overridden=_is_pattern_overridden(row),
            locale=locale,
            engine_version=CANAL_PATTERN_VERSION,
            reference=CANAL_PATTERN_REFERENCE,
            flags=[],
        )
    pattern_input = canal_pattern_input_from_rows(
        positional,
        roll_stronger_side=row.roll_stronger_side,
    )
    result = match_canal_pattern(pattern_input, locale=locale)
    suggested_code = row.suggested_pattern or result.value
    suggested_text = format_canal_pattern(suggested_code, locale=locale)
    confirmed_text = (
        format_canal_pattern(row.confirmed_pattern, locale=locale)
        if row.confirmed_pattern
        else None
    )
    return CanalPatternRead(
        suggested_pattern=suggested_code,
        suggested_text=suggested_text,
        confirmed_pattern=row.confirmed_pattern,
        confirmed_text=confirmed_text,
        confirmed_by_id=confirmed_by_public_id,
        confirmed_at=row.pattern_confirmed_at,
        is_overridden=_is_pattern_overridden(row),
        locale=locale,
        engine_version=CANAL_PATTERN_VERSION,
        reference=CANAL_PATTERN_REFERENCE,
        flags=[
            CanalPatternFlagRead(code=flag.code, detail=dict(flag.detail))
            for flag in result.flags
        ],
    )


def _is_pattern_overridden(row: VestibularAssessment) -> bool:
    if row.confirmed_pattern is None or row.suggested_pattern is None:
        return False
    return row.confirmed_pattern != row.suggested_pattern


def positional_read(row: PositionalTest) -> PositionalTestRead:
    return PositionalTestRead(
        public_id=row.public_id,
        test=row.test,
        side_tested=row.side_tested,
        nystagmus_present=row.nystagmus_present,
        direction=row.direction,
        latency_s=row.latency_s,
        duration_s=row.duration_s,
        fatigable=row.fatigable,
        reversal_on_sitting=row.reversal_on_sitting,
        symptoms=row.symptoms,
    )


def _gaze(payload: list[Any] | None) -> list[GazeNystagmusRead]:
    result: list[GazeNystagmusRead] = []
    for entry in payload or []:
        if not isinstance(entry, dict):
            continue
        result.append(
            GazeNystagmusRead(
                direction=str(entry.get("direction", "")),
                present=bool(entry.get("present")),
            ),
        )
    return result


def _orthostatic(payload: dict[str, Any] | None) -> OrthostaticBpRead | None:
    if not payload:
        return None
    return OrthostaticBpRead(
        systolic_supine_mmhg=_optional_int(payload.get("systolic_supine_mmhg")),
        diastolic_supine_mmhg=_optional_int(payload.get("diastolic_supine_mmhg")),
        systolic_standing_mmhg=_optional_int(payload.get("systolic_standing_mmhg")),
        diastolic_standing_mmhg=_optional_int(payload.get("diastolic_standing_mmhg")),
    )


def _optional_int(value: object) -> int | None:
    if value is None:
        return None
    return int(str(value))


def evidence_input_from_assessment(
    row: VestibularAssessment,
    *,
    positional: list[PositionalTest],
    has_audiogram_on_record: bool,
) -> VestibularEvidenceInput:
    auditory = tuple(item.symptom for item in auditory_from_json(row.auditory_symptoms))
    pattern_input = canal_pattern_input_from_rows(
        positional,
        roll_stronger_side=row.roll_stronger_side,
    )
    pattern_result = match_canal_pattern(pattern_input, locale="en")
    effective_pattern = row.confirmed_pattern or row.suggested_pattern
    if effective_pattern is None and pattern_result.value:
        effective_pattern = pattern_result.value
    as_of = row.performed_at.date()
    return VestibularEvidenceInput(
        character=row.character,
        timing_pattern=row.timing_pattern,
        episode_duration=row.episode_duration,
        triggers=tuple(str(code) for code in row.triggers),
        auditory_symptoms=auditory,
        migraine_features=tuple(str(code) for code in row.migraine_features),
        associated_features=tuple(str(code) for code in row.associated_features),
        first_episode_onset_date=row.first_episode_onset_date,
        current_episode_onset_date=row.current_episode_onset_date,
        as_of_date=as_of,
        hit_right=row.hit_right,
        hit_left=row.hit_left,
        positional_findings=pattern_input.findings,
        effective_canal_pattern=effective_pattern,
        has_audiogram_on_record=has_audiogram_on_record,
    )


def criteria_set_specs_from_rows(
    sets: list[VestibularCriteriaSet],
) -> tuple[CriteriaSetSpec, ...]:
    specs: list[CriteriaSetSpec] = []
    for row in sets:
        items = tuple(
            CriteriaItemSpec(
                item_code=item.item_code,
                position=item.position,
                evidence_rule=dict(item.evidence_rule),
            )
            for item in sorted(row.items, key=lambda entry: entry.position)
            if item.deleted_at is None
        )
        specs.append(
            CriteriaSetSpec(
                code=row.code,
                criteria_version=row.criteria_version,
                publication_year=int(row.publication_year),
                citation=row.citation,
                display_order=int(row.display_order),
                items=items,
            ),
        )
    return tuple(specs)


def _translation_text(
    translations: list[Any],
    *,
    criteria_item_id: int | None,
    locale: str,
) -> str | None:
    exact = None
    fallback = None
    for entry in translations:
        if entry.deleted_at is not None:
            continue
        if entry.criteria_item_id != criteria_item_id:
            continue
        if entry.locale == locale:
            exact = entry.text
        if entry.locale == "en":
            fallback = entry.text
    return exact or fallback


def criteria_checklists_response(
    *,
    assessment_public_id: str,
    locale: str,
    sets: list[VestibularCriteriaSet],
    evaluated: tuple[EvaluatedChecklist, ...],
) -> CriteriaChecklistsResponse:
    by_code = {row.code: row for row in sets}
    checklists: list[CriteriaChecklistRead] = []
    for result in evaluated:
        row = by_code[result.set_code]
        title = (
            _translation_text(
                row.translations,
                criteria_item_id=None,
                locale=locale,
            )
            or result.set_code
        )
        items_by_code = {item.item_code: item for item in row.items}
        items: list[CriteriaChecklistItemRead] = []
        for item in result.items:
            item_row = items_by_code[item.item_code]
            text = (
                _translation_text(
                    item_row.translations,
                    criteria_item_id=int(item_row.id),
                    locale=locale,
                )
                or item.item_code
            )
            items.append(
                CriteriaChecklistItemRead(
                    item_code=item.item_code,
                    position=item.position,
                    text=text,
                    status=item.status,
                    missing_hint=item.missing_hint,
                ),
            )
        checklists.append(
            CriteriaChecklistRead(
                code=result.set_code,
                title=title,
                criteria_version=result.criteria_version,
                publication_year=result.publication_year,
                citation=result.citation,
                documented_count=result.documented_count,
                missing_count=result.missing_count,
                clinician_review_count=result.clinician_review_count,
                items=items,
            ),
        )
    return CriteriaChecklistsResponse(
        assessment_id=assessment_public_id,
        locale=locale,
        engine_version=CRITERIA_VERSION,
        reference=CRITERIA_REFERENCE,
        checklists=checklists,
    )


def evaluate_criteria_for_sets(
    specs: tuple[CriteriaSetSpec, ...],
    evidence: VestibularEvidenceInput,
) -> tuple[EvaluatedChecklist, ...]:
    return evaluate_all_criteria_sets(specs, evidence)
