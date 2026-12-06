"""Vertigo history summary card (feature specification §9.1)."""

from __future__ import annotations

from decimal import Decimal

from ent.engines.results import CalculationResult, Flag
from ent.engines.vestibular.errors import VestibularInputError
from ent.engines.vestibular.grammar import (
    GRAMMAR,
    SUPPORTED_LOCALES,
    VertigoSummaryGrammar,
)
from ent.engines.vestibular.types import VertigoHistorySummaryInput

VERSION = "1.0.0"
CODE = "vestibular.vertigo_summary"
REFERENCE = (
    "Newman-Toker DE, Edlow JA. TiTrATE-based vestibular history framework. "
    "Feature specification §9.1; Newman-Toker DE, Edlow JA. Diagnosis of acute "
    "dizziness and vertigo. Ann Intern Med 2013. # VERIFY: institutional wording."
)
FORMULA = (
    "timing_pattern + episode_duration + triggers + auditory + neurological + "
    "optional DHI total and severity band"
)

_VALID_TIMING = frozenset({"single_episode", "recurrent", "continuous"})
_VALID_DURATION = frozenset(
    {
        "seconds",
        "under_minute",
        "minutes",
        "under_hour",
        "hours",
        "days",
    }
)
_TRIGGER_ORDER = (
    "head_position",
    "standing_up",
    "sound_or_pressure",
    "visual_motion",
    "stress",
    "menstruation",
    "spontaneous",
)
_AUDITORY = frozenset({"hearing_loss", "tinnitus", "aural_fullness"})
_NEURO = frozenset(
    {
        "diplopia",
        "dysarthria",
        "dysphagia",
        "weakness",
        "numbness",
        "severe_headache",
        "loss_of_consciousness",
    }
)


def _grammar(locale: str) -> VertigoSummaryGrammar:
    if locale not in SUPPORTED_LOCALES:
        raise VestibularInputError("vestibular.summary_locale_invalid")
    return GRAMMAR[locale]


def _timing_opening(grammar: VertigoSummaryGrammar, timing_pattern: str) -> str:
    if timing_pattern == "single_episode":
        return grammar.timing_single
    if timing_pattern == "recurrent":
        return grammar.timing_recurrent
    return grammar.timing_continuous


def _duration_clause(grammar: VertigoSummaryGrammar, episode_duration: str) -> str:
    mapping = {
        "seconds": grammar.duration_seconds,
        "under_minute": grammar.duration_under_minute,
        "minutes": grammar.duration_minutes,
        "under_hour": grammar.duration_under_hour,
        "hours": grammar.duration_hours,
        "days": grammar.duration_days,
    }
    return mapping[episode_duration]


def _trigger_clause(
    grammar: VertigoSummaryGrammar, triggers: tuple[str, ...]
) -> str | None:
    if "spontaneous" in triggers:
        return grammar.trigger_spontaneous
    parts: list[str] = []
    trigger_phrases = {
        "head_position": grammar.trigger_head_position,
        "standing_up": grammar.trigger_standing,
        "sound_or_pressure": grammar.trigger_sound_pressure,
        "visual_motion": grammar.trigger_visual_motion,
        "stress": grammar.trigger_stress,
        "menstruation": grammar.trigger_menstruation,
    }
    for key in _TRIGGER_ORDER:
        if key in triggers and key in trigger_phrases:
            parts.append(trigger_phrases[key])
    if not parts:
        return None
    if len(parts) == 1:
        return parts[0]
    return parts[0] + grammar.list_separator + parts[1]


def _dhi_clause(
    grammar: VertigoSummaryGrammar,
    total: Decimal | None,
    band: str | None,
) -> str | None:
    if total is None:
        return None
    if total == total.to_integral_value():
        formatted = str(int(total))
    else:
        formatted = format(total, "f").rstrip("0").rstrip(".")
    if band:
        return grammar.dhi_with_band.format(total=formatted, band=band)
    return grammar.dhi_total_only.format(total=formatted)


def _validate(data: VertigoHistorySummaryInput) -> None:
    if data.timing_pattern not in _VALID_TIMING:
        raise VestibularInputError("vestibular.timing_pattern_invalid")
    if data.episode_duration not in _VALID_DURATION:
        raise VestibularInputError("vestibular.episode_duration_invalid")
    for code in data.triggers:
        if code not in _TRIGGER_ORDER:
            raise VestibularInputError("vestibular.trigger_invalid", field=code)
    for code in data.auditory_symptoms:
        if code not in _AUDITORY:
            raise VestibularInputError(
                "vestibular.auditory_symptom_invalid", field=code
            )
    for code in data.neuro_symptoms:
        if code not in _NEURO:
            raise VestibularInputError("vestibular.neuro_symptom_invalid", field=code)
    if "spontaneous" in data.triggers and len(data.triggers) > 1:
        raise VestibularInputError("vestibular.trigger_spontaneous_exclusive")


def build_vertigo_summary(
    data: VertigoHistorySummaryInput,
    *,
    locale: str,
) -> CalculationResult:
    """Compose the doctor-facing pre-exam summary; does not diagnose."""

    _validate(data)
    grammar = _grammar(locale)
    opening = _timing_opening(grammar, data.timing_pattern)
    duration = _duration_clause(grammar, data.episode_duration)
    segments = [f"{opening} {duration}"]
    trigger = _trigger_clause(grammar, data.triggers)
    if trigger:
        segments.append(trigger)
    auditory_present = bool(data.auditory_symptoms)
    segments.append(
        grammar.auditory_present if auditory_present else grammar.auditory_none
    )
    neuro_present = bool(data.neuro_symptoms)
    segments.append(grammar.neuro_present if neuro_present else grammar.neuro_none)
    dhi = _dhi_clause(grammar, data.dhi_total, data.dhi_severity_band)
    if dhi:
        segments.append(dhi)
    text = grammar.list_separator.join(segments) + "."
    flags: list[Flag] = [
        Flag(
            code="auditory_symptoms_present",
            detail={"met": str(auditory_present).lower()},
        ),
        Flag(
            code="neuro_red_flag_present",
            detail={"met": str(neuro_present).lower()},
        ),
    ]
    if data.dhi_total is not None:
        flags.append(
            Flag(
                code="dhi_linked",
                detail={
                    "total": format(data.dhi_total, "f"),
                    "band": data.dhi_severity_band or "",
                },
            )
        )
    inputs = {
        "character": data.character,
        "timing_pattern": data.timing_pattern,
        "episode_duration": data.episode_duration,
        "triggers": ",".join(data.triggers),
        "locale": locale,
    }
    return CalculationResult(
        code=CODE,
        value=text,
        unit=None,
        inputs=inputs,
        formula=FORMULA,
        version=VERSION,
        reference=REFERENCE,
        flags=tuple(flags),
    )
