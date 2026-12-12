"""Bárány Society checklist definitions for P6-04 seed (EN/FR/AR text + rules)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

_CRITERIA_VERSION = "barany-2015-2022"
# VERIFY: institutional phrasing of checklist lines; rules are simplified to
# structured visit data and never replace full Bárány Society wording.


@dataclass(frozen=True, slots=True)
class CriteriaItemLaunch:
    item_code: str
    position: int
    evidence_rule: dict[str, Any]
    translations: dict[str, str]


@dataclass(frozen=True, slots=True)
class CriteriaSetLaunch:
    code: str
    publication_year: int
    citation: str
    display_order: int
    title: dict[str, str]
    items: tuple[CriteriaItemLaunch, ...]


def launch_criteria_sets() -> tuple[CriteriaSetLaunch, ...]:
    return (
        _meniere_definite(),
        _meniere_probable(),
        _vestibular_migraine(),
        _bppv_posterior(),
        _bppv_horizontal_geotropic(),
        _bppv_horizontal_apogeotropic(),
        _pppd(),
        _vestibular_paroxysmia(),
        _bilateral_vestibulopathy(),
    )


def _meniere_definite() -> CriteriaSetLaunch:
    return CriteriaSetLaunch(
        code="meniere_definite",
        publication_year=2015,
        citation=(
            "Lopez-Escamez JA et al. Diagnostic criteria for Menière's disease. "
            "J Vestib Res. 2015;25(1):1-7."
        ),
        display_order=10,
        title={
            "en": "Definite Ménière's disease (Bárány Society)",
            "fr": "Maladie de Ménière certaine (Société Bárány)",
            "ar": "مرض مينيير المؤكد (جمعية باراني)",
        },
        items=(
            CriteriaItemLaunch(
                item_code="episodic_vertigo",
                position=1,
                evidence_rule={
                    "type": "timing_and_duration",
                    "timing_patterns": ["recurrent", "single_episode"],
                    "episode_durations": ["minutes", "under_hour", "hours"],
                    "missing_hint": "episodic_vertigo",
                },
                translations={
                    "en": "Two or more spontaneous episodic vestibular symptoms "
                    "of minutes to hours documented in history",
                    "fr": "Deux épisodes ou plus de symptômes vestibulaires "
                    "épisodiques spontanés de quelques minutes à quelques heures",
                    "ar": "حلقتان أو أكثر من أعراض دوار طنينية تلقائية لدقائق إلى ساعات",
                },
            ),
            CriteriaItemLaunch(
                item_code="audiometric_hearing_loss",
                position=2,
                evidence_rule={
                    "type": "audiogram_documented",
                    "missing_hint": "audiogram",
                },
                translations={
                    "en": "Hearing loss documented with audiometry on record",
                    "fr": "Perte auditive documentée par audiométrie au dossier",
                    "ar": "فقدان سمع موثق بتسجيل audiogram",
                },
            ),
            CriteriaItemLaunch(
                item_code="cochlear_symptoms",
                position=3,
                evidence_rule={
                    "type": "auditory_any",
                    "values": ["hearing_loss", "tinnitus", "aural_fullness"],
                    "missing_hint": "cochlear_symptoms",
                },
                translations={
                    "en": "Fluctuating aural symptoms (hearing loss, tinnitus, "
                    "or aural fullness) recorded",
                    "fr": "Symptômes cochléaires fluctuants (acouphènes, "
                    "plénitude ou perte) enregistrés",
                    "ar": "أعراض قوقعة متقلبة (طنين، امتلاء أو فقدان سمع) مسجلة",
                },
            ),
            CriteriaItemLaunch(
                item_code="exclude_other_causes",
                position=4,
                evidence_rule={"type": "clinician_review_only"},
                translations={
                    "en": "Other causes excluded by the clinician (not verified "
                    "from structured data alone)",
                    "fr": "Autres étiologies exclues par le clinicien",
                    "ar": "استبعاد أسباب أخرى من قبل الطبيب",
                },
            ),
        ),
    )


def _meniere_probable() -> CriteriaSetLaunch:
    return CriteriaSetLaunch(
        code="meniere_probable",
        publication_year=2015,
        citation=(
            "Lopez-Escamez JA et al. Diagnostic criteria for Menière's disease. "
            "J Vestib Res. 2015;25(1):1-7."
        ),
        display_order=20,
        title={
            "en": "Probable Ménière's disease (Bárány Society)",
            "fr": "Maladie de Ménière probable (Société Bárány)",
            "ar": "مرض مينيير المحتمل (جمعية باراني)",
        },
        items=(
            CriteriaItemLaunch(
                item_code="episodic_vertigo",
                position=1,
                evidence_rule={
                    "type": "timing_and_duration",
                    "timing_patterns": ["recurrent", "single_episode"],
                    "episode_durations": [
                        "minutes",
                        "under_hour",
                        "hours",
                        "days",
                    ],
                    "missing_hint": "episodic_vertigo",
                },
                translations={
                    "en": "Episodic vestibular symptoms documented",
                    "fr": "Symptômes vestibulaires épisodiques documentés",
                    "ar": "أعراض دوار طنينية مسجلة",
                },
            ),
            CriteriaItemLaunch(
                item_code="auditory_symptoms",
                position=2,
                evidence_rule={
                    "type": "auditory_any",
                    "values": ["hearing_loss", "tinnitus", "aural_fullness"],
                    "missing_hint": "cochlear_symptoms",
                },
                translations={
                    "en": "Cochlear symptoms recorded in history",
                    "fr": "Symptômes cochléaires enregistrés",
                    "ar": "أعراض قوقعة مسجلة في التاريخ المرضي",
                },
            ),
            CriteriaItemLaunch(
                item_code="audiometry_gap",
                position=3,
                evidence_rule={"type": "clinician_review_only"},
                translations={
                    "en": "Audiometric loss pattern or exclusion criteria reviewed "
                    "clinically when audiogram missing or incomplete",
                    "fr": "Profil audiometrique ou critères d'exclusion revus "
                    "cliniquement",
                    "ar": "مراجعة سريرية لنمط السمع أو الاستبعاد عند نقص الفحص",
                },
            ),
        ),
    )


def _vestibular_migraine() -> CriteriaSetLaunch:
    return CriteriaSetLaunch(
        code="vestibular_migraine",
        publication_year=2022,
        citation="Lempert T et al. Vestibular migraine. J Vestib Res. 2022.",
        display_order=30,
        title={
            "en": "Vestibular migraine (Bárány / IHS)",
            "fr": "Migraine vestibulaire (Bárány / IHS)",
            "ar": "الصداع النصفي الدهليزي (باراني / IHS)",
        },
        items=(
            CriteriaItemLaunch(
                item_code="vestibular_symptoms",
                position=1,
                evidence_rule={
                    "type": "all_of",
                    "rules": [
                        {
                            "type": "character_in",
                            "values": [
                                "spinning",
                                "swaying",
                                "imbalance",
                                "lightheadedness",
                            ],
                            "missing_hint": "vestibular_character",
                        },
                        {
                            "type": "timing_in",
                            "values": ["recurrent", "single_episode"],
                            "missing_hint": "episodic_timing",
                        },
                    ],
                },
                translations={
                    "en": "Recurrent or single-episode vestibular symptoms documented",
                    "fr": "Symptômes vestibulaires récurrents ou épisode unique documentés",
                    "ar": "أعراض دهيليزية متكررة أو حلقة واحدة مسجلة",
                },
            ),
            CriteriaItemLaunch(
                item_code="migraine_association",
                position=2,
                evidence_rule={
                    "type": "migraine_features_any",
                    "values": [
                        "photophobia",
                        "phonophobia",
                        "visual_aura",
                        "migraine_history",
                    ],
                    "missing_hint": "migraine_features",
                },
                translations={
                    "en": "Migraine features or history associated with episodes",
                    "fr": "Signes ou antécédents de migraine associés",
                    "ar": "معالم صداع نصفي أو تاريخ مرتبط بالحلقات",
                },
            ),
            CriteriaItemLaunch(
                item_code="exclude_other_vestibular",
                position=3,
                evidence_rule={"type": "clinician_review_only"},
                translations={
                    "en": "Other vestibular disorders excluded clinically",
                    "fr": "Autres pathologies vestibulaires exclues cliniquement",
                    "ar": "استبعاد اضطرابات دهيليزية أخرى سريرياً",
                },
            ),
        ),
    )


def _bppv_posterior() -> CriteriaSetLaunch:
    return CriteriaSetLaunch(
        code="bppv_posterior",
        publication_year=2015,
        citation="von Brevern M et al. BPPV diagnostic criteria. J Vestib Res. 2015.",
        display_order=40,
        title={
            "en": "BPPV — posterior canal (Bárány Society)",
            "fr": "VPPB — canal postérieur (Société Bárány)",
            "ar": "دوار الوضع الحميد — القناة الخلفية",
        },
        items=(
            CriteriaItemLaunch(
                item_code="positional_vertigo",
                position=1,
                evidence_rule={
                    "type": "all_of",
                    "rules": [
                        {
                            "type": "triggers_any",
                            "values": ["head_position"],
                            "missing_hint": "head_position_trigger",
                        },
                        {
                            "type": "timing_and_duration",
                            "timing_patterns": ["recurrent", "single_episode"],
                            "episode_durations": ["seconds", "under_minute"],
                            "missing_hint": "brief_episodes",
                        },
                    ],
                },
                translations={
                    "en": "Brief positional vertigo episodes triggered by head movement",
                    "fr": "Épisodes brefs de vertige positionnel déclenchés par la tête",
                    "ar": "حلقات دوار وضعية قصيرة بعد حركة الرأس",
                },
            ),
            CriteriaItemLaunch(
                item_code="posterior_pattern",
                position=2,
                evidence_rule={
                    "type": "canal_pattern_in",
                    "patterns": [
                        "posterior_right",
                        "posterior_left",
                        "posterior_bilateral",
                    ],
                    "missing_hint": "posterior_canal_pattern",
                },
                translations={
                    "en": "Positional nystagmus pattern consistent with posterior canal "
                    "(documented exam)",
                    "fr": "Nystagmus positionnel compatible avec canal postérieur",
                    "ar": "نمط ارتعاش وضعي متسق مع القناة الخلفية",
                },
            ),
            CriteriaItemLaunch(
                item_code="dix_hallpike_finding",
                position=3,
                evidence_rule={
                    "type": "positional_finding",
                    "test": "dix_hallpike",
                    "direction": "upbeating_torsional",
                    "nystagmus_present": True,
                    "short_duration_s": True,
                    "missing_hint": "dix_hallpike",
                },
                translations={
                    "en": "Dix–Hallpike with upbeating torsional nystagmus and brief duration",
                    "fr": "Manœuvre de Dix–Hallpike avec nystagmus ascensionnel torsionnel bref",
                    "ar": "اختبار ديكس-هالبايك مع ارتعاش صاعد لولبي قصير",
                },
            ),
        ),
    )


def _bppv_horizontal_geotropic() -> CriteriaSetLaunch:
    return CriteriaSetLaunch(
        code="bppv_horizontal_geotropic",
        publication_year=2015,
        citation="von Brevern M et al. BPPV diagnostic criteria. J Vestib Res. 2015.",
        display_order=50,
        title={
            "en": "BPPV — horizontal geotropic (Bárány Society)",
            "fr": "VPPB — horizontal géotrope",
            "ar": "دوار الوضع الحميد — أفقي جيوتروب",
        },
        items=(
            CriteriaItemLaunch(
                item_code="roll_geotropic",
                position=1,
                evidence_rule={
                    "type": "positional_finding",
                    "test": "roll",
                    "direction": "horizontal_geotropic",
                    "nystagmus_present": True,
                    "missing_hint": "roll_geotropic",
                },
                translations={
                    "en": "Roll test horizontal geotropic nystagmus documented",
                    "fr": "Manœuvre en rotation : nystagmus horizontal géotrope",
                    "ar": "اختبار دوران: ارتعاش أفقي جيوتروب",
                },
            ),
            CriteriaItemLaunch(
                item_code="horizontal_geotropic_pattern",
                position=2,
                evidence_rule={
                    "type": "canal_pattern_in",
                    "patterns": [
                        "horizontal_geotropic_right",
                        "horizontal_geotropic_left",
                        "horizontal_geotropic_indeterminate",
                    ],
                    "missing_hint": "canal_pattern",
                },
                translations={
                    "en": "Pattern consistent with horizontal geotropic BPPV",
                    "fr": "Profil compatible avec VPPB horizontal géotrope",
                    "ar": "نمط متسق مع دوار وضع أفقي جيوتروب",
                },
            ),
        ),
    )


def _bppv_horizontal_apogeotropic() -> CriteriaSetLaunch:
    return CriteriaSetLaunch(
        code="bppv_horizontal_apogeotropic",
        publication_year=2015,
        citation="von Brevern M et al. BPPV diagnostic criteria. J Vestib Res. 2015.",
        display_order=60,
        title={
            "en": "BPPV — horizontal apogeotropic (Bárány Society)",
            "fr": "VPPB — horizontal apogéotrope",
            "ar": "دوار الوضع الحميد — أفقي أبوجيوتروب",
        },
        items=(
            CriteriaItemLaunch(
                item_code="roll_apogeotropic",
                position=1,
                evidence_rule={
                    "type": "positional_finding",
                    "test": "roll",
                    "direction": "horizontal_apogeotropic",
                    "nystagmus_present": True,
                    "missing_hint": "roll_apogeotropic",
                },
                translations={
                    "en": "Roll test horizontal apogeotropic nystagmus documented",
                    "fr": "Rotation : nystagmus horizontal apogéotrope",
                    "ar": "اختبار دوران: ارتعاش أفقي أبوجيوتروب",
                },
            ),
            CriteriaItemLaunch(
                item_code="horizontal_apogeotropic_pattern",
                position=2,
                evidence_rule={
                    "type": "canal_pattern_in",
                    "patterns": [
                        "horizontal_apogeotropic_right",
                        "horizontal_apogeotropic_left",
                        "horizontal_apogeotropic_indeterminate",
                    ],
                    "missing_hint": "canal_pattern",
                },
                translations={
                    "en": "Pattern consistent with horizontal apogeotropic BPPV",
                    "fr": "Profil compatible avec VPPB horizontal apogéotrope",
                    "ar": "نمط متسق مع دوار وضع أفقي أبوجيوتروب",
                },
            ),
        ),
    )


def _pppd() -> CriteriaSetLaunch:
    return CriteriaSetLaunch(
        code="pppd",
        publication_year=2017,
        citation="Staab JP et al. PPPD diagnostic criteria. J Vestib Res. 2017.",
        display_order=70,
        title={
            "en": "Persistent postural-perceptual dizziness (Bárány Society)",
            "fr": "Vertige postural-perceptif persistant (Bárány)",
            "ar": "دوار وضعي-إدراكي مستمر",
        },
        items=(
            CriteriaItemLaunch(
                item_code="persistent_course",
                position=1,
                evidence_rule={
                    "type": "all_of",
                    "rules": [
                        {
                            "type": "timing_in",
                            "values": ["continuous", "recurrent"],
                            "missing_hint": "persistent_timing",
                        },
                        {
                            "type": "onset_at_least_days",
                            "minimum_days": 90,
                            "missing_hint": "duration_90_days",
                        },
                    ],
                },
                translations={
                    "en": "Persistent dizziness lasting three months or more documented",
                    "fr": "Vertiges persistants depuis au moins trois mois",
                    "ar": "دوار مستمر لمدة ثلاثة أشهر أو أكثر",
                },
            ),
            CriteriaItemLaunch(
                item_code="postural_or_visual_trigger",
                position=2,
                evidence_rule={
                    "type": "triggers_any",
                    "values": ["standing_up", "visual_motion", "head_position"],
                    "missing_hint": "postural_triggers",
                },
                translations={
                    "en": "Symptoms triggered by upright posture, active or passive motion, "
                    "or exposure to complex visual stimuli",
                    "fr": "Symptômes déclenchés par la station debout, le mouvement "
                    "ou les stimuli visuels complexes",
                    "ar": "أعراض تتفاقم بالوقوف أو الحركة أو المؤثرات البصرية المعقدة",
                },
            ),
            CriteriaItemLaunch(
                item_code="functional_impairment",
                position=3,
                evidence_rule={
                    "type": "associated_features_any",
                    "values": ["anxiety_avoidance"],
                    "missing_hint": "functional_impairment",
                },
                translations={
                    "en": "Functional impairment or avoidance behavior recorded",
                    "fr": "Gêne fonctionnelle ou évitement comportemental enregistré",
                    "ar": "ضعف وظيفي أو تجنب مسجل",
                },
            ),
            CriteriaItemLaunch(
                item_code="exclude_active_vestibular",
                position=4,
                evidence_rule={"type": "clinician_review_only"},
                translations={
                    "en": "Not attributable to another active vestibular disorder "
                    "(clinician judgment)",
                    "fr": "Non attribuable à une autre pathologie vestibulaire active",
                    "ar": "عدم إرجاعه لاضطراب دهيليزي نشط آخر (حكم سريري)",
                },
            ),
        ),
    )


def _vestibular_paroxysmia() -> CriteriaSetLaunch:
    return CriteriaSetLaunch(
        code="vestibular_paroxysmia",
        publication_year=2016,
        citation="Strupp M et al. Vestibular paroxysmia. J Vestib Res. 2016.",
        display_order=80,
        title={
            "en": "Vestibular paroxysmia (Bárány Society)",
            "fr": "Paroxysmie vestibulaire (Bárány)",
            "ar": "نشاط دهيليزي انتيابي",
        },
        items=(
            CriteriaItemLaunch(
                item_code="brief_attacks",
                position=1,
                evidence_rule={
                    "type": "timing_and_duration",
                    "timing_patterns": ["recurrent"],
                    "episode_durations": ["seconds", "under_minute"],
                    "missing_hint": "brief_attacks",
                },
                translations={
                    "en": "Recurrent short attacks of spinning or swaying documented",
                    "fr": "Crises brèves récurrentes de rotation ou oscillation",
                    "ar": "نوبات قصيرة متكررة من الدوار أو التمايل",
                },
            ),
            CriteriaItemLaunch(
                item_code="frequency_threshold",
                position=2,
                evidence_rule={"type": "clinician_review_only"},
                translations={
                    "en": "Attack frequency threshold met (typically many per day) — "
                    "clinician review",
                    "fr": "Fréquence des crises suffisante — revue clinicien",
                    "ar": "تكرار النوبات الكافي — مراجعة طبيب",
                },
            ),
            CriteriaItemLaunch(
                item_code="response_to_carbamazepine",
                position=3,
                evidence_rule={"type": "clinician_review_only"},
                translations={
                    "en": "Response to anticonvulsant therapy documented clinically",
                    "fr": "Réponse aux anticonvulsivants documentée",
                    "ar": "استجابة لمضادات الاختلاج مسجلة سريرياً",
                },
            ),
        ),
    )


def _bilateral_vestibulopathy() -> CriteriaSetLaunch:
    return CriteriaSetLaunch(
        code="bilateral_vestibulopathy",
        publication_year=2017,
        citation="Strupp M et al. Bilateral vestibulopathy. J Vestib Res. 2017.",
        display_order=90,
        title={
            "en": "Bilateral vestibulopathy (Bárány Society)",
            "fr": "Hypofonction vestibulaire bilatérale (Bárány)",
            "ar": "قصور دهيليزي ثنائي الجانب",
        },
        items=(
            CriteriaItemLaunch(
                item_code="chronic_imbalance",
                position=1,
                evidence_rule={
                    "type": "all_of",
                    "rules": [
                        {
                            "type": "character_in",
                            "values": ["imbalance", "swaying", "lightheadedness"],
                            "missing_hint": "imbalance_character",
                        },
                        {
                            "type": "onset_at_least_days",
                            "minimum_days": 90,
                            "missing_hint": "chronic_course",
                        },
                    ],
                },
                translations={
                    "en": "Chronic imbalance or unsteadiness for three months or more",
                    "fr": "Déséquilibre chronique depuis au moins trois mois",
                    "ar": "عدم توازن مزمن لثلاثة أشهر أو أكثر",
                },
            ),
            CriteriaItemLaunch(
                item_code="bilateral_hit_abnormal",
                position=2,
                evidence_rule={
                    "type": "head_impulse_bilateral_abnormal",
                    "missing_hint": "head_impulse",
                },
                translations={
                    "en": "Bilateral abnormal head impulse test (covert or overt "
                    "corrective saccades both sides)",
                    "fr": "Hyper-impulsion céphalique anormale bilatérale",
                    "ar": "اختبار دفع الرأس غير طبيعي على الجانبين",
                },
            ),
            CriteriaItemLaunch(
                item_code="vng_or_caloric",
                position=3,
                evidence_rule={"type": "clinician_review_only"},
                translations={
                    "en": "Bilateral hypofunction on caloric or rotatory chair testing "
                    "(clinician or lab review)",
                    "fr": "Hypofonction bilatérale aux épreuves caloriques ou chaise",
                    "ar": "قصور ثنائي في اختبارات الحرارة أو الكرسي الدوار",
                },
            ),
        ),
    )
