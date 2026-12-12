"""Known-answer Jongkees caloric indices (feature spec §9.3)."""

from __future__ import annotations

from decimal import Decimal

import pytest

from ent.engines.vestibular.errors import VestibularInputError
from ent.engines.vestibular.jongkees import (
    JongkeesInput,
    evaluate_jongkees,
    jongkees_checklist,
)


@pytest.mark.clinical
def test_jongkees_right_weakness_at_default_threshold() -> None:
    data = JongkeesInput(
        right_warm=Decimal("20"),
        right_cool=Decimal("10"),
        left_warm=Decimal("5"),
        left_cool=Decimal("5"),
        threshold_pct=Decimal("25"),
    )
    result = evaluate_jongkees(data)
    assert result.unilateral_weakness_pct == Decimal("50.00")
    assert result.directional_preponderance_pct == Decimal("25.00")
    assert result.weaker_ear == "right"
    assert result.preponderance_direction == "right_beating"
    flags = {flag.code: flag.detail for flag in result.calculation.flags}
    assert flags["unilateral_weakness_significant"]["met"] == "true"
    assert flags["directional_preponderance_significant"]["met"] == "true"


@pytest.mark.clinical
def test_jongkees_bilateral_absent_caloric() -> None:
    data = JongkeesInput(
        right_warm=Decimal("0"),
        right_cool=Decimal("0"),
        left_warm=Decimal("0"),
        left_cool=Decimal("0"),
        threshold_pct=Decimal("25"),
    )
    result = evaluate_jongkees(data)
    assert result.unilateral_weakness_pct is None
    assert result.calculation.value == "no_response"
    assert any(
        flag.code == "bilateral_absent_caloric" for flag in result.calculation.flags
    )


@pytest.mark.clinical
def test_jongkees_respects_custom_threshold() -> None:
    data = JongkeesInput(
        right_warm=Decimal("12"),
        right_cool=Decimal("8"),
        left_warm=Decimal("10"),
        left_cool=Decimal("10"),
        threshold_pct=Decimal("30"),
    )
    result = evaluate_jongkees(data)
    assert result.unilateral_weakness_pct == Decimal("0.00")
    flags = {flag.code: flag.detail for flag in result.calculation.flags}
    assert flags["unilateral_weakness_significant"]["met"] == "false"


@pytest.mark.clinical
def test_jongkees_rejects_out_of_range_spv() -> None:
    data = JongkeesInput(
        right_warm=Decimal("201"),
        right_cool=Decimal("10"),
        left_warm=Decimal("5"),
        left_cool=Decimal("5"),
        threshold_pct=Decimal("25"),
    )
    with pytest.raises(VestibularInputError) as exc:
        evaluate_jongkees(data)
    assert exc.value.code == "vestibular.caloric_spv_out_of_range"


@pytest.mark.clinical
def test_jongkees_rejects_negative_spv() -> None:
    data = JongkeesInput(
        right_warm=Decimal("-1"),
        right_cool=Decimal("10"),
        left_warm=Decimal("5"),
        left_cool=Decimal("5"),
        threshold_pct=Decimal("25"),
    )
    with pytest.raises(VestibularInputError) as exc:
        evaluate_jongkees(data)
    assert exc.value.code == "vestibular.caloric_spv_out_of_range"


@pytest.mark.clinical
def test_jongkees_rejects_threshold_out_of_range() -> None:
    data = JongkeesInput(
        right_warm=Decimal("10"),
        right_cool=Decimal("10"),
        left_warm=Decimal("10"),
        left_cool=Decimal("10"),
        threshold_pct=Decimal("0"),
    )
    with pytest.raises(VestibularInputError) as exc:
        evaluate_jongkees(data)
    assert exc.value.code == "vestibular.caloric_threshold_out_of_range"


@pytest.mark.clinical
def test_jongkees_left_weakness_and_left_beating() -> None:
    data = JongkeesInput(
        right_warm=Decimal("5"),
        right_cool=Decimal("5"),
        left_warm=Decimal("20"),
        left_cool=Decimal("10"),
        threshold_pct=Decimal("25"),
    )
    result = evaluate_jongkees(data)
    assert result.weaker_ear == "left"
    assert result.unilateral_weakness_pct == Decimal("-50.00")
    assert result.preponderance_direction == "left_beating"
    flags = {flag.code: flag.detail for flag in result.calculation.flags}
    assert flags["weaker_ear"]["ear"] == "left"
    assert flags["preponderance_direction"]["direction"] == "left_beating"


@pytest.mark.clinical
def test_jongkees_checklist_returns_calculation() -> None:
    data = JongkeesInput(
        right_warm=Decimal("10"),
        right_cool=Decimal("10"),
        left_warm=Decimal("10"),
        left_cool=Decimal("10"),
        threshold_pct=Decimal("25"),
    )
    calculation = jongkees_checklist(data)
    assert calculation.value == "0.00"
    assert calculation.unit == "%"
