"""Bárány Society criteria checklist evaluation (feature spec §9.4).

Ticks documented evidence only — never concludes a diagnosis.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any, Literal

from ent.engines.results import CalculationResult, Flag
from ent.engines.vestibular.canal_pattern import PositionalFindingInput
from ent.engines.vestibular.errors import VestibularInputError

VERSION = "1.0.0"
CODE = "vestibular.criteria_checklist"
REFERENCE = (
    "Lopez-Escamez JA et al. Diagnostic criteria for Menière's disease. J Vestib Res. "
    "2015;25(1):1-7. Lempert T et al. Vestibular migraine criteria. J Vestib Res. 2022. "
    "von Brevern M et al. BPPV criteria. J Vestib Res. 2015. Staab JP et al. PPPD. "
    "J Vestib Res. 2017. Strupp M et al. Vestibular paroxysmia and bilateral "
    "vestibulopathy. J Vestib Res. 2016–2017. Feature specification §9.4."
)
FORMULA = (
    "for each seeded criteria item, evaluate evidence_rule against "
    "VestibularEvidenceInput -> documented | missing | clinician_review"
)

ItemStatus = Literal["documented", "missing", "clinician_review"]
_ABNORMAL_HIT = frozenset({"overt", "covert"})


@dataclass(frozen=True, slots=True)
class VestibularEvidenceInput:
    character: str
    timing_pattern: str
    episode_duration: str
    triggers: tuple[str, ...]
    auditory_symptoms: tuple[str, ...]
    migraine_features: tuple[str, ...]
    associated_features: tuple[str, ...]
    first_episode_onset_date: date | None
    current_episode_onset_date: date | None
    as_of_date: date
    hit_right: str | None
    hit_left: str | None
    positional_findings: tuple[PositionalFindingInput, ...]
    effective_canal_pattern: str | None
    has_audiogram_on_record: bool


@dataclass(frozen=True, slots=True)
class CriteriaItemSpec:
    item_code: str
    position: int
    evidence_rule: dict[str, Any]


@dataclass(frozen=True, slots=True)
class CriteriaSetSpec:
    code: str
    criteria_version: str
    publication_year: int
    citation: str
    display_order: int
    items: tuple[CriteriaItemSpec, ...]


@dataclass(frozen=True, slots=True)
class EvaluatedCriteriaItem:
    item_code: str
    position: int
    status: ItemStatus
    missing_hint: str | None


@dataclass(frozen=True, slots=True)
class EvaluatedChecklist:
    set_code: str
    criteria_version: str
    publication_year: int
    citation: str
    display_order: int
    items: tuple[EvaluatedCriteriaItem, ...]
    documented_count: int
    missing_count: int
    clinician_review_count: int
    calculation: CalculationResult


def _rule_type(rule: dict[str, Any]) -> str:
    raw = rule.get("type")
    if not isinstance(raw, str) or not raw:
        raise VestibularInputError(
            "vestibular.criteria_invalid_rule",
            field="type",
        )
    return raw


def _evaluate_rule(
    rule: dict[str, Any],
    evidence: VestibularEvidenceInput,
) -> tuple[ItemStatus, str | None]:
    kind = _rule_type(rule)
    if kind == "clinician_review_only":
        return "clinician_review", None
    if kind == "character_in":
        values = rule.get("values", [])
        if evidence.character in values:
            return "documented", None
        return "missing", str(rule.get("missing_hint", "character"))
    if kind == "timing_in":
        values = rule.get("values", [])
        if evidence.timing_pattern in values:
            return "documented", None
        return "missing", str(rule.get("missing_hint", "timing_pattern"))
    if kind == "timing_and_duration":
        timings = rule.get("timing_patterns", [])
        durations = rule.get("episode_durations", [])
        if (
            evidence.timing_pattern in timings
            and evidence.episode_duration in durations
        ):
            return "documented", None
        return "missing", str(rule.get("missing_hint", "timing_duration"))
    if kind == "triggers_any":
        wanted = frozenset(rule.get("values", []))
        if wanted.intersection(evidence.triggers):
            return "documented", None
        return "missing", str(rule.get("missing_hint", "triggers"))
    if kind == "auditory_any":
        wanted = frozenset(rule.get("values", []))
        if wanted.intersection(evidence.auditory_symptoms):
            return "documented", None
        return "missing", str(rule.get("missing_hint", "auditory_symptoms"))
    if kind == "migraine_features_any":
        wanted = frozenset(rule.get("values", []))
        if wanted.intersection(evidence.migraine_features):
            return "documented", None
        return "missing", str(rule.get("missing_hint", "migraine_features"))
    if kind == "associated_features_any":
        wanted = frozenset(rule.get("values", []))
        if wanted.intersection(evidence.associated_features):
            return "documented", None
        return "missing", str(rule.get("missing_hint", "associated_features"))
    if kind == "onset_at_least_days":
        minimum = int(rule["minimum_days"])
        onset = evidence.first_episode_onset_date or evidence.current_episode_onset_date
        if onset is None:
            return "missing", str(rule.get("missing_hint", "onset_date"))
        elapsed = (evidence.as_of_date - onset).days
        if elapsed >= minimum:
            return "documented", None
        return "missing", str(rule.get("missing_hint", "onset_duration"))
    if kind == "canal_pattern_in":
        patterns = frozenset(rule.get("patterns", []))
        pattern = evidence.effective_canal_pattern
        if pattern is not None and pattern in patterns:
            return "documented", None
        return "missing", str(rule.get("missing_hint", "canal_pattern"))
    if kind == "audiogram_documented":
        if evidence.has_audiogram_on_record:
            return "documented", None
        return "missing", str(rule.get("missing_hint", "audiogram"))
    if kind == "head_impulse_bilateral_abnormal":
        right = evidence.hit_right in _ABNORMAL_HIT
        left = evidence.hit_left in _ABNORMAL_HIT
        if right and left:
            return "documented", None
        return "missing", str(rule.get("missing_hint", "head_impulse"))
    if kind == "positional_finding":
        return _positional_finding(rule, evidence)
    if kind == "all_of":
        children = rule.get("rules", [])
        if not isinstance(children, list):
            raise VestibularInputError(
                "vestibular.criteria_invalid_rule",
                field="rules",
            )
        saw_clinician = False
        for child in children:
            if not isinstance(child, dict):
                raise VestibularInputError(
                    "vestibular.criteria_invalid_rule",
                    field="rules",
                )
            status, hint = _evaluate_rule(child, evidence)
            if status == "missing":
                return "missing", hint
            if status == "clinician_review":
                saw_clinician = True
        if saw_clinician:
            return "clinician_review", None
        return "documented", None
    raise VestibularInputError("vestibular.criteria_unknown_rule", field=kind)


def _positional_finding(
    rule: dict[str, Any],
    evidence: VestibularEvidenceInput,
) -> tuple[ItemStatus, str | None]:
    test = rule.get("test")
    side = rule.get("side_tested")
    direction = rule.get("direction")
    require_nystagmus = bool(rule.get("nystagmus_present", True))
    require_fatigable = rule.get("fatigable")
    require_short_duration = bool(rule.get("short_duration_s", False))

    for finding in evidence.positional_findings:
        if test is not None and finding.test != test:
            continue
        if side is not None and finding.side_tested != side:
            continue
        if require_nystagmus and not finding.nystagmus_present:
            continue
        if direction is not None and finding.direction != direction:
            continue
        if require_fatigable is True and finding.fatigable is not True:
            continue
        if require_fatigable is False and finding.fatigable is not False:
            continue
        if require_short_duration:
            duration = finding.duration_s
            if duration is None or duration > 60:
                continue
        return "documented", None
    return "missing", str(rule.get("missing_hint", "positional_test"))


def evaluate_criteria_item(
    spec: CriteriaItemSpec,
    evidence: VestibularEvidenceInput,
) -> EvaluatedCriteriaItem:
    status, hint = _evaluate_rule(spec.evidence_rule, evidence)
    return EvaluatedCriteriaItem(
        item_code=spec.item_code,
        position=spec.position,
        status=status,
        missing_hint=hint,
    )


def evaluate_criteria_set(
    spec: CriteriaSetSpec,
    evidence: VestibularEvidenceInput,
) -> EvaluatedChecklist:
    evaluated = tuple(evaluate_criteria_item(item, evidence) for item in spec.items)
    documented = sum(1 for item in evaluated if item.status == "documented")
    missing = sum(1 for item in evaluated if item.status == "missing")
    clinician = sum(1 for item in evaluated if item.status == "clinician_review")
    flags: tuple[Flag, ...] = (
        Flag(code="checklist_support_only", detail={"conclusion": "false"}),
        Flag(
            code="criteria_set_evaluated",
            detail={
                "set": spec.code,
                "documented": str(documented),
                "missing": str(missing),
                "clinician_review": str(clinician),
            },
        ),
    )
    calculation = CalculationResult(
        code=CODE,
        value=spec.code,
        unit=None,
        inputs={
            "set_code": spec.code,
            "criteria_version": spec.criteria_version,
            "as_of_date": evidence.as_of_date.isoformat(),
        },
        formula=FORMULA,
        version=VERSION,
        reference=REFERENCE,
        flags=flags,
    )
    return EvaluatedChecklist(
        set_code=spec.code,
        criteria_version=spec.criteria_version,
        publication_year=spec.publication_year,
        citation=spec.citation,
        display_order=spec.display_order,
        items=evaluated,
        documented_count=documented,
        missing_count=missing,
        clinician_review_count=clinician,
        calculation=calculation,
    )


def evaluate_all_criteria_sets(
    specs: tuple[CriteriaSetSpec, ...],
    evidence: VestibularEvidenceInput,
) -> tuple[EvaluatedChecklist, ...]:
    ordered = sorted(specs, key=lambda item: item.display_order)
    return tuple(evaluate_criteria_set(spec, evidence) for spec in ordered)
