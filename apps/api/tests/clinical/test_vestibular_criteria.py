"""Bárány criteria checklist engine (P6-04)."""

from __future__ import annotations

from datetime import date

import pytest

from ent.engines.vestibular.canal_pattern import PositionalFindingInput
from ent.engines.vestibular.criteria import (
    CriteriaItemSpec,
    CriteriaSetSpec,
    VestibularEvidenceInput,
    evaluate_all_criteria_sets,
    evaluate_criteria_item,
    evaluate_criteria_set,
)
from ent.engines.vestibular.errors import VestibularInputError
from ent.seeds.vestibular_criteria_specs import launch_criteria_sets


def _evidence(**overrides: object) -> VestibularEvidenceInput:
    base = dict(
        character="spinning",
        timing_pattern="recurrent",
        episode_duration="seconds",
        triggers=("head_position",),
        auditory_symptoms=("tinnitus",),
        migraine_features=("migraine_history",),
        associated_features=("anxiety_avoidance",),
        first_episode_onset_date=date(2026, 1, 1),
        current_episode_onset_date=None,
        as_of_date=date(2026, 6, 15),
        hit_right="overt",
        hit_left="covert",
        positional_findings=(
            PositionalFindingInput(
                test="dix_hallpike",
                side_tested="right",
                nystagmus_present=True,
                direction="upbeating_torsional",
                latency_s=2,
                duration_s=15,
                fatigable=True,
                reversal_on_sitting=True,
            ),
        ),
        effective_canal_pattern="posterior_right",
        has_audiogram_on_record=True,
    )
    base.update(overrides)
    return VestibularEvidenceInput(**base)  # type: ignore[arg-type]


def test_seed_specs_evaluate_without_error() -> None:
    evidence = _evidence()
    specs = tuple(
        CriteriaSetSpec(
            code=launch.code,
            criteria_version="test",
            publication_year=launch.publication_year,
            citation=launch.citation,
            display_order=launch.display_order,
            items=tuple(
                CriteriaItemSpec(
                    item_code=item.item_code,
                    position=item.position,
                    evidence_rule=item.evidence_rule,
                )
                for item in launch.items
            ),
        )
        for launch in launch_criteria_sets()
    )
    results = evaluate_all_criteria_sets(specs, evidence)
    assert len(results) == 9
    for result in results:
        assert result.calculation.flags[0].code == "checklist_support_only"
        assert result.calculation.flags[0].detail["conclusion"] == "false"


def test_timing_and_duration_missing() -> None:
    item = CriteriaItemSpec(
        item_code="x",
        position=1,
        evidence_rule={
            "type": "timing_and_duration",
            "timing_patterns": ["recurrent"],
            "episode_durations": ["hours"],
            "missing_hint": "timing_duration",
        },
    )
    evaluated = evaluate_criteria_item(item, _evidence(episode_duration="seconds"))
    assert evaluated.status == "missing"
    assert evaluated.missing_hint == "timing_duration"


def test_all_of_clinician_review_aggregation() -> None:
    item = CriteriaItemSpec(
        item_code="x",
        position=1,
        evidence_rule={
            "type": "all_of",
            "rules": [
                {"type": "clinician_review_only"},
                {
                    "type": "character_in",
                    "values": ["spinning"],
                    "missing_hint": "character",
                },
            ],
        },
    )
    evaluated = evaluate_criteria_item(item, _evidence())
    assert evaluated.status == "clinician_review"


def test_positional_finding_short_duration() -> None:
    item = CriteriaItemSpec(
        item_code="x",
        position=1,
        evidence_rule={
            "type": "positional_finding",
            "test": "dix_hallpike",
            "direction": "upbeating_torsional",
            "short_duration_s": True,
            "missing_hint": "dix_hallpike",
        },
    )
    evaluated = evaluate_criteria_item(
        item,
        _evidence(
            positional_findings=(
                PositionalFindingInput(
                    test="dix_hallpike",
                    side_tested="right",
                    nystagmus_present=True,
                    direction="upbeating_torsional",
                    latency_s=1,
                    duration_s=120,
                    fatigable=True,
                    reversal_on_sitting=None,
                ),
            ),
        ),
    )
    assert evaluated.status == "missing"


def test_onset_at_least_days_and_pppd_window() -> None:
    launch = next(s for s in launch_criteria_sets() if s.code == "pppd")
    spec = CriteriaSetSpec(
        code=launch.code,
        criteria_version="test",
        publication_year=launch.publication_year,
        citation=launch.citation,
        display_order=launch.display_order,
        items=tuple(
            CriteriaItemSpec(
                item_code=item.item_code,
                position=item.position,
                evidence_rule=item.evidence_rule,
            )
            for item in launch.items
        ),
    )
    young = evaluate_criteria_set(
        spec,
        _evidence(
            timing_pattern="continuous",
            first_episode_onset_date=date(2026, 5, 1),
            as_of_date=date(2026, 6, 15),
        ),
    )
    persistent = next(i for i in young.items if i.item_code == "persistent_course")
    assert persistent.status == "missing"
    mature = evaluate_criteria_set(
        spec,
        _evidence(
            timing_pattern="continuous",
            first_episode_onset_date=date(2025, 1, 1),
            as_of_date=date(2026, 6, 15),
            triggers=("standing_up",),
            associated_features=("anxiety_avoidance",),
        ),
    )
    persistent_ok = next(i for i in mature.items if i.item_code == "persistent_course")
    assert persistent_ok.status == "documented"


def test_invalid_rules_raise() -> None:
    with pytest.raises(VestibularInputError):
        evaluate_criteria_item(
            CriteriaItemSpec(item_code="x", position=1, evidence_rule={}),
            _evidence(),
        )
    with pytest.raises(VestibularInputError):
        evaluate_criteria_item(
            CriteriaItemSpec(
                item_code="x",
                position=1,
                evidence_rule={"type": "unknown_rule"},
            ),
            _evidence(),
        )
    with pytest.raises(VestibularInputError):
        evaluate_criteria_item(
            CriteriaItemSpec(
                item_code="x",
                position=1,
                evidence_rule={"type": "all_of", "rules": "bad"},
            ),
            _evidence(),
        )
