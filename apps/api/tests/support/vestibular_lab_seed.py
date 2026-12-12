"""Fixtures for vestibular lab integration when migrations are behind locally."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ent.features.clinics.models import Setting


async def ensure_caloric_system_setting(session: AsyncSession) -> None:
    existing = await session.scalar(
        select(Setting).where(
            Setting.key == "caloric_significance_threshold_pct",
            Setting.clinic_id.is_(None),
            Setting.user_id.is_(None),
        ),
    )
    if existing is not None:
        return
    session.add(
        Setting(
            public_id="01JP1A00000000000000000009",
            clinic_id=None,
            user_id=None,
            key="caloric_significance_threshold_pct",
            value={"threshold_pct": 25},
            version=1,
        ),
    )
