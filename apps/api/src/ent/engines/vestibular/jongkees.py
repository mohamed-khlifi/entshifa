"""Jongkees caloric unilateral weakness and directional preponderance (§9.3).

Jongkees LBW, Maas JP, Philipszoon AJ. Pract Otorhinolaryngol (Basel). 1962;24:65-72.
Feature specification §9.3; appendix A.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from ent.engines.results import CalculationResult, Flag
from ent.engines.vestibular.errors import VestibularInputError

VERSION = "1.0.0"
CODE = "vestibular.jongkees"
REFERENCE = (
    "Jongkees LBW, Maas JP, Philipszoon AJ. Calculation of labyrinthine reactivity. "
    "Pract Otorhinolaryngol (Basel). 1962;24:65-72. "
    "Feature specification §9.3 (unilateral weakness, directional preponderance)."
)
FORMULA = "R=RW+RC, L=LW+LC; UW%=((R-L)/(R+L))*100; DP%=((RW+LC-LW-RC)/(R+L))*100"

_TWO_PLACES = Decimal("0.01")
_MAX_SPV = Decimal("200")
_MIN_THRESHOLD = Decimal("1")
_MAX_THRESHOLD = Decimal("100")


@dataclass(frozen=True, slots=True)
class JongkeesInput:
    right_warm: Decimal
    right_cool: Decimal
    left_warm: Decimal
    left_cool: Decimal
    threshold_pct: Decimal


@dataclass(frozen=True, slots=True)
class JongkeesEvaluation:
    unilateral_weakness_pct: Decimal | None
    directional_preponderance_pct: Decimal | None
    weaker_ear: str | None
    preponderance_direction: str | None
    calculation: CalculationResult


def _quantize(value: Decimal) -> Decimal:
    return value.quantize(_TWO_PLACES, rounding=ROUND_HALF_UP)


def _validate_spv(value: Decimal, field: str) -> None:
    if value < Decimal("0") or value > _MAX_SPV:
        raise VestibularInputError(
            "vestibular.caloric_spv_out_of_range",
            field=field,
        )


def _validate_threshold(value: Decimal) -> None:
    if value < _MIN_THRESHOLD or value > _MAX_THRESHOLD:
        raise VestibularInputError(
            "vestibular.caloric_threshold_out_of_range",
            field="threshold_pct",
        )


def evaluate_jongkees(data: JongkeesInput) -> JongkeesEvaluation:
    _validate_spv(data.right_warm, "right_warm")
    _validate_spv(data.right_cool, "right_cool")
    _validate_spv(data.left_warm, "left_warm")
    _validate_spv(data.left_cool, "left_cool")
    _validate_threshold(data.threshold_pct)

    right_total = data.right_warm + data.right_cool
    left_total = data.left_warm + data.left_cool
    denominator = right_total + left_total

    flags: list[Flag] = [
        Flag(
            code="threshold_pct",
            detail={"value": str(_quantize(data.threshold_pct))},
        ),
    ]

    if denominator == Decimal("0"):
        flags.append(Flag(code="bilateral_absent_caloric", detail={}))
        calculation = CalculationResult(
            code=CODE,
            value="no_response",
            unit=None,
            inputs={
                "right_warm": str(data.right_warm),
                "right_cool": str(data.right_cool),
                "left_warm": str(data.left_warm),
                "left_cool": str(data.left_cool),
                "threshold_pct": str(data.threshold_pct),
            },
            formula=FORMULA,
            version=VERSION,
            reference=REFERENCE,
            flags=tuple(flags),
        )
        return JongkeesEvaluation(
            unilateral_weakness_pct=None,
            directional_preponderance_pct=None,
            weaker_ear=None,
            preponderance_direction=None,
            calculation=calculation,
        )

    uw_raw = (right_total - left_total) / denominator * Decimal("100")
    dp_raw = (
        (data.right_warm + data.left_cool - data.left_warm - data.right_cool)
        / denominator
        * Decimal("100")
    )
    uw = _quantize(uw_raw)
    dp = _quantize(dp_raw)

    weaker_ear: str | None
    if uw == Decimal("0"):
        weaker_ear = None
    elif uw > Decimal("0"):
        weaker_ear = "right"
    else:
        weaker_ear = "left"
    uw_abs = abs(uw)

    if dp == Decimal("0"):
        preponderance_direction = None
    elif dp > Decimal("0"):
        preponderance_direction = "right_beating"
    else:
        preponderance_direction = "left_beating"
    dp_abs = abs(dp)

    uw_significant = uw_abs >= data.threshold_pct
    dp_significant = dp_abs >= data.threshold_pct

    flags.append(
        Flag(
            code="unilateral_weakness_significant",
            detail={"met": str(uw_significant).lower()},
        ),
    )
    flags.append(
        Flag(
            code="directional_preponderance_significant",
            detail={"met": str(dp_significant).lower()},
        ),
    )
    if weaker_ear is not None:
        flags.append(Flag(code="weaker_ear", detail={"ear": weaker_ear}))
    if preponderance_direction is not None:
        flags.append(
            Flag(
                code="preponderance_direction",
                detail={"direction": preponderance_direction},
            ),
        )

    calculation = CalculationResult(
        code=CODE,
        value=str(uw),
        unit="%",
        inputs={
            "right_warm": str(data.right_warm),
            "right_cool": str(data.right_cool),
            "left_warm": str(data.left_warm),
            "left_cool": str(data.left_cool),
            "threshold_pct": str(data.threshold_pct),
            "directional_preponderance_pct": str(dp),
        },
        formula=FORMULA,
        version=VERSION,
        reference=REFERENCE,
        flags=tuple(flags),
    )
    return JongkeesEvaluation(
        unilateral_weakness_pct=uw,
        directional_preponderance_pct=dp,
        weaker_ear=weaker_ear,
        preponderance_direction=preponderance_direction,
        calculation=calculation,
    )


def jongkees_checklist(data: JongkeesInput) -> CalculationResult:
    return evaluate_jongkees(data).calculation
