"""Shared vestibular schema fragments (break import cycles)."""

from __future__ import annotations

from pydantic import Field

from ent.core.schemas.base import CamelModel
from ent.core.schemas.common import Laterality


class AuditorySymptomWrite(CamelModel):
    symptom: str = Field(min_length=1, max_length=40)
    laterality: Laterality | None = None
