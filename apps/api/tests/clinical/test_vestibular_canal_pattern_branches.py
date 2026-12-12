"""Branch coverage for canal pattern engine."""

from __future__ import annotations

import pytest

from ent.engines.vestibular.canal_pattern import (
    CanalPatternInput,
    PositionalFindingInput,
    match_canal_pattern,
)
from ent.engines.vestibular.errors import VestibularInputError


@pytest.mark.clinical
def test_geotropic_on_non_roll_test_is_indeterminate() -> None:
    result = match_canal_pattern(
        CanalPatternInput(
            findings=(
                PositionalFindingInput(
                    test="dix_hallpike",
                    side_tested="right",
                    nystagmus_present=True,
                    direction="horizontal_geotropic",
                    latency_s=0,
                    duration_s=10,
                    fatigable=True,
                    reversal_on_sitting=False,
                ),
            ),
            roll_stronger_side=None,
        ),
        locale="en",
    )
    assert result.value == "indeterminate"


@pytest.mark.clinical
def test_negative_latency_rejected() -> None:
    with pytest.raises(VestibularInputError) as exc:
        match_canal_pattern(
            CanalPatternInput(
                findings=(
                    PositionalFindingInput(
                        test="roll",
                        side_tested="right",
                        nystagmus_present=True,
                        direction="horizontal_geotropic",
                        latency_s=-1,
                        duration_s=10,
                        fatigable=True,
                        reversal_on_sitting=False,
                    ),
                ),
                roll_stronger_side="right",
            ),
            locale="en",
        )
    assert exc.value.code == "vestibular.positional_latency_invalid"


@pytest.mark.clinical
def test_horizontal_apogeotropic_left_stronger_maps_right() -> None:
    result = match_canal_pattern(
        CanalPatternInput(
            findings=(
                PositionalFindingInput(
                    test="roll",
                    side_tested="left",
                    nystagmus_present=True,
                    direction="horizontal_apogeotropic",
                    latency_s=1,
                    duration_s=12,
                    fatigable=True,
                    reversal_on_sitting=False,
                ),
            ),
            roll_stronger_side="left",
        ),
        locale="en",
    )
    assert result.value == "horizontal_apogeotropic_right"


@pytest.mark.clinical
def test_format_canal_pattern_rejects_unknown_locale() -> None:
    with pytest.raises(VestibularInputError) as exc:
        from ent.engines.vestibular.canal_pattern import format_canal_pattern

        format_canal_pattern("posterior_right", locale="de")
    assert exc.value.code == "vestibular.summary_locale_invalid"


@pytest.mark.clinical
def test_validate_rejects_bad_finding_fields() -> None:
    from dataclasses import replace

    from ent.engines.vestibular.canal_pattern import CanalPatternInput, PositionalFindingInput

    base = PositionalFindingInput(
        test="dix_hallpike",
        side_tested="right",
        nystagmus_present=True,
        direction="upbeating_torsional",
        latency_s=1,
        duration_s=10,
        fatigable=True,
        reversal_on_sitting=False,
    )
    cases = (
        (replace(base, test="invalid"), "positional_test_invalid"),
        (replace(base, side_tested="midline"), "positional_side_invalid"),
        (replace(base, direction="vertical"), "positional_direction_invalid"),
        (replace(base, duration_s=-2), "positional_duration_invalid"),
    )
    for finding, code in cases:
        with pytest.raises(VestibularInputError) as exc:
            match_canal_pattern(
                CanalPatternInput(findings=(finding,), roll_stronger_side=None),
                locale="en",
            )
        assert exc.value.code == f"vestibular.{code}"


@pytest.mark.clinical
def test_upbeating_on_roll_and_downbeating_on_wrong_test() -> None:
    result = match_canal_pattern(
        CanalPatternInput(
            findings=(
                PositionalFindingInput(
                    test="roll",
                    side_tested="right",
                    nystagmus_present=True,
                    direction="upbeating_torsional",
                    latency_s=1,
                    duration_s=10,
                    fatigable=True,
                    reversal_on_sitting=False,
                ),
            ),
            roll_stronger_side=None,
        ),
        locale="en",
    )
    assert result.value == "indeterminate"

    down_roll = match_canal_pattern(
        CanalPatternInput(
            findings=(
                PositionalFindingInput(
                    test="roll",
                    side_tested="left",
                    nystagmus_present=True,
                    direction="downbeating",
                    latency_s=1,
                    duration_s=10,
                    fatigable=True,
                    reversal_on_sitting=False,
                ),
            ),
            roll_stronger_side=None,
        ),
        locale="en",
    )
    assert down_roll.value == "indeterminate"


@pytest.mark.clinical
def test_posterior_plus_downbeating_is_multicanal() -> None:
    result = match_canal_pattern(
        CanalPatternInput(
            findings=(
                PositionalFindingInput(
                    test="dix_hallpike",
                    side_tested="right",
                    nystagmus_present=True,
                    direction="upbeating_torsional",
                    latency_s=1,
                    duration_s=12,
                    fatigable=True,
                    reversal_on_sitting=False,
                ),
                PositionalFindingInput(
                    test="dix_hallpike",
                    side_tested="left",
                    nystagmus_present=True,
                    direction="downbeating",
                    latency_s=1,
                    duration_s=12,
                    fatigable=True,
                    reversal_on_sitting=False,
                ),
            ),
            roll_stronger_side=None,
        ),
        locale="en",
    )
    assert result.value == "multicanal"


@pytest.mark.clinical
def test_apogeotropic_on_non_roll_test_is_indeterminate() -> None:
    result = match_canal_pattern(
        CanalPatternInput(
            findings=(
                PositionalFindingInput(
                    test="dix_hallpike",
                    side_tested="right",
                    nystagmus_present=True,
                    direction="horizontal_apogeotropic",
                    latency_s=1,
                    duration_s=10,
                    fatigable=True,
                    reversal_on_sitting=False,
                ),
            ),
            roll_stronger_side=None,
        ),
        locale="en",
    )
    assert result.value == "indeterminate"


@pytest.mark.clinical
def test_horizontal_geotropic_with_stronger_side_left() -> None:
    result = match_canal_pattern(
        CanalPatternInput(
            findings=(
                PositionalFindingInput(
                    test="roll",
                    side_tested="left",
                    nystagmus_present=True,
                    direction="horizontal_geotropic",
                    latency_s=1,
                    duration_s=12,
                    fatigable=True,
                    reversal_on_sitting=False,
                ),
            ),
            roll_stronger_side="left",
        ),
        locale="en",
    )
    assert result.value == "horizontal_geotropic_left"


@pytest.mark.clinical
def test_equal_stronger_side_apogeotropic_indeterminate() -> None:
    result = match_canal_pattern(
        CanalPatternInput(
            findings=(
                PositionalFindingInput(
                    test="roll",
                    side_tested="right",
                    nystagmus_present=True,
                    direction="horizontal_apogeotropic",
                    latency_s=1,
                    duration_s=12,
                    fatigable=True,
                    reversal_on_sitting=False,
                ),
            ),
            roll_stronger_side="equal",
        ),
        locale="en",
    )
    assert result.value == "horizontal_apogeotropic_indeterminate"


@pytest.mark.clinical
def test_forbidden_diagnostic_token_in_label(monkeypatch: pytest.MonkeyPatch) -> None:
    from ent.engines.vestibular import canal_pattern as module

    labels = dict(module._LABELS["en"])
    labels["posterior_right"] = "diagnosis of posterior"
    monkeypatch.setitem(module._LABELS, "en", labels)
    with pytest.raises(VestibularInputError) as exc:
        module.format_canal_pattern("posterior_right", locale="en")
    assert exc.value.code == "vestibular.canal_pattern_verdict_forbidden"
