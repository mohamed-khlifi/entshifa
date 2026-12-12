"""Bedside exam code checks (feature spec §9.2)."""

from __future__ import annotations

from ent.features.vestibular.constants import (
    BEATING_DIRECTIONS,
    CANAL_PATTERNS,
    CEREBELLAR_SIGNS,
    FISTULA,
    FIXATION_REMOVED,
    GAZE_DIRECTIONS,
    HEAD_IMPULSE,
    HEAD_SHAKING,
    NYSTAGMUS_DEGREES,
    NYSTAGMUS_DIRECTIONS,
    POSITIONAL_DIRECTIONS,
    POSITIONAL_SIDES,
    POSITIONAL_SYMPTOMS,
    POSITIONAL_TESTS,
    PRESENT_ABSENT,
    ROLL_STRONGER_SIDES,
    ROMBERG,
    SKEW,
    STEPPING,
    TANDEM_GAIT,
)
from ent.features.vestibular.exceptions import VestibularInvalidHistoryError
from ent.features.vestibular.schemas.exam import (
    CanalPatternConfirm,
    VestibularExamUpdate,
)


def _member(value: str | None, allowed: tuple[str, ...], reason: str) -> None:
    if value is not None and value not in allowed:
        raise VestibularInvalidHistoryError(reason=reason)


def validate_exam_payload(body: VestibularExamUpdate) -> None:
    _member(body.spontaneous_nystagmus_present, PRESENT_ABSENT, "nystagmus_present")
    _member(
        body.spontaneous_nystagmus_direction,
        NYSTAGMUS_DIRECTIONS,
        "nystagmus_direction",
    )
    _member(body.spontaneous_beating_direction, BEATING_DIRECTIONS, "beating_direction")
    _member(body.fixation_removed, FIXATION_REMOVED, "fixation_removed")
    _member(body.nystagmus_degree, NYSTAGMUS_DEGREES, "nystagmus_degree")
    seen_gaze: set[str] = set()
    for gaze in body.gaze_nystagmus:
        if gaze.direction not in GAZE_DIRECTIONS:
            raise VestibularInvalidHistoryError(reason="gaze_direction")
        if gaze.direction in seen_gaze:
            raise VestibularInvalidHistoryError(reason="duplicate_gaze")
        seen_gaze.add(gaze.direction)
    _member(body.hit_right, HEAD_IMPULSE, "hit_right")
    _member(body.hit_left, HEAD_IMPULSE, "hit_left")
    _member(body.skew, SKEW, "skew")
    _member(body.head_shaking, HEAD_SHAKING, "head_shaking")
    _member(body.romberg_eyes_open, ROMBERG, "romberg")
    _member(body.romberg_eyes_closed, ROMBERG, "romberg")
    _member(body.romberg_sharpened, ROMBERG, "romberg")
    _member(body.gait_tandem, TANDEM_GAIT, "gait_tandem")
    _member(body.fukuda, STEPPING, "fukuda")
    _member(body.unterberger, STEPPING, "unterberger")
    for sign in body.cerebellar_signs:
        if sign not in CEREBELLAR_SIGNS:
            raise VestibularInvalidHistoryError(reason="cerebellar_sign")
    if len(body.cerebellar_signs) != len(set(body.cerebellar_signs)):
        raise VestibularInvalidHistoryError(reason="duplicate_cerebellar")
    _member(body.fistula_test, FISTULA, "fistula")
    seen_positional: set[tuple[str, str]] = set()
    for item in body.positional_tests:
        if item.test not in POSITIONAL_TESTS:
            raise VestibularInvalidHistoryError(reason="positional_test")
        if item.side_tested not in POSITIONAL_SIDES:
            raise VestibularInvalidHistoryError(reason="positional_side")
        key = (item.test, item.side_tested)
        if key in seen_positional:
            raise VestibularInvalidHistoryError(reason="duplicate_positional")
        seen_positional.add(key)
        _member(item.direction, POSITIONAL_DIRECTIONS, "positional_direction")
        _member(item.symptoms, POSITIONAL_SYMPTOMS, "positional_symptoms")
    _member(body.roll_stronger_side, ROLL_STRONGER_SIDES, "roll_stronger_side")


def validate_canal_pattern_confirm(body: CanalPatternConfirm) -> None:
    if body.confirmed_pattern not in CANAL_PATTERNS:
        raise VestibularInvalidHistoryError(reason="canal_pattern")
