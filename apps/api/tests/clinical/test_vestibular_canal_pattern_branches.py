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
