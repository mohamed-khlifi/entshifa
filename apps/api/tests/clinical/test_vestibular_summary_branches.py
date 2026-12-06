"""Branch coverage for vestibular summary engine."""

from __future__ import annotations

import pytest

from ent.engines.vestibular.errors import VestibularInputError
from ent.engines.vestibular.summary import build_vertigo_summary
from ent.engines.vestibular.types import VertigoHistorySummaryInput


@pytest.mark.clinical
def test_summary_invalid_locale_and_fields() -> None:
    base = VertigoHistorySummaryInput(
        character="spinning",
        timing_pattern="recurrent",
        episode_duration="seconds",
        triggers=("head_position",),
        auditory_symptoms=(),
        neuro_symptoms=(),
        dhi_total=None,
        dhi_severity_band=None,
    )
    with pytest.raises(VestibularInputError):
        build_vertigo_summary(base, locale="de")
    with pytest.raises(VestibularInputError):
        build_vertigo_summary(
            VertigoHistorySummaryInput(
                character="spinning",
                timing_pattern="bad",
                episode_duration="seconds",
                triggers=("head_position",),
                auditory_symptoms=(),
                neuro_symptoms=(),
                dhi_total=None,
                dhi_severity_band=None,
            ),
            locale="en",
        )
    with pytest.raises(VestibularInputError):
        build_vertigo_summary(
            VertigoHistorySummaryInput(
                character="spinning",
                timing_pattern="recurrent",
                episode_duration="bad",
                triggers=("head_position",),
                auditory_symptoms=(),
                neuro_symptoms=(),
                dhi_total=None,
                dhi_severity_band=None,
            ),
            locale="en",
        )


@pytest.mark.clinical
def test_summary_without_triggers_omits_trigger_clause() -> None:
    data = VertigoHistorySummaryInput(
        character="spinning",
        timing_pattern="recurrent",
        episode_duration="seconds",
        triggers=(),
        auditory_symptoms=(),
        neuro_symptoms=(),
        dhi_total=None,
        dhi_severity_band=None,
    )
    result = build_vertigo_summary(data, locale="en")
    assert "turning in bed" not in result.value
    assert result.value.startswith("Recurrent episodes lasting seconds")


@pytest.mark.clinical
def test_summary_continuous_and_multiple_triggers() -> None:
    data = VertigoHistorySummaryInput(
        character="spinning",
        timing_pattern="continuous",
        episode_duration="days",
        triggers=("head_position", "stress"),
        auditory_symptoms=("hearing_loss",),
        neuro_symptoms=(),
        dhi_total=None,
        dhi_severity_band=None,
    )
    result = build_vertigo_summary(data, locale="en")
    assert "Continuous symptoms" in result.value
    assert "stress" in result.value or "triggered" in result.value


@pytest.mark.clinical
def test_summary_single_episode_and_two_triggers() -> None:
    data = VertigoHistorySummaryInput(
        character="spinning",
        timing_pattern="single_episode",
        episode_duration="minutes",
        triggers=("head_position", "stress"),
        auditory_symptoms=("hearing_loss",),
        neuro_symptoms=(),
        dhi_total=None,
        dhi_severity_band=None,
    )
    result = build_vertigo_summary(data, locale="en")
    assert result.value.startswith("Single episode lasting minutes")
    assert "stress" in result.value or "triggered" in result.value


@pytest.mark.clinical
def test_summary_dhi_decimal_score() -> None:
    from decimal import Decimal

    data = VertigoHistorySummaryInput(
        character="spinning",
        timing_pattern="recurrent",
        episode_duration="seconds",
        triggers=("visual_motion",),
        auditory_symptoms=(),
        neuro_symptoms=(),
        dhi_total=Decimal("10.5"),
        dhi_severity_band="mild",
    )
    result = build_vertigo_summary(data, locale="en")
    assert "DHI 10.5 (mild)" in result.value


@pytest.mark.clinical
def test_summary_validation_auditory_and_neuro_codes() -> None:
    base = VertigoHistorySummaryInput(
        character="spinning",
        timing_pattern="recurrent",
        episode_duration="seconds",
        triggers=("head_position",),
        auditory_symptoms=(),
        neuro_symptoms=(),
        dhi_total=None,
        dhi_severity_band=None,
    )
    with pytest.raises(VestibularInputError):
        build_vertigo_summary(
            VertigoHistorySummaryInput(
                character=base.character,
                timing_pattern=base.timing_pattern,
                episode_duration=base.episode_duration,
                triggers=("bad_trigger",),
                auditory_symptoms=base.auditory_symptoms,
                neuro_symptoms=base.neuro_symptoms,
                dhi_total=base.dhi_total,
                dhi_severity_band=base.dhi_severity_band,
            ),
            locale="en",
        )
    with pytest.raises(VestibularInputError):
        build_vertigo_summary(
            VertigoHistorySummaryInput(
                character=base.character,
                timing_pattern=base.timing_pattern,
                episode_duration=base.episode_duration,
                triggers=base.triggers,
                auditory_symptoms=("bad",),
                neuro_symptoms=base.neuro_symptoms,
                dhi_total=base.dhi_total,
                dhi_severity_band=base.dhi_severity_band,
            ),
            locale="en",
        )
    with pytest.raises(VestibularInputError):
        build_vertigo_summary(
            VertigoHistorySummaryInput(
                character=base.character,
                timing_pattern=base.timing_pattern,
                episode_duration=base.episode_duration,
                triggers=base.triggers,
                auditory_symptoms=base.auditory_symptoms,
                neuro_symptoms=("bad",),
                dhi_total=base.dhi_total,
                dhi_severity_band=base.dhi_severity_band,
            ),
            locale="en",
        )


@pytest.mark.clinical
def test_summary_dhi_without_band() -> None:
    from decimal import Decimal

    data = VertigoHistorySummaryInput(
        character="spinning",
        timing_pattern="single_episode",
        episode_duration="under_hour",
        triggers=("visual_motion",),
        auditory_symptoms=(),
        neuro_symptoms=(),
        dhi_total=Decimal("10"),
        dhi_severity_band=None,
    )
    result = build_vertigo_summary(data, locale="en")
    assert "DHI 10" in result.value
    assert "(" not in result.value.split("DHI")[1]
