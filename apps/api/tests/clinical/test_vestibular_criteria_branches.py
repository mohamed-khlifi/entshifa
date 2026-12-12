"""Branch coverage for vestibular criteria engine."""

from __future__ import annotations

from datetime import date

import pytest

from ent.engines.vestibular.canal_pattern import PositionalFindingInput
from ent.engines.vestibular.criteria import (
    VestibularEvidenceInput,
    _evaluate_rule,
)
from ent.engines.vestibular.errors import VestibularInputError


def _evidence() -> VestibularEvidenceInput:
    return VestibularEvidenceInput(
        character="imbalance",
        timing_pattern="single_episode",
        episode_duration="minutes",
        triggers=(),
        auditory_symptoms=(),
        migraine_features=(),
        associated_features=(),
        first_episode_onset_date=None,
        current_episode_onset_date=date(2026, 1, 1),
        as_of_date=date(2026, 6, 1),
        hit_right="no_saccade",
        hit_left="overt",
        positional_findings=(),
        effective_canal_pattern=None,
        has_audiogram_on_record=False,
    )


def test_each_rule_type_documented_or_missing() -> None:
    evidence = _evidence()
    cases: list[tuple[dict[str, object], str]] = [
        ({"type": "clinician_review_only"}, "clinician_review"),
        (
            {
                "type": "character_in",
                "values": ["imbalance"],
                "missing_hint": "character",
            },
            "documented",
        ),
        (
            {"type": "timing_in", "values": ["single_episode"], "missing_hint": "t"},
            "documented",
        ),
        (
            {
                "type": "triggers_any",
                "values": ["x"],
                "missing_hint": "triggers",
            },
            "missing",
        ),
        (
            {
                "type": "auditory_any",
                "values": ["tinnitus"],
                "missing_hint": "auditory_symptoms",
            },
            "missing",
        ),
        (
            {
                "type": "migraine_features_any",
                "values": ["photophobia"],
                "missing_hint": "migraine",
            },
            "missing",
        ),
        (
            {
                "type": "associated_features_any",
                "values": ["falls"],
                "missing_hint": "associated",
            },
            "missing",
        ),
        (
            {
                "type": "onset_at_least_days",
                "minimum_days": 90,
                "missing_hint": "onset",
            },
            "documented",
        ),
        (
            {
                "type": "canal_pattern_in",
                "patterns": ["posterior_right"],
                "missing_hint": "canal_pattern",
            },
            "missing",
        ),
        (
            {"type": "audiogram_documented", "missing_hint": "audiogram"},
            "missing",
        ),
        (
            {"type": "head_impulse_bilateral_abnormal", "missing_hint": "hit"},
            "missing",
        ),
        (
            {
                "type": "positional_finding",
                "test": "roll",
                "missing_hint": "positional_test",
            },
            "missing",
        ),
    ]
    for rule, expected in cases:
        status, _ = _evaluate_rule(rule, evidence)  # type: ignore[arg-type]
        assert status == expected


def test_positional_finding_documented_with_filters() -> None:
    evidence = VestibularEvidenceInput(
        character="spinning",
        timing_pattern="recurrent",
        episode_duration="seconds",
        triggers=("head_position",),
        auditory_symptoms=(),
        migraine_features=(),
        associated_features=(),
        first_episode_onset_date=None,
        current_episode_onset_date=None,
        as_of_date=date(2026, 1, 1),
        hit_right=None,
        hit_left=None,
        positional_findings=(
            PositionalFindingInput(
                test="roll",
                side_tested="left",
                nystagmus_present=True,
                direction="horizontal_geotropic",
                latency_s=None,
                duration_s=20,
                fatigable=False,
                reversal_on_sitting=None,
            ),
        ),
        effective_canal_pattern="horizontal_geotropic_left",
        has_audiogram_on_record=False,
    )
    rule = {
        "type": "positional_finding",
        "test": "roll",
        "side_tested": "left",
        "direction": "horizontal_geotropic",
        "fatigable": False,
        "missing_hint": "roll",
    }
    status, _ = _evaluate_rule(rule, evidence)
    assert status == "documented"


def test_all_of_missing_propagates_hint() -> None:
    evidence = _evidence()
    rule = {
        "type": "all_of",
        "rules": [
            {
                "type": "character_in",
                "values": ["spinning"],
                "missing_hint": "character",
            },
        ],
    }
    status, hint = _evaluate_rule(rule, evidence)
    assert status == "missing"
    assert hint == "character"


def test_timing_and_duration_documented() -> None:
    evidence = _evidence()
    rule = {
        "type": "timing_and_duration",
        "timing_patterns": ["single_episode"],
        "episode_durations": ["minutes"],
        "missing_hint": "timing_duration",
    }
    status, hint = _evaluate_rule(rule, evidence)
    assert status == "documented"
    assert hint is None


def test_documented_paths_and_positional_filters() -> None:
    evidence = VestibularEvidenceInput(
        character="spinning",
        timing_pattern="recurrent",
        episode_duration="seconds",
        triggers=("head_position",),
        auditory_symptoms=("tinnitus",),
        migraine_features=("photophobia",),
        associated_features=("falls",),
        first_episode_onset_date=None,
        current_episode_onset_date=None,
        as_of_date=date(2026, 1, 1),
        hit_right="overt",
        hit_left="covert",
        positional_findings=(
            PositionalFindingInput(
                test="roll",
                side_tested="right",
                nystagmus_present=False,
                direction="horizontal_geotropic",
                latency_s=None,
                duration_s=10,
                fatigable=True,
                reversal_on_sitting=None,
            ),
            PositionalFindingInput(
                test="roll",
                side_tested="left",
                nystagmus_present=True,
                direction="horizontal_geotropic",
                latency_s=None,
                duration_s=10,
                fatigable=True,
                reversal_on_sitting=None,
            ),
        ),
        effective_canal_pattern="horizontal_geotropic_left",
        has_audiogram_on_record=True,
    )
    assert (
        _evaluate_rule({"type": "timing_in", "values": ["recurrent"]}, evidence)[0]
        == "documented"
    )
    assert (
        _evaluate_rule(
            {"type": "auditory_any", "values": ["tinnitus"]},
            evidence,
        )[0]
        == "documented"
    )
    assert (
        _evaluate_rule(
            {"type": "migraine_features_any", "values": ["photophobia"]},
            evidence,
        )[0]
        == "documented"
    )
    assert (
        _evaluate_rule(
            {"type": "associated_features_any", "values": ["falls"]},
            evidence,
        )[0]
        == "documented"
    )
    assert (
        _evaluate_rule(
            {"type": "triggers_any", "values": ["head_position"]},
            evidence,
        )[0]
        == "documented"
    )
    assert (
        _evaluate_rule(
            {
                "type": "canal_pattern_in",
                "patterns": ["horizontal_geotropic_left"],
            },
            evidence,
        )[0]
        == "documented"
    )
    assert _evaluate_rule({"type": "audiogram_documented"}, evidence)[0] == "documented"
    assert (
        _evaluate_rule(
            {"type": "head_impulse_bilateral_abnormal"},
            evidence,
        )[0]
        == "documented"
    )
    assert (
        _evaluate_rule(
            {
                "type": "onset_at_least_days",
                "minimum_days": 1,
            },
            VestibularEvidenceInput(
                character="spinning",
                timing_pattern="recurrent",
                episode_duration="seconds",
                triggers=(),
                auditory_symptoms=(),
                migraine_features=(),
                associated_features=(),
                first_episode_onset_date=None,
                current_episode_onset_date=None,
                as_of_date=date(2026, 1, 1),
                hit_right=None,
                hit_left=None,
                positional_findings=(),
                effective_canal_pattern=None,
                has_audiogram_on_record=False,
            ),
        )[0]
        == "missing"
    )
    assert (
        _evaluate_rule(
            {
                "type": "positional_finding",
                "test": "roll",
                "side_tested": "left",
                "direction": "horizontal_geotropic",
                "fatigable": True,
            },
            evidence,
        )[0]
        == "documented"
    )


def test_all_of_invalid_child_raises() -> None:
    with pytest.raises(VestibularInputError):
        _evaluate_rule(
            {"type": "all_of", "rules": ["not-a-dict"]},
            _evidence(),
        )


def test_timing_in_missing_and_positional_continue_paths() -> None:
    evidence = _evidence()
    assert _evaluate_rule(
        {"type": "timing_in", "values": ["continuous"], "missing_hint": "timing"},
        evidence,
    ) == ("missing", "timing")

    noisy = VestibularEvidenceInput(
        character="spinning",
        timing_pattern="recurrent",
        episode_duration="seconds",
        triggers=(),
        auditory_symptoms=(),
        migraine_features=(),
        associated_features=(),
        first_episode_onset_date=None,
        current_episode_onset_date=None,
        as_of_date=date(2026, 1, 1),
        hit_right=None,
        hit_left=None,
        positional_findings=(
            PositionalFindingInput(
                test="dix_hallpike",
                side_tested="right",
                nystagmus_present=False,
                direction="upbeating_torsional",
                latency_s=1,
                duration_s=5,
                fatigable=False,
                reversal_on_sitting=None,
            ),
        ),
        effective_canal_pattern=None,
        has_audiogram_on_record=False,
    )
    assert _evaluate_rule(
        {
            "type": "positional_finding",
            "test": "roll",
            "nystagmus_present": True,
            "direction": "horizontal_geotropic",
            "fatigable": False,
            "short_duration_s": True,
        },
        noisy,
    ) == ("missing", "positional_test")

    base = PositionalFindingInput(
        test="dix_hallpike",
        side_tested="right",
        nystagmus_present=True,
        direction="upbeating_torsional",
        latency_s=1,
        duration_s=10,
        fatigable=True,
        reversal_on_sitting=None,
    )
    empty = VestibularEvidenceInput(
        character="spinning",
        timing_pattern="recurrent",
        episode_duration="seconds",
        triggers=(),
        auditory_symptoms=(),
        migraine_features=(),
        associated_features=(),
        first_episode_onset_date=None,
        current_episode_onset_date=None,
        as_of_date=date(2026, 1, 1),
        hit_right=None,
        hit_left=None,
        positional_findings=(),
        effective_canal_pattern=None,
        has_audiogram_on_record=False,
    )

    def with_finding(finding: PositionalFindingInput) -> VestibularEvidenceInput:
        return VestibularEvidenceInput(
            character=empty.character,
            timing_pattern=empty.timing_pattern,
            episode_duration=empty.episode_duration,
            triggers=empty.triggers,
            auditory_symptoms=empty.auditory_symptoms,
            migraine_features=empty.migraine_features,
            associated_features=empty.associated_features,
            first_episode_onset_date=empty.first_episode_onset_date,
            current_episode_onset_date=empty.current_episode_onset_date,
            as_of_date=empty.as_of_date,
            hit_right=empty.hit_right,
            hit_left=empty.hit_left,
            positional_findings=(finding,),
            effective_canal_pattern=empty.effective_canal_pattern,
            has_audiogram_on_record=empty.has_audiogram_on_record,
        )

    no_nystagmus = PositionalFindingInput(
        test=base.test,
        side_tested=base.side_tested,
        nystagmus_present=False,
        direction=base.direction,
        latency_s=base.latency_s,
        duration_s=base.duration_s,
        fatigable=base.fatigable,
        reversal_on_sitting=base.reversal_on_sitting,
    )
    assert (
        _evaluate_rule(
            {"type": "positional_finding", "test": "dix_hallpike"},
            with_finding(no_nystagmus),
        )[0]
        == "missing"
    )
    wrong_direction = PositionalFindingInput(
        test=base.test,
        side_tested=base.side_tested,
        nystagmus_present=True,
        direction="downbeating",
        latency_s=base.latency_s,
        duration_s=base.duration_s,
        fatigable=base.fatigable,
        reversal_on_sitting=base.reversal_on_sitting,
    )
    assert (
        _evaluate_rule(
            {
                "type": "positional_finding",
                "direction": "upbeating_torsional",
            },
            with_finding(wrong_direction),
        )[0]
        == "missing"
    )
    not_fatigable = PositionalFindingInput(
        test=base.test,
        side_tested=base.side_tested,
        nystagmus_present=True,
        direction=base.direction,
        latency_s=base.latency_s,
        duration_s=base.duration_s,
        fatigable=False,
        reversal_on_sitting=base.reversal_on_sitting,
    )
    assert (
        _evaluate_rule(
            {"type": "positional_finding", "fatigable": True},
            with_finding(not_fatigable),
        )[0]
        == "missing"
    )
    is_fatigable = PositionalFindingInput(
        test=base.test,
        side_tested=base.side_tested,
        nystagmus_present=True,
        direction=base.direction,
        latency_s=base.latency_s,
        duration_s=base.duration_s,
        fatigable=True,
        reversal_on_sitting=base.reversal_on_sitting,
    )
    assert (
        _evaluate_rule(
            {"type": "positional_finding", "fatigable": False},
            with_finding(is_fatigable),
        )[0]
        == "missing"
    )
