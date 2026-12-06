"""Known-answer vertigo history summary card (feature spec §9.1)."""

from __future__ import annotations

from decimal import Decimal

import pytest

from ent.engines.vestibular.errors import VestibularInputError
from ent.engines.vestibular.summary import build_vertigo_summary
from ent.engines.vestibular.types import VertigoHistorySummaryInput


@pytest.mark.clinical
def test_summary_spec_example_en() -> None:
    data = VertigoHistorySummaryInput(
        character="spinning",
        timing_pattern="recurrent",
        episode_duration="seconds",
        triggers=("head_position",),
        auditory_symptoms=(),
        neuro_symptoms=(),
        dhi_total=Decimal("48"),
        dhi_severity_band="moderate",
    )
    result = build_vertigo_summary(data, locale="en")
    assert (
        result.value
        == "Recurrent episodes lasting seconds, triggered by turning in bed, "
        "no auditory symptoms, no neurological symptoms, DHI 48 (moderate)."
    )
    assert any(flag.code == "dhi_linked" for flag in result.flags)


@pytest.mark.clinical
def test_summary_fr_and_neuro_flag() -> None:
    data = VertigoHistorySummaryInput(
        character="imbalance",
        timing_pattern="continuous",
        episode_duration="hours",
        triggers=("spontaneous",),
        auditory_symptoms=("tinnitus",),
        neuro_symptoms=("severe_headache",),
        dhi_total=None,
        dhi_severity_band=None,
    )
    result = build_vertigo_summary(data, locale="fr")
    assert "Symptômes continus" in result.value
    assert any(
        flag.code == "neuro_red_flag_present" and flag.detail["met"] == "true"
        for flag in result.flags
    )


@pytest.mark.clinical
def test_summary_invalid_spontaneous_mix() -> None:
    data = VertigoHistorySummaryInput(
        character="spinning",
        timing_pattern="recurrent",
        episode_duration="seconds",
        triggers=("spontaneous", "head_position"),
        auditory_symptoms=(),
        neuro_symptoms=(),
        dhi_total=None,
        dhi_severity_band=None,
    )
    with pytest.raises(VestibularInputError):
        build_vertigo_summary(data, locale="en")


@pytest.mark.clinical
def test_summary_ar_locale() -> None:
    data = VertigoHistorySummaryInput(
        character="lightheadedness",
        timing_pattern="single_episode",
        episode_duration="minutes",
        triggers=("standing_up",),
        auditory_symptoms=(),
        neuro_symptoms=(),
        dhi_total=None,
        dhi_severity_band=None,
    )
    result = build_vertigo_summary(data, locale="ar")
    assert "نوبة واحدة" in result.value
