"""Positional-test canal pattern matching (Bárány Society 2015; feature spec §9.2).

Pattern naming only — never a diagnosis.
"""

from __future__ import annotations

from dataclasses import dataclass

from ent.engines.results import CalculationResult, Flag
from ent.engines.vestibular.errors import VestibularInputError

VERSION = "1.0.0"
CODE = "vestibular.canal_pattern"
REFERENCE = (
    "von Brevern M, Bertholon P, Brandt T, et al. Benign paroxysmal positional "
    "vertigo: Diagnostic criteria. J Vestib Res. 2015;25(3-4):105-117. "
    "Feature specification §9.2; lateralization per Ewald's second law. "
    "# VERIFY: institutional phrasing of pattern labels."
)
FORMULA = (
    "match(positional findings by test, direction, side) -> canonical pattern code"
)

POSTERIOR_TESTS = frozenset({"dix_hallpike", "side_lying"})
ROLL_TEST = "roll"
POSITIONAL_TESTS = frozenset({"dix_hallpike", "roll", "side_lying"})
ROLL_STRONGER_SIDES = frozenset({"right", "left", "equal"})
DIRECTIONS = frozenset(
    {
        "upbeating_torsional",
        "downbeating",
        "horizontal_geotropic",
        "horizontal_apogeotropic",
    },
)

CANAL_PATTERN_CODES = (
    "no_positional_tests",
    "no_positional_nystagmus",
    "posterior_right",
    "posterior_left",
    "posterior_bilateral",
    "horizontal_geotropic_right",
    "horizontal_geotropic_left",
    "horizontal_geotropic_indeterminate",
    "horizontal_apogeotropic_right",
    "horizontal_apogeotropic_left",
    "horizontal_apogeotropic_indeterminate",
    "anterior_downbeating",
    "multicanal",
    "indeterminate",
)

_VERDICT_TOKENS = (
    "diagnos",
    "bppv",
    "vppb",
    "benign paroxysmal",
    "تشخيص",
    "central vertigo",
)


@dataclass(frozen=True, slots=True)
class PositionalFindingInput:
    test: str
    side_tested: str
    nystagmus_present: bool
    direction: str | None
    latency_s: int | None
    duration_s: int | None
    fatigable: bool | None
    reversal_on_sitting: bool | None


@dataclass(frozen=True, slots=True)
class CanalPatternInput:
    findings: tuple[PositionalFindingInput, ...]
    roll_stronger_side: str | None


_LABELS: dict[str, dict[str, str]] = {
    "en": {
        "no_positional_tests": "No positional tests recorded",
        "no_positional_nystagmus": "Positional tests without evoked nystagmus",
        "posterior_right": "Pattern consistent with right posterior canal",
        "posterior_left": "Pattern consistent with left posterior canal",
        "posterior_bilateral": "Pattern consistent with bilateral posterior canals",
        "horizontal_geotropic_right": (
            "Pattern consistent with right horizontal canal (geotropic)"
        ),
        "horizontal_geotropic_left": (
            "Pattern consistent with left horizontal canal (geotropic)"
        ),
        "horizontal_geotropic_indeterminate": (
            "Pattern consistent with horizontal canal geotropic (side unclear)"
        ),
        "horizontal_apogeotropic_right": (
            "Pattern consistent with right horizontal canal (apogeotropic)"
        ),
        "horizontal_apogeotropic_left": (
            "Pattern consistent with left horizontal canal (apogeotropic)"
        ),
        "horizontal_apogeotropic_indeterminate": (
            "Pattern consistent with horizontal canal apogeotropic (side unclear)"
        ),
        "anterior_downbeating": "Pattern consistent with downbeating positional nystagmus",
        "multicanal": "Pattern consistent with more than one canal plane",
        "indeterminate": "Positional findings do not match a single canal pattern",
        "prefix_consistent": "Pattern consistent with",
    },
    "fr": {
        "no_positional_tests": "Aucun test positionnel consigné",
        "no_positional_nystagmus": "Tests positionnels sans nystagmus provoqué",
        "posterior_right": "Profil compatible avec canal postérieur droit",
        "posterior_left": "Profil compatible avec canal postérieur gauche",
        "posterior_bilateral": "Profil compatible avec canaux postérieurs bilatéraux",
        "horizontal_geotropic_right": (
            "Profil compatible avec canal horizontal droit (géotrope)"
        ),
        "horizontal_geotropic_left": (
            "Profil compatible avec canal horizontal gauche (géotrope)"
        ),
        "horizontal_geotropic_indeterminate": (
            "Profil compatible avec canal horizontal géotrope (côté indéterminé)"
        ),
        "horizontal_apogeotropic_right": (
            "Profil compatible avec canal horizontal droit (apogéotrope)"
        ),
        "horizontal_apogeotropic_left": (
            "Profil compatible avec canal horizontal gauche (apogéotrope)"
        ),
        "horizontal_apogeotropic_indeterminate": (
            "Profil compatible avec canal horizontal apogéotrope (côté indéterminé)"
        ),
        "anterior_downbeating": (
            "Profil compatible avec nystagmus positionnel batissant vers le bas"
        ),
        "multicanal": "Profil compatible avec plusieurs plans canalaires",
        "indeterminate": "Les résultats positionnels ne correspondent pas à un seul profil",
        "prefix_consistent": "Profil compatible avec",
    },
    "ar": {
        "no_positional_tests": "لا اختبارات وضعية مسجلة",
        "no_positional_nystagmus": "اختبارات وضعية دون رأرأة محفزة",
        "posterior_right": "نمط متوافق مع القناة الخلفية اليمنى",
        "posterior_left": "نمط متوافق مع القناة الخلفية اليسرى",
        "posterior_bilateral": "نمط متوافق مع القناتين الخلفيتين",
        "horizontal_geotropic_right": "نمط متوافق مع القناة الأفقية اليمنى (جيوتروبيك)",
        "horizontal_geotropic_left": "نمط متوافق مع القناة الأفقية اليسرى (جيوتروبيك)",
        "horizontal_geotropic_indeterminate": (
            "نمط متوافق مع القناة الأفقية جيوتروبيك (الجانب غير محدد)"
        ),
        "horizontal_apogeotropic_right": (
            "نمط متوافق مع القناة الأفقية اليمنى (أبوجيوتروبيك)"
        ),
        "horizontal_apogeotropic_left": (
            "نمط متوافق مع القناة الأفقية اليسرى (أبوجيوتروبيك)"
        ),
        "horizontal_apogeotropic_indeterminate": (
            "نمط متوافق مع القناة الأفقية أبوجيوتروبيك (الجانب غير محدد)"
        ),
        "anterior_downbeating": "نمط متوافق مع رأرأة وضعية نحو الأسفل",
        "multicanal": "نمط متوافق مع أكثر من مستوى قناة واحد",
        "indeterminate": "النتائج الوضعية لا تطابق نمط قناة واحد",
        "prefix_consistent": "نمط متوافق مع",
    },
}


def match_canal_pattern(data: CanalPatternInput, *, locale: str) -> CalculationResult:
    """Return canonical pattern code with safety flags. Never asserts diagnosis."""

    labels = _LABELS.get(locale)
    if labels is None:
        raise VestibularInputError("vestibular.summary_locale_invalid")
    _validate_input(data)
    pattern_code, extra_flags = _resolve_pattern(data)
    text = format_canal_pattern(pattern_code, locale=locale)
    _assert_non_diagnostic(text)
    flags: list[Flag] = [
        Flag(code="pattern_match_only", detail={"diagnosis": "false"}),
        *extra_flags,
    ]
    inputs: dict[str, str] = {
        "pattern": pattern_code,
        "roll_stronger_side": data.roll_stronger_side or "",
        "positive_count": str(_positive_count(data)),
        "locale": locale,
    }
    return CalculationResult(
        code=CODE,
        value=pattern_code,
        unit=None,
        inputs=inputs,
        formula=FORMULA,
        version=VERSION,
        reference=REFERENCE,
        flags=tuple(flags),
    )


def format_canal_pattern(pattern_code: str, *, locale: str) -> str:
    labels = _LABELS.get(locale)
    if labels is None:
        raise VestibularInputError("vestibular.summary_locale_invalid")
    if pattern_code not in CANAL_PATTERN_CODES:
        raise VestibularInputError("vestibular.canal_pattern_invalid")
    text = labels[pattern_code]
    _assert_non_diagnostic(text)
    return text


def _validate_input(data: CanalPatternInput) -> None:
    if data.roll_stronger_side is not None:
        if data.roll_stronger_side not in ROLL_STRONGER_SIDES:
            raise VestibularInputError("vestibular.roll_stronger_side_invalid")
    for item in data.findings:
        if item.test not in POSITIONAL_TESTS:
            raise VestibularInputError("vestibular.positional_test_invalid")
        if item.side_tested not in {"right", "left"}:
            raise VestibularInputError("vestibular.positional_side_invalid")
        if item.direction is not None and item.direction not in DIRECTIONS:
            raise VestibularInputError("vestibular.positional_direction_invalid")
        if item.latency_s is not None and item.latency_s < 0:
            raise VestibularInputError("vestibular.positional_latency_invalid")
        if item.duration_s is not None and item.duration_s < 0:
            raise VestibularInputError("vestibular.positional_duration_invalid")


def _positive_count(data: CanalPatternInput) -> int:
    return sum(1 for item in data.findings if item.nystagmus_present)


def _resolve_pattern(data: CanalPatternInput) -> tuple[str, list[Flag]]:
    if not data.findings:
        return "no_positional_tests", []
    if _positive_count(data) == 0:
        return "no_positional_nystagmus", []

    positives = [item for item in data.findings if item.nystagmus_present]
    flags: list[Flag] = []
    posterior_sides: set[str] = set()
    has_geotropic = False
    has_apogeotropic = False
    has_downbeating = False
    roll_geotropic_sides: set[str] = set()
    roll_apogeotropic_sides: set[str] = set()

    for item in positives:
        direction = item.direction
        if direction is None:
            return "indeterminate", flags
        if item.duration_s is not None and item.duration_s > 60:
            flags.append(Flag(code="duration_over_60s", detail={"seconds": "60"}))
        if item.fatigable is False:
            flags.append(Flag(code="non_fatigable", detail={}))

        if direction == "upbeating_torsional":
            if item.test not in POSTERIOR_TESTS:
                return "indeterminate", flags
            posterior_sides.add(item.side_tested)
        elif direction == "downbeating":
            if item.test not in POSTERIOR_TESTS:
                return "indeterminate", flags
            has_downbeating = True
            flags.append(
                Flag(
                    code="downbeating_central_correlation",
                    detail={"note": "clinical_review"},
                ),
            )
        elif direction == "horizontal_geotropic":
            if item.test != ROLL_TEST:
                return "indeterminate", flags
            has_geotropic = True
            roll_geotropic_sides.add(item.side_tested)
        elif direction == "horizontal_apogeotropic":
            if item.test != ROLL_TEST:
                return "indeterminate", flags
            has_apogeotropic = True
            roll_apogeotropic_sides.add(item.side_tested)

    planes = 0
    if posterior_sides:
        planes += 1
    if has_geotropic or has_apogeotropic:
        planes += 1
    if has_downbeating and not posterior_sides:
        planes += 1
    elif has_downbeating and posterior_sides:
        planes += 1

    if has_geotropic and has_apogeotropic:
        return "indeterminate", flags

    if planes > 1:
        return "multicanal", flags

    if posterior_sides:
        if len(posterior_sides) == 2:
            return "posterior_bilateral", flags
        side = next(iter(posterior_sides))
        return f"posterior_{side}", flags

    if has_geotropic:
        return _horizontal_geotropic(data.roll_stronger_side, flags)

    if has_apogeotropic:
        return _horizontal_apogeotropic(data.roll_stronger_side, flags)

    if has_downbeating:
        return "anterior_downbeating", flags

    return "indeterminate", flags  # pragma: no cover


def _horizontal_geotropic(
    stronger: str | None,
    flags: list[Flag],
) -> tuple[str, list[Flag]]:
    if stronger is None or stronger == "equal":
        flags.append(
            Flag(code="stronger_side_not_specified", detail={}),
        )
        return "horizontal_geotropic_indeterminate", flags
    return f"horizontal_geotropic_{stronger}", flags


def _horizontal_apogeotropic(
    stronger: str | None,
    flags: list[Flag],
) -> tuple[str, list[Flag]]:
    if stronger is None or stronger == "equal":
        flags.append(
            Flag(code="stronger_side_not_specified", detail={}),
        )
        return "horizontal_apogeotropic_indeterminate", flags
    affected = "left" if stronger == "right" else "right"
    return f"horizontal_apogeotropic_{affected}", flags


def _assert_non_diagnostic(text: str) -> None:
    lowered = text.casefold()
    for token in _VERDICT_TOKENS:
        if token in lowered:
            raise VestibularInputError("vestibular.canal_pattern_verdict_forbidden")
