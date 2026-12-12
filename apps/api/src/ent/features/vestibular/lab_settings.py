"""Clinic settings for vestibular laboratory interpretation."""

from __future__ import annotations

from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from ent.core.security.principal import CurrentUser
from ent.features.clinics.resolver import SettingResolver
from ent.features.clinics.setting_keys import (
    CaloricThresholdValue,
    ClinicalSettingKey,
)


async def resolve_caloric_threshold_pct(
    session: AsyncSession,
    user: CurrentUser,
) -> Decimal:
    resolver = SettingResolver(session)
    resolved = await resolver.resolve(
        key=ClinicalSettingKey.CALORIC_SIGNIFICANCE_THRESHOLD_PCT.value,
        clinic_id=user.clinic_id,
        user_id=user.user_id,
    )
    parsed = CaloricThresholdValue.model_validate(resolved.value)
    return parsed.threshold_pct
