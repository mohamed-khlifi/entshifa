"""Bedside exam write models (P6-02). Separate from history updates."""

from __future__ import annotations

from pydantic import Field

from ent.core.schemas.base import CamelModel


class GazeNystagmusWrite(CamelModel):
    direction: str
    present: bool


class OrthostaticBpWrite(CamelModel):
    systolic_supine_mmhg: int | None = Field(default=None, ge=40, le=300)
    diastolic_supine_mmhg: int | None = Field(default=None, ge=20, le=200)
    systolic_standing_mmhg: int | None = Field(default=None, ge=40, le=300)
    diastolic_standing_mmhg: int | None = Field(default=None, ge=20, le=200)


class PositionalTestWrite(CamelModel):
    test: str
    side_tested: str
    nystagmus_present: bool
    direction: str | None = None
    latency_s: int | None = Field(default=None, ge=0, le=180)
    duration_s: int | None = Field(default=None, ge=0, le=600)
    fatigable: bool | None = None
    reversal_on_sitting: bool | None = None
    symptoms: str | None = None


class VestibularExamUpdate(CamelModel):
    version: int = Field(ge=1)
    spontaneous_nystagmus_present: str | None = None
    spontaneous_nystagmus_direction: str | None = None
    spontaneous_beating_direction: str | None = None
    fixation_removed: str | None = None
    nystagmus_degree: str | None = None
    gaze_nystagmus: list[GazeNystagmusWrite] = Field(default_factory=list)
    hit_right: str | None = None
    hit_left: str | None = None
    skew: str | None = None
    head_shaking: str | None = None
    romberg_eyes_open: str | None = None
    romberg_eyes_closed: str | None = None
    romberg_sharpened: str | None = None
    gait_tandem: str | None = None
    fukuda: str | None = None
    unterberger: str | None = None
    cerebellar_signs: list[str] = Field(default_factory=list)
    dix_hallpike_neck_contraindication: bool | None = None
    fistula_test: str | None = None
    orthostatic_bp: OrthostaticBpWrite | None = None
    positional_tests: list[PositionalTestWrite] = Field(default_factory=list)
    roll_stronger_side: str | None = None


class CanalPatternConfirm(CamelModel):
    version: int = Field(ge=1)
    confirmed_pattern: str
