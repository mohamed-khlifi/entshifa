"""Vestibular laboratory derived metrics (vHIT, VEMP)."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from ent.engines.results import CalculationResult, Flag
from ent.engines.vestibular.errors import VestibularInputError

VERSION = "1.0.0"
VHIT_CODE = "vestibular.vhit_gains"
VEMP_CODE = "vestibular.vemp_asymmetry"
VHIT_REFERENCE = (
    "Feature specification §9.3 video head impulse test gains per canal. "
    "# VERIFY: lateral gain <0.80, vertical canal gain <0.70 (institutional norms)."
)
VEMP_REFERENCE = (
    "Feature specification §9.3 VEMP amplitude asymmetry ratio. "
    "# VERIFY: institutional asymmetry cutoff not asserted in engine."
)
VHIT_FORMULA = "flag_gain_per_canal(gain, canal_type, saccade_present)"
VEMP_FORMULA = "asymmetry_pct = |A_right - A_left| / (A_right + A_left) * 100"

_TWO_PLACES = Decimal("0.01")
_MIN_GAIN = Decimal("0")
_MAX_GAIN = Decimal("2")

# # VERIFY: reference gain cutoffs against clinic protocol / Halmagyi.
_LATERAL_GAIN_MIN = Decimal("0.80")
_VERTICAL_GAIN_MIN = Decimal("0.70")

_LATERAL_CANALS = frozenset({"right_lateral", "left_lateral"})

VHIT_CANAL_CODES: tuple[str, ...] = (
    "right_lateral",
    "left_lateral",
    "right_anterior",
    "left_anterior",
    "right_posterior",
    "left_posterior",
)


@dataclass(frozen=True, slots=True)
class VhitCanalInput:
    canal: str
    gain: Decimal
    saccade_present: bool | None


@dataclass(frozen=True, slots=True)
class VempSideInput:
    present: bool
    amplitude_uv: Decimal | None


@dataclass(frozen=True, slots=True)
class VempAsymmetryInput:
    right: VempSideInput
    left: VempSideInput


def _quantize_pct(value: Decimal) -> Decimal:
    return value.quantize(_TWO_PLACES, rounding=ROUND_HALF_UP)


def _validate_gain(value: Decimal, canal: str) -> None:
    if value < _MIN_GAIN or value > _MAX_GAIN:
        raise VestibularInputError(
            "vestibular.vhit_gain_out_of_range",
            canal=canal,
        )


def _gain_minimum(canal: str) -> Decimal:
    if canal in _LATERAL_CANALS:
        return _LATERAL_GAIN_MIN
    return _VERTICAL_GAIN_MIN


def evaluate_vhit_gains(canals: tuple[VhitCanalInput, ...]) -> CalculationResult:
    if not canals:
        raise VestibularInputError("vestibular.vhit_no_canals", field="canals")

    flags: list[Flag] = []
    inputs: dict[str, str] = {}
    for entry in canals:
        _validate_gain(entry.gain, entry.canal)
        minimum = _gain_minimum(entry.canal)
        reduced = entry.gain < minimum
        inputs[f"{entry.canal}_gain"] = str(entry.gain)
        if entry.saccade_present is not None:
            inputs[f"{entry.canal}_saccade"] = str(entry.saccade_present).lower()
        flags.append(
            Flag(
                code="canal_gain_reduced",
                detail={
                    "canal": entry.canal,
                    "met": str(reduced).lower(),
                    "reference_min": str(minimum),
                },
            ),
        )
        if entry.saccade_present:
            flags.append(
                Flag(
                    code="covert_or_overt_saccade",
                    detail={"canal": entry.canal, "met": "true"},
                ),
            )

    return CalculationResult(
        code=VHIT_CODE,
        value="evaluated",
        unit=None,
        inputs=inputs,
        formula=VHIT_FORMULA,
        version=VERSION,
        reference=VHIT_REFERENCE,
        flags=tuple(flags),
    )


def evaluate_vemp_asymmetry(data: VempAsymmetryInput) -> CalculationResult:
    flags: list[Flag] = []
    inputs = {
        "right_present": str(data.right.present).lower(),
        "left_present": str(data.left.present).lower(),
    }

    if not data.right.present and not data.left.present:
        flags.append(Flag(code="bilateral_absent_vemp", detail={}))
        return CalculationResult(
            code=VEMP_CODE,
            value="no_response",
            unit=None,
            inputs=inputs,
            formula=VEMP_FORMULA,
            version=VERSION,
            reference=VEMP_REFERENCE,
            flags=tuple(flags),
        )

    if data.right.present != data.left.present:
        flags.append(Flag(code="unilateral_vemp_response", detail={}))
        return CalculationResult(
            code=VEMP_CODE,
            value="unilateral",
            unit=None,
            inputs=inputs,
            formula=VEMP_FORMULA,
            version=VERSION,
            reference=VEMP_REFERENCE,
            flags=tuple(flags),
        )

    right_amp = data.right.amplitude_uv
    left_amp = data.left.amplitude_uv
    if right_amp is None or left_amp is None:
        raise VestibularInputError(
            "vestibular.vemp_amplitude_required",
            field="amplitude_uv",
        )
    if right_amp < Decimal("0") or left_amp < Decimal("0"):
        raise VestibularInputError(
            "vestibular.vemp_amplitude_out_of_range",
            field="amplitude_uv",
        )

    denominator = right_amp + left_amp
    if denominator == Decimal("0"):
        flags.append(Flag(code="bilateral_zero_amplitude", detail={}))
        return CalculationResult(
            code=VEMP_CODE,
            value="zero_amplitude",
            unit=None,
            inputs={
                **inputs,
                "right_amplitude_uv": str(right_amp),
                "left_amplitude_uv": str(left_amp),
            },
            formula=VEMP_FORMULA,
            version=VERSION,
            reference=VEMP_REFERENCE,
            flags=tuple(flags),
        )

    asymmetry = _quantize_pct(abs(right_amp - left_amp) / denominator * Decimal("100"))
    inputs["right_amplitude_uv"] = str(right_amp)
    inputs["left_amplitude_uv"] = str(left_amp)
    inputs["asymmetry_pct"] = str(asymmetry)

    return CalculationResult(
        code=VEMP_CODE,
        value=str(asymmetry),
        unit="%",
        inputs=inputs,
        formula=VEMP_FORMULA,
        version=VERSION,
        reference=VEMP_REFERENCE,
        flags=tuple(flags),
    )
