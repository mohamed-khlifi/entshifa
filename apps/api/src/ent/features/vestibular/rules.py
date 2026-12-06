"""Vestibular history validation (service-side mirror of Pydantic)."""

from __future__ import annotations

from datetime import date
from typing import Protocol

from ent.features.vestibular.constants import (
    ASSOCIATED_FEATURES,
    AUDITORY_SYMPTOMS,
    CARDIOVASCULAR_FLAGS,
    CHARACTERS,
    EPISODE_DURATIONS,
    MIGRAINE_FEATURES,
    NEURO_SYMPTOMS,
    POSITIONAL_TRIGGERS,
    TIMING_PATTERNS,
    TRIGGERS,
)
from ent.features.vestibular.exceptions import VestibularInvalidHistoryError
from ent.features.vestibular.schemas.shared import AuditorySymptomWrite


class HistoryPayload(Protocol):
    character: str
    timing_pattern: str
    episode_duration: str
    first_episode_onset_date: date | None
    current_episode_onset_date: date | None
    triggers: list[str]
    auditory_symptoms: list[AuditorySymptomWrite]
    neuro_symptoms: list[str]
    migraine_features: list[str]
    associated_features: list[str]
    cardiovascular_history: list[str]


def _require_members(values: list[str], allowed: tuple[str, ...], reason: str) -> None:
    allowed_set = set(allowed)
    for value in values:
        if value not in allowed_set:
            raise VestibularInvalidHistoryError(reason=reason)


def validate_history_payload(body: HistoryPayload) -> None:
    if body.character not in CHARACTERS:
        raise VestibularInvalidHistoryError(reason="character_invalid")
    if body.timing_pattern not in TIMING_PATTERNS:
        raise VestibularInvalidHistoryError(reason="timing_pattern_invalid")
    if body.episode_duration not in EPISODE_DURATIONS:
        raise VestibularInvalidHistoryError(reason="episode_duration_invalid")
    _require_members(list(body.triggers), TRIGGERS, "trigger_invalid")
    if (
        body.first_episode_onset_date is not None
        and body.current_episode_onset_date is not None
        and body.current_episode_onset_date < body.first_episode_onset_date
    ):
        raise VestibularInvalidHistoryError(reason="current_before_first_onset")
    triggers = set(body.triggers)
    if "spontaneous" in triggers and triggers & POSITIONAL_TRIGGERS:
        raise VestibularInvalidHistoryError(
            reason="spontaneous_with_positional_triggers"
        )
    if "spontaneous" in triggers and len(triggers) > 1:
        raise VestibularInvalidHistoryError(reason="spontaneous_not_exclusive")
    _require_members(
        [item.symptom for item in body.auditory_symptoms],
        AUDITORY_SYMPTOMS,
        "auditory_symptom_invalid",
    )
    seen_auditory: set[str] = set()
    for item in body.auditory_symptoms:
        if item.symptom in seen_auditory:
            raise VestibularInvalidHistoryError(reason="duplicate_auditory_symptom")
        seen_auditory.add(item.symptom)
        if item.laterality is None:
            raise VestibularInvalidHistoryError(reason="auditory_laterality_required")
    _require_members(body.neuro_symptoms, NEURO_SYMPTOMS, "neuro_symptom_invalid")
    if len(body.neuro_symptoms) != len(set(body.neuro_symptoms)):
        raise VestibularInvalidHistoryError(reason="duplicate_neuro_symptom")
    _require_members(
        body.migraine_features, MIGRAINE_FEATURES, "migraine_feature_invalid"
    )
    _require_members(
        body.associated_features, ASSOCIATED_FEATURES, "associated_invalid"
    )
    _require_members(
        body.cardiovascular_history,
        CARDIOVASCULAR_FLAGS,
        "cardiovascular_invalid",
    )
