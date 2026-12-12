"""Validate lab payloads and compute derived vestibular metrics."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Literal

from pydantic import ValidationError as PydanticValidationError

from ent.core.errors.exceptions import ValidationError
from ent.engines.results import CalculationResult, Flag
from ent.engines.vestibular.errors import VestibularInputError
from ent.engines.vestibular.jongkees import (
    VERSION as JONGKEES_VERSION,
)
from ent.engines.vestibular.jongkees import (
    JongkeesInput,
    evaluate_jongkees,
)
from ent.engines.vestibular.lab_metrics import (
    VERSION as LAB_METRICS_VERSION,
)
from ent.engines.vestibular.lab_metrics import (
    VempAsymmetryInput,
    VempSideInput,
    VhitCanalInput,
    evaluate_vemp_asymmetry,
    evaluate_vhit_gains,
)
from ent.features.vestibular.lab_models import VestibularLabResult
from ent.features.vestibular.schemas.lab import (
    CaloricPayloadSchema,
    LabMetricFlagRead,
    PosturographyPayloadSchema,
    RotaryPayloadSchema,
    VempPayloadSchema,
    VestibularLabResultRead,
    VhitPayloadSchema,
)


@dataclass(frozen=True, slots=True)
class LabComputedMetrics:
    payload: dict[str, Any]
    unilateral_weakness_pct: Decimal | None
    directional_preponderance_pct: Decimal | None
    vemp_asymmetry_ratio_pct: Decimal | None
    significance_threshold_pct: Decimal | None
    engine_version: str
    metrics_flags: list[dict[str, Any]]
    calculations: tuple[CalculationResult, ...]


def _flags_to_json(flags: tuple[Flag, ...]) -> list[dict[str, Any]]:
    return [{"code": flag.code, "detail": dict(flag.detail)} for flag in flags]


def _raise_validation(field: str) -> None:
    raise ValidationError(reason="vestibular_lab_invalid_payload", field=field)


def _parse_payload(
    test_type: str,
    payload: dict[str, Any],
) -> dict[str, Any]:
    try:
        if test_type == "vhit":
            return VhitPayloadSchema.model_validate(payload).model_dump(mode="json")
        if test_type == "caloric":
            return CaloricPayloadSchema.model_validate(payload).model_dump(mode="json")
        if test_type in {"cvemp", "ovemp"}:
            return VempPayloadSchema.model_validate(payload).model_dump(mode="json")
        if test_type == "posturography":
            return PosturographyPayloadSchema.model_validate(payload).model_dump(
                mode="json",
            )
        if test_type == "rotary":
            return RotaryPayloadSchema.model_validate(payload).model_dump(mode="json")
        _raise_validation("test_type")
        raise AssertionError("unreachable")
    except PydanticValidationError as exc:
        raise ValidationError(
            reason="vestibular_lab_invalid_payload",
            detail=str(exc.error_count()),
        ) from exc


def compute_lab_metrics(
    *,
    test_type: Literal["vhit", "caloric", "cvemp", "ovemp", "posturography", "rotary"],
    payload: dict[str, Any],
    caloric_threshold_pct: Decimal,
) -> LabComputedMetrics:
    normalized = _parse_payload(test_type, payload)
    calculations: list[CalculationResult] = []
    uw: Decimal | None = None
    dp: Decimal | None = None
    vemp_asymmetry: Decimal | None = None
    significance: Decimal | None = None
    engine_version = LAB_METRICS_VERSION

    try:
        if test_type == "caloric":
            caloric = CaloricPayloadSchema.model_validate(normalized)
            evaluation = evaluate_jongkees(
                JongkeesInput(
                    right_warm=caloric.right_warm_spv,
                    right_cool=caloric.right_cool_spv,
                    left_warm=caloric.left_warm_spv,
                    left_cool=caloric.left_cool_spv,
                    threshold_pct=caloric_threshold_pct,
                ),
            )
            calculations.append(evaluation.calculation)
            uw = evaluation.unilateral_weakness_pct
            dp = evaluation.directional_preponderance_pct
            significance = caloric_threshold_pct
            engine_version = JONGKEES_VERSION
        elif test_type == "vhit":
            vhit = VhitPayloadSchema.model_validate(normalized)
            canals = tuple(
                VhitCanalInput(
                    canal=item.canal,
                    gain=item.gain,
                    saccade_present=item.saccade_present,
                )
                for item in vhit.canals
            )
            calculations.append(evaluate_vhit_gains(canals))
        elif test_type in {"cvemp", "ovemp"}:
            vemp = VempPayloadSchema.model_validate(normalized)
            result = evaluate_vemp_asymmetry(
                VempAsymmetryInput(
                    right=VempSideInput(
                        present=vemp.right.present,
                        amplitude_uv=vemp.right.amplitude_uv,
                    ),
                    left=VempSideInput(
                        present=vemp.left.present,
                        amplitude_uv=vemp.left.amplitude_uv,
                    ),
                ),
            )
            calculations.append(result)
            if result.unit == "%":
                vemp_asymmetry = Decimal(result.value)
        elif test_type in {"posturography", "rotary"}:
            pass
    except VestibularInputError as exc:
        raise ValidationError(reason=exc.code, **exc.context) from exc

    flags: list[dict[str, Any]] = []
    for calculation in calculations:
        flags.extend(_flags_to_json(calculation.flags))

    return LabComputedMetrics(
        payload=normalized,
        unilateral_weakness_pct=uw,
        directional_preponderance_pct=dp,
        vemp_asymmetry_ratio_pct=vemp_asymmetry,
        significance_threshold_pct=significance,
        engine_version=engine_version,
        metrics_flags=flags,
        calculations=tuple(calculations),
    )


def lab_read(row: VestibularLabResult) -> VestibularLabResultRead:
    flags_raw = row.metrics_flags or []
    flags = [
        LabMetricFlagRead(
            code=str(item.get("code", "")),
            detail={
                str(key): str(value)
                for key, value in dict(item.get("detail", {})).items()
            },
        )
        for item in flags_raw
        if isinstance(item, dict)
    ]
    return VestibularLabResultRead(
        public_id=row.public_id,
        patient_public_id=row.patient.public_id,
        encounter_public_id=row.encounter.public_id if row.encounter else None,
        vestibular_assessment_public_id=(
            row.vestibular_assessment.public_id if row.vestibular_assessment else None
        ),
        performed_at=row.performed_at,
        performed_by_public_id=row.performed_by.public_id,
        test_type=row.test_type,  # type: ignore[arg-type]
        payload=dict(row.payload),
        unilateral_weakness_pct=row.unilateral_weakness_pct,
        directional_preponderance_pct=row.directional_preponderance_pct,
        vemp_asymmetry_ratio_pct=row.vemp_asymmetry_ratio_pct,
        significance_threshold_pct=row.significance_threshold_pct,
        engine_version=row.engine_version,
        audiogram_public_id=row.audiogram.public_id if row.audiogram else None,
        imaging_attachment_public_id=(
            row.imaging_attachment.public_id if row.imaging_attachment else None
        ),
        interpretation=row.interpretation,
        interpretation_locale=row.interpretation_locale,
        metrics_flags=flags,
        version=int(row.version),
    )
