"""Per-locale phrases for vertigo history summary cards (narrative data)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class VertigoSummaryGrammar:
    timing_single: str
    timing_recurrent: str
    timing_continuous: str
    duration_seconds: str
    duration_under_minute: str
    duration_minutes: str
    duration_under_hour: str
    duration_hours: str
    duration_days: str
    trigger_head_position: str
    trigger_standing: str
    trigger_sound_pressure: str
    trigger_visual_motion: str
    trigger_stress: str
    trigger_menstruation: str
    trigger_spontaneous: str
    auditory_none: str
    auditory_present: str
    neuro_none: str
    neuro_present: str
    dhi_with_band: str
    dhi_total_only: str
    list_separator: str
    list_final: str


GRAMMAR: dict[str, VertigoSummaryGrammar] = {
    "en": VertigoSummaryGrammar(
        timing_single="Single episode",
        timing_recurrent="Recurrent episodes",
        timing_continuous="Continuous symptoms",
        duration_seconds="lasting seconds",
        duration_under_minute="lasting under a minute",
        duration_minutes="lasting minutes",
        duration_under_hour="lasting under an hour",
        duration_hours="lasting hours",
        duration_days="lasting days",
        trigger_head_position="triggered by turning in bed",
        trigger_standing="triggered by standing up",
        trigger_sound_pressure="triggered by loud sound or pressure",
        trigger_visual_motion="triggered by visual motion",
        trigger_stress="triggered by stress",
        trigger_menstruation="triggered by menstruation",
        trigger_spontaneous="spontaneous, not positional",
        auditory_none="no auditory symptoms",
        auditory_present="auditory symptoms present",
        neuro_none="no neurological symptoms",
        neuro_present="neurological symptoms present",
        dhi_with_band="DHI {total} ({band})",
        dhi_total_only="DHI {total}",
        list_separator=", ",
        list_final=" and ",
    ),
    "fr": VertigoSummaryGrammar(
        timing_single="Épisode unique",
        timing_recurrent="Épisodes récurrents",
        timing_continuous="Symptômes continus",
        duration_seconds="durée en secondes",
        duration_under_minute="durée inférieure à une minute",
        duration_minutes="durée en minutes",
        duration_under_hour="durée inférieure à une heure",
        duration_hours="durée en heures",
        duration_days="durée en jours",
        trigger_head_position="déclenché en se tournant au lit",
        trigger_standing="déclenché en se levant",
        trigger_sound_pressure="déclenché par un son fort ou une pression",
        trigger_visual_motion="déclenché par le mouvement visuel",
        trigger_stress="déclenché par le stress",
        trigger_menstruation="déclenché pendant les menstruations",
        trigger_spontaneous="spontané, non positionnel",
        auditory_none="pas de symptômes auditifs",
        auditory_present="symptômes auditifs présents",
        neuro_none="pas de symptômes neurologiques",
        neuro_present="symptômes neurologiques présents",
        dhi_with_band="DHI {total} ({band})",
        dhi_total_only="DHI {total}",
        list_separator=", ",
        list_final=" et ",
    ),
    # VERIFY: Arabic vertigo summary phrasing with a clinician.
    "ar": VertigoSummaryGrammar(
        timing_single="نوبة واحدة",
        timing_recurrent="نوبات متكررة",
        timing_continuous="أعراض مستمرة",
        duration_seconds="تستمر ثوانٍ",
        duration_under_minute="تستمر أقل من دقيقة",
        duration_minutes="تستمر دقائق",
        duration_under_hour="تستمر أقل من ساعة",
        duration_hours="تستمر ساعات",
        duration_days="تستمر أيامًا",
        trigger_head_position="تتفاقم عند الالتفاف في السرير",
        trigger_standing="تتفاقم عند الوقوف",
        trigger_sound_pressure="تتفاقم مع الصوت العالي أو الضغط",
        trigger_visual_motion="تتفاقم مع الحركة البصرية",
        trigger_stress="تتفاقم مع التوتر",
        trigger_menstruation="تتفاقم مع الحيض",
        trigger_spontaneous="تلقائية، غير وضعية",
        auditory_none="لا أعراض سمعية",
        auditory_present="أعراض سمعية موجودة",
        neuro_none="لا أعراض عصبية",
        neuro_present="أعراض عصبية موجودة",
        dhi_with_band="DHI {total} ({band})",
        dhi_total_only="DHI {total}",
        list_separator="، ",
        list_final=" و",
    ),
}

SUPPORTED_LOCALES = frozenset(GRAMMAR)
