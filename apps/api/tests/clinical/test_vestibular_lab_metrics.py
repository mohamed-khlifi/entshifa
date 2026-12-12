"""Known-answer vHIT gain and VEMP asymmetry engines (§9.3)."""

from __future__ import annotations

from decimal import Decimal

import pytest

from ent.engines.vestibular.errors import VestibularInputError
from ent.engines.vestibular.lab_metrics import (
    VempAsymmetryInput,
    VempSideInput,
    VhitCanalInput,
    evaluate_vemp_asymmetry,
    evaluate_vhit_gains,
)


@pytest.mark.clinical
def test_vhit_flags_reduced_lateral_gain() -> None:
    result = evaluate_vhit_gains(
        (
            VhitCanalInput(
                canal="right_lateral",
                gain=Decimal("0.75"),
                saccade_present=True,
            ),
        ),
    )
    reduced = [
        flag
        for flag in result.flags
        if flag.code == "canal_gain_reduced" and flag.detail["canal"] == "right_lateral"
    ]
    assert reduced and reduced[0].detail["met"] == "true"
    assert any(flag.code == "covert_or_overt_saccade" for flag in result.flags)


@pytest.mark.clinical
def test_vemp_asymmetry_known_answer() -> None:
    result = evaluate_vemp_asymmetry(
        VempAsymmetryInput(
            right=VempSideInput(present=True, amplitude_uv=Decimal("120")),
            left=VempSideInput(present=True, amplitude_uv=Decimal("80")),
        ),
    )
    assert result.value == "20.00"
    assert result.unit == "%"


@pytest.mark.clinical
def test_vemp_unilateral_response() -> None:
    result = evaluate_vemp_asymmetry(
        VempAsymmetryInput(
            right=VempSideInput(present=True, amplitude_uv=Decimal("100")),
            left=VempSideInput(present=False, amplitude_uv=None),
        ),
    )
    assert result.value == "unilateral"
    assert any(flag.code == "unilateral_vemp_response" for flag in result.flags)


@pytest.mark.clinical
def test_vhit_requires_canals() -> None:
    with pytest.raises(VestibularInputError) as exc:
        evaluate_vhit_gains(())
    assert exc.value.code == "vestibular.vhit_no_canals"
