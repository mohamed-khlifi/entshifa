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


@pytest.mark.clinical
def test_vhit_vertical_canal_gain_threshold() -> None:
    result = evaluate_vhit_gains(
        (
            VhitCanalInput(
                canal="right_anterior",
                gain=Decimal("0.65"),
                saccade_present=False,
            ),
        ),
    )
    reduced = [
        flag
        for flag in result.flags
        if flag.code == "canal_gain_reduced"
        and flag.detail["canal"] == "right_anterior"
    ]
    assert reduced and reduced[0].detail["met"] == "true"
    assert not any(flag.code == "covert_or_overt_saccade" for flag in result.flags)


@pytest.mark.clinical
def test_vhit_normal_lateral_gain_not_reduced() -> None:
    result = evaluate_vhit_gains(
        (
            VhitCanalInput(
                canal="left_lateral",
                gain=Decimal("0.85"),
                saccade_present=None,
            ),
        ),
    )
    reduced = [
        flag
        for flag in result.flags
        if flag.code == "canal_gain_reduced" and flag.detail["canal"] == "left_lateral"
    ]
    assert reduced and reduced[0].detail["met"] == "false"
    assert "left_lateral_saccade" not in result.inputs


@pytest.mark.clinical
def test_vhit_rejects_gain_out_of_range() -> None:
    with pytest.raises(VestibularInputError) as exc:
        evaluate_vhit_gains(
            (
                VhitCanalInput(
                    canal="right_lateral",
                    gain=Decimal("2.1"),
                    saccade_present=None,
                ),
            ),
        )
    assert exc.value.code == "vestibular.vhit_gain_out_of_range"


@pytest.mark.clinical
def test_vemp_bilateral_absent() -> None:
    result = evaluate_vemp_asymmetry(
        VempAsymmetryInput(
            right=VempSideInput(present=False, amplitude_uv=None),
            left=VempSideInput(present=False, amplitude_uv=None),
        ),
    )
    assert result.value == "no_response"
    assert any(flag.code == "bilateral_absent_vemp" for flag in result.flags)


@pytest.mark.clinical
def test_vemp_requires_amplitude_when_bilateral_present() -> None:
    with pytest.raises(VestibularInputError) as exc:
        evaluate_vemp_asymmetry(
            VempAsymmetryInput(
                right=VempSideInput(present=True, amplitude_uv=Decimal("50")),
                left=VempSideInput(present=True, amplitude_uv=None),
            ),
        )
    assert exc.value.code == "vestibular.vemp_amplitude_required"


@pytest.mark.clinical
def test_vemp_rejects_negative_amplitude() -> None:
    with pytest.raises(VestibularInputError) as exc:
        evaluate_vemp_asymmetry(
            VempAsymmetryInput(
                right=VempSideInput(present=True, amplitude_uv=Decimal("-1")),
                left=VempSideInput(present=True, amplitude_uv=Decimal("10")),
            ),
        )
    assert exc.value.code == "vestibular.vemp_amplitude_out_of_range"


@pytest.mark.clinical
def test_vemp_bilateral_zero_amplitude() -> None:
    result = evaluate_vemp_asymmetry(
        VempAsymmetryInput(
            right=VempSideInput(present=True, amplitude_uv=Decimal("0")),
            left=VempSideInput(present=True, amplitude_uv=Decimal("0")),
        ),
    )
    assert result.value == "zero_amplitude"
    assert any(flag.code == "bilateral_zero_amplitude" for flag in result.flags)
