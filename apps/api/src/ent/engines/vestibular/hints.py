"""HINTS three-finding display (feature spec §9.2). No diagnostic verdict."""

from __future__ import annotations

from dataclasses import dataclass

from ent.engines.results import CalculationResult, Flag
from ent.engines.vestibular.errors import VestibularInputError

VERSION = "1.0.0"
CODE = "vestibular.hints_display"
REFERENCE = (
    "Kattah JC, Talkad AV, Wang DZ, Hsieh YH, Newman-Toker DE. HINTS to "
    "diagnose stroke in the acute vestibular syndrome. Stroke. 2009. "
    "Display of the three findings only; no central or peripheral conclusion. "
    "# VERIFY: institutional wording of labels."
)
FORMULA = "label(head impulse right, head impulse left, nystagmus, skew)"

_VERDICT_TOKENS = ("central", "peripheral", "stroke", "périph", "سكتة")


@dataclass(frozen=True, slots=True)
class HintsDisplayInput:
    hit_right: str | None
    hit_left: str | None
    skew: str | None
    spontaneous_present: str | None
    spontaneous_direction: str | None
    gaze_recorded: bool


_LABELS: dict[str, dict[str, str]] = {
    "en": {
        "hit_right": "Head impulse right",
        "hit_left": "Head impulse left",
        "nystagmus": "Nystagmus",
        "skew": "Skew",
        "missing": "not recorded",
        "spontaneous_absent": "spontaneous absent",
        "spontaneous": "spontaneous {direction}",
        "gaze": "gaze-evoked recorded",
        "no_saccade": "no corrective saccade",
        "overt": "overt corrective saccade",
        "covert": "covert corrective saccade",
        "absent": "absent",
        "present": "present",
        "separator": ". ",
    },
    "fr": {
        "hit_right": "Impulsion céphalique droite",
        "hit_left": "Impulsion céphalique gauche",
        "nystagmus": "Nystagmus",
        "skew": "Skew",
        "missing": "non consigné",
        "spontaneous_absent": "spontané absent",
        "spontaneous": "spontané {direction}",
        "gaze": "évoqué par le regard consigné",
        "no_saccade": "pas de saccade de rattrapage",
        "overt": "saccade de rattrapage visible",
        "covert": "saccade de rattrapage couverte",
        "absent": "absent",
        "present": "présent",
        "separator": ". ",
    },
    "ar": {
        "hit_right": "دفع الرأس أيمن",
        "hit_left": "دفع الرأس أيسر",
        "nystagmus": "رأرأة",
        "skew": "انحراف",
        "missing": "غير مسجل",
        "spontaneous_absent": "عفوية غائبة",
        "spontaneous": "عفوية {direction}",
        "gaze": "مثارة بالنظر مسجلة",
        "no_saccade": "لا حركة تصحيحية",
        "overt": "حركة تصحيحية ظاهرة",
        "covert": "حركة تصحيحية خفية",
        "absent": "غائب",
        "present": "موجود",
        "separator": ". ",
    },
}


def build_hints_display(data: HintsDisplayInput, *, locale: str) -> CalculationResult:
    """Restate HIT, nystagmus, and skew. Never states a lesion site."""

    labels = _LABELS.get(locale)
    if labels is None:
        raise VestibularInputError("vestibular.summary_locale_invalid")
    nystagmus = _nystagmus_clause(labels, data)
    parts = [
        f"{labels['hit_right']}: {_hit(labels, data.hit_right)}",
        f"{labels['hit_left']}: {_hit(labels, data.hit_left)}",
        f"{labels['nystagmus']}: {nystagmus}",
        f"{labels['skew']}: {_skew(labels, data.skew)}",
    ]
    text = labels["separator"].join(parts) + "."
    lowered = text.casefold()
    for token in _VERDICT_TOKENS:
        if token in lowered:
            raise VestibularInputError("vestibular.hints_verdict_forbidden")
    return CalculationResult(
        code=CODE,
        value=text,
        unit=None,
        inputs={
            "hit_right": data.hit_right or "",
            "hit_left": data.hit_left or "",
            "skew": data.skew or "",
            "spontaneous_present": data.spontaneous_present or "",
            "locale": locale,
        },
        formula=FORMULA,
        version=VERSION,
        reference=REFERENCE,
        flags=(
            Flag(
                code="hints_display_only",
                detail={"verdict": "false"},
            ),
        ),
    )


def _hit(labels: dict[str, str], value: str | None) -> str:
    if value is None:
        return labels["missing"]
    mapped = labels.get(value)
    if mapped is None:
        raise VestibularInputError("vestibular.head_impulse_invalid")
    return mapped


def _skew(labels: dict[str, str], value: str | None) -> str:
    if value is None:
        return labels["missing"]
    if value not in {"absent", "present"}:
        raise VestibularInputError("vestibular.skew_invalid")
    return labels[value]


def _nystagmus_clause(labels: dict[str, str], data: HintsDisplayInput) -> str:
    chunks: list[str] = []
    if data.spontaneous_present == "absent":
        chunks.append(labels["spontaneous_absent"])
    elif data.spontaneous_present == "present":
        direction = data.spontaneous_direction or labels["missing"]
        chunks.append(labels["spontaneous"].format(direction=direction))
    else:
        chunks.append(labels["missing"])
    if data.gaze_recorded:
        chunks.append(labels["gaze"])
    return ", ".join(chunks)
