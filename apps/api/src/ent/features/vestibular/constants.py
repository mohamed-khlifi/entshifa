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

PRESENT_ABSENT = ("present", "absent")
NYSTAGMUS_DIRECTIONS = ("horizontal", "vertical", "torsional", "mixed")
BEATING_DIRECTIONS = ("left", "right", "up", "down")
FIXATION_REMOVED = ("none", "frenzel", "video")
NYSTAGMUS_DEGREES = ("first", "second", "third")
GAZE_DIRECTIONS = ("left", "right", "up", "down")
HEAD_IMPULSE = ("no_saccade", "overt", "covert")
SKEW = ("absent", "present")
HEAD_SHAKING = ("absent", "horizontal", "vertical")
ROMBERG = ("normal", "sway", "fall")
TANDEM_GAIT = ("normal", "impaired")
STEPPING = ("normal", "rotates_right", "rotates_left")
CEREBELLAR_SIGNS = ("finger_nose", "heel_shin", "dysdiadochokinesia")
FISTULA = ("absent", "present")
POSITIONAL_TESTS = ("dix_hallpike", "roll", "side_lying")
POSITIONAL_SIDES = ("right", "left")
POSITIONAL_DIRECTIONS = (
    "upbeating_torsional",
    "downbeating",
    "horizontal_geotropic",
    "horizontal_apogeotropic",
)
POSITIONAL_SYMPTOMS = ("none", "vertigo", "nausea")

ROLL_STRONGER_SIDES = ("right", "left", "equal")

CRITERIA_LOCALES = ("en", "fr", "ar")

CRITERIA_ITEM_STATUSES = ("documented", "missing", "clinician_review")

CRITERIA_SET_CODES = (
    "meniere_definite",
    "meniere_probable",
    "vestibular_migraine",
    "bppv_posterior",
    "bppv_horizontal_geotropic",
    "bppv_horizontal_apogeotropic",
    "pppd",
    "vestibular_paroxysmia",
    "bilateral_vestibulopathy",
)

LAB_TEST_TYPES = (
    "vhit",
    "caloric",
    "cvemp",
    "ovemp",
    "posturography",
    "rotary",
)

VHIT_CANALS = (
    "right_lateral",
    "left_lateral",
    "right_anterior",
    "left_anterior",
    "right_posterior",
    "left_posterior",
)

VEMP_STATUSES = ("present", "absent")

LAB_RESOURCE_CREATE = "vestibular_lab_result"

CANAL_PATTERNS = (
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
