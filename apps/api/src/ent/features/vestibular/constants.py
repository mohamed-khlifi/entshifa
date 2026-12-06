"""Vestibular assessment allowed codes (feature spec §9.1, P6-01 scope)."""

from __future__ import annotations

CHARACTERS = (
    "spinning",
    "swaying",
    "lightheadedness",
    "imbalance",
    "presyncope",
    "visual_disturbance",
)

TIMING_PATTERNS = ("single_episode", "recurrent", "continuous")

EPISODE_DURATIONS = (
    "seconds",
    "under_minute",
    "minutes",
    "under_hour",
    "hours",
    "days",
)

TRIGGERS = (
    "head_position",
    "standing_up",
    "sound_or_pressure",
    "visual_motion",
    "stress",
    "menstruation",
    "spontaneous",
)

POSITIONAL_TRIGGERS = frozenset(
    {
        "head_position",
        "standing_up",
        "sound_or_pressure",
        "visual_motion",
    }
)

AUDITORY_SYMPTOMS = ("hearing_loss", "tinnitus", "aural_fullness")

LATERALITIES = ("right", "left", "bilateral", "na")

NEURO_SYMPTOMS = (
    "diplopia",
    "dysarthria",
    "dysphagia",
    "weakness",
    "numbness",
    "severe_headache",
    "loss_of_consciousness",
)

MIGRAINE_FEATURES = ("photophobia", "phonophobia", "visual_aura", "migraine_history")

ASSOCIATED_FEATURES = ("nausea_vomiting", "falls", "injuries", "anxiety_avoidance")

CARDIOVASCULAR_FLAGS = (
    "hypertension",
    "arrhythmia",
    "syncope_history",
    "antihypertensive_meds",
    "ototoxic_meds",
    "other_dizziness_meds",
)

DHI_INSTRUMENT_CODE = "dhi"

CONTENT_LOCALES = ("en", "fr", "ar")
