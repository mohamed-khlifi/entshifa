"""Typed inputs for vestibular history narrative engines."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class VertigoHistorySummaryInput:
    """History fields needed for the pre-exam summary card (feature spec §9.1)."""

    character: str
    timing_pattern: str
    episode_duration: str
    triggers: tuple[str, ...]
    auditory_symptoms: tuple[str, ...]
    neuro_symptoms: tuple[str, ...]
    dhi_total: Decimal | None
    dhi_severity_band: str | None
