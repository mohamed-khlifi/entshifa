"""Known-answer HINTS display (Kattah 2009 labels only; no verdict)."""

from __future__ import annotations

import pytest

from ent.engines.vestibular.errors import VestibularInputError
from ent.engines.vestibular.hints import HintsDisplayInput, build_hints_display

_FORBIDDEN = ("central", "peripheral", "stroke", "périph", "سكتة")


def _sample(
    *,
    hit_right: str | None = "overt",
    hit_left: str | None = "no_saccade",
    skew: str | None = "absent",
    spontaneous_present: str | None = "present",
    spontaneous_direction: str | None = "horizontal",
    gaze_recorded: bool = False,
) -> HintsDisplayInput:
    return HintsDisplayInput(
        hit_right=hit_right,
        hit_left=hit_left,
        skew=skew,
        spontaneous_present=spontaneous_present,
        spontaneous_direction=spontaneous_direction,
        gaze_recorded=gaze_recorded,
    )


@pytest.mark.clinical
def test_hints_display_lists_three_findings_without_verdict() -> None:
    result = build_hints_display(_sample(), locale="en")
    assert result.value == (
        "Head impulse right: overt corrective saccade. "
        "Head impulse left: no corrective saccade. "
        "Nystagmus: spontaneous horizontal. "
        "Skew: absent."
    )
    assert result.flags[0].detail["verdict"] == "false"
    lowered = result.value.casefold()
    for token in _FORBIDDEN:
        assert token not in lowered


@pytest.mark.clinical
def test_hints_missing_fields_are_labeled_not_recorded() -> None:
    result = build_hints_display(
        HintsDisplayInput(
            hit_right=None,
            hit_left=None,
            skew=None,
            spontaneous_present=None,
            spontaneous_direction=None,
            gaze_recorded=True,
        ),
        locale="fr",
    )
    assert "non consigné" in result.value
    assert "évoqué par le regard consigné" in result.value
    for token in _FORBIDDEN:
        assert token not in result.value.casefold()


@pytest.mark.clinical
def test_hints_rejects_unknown_locale_and_impulse() -> None:
    with pytest.raises(VestibularInputError):
        build_hints_display(_sample(), locale="de")
    with pytest.raises(VestibularInputError):
        build_hints_display(_sample(hit_right="catch-up"), locale="en")
