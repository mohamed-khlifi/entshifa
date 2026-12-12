"""Canal pattern engine — von Brevern et al. Bárány Society 2015 criteria."""

from __future__ import annotations

import pytest

from ent.engines.vestibular.canal_pattern import (
    CANAL_PATTERN_CODES,
    CanalPatternInput,
    PositionalFindingInput,
    format_canal_pattern,
    match_canal_pattern,
)
from ent.engines.vestibular.errors import VestibularInputError

_FORBIDDEN = ("diagnos", "bppv", "vppb", "تشخيص")


def _dix(
    side: str,
    *,
    present: bool = True,
    direction: str | None = "upbeating_torsional",
    duration_s: int | None = 20,
    fatigable: bool | None = True,
) -> PositionalFindingInput:
    return PositionalFindingInput(
        test="dix_hallpike",
        side_tested=side,
        nystagmus_present=present,
        direction=direction,
        latency_s=5 if present else None,
        duration_s=duration_s,
        fatigable=fatigable,
        reversal_on_sitting=False,
    )


def _roll(
    side: str,
    *,
    direction: str,
    present: bool = True,
) -> PositionalFindingInput:
    return PositionalFindingInput(
        test="roll",
        side_tested=side,
        nystagmus_present=present,
        direction=direction,
        latency_s=2,
        duration_s=30,
        fatigable=True,
        reversal_on_sitting=False,
    )


@pytest.mark.clinical
def test_no_positional_tests_recorded() -> None:
    """Empty findings → no_positional_tests."""
    result = match_canal_pattern(
        CanalPatternInput(findings=(), roll_stronger_side=None),
        locale="en",
    )
    assert result.value == "no_positional_tests"
    text = format_canal_pattern(result.value, locale="en")
    assert "No positional tests" in text


@pytest.mark.clinical
def test_no_nystagmus_on_recorded_tests() -> None:
    result = match_canal_pattern(
        CanalPatternInput(
            findings=(_dix("right", present=False, direction=None),),
            roll_stronger_side=None,
        ),
        locale="en",
    )
    assert result.value == "no_positional_nystagmus"


@pytest.mark.clinical
def test_posterior_canal_right_dix_hallpike() -> None:
    """Bárány 2015: upbeating torsional on affected side posterior canal."""
    result = match_canal_pattern(
        CanalPatternInput(findings=(_dix("right"),), roll_stronger_side=None),
        locale="en",
    )
    assert result.value == "posterior_right"
    text = format_canal_pattern(result.value, locale="en")
    assert text == "Pattern consistent with right posterior canal"
    for token in _FORBIDDEN:
        assert token not in text.casefold()


@pytest.mark.clinical
def test_posterior_canal_left_side_lying() -> None:
    result = match_canal_pattern(
        CanalPatternInput(
            findings=(
                PositionalFindingInput(
                    test="side_lying",
                    side_tested="left",
                    nystagmus_present=True,
                    direction="upbeating_torsional",
                    latency_s=3,
                    duration_s=15,
                    fatigable=True,
                    reversal_on_sitting=True,
                ),
            ),
            roll_stronger_side=None,
        ),
        locale="en",
    )
    assert result.value == "posterior_left"


@pytest.mark.clinical
def test_posterior_bilateral() -> None:
    result = match_canal_pattern(
        CanalPatternInput(
            findings=(_dix("right"), _dix("left")),
            roll_stronger_side=None,
        ),
        locale="en",
    )
    assert result.value == "posterior_bilateral"


@pytest.mark.clinical
def test_horizontal_geotropic_right_stronger_side() -> None:
    """Geotropic: affected ear = stronger nystagmus ear down."""
    result = match_canal_pattern(
        CanalPatternInput(
            findings=(_roll("right", direction="horizontal_geotropic"),),
            roll_stronger_side="right",
        ),
        locale="en",
    )
    assert result.value == "horizontal_geotropic_right"


@pytest.mark.clinical
def test_horizontal_apogeotropic_contralateral_lateralization() -> None:
    """Apogeotropic: affected ear contralateral to stronger side (Ewald)."""
    result = match_canal_pattern(
        CanalPatternInput(
            findings=(_roll("right", direction="horizontal_apogeotropic"),),
            roll_stronger_side="right",
        ),
        locale="en",
    )
    assert result.value == "horizontal_apogeotropic_left"


@pytest.mark.clinical
def test_horizontal_geotropic_indeterminate_without_stronger_side() -> None:
    result = match_canal_pattern(
        CanalPatternInput(
            findings=(_roll("left", direction="horizontal_geotropic"),),
            roll_stronger_side=None,
        ),
        locale="en",
    )
    assert result.value == "horizontal_geotropic_indeterminate"
    assert any(flag.code == "stronger_side_not_specified" for flag in result.flags)


@pytest.mark.clinical
def test_downbeating_flags_central_correlation() -> None:
    result = match_canal_pattern(
        CanalPatternInput(
            findings=(_dix("right", direction="downbeating"),),
            roll_stronger_side=None,
        ),
        locale="en",
    )
    assert result.value == "anterior_downbeating"
    assert any(flag.code == "downbeating_central_correlation" for flag in result.flags)


@pytest.mark.clinical
def test_multicanal_posterior_and_horizontal() -> None:
    result = match_canal_pattern(
        CanalPatternInput(
            findings=(
                _dix("right"),
                _roll("left", direction="horizontal_geotropic"),
            ),
            roll_stronger_side="left",
        ),
        locale="en",
    )
    assert result.value == "multicanal"


@pytest.mark.clinical
def test_indeterminate_missing_direction() -> None:
    result = match_canal_pattern(
        CanalPatternInput(
            findings=(
                PositionalFindingInput(
                    test="dix_hallpike",
                    side_tested="right",
                    nystagmus_present=True,
                    direction=None,
                    latency_s=1,
                    duration_s=10,
                    fatigable=True,
                    reversal_on_sitting=False,
                ),
            ),
            roll_stronger_side=None,
        ),
        locale="en",
    )
    assert result.value == "indeterminate"


@pytest.mark.clinical
def test_indeterminate_mixed_roll_directions() -> None:
    result = match_canal_pattern(
        CanalPatternInput(
            findings=(
                _roll("right", direction="horizontal_geotropic"),
                _roll("left", direction="horizontal_apogeotropic"),
            ),
            roll_stronger_side="right",
        ),
        locale="en",
    )
    assert result.value == "indeterminate"


@pytest.mark.clinical
def test_atypical_duration_and_non_fatigable_flags() -> None:
    result = match_canal_pattern(
        CanalPatternInput(
            findings=(_dix("right", duration_s=90, fatigable=False),),
            roll_stronger_side=None,
        ),
        locale="en",
    )
    assert result.value == "posterior_right"
    codes = {flag.code for flag in result.flags}
    assert "duration_over_60s" in codes
    assert "non_fatigable" in codes


@pytest.mark.clinical
def test_french_and_arabic_non_diagnostic_wording() -> None:
    for locale, needle in (
        ("fr", "Profil compatible avec"),
        ("ar", "نمط متوافق مع"),
    ):
        result = match_canal_pattern(
            CanalPatternInput(findings=(_dix("right"),), roll_stronger_side=None),
            locale=locale,
        )
        text = format_canal_pattern(result.value, locale=locale)
        assert needle in text
        for token in _FORBIDDEN:
            assert token not in text.casefold()


@pytest.mark.clinical
def test_validation_errors() -> None:
    with pytest.raises(VestibularInputError) as locale_err:
        match_canal_pattern(
            CanalPatternInput(findings=(), roll_stronger_side=None), locale="de"
        )
    assert locale_err.value.code == "vestibular.summary_locale_invalid"

    with pytest.raises(VestibularInputError) as roll_err:
        match_canal_pattern(
            CanalPatternInput(findings=(), roll_stronger_side="up"),
            locale="en",
        )
    assert roll_err.value.code == "vestibular.roll_stronger_side_invalid"

    with pytest.raises(VestibularInputError) as fmt:
        format_canal_pattern("not_a_code", locale="en")
    assert fmt.value.code == "vestibular.canal_pattern_invalid"


@pytest.mark.clinical
def test_every_pattern_code_has_localized_label() -> None:
    for code in CANAL_PATTERN_CODES:
        for locale in ("en", "fr", "ar"):
            label = format_canal_pattern(code, locale=locale)
            assert label
            for token in _FORBIDDEN:
                assert token not in label.casefold()
