"""Tenant-scoped vestibular assessment queries."""

from __future__ import annotations

from sqlalchemy import func, select

from ent.core.repository.base import BaseRepository
from ent.core.repository.pagination import Page, normalize_pagination
from ent.core.schemas.base import PaginationParams
from ent.features.vestibular.models import (
    PositionalTest,
    VestibularAssessment,
    VestibularRequestIdempotency,
)


class VestibularAssessmentRepository(BaseRepository[VestibularAssessment]):
    model = VestibularAssessment

    async def list_for_patient(
        self,
        *,
        patient_id: int,
        encounter_id: int | None,
        page: PaginationParams | None,
    ) -> Page[VestibularAssessment]:
        resolved = normalize_pagination(page)
        stmt = (
            self._base_query()
            .where(VestibularAssessment.patient_id == patient_id)
            .order_by(VestibularAssessment.performed_at.desc())
        )
        if encounter_id is not None:
            stmt = stmt.where(VestibularAssessment.encounter_id == encounter_id)
        total_stmt = select(func.count()).select_from(stmt.subquery())
        total = int(await self.session.scalar(total_stmt) or 0)
        rows = list(
            await self.session.scalars(
                stmt.limit(resolved.limit).offset(resolved.offset),
            ),
        )
        return Page(
            items=rows,
            total=total,
            limit=resolved.limit,
            offset=resolved.offset,
        )

    async def get_by_public_id(self, public_id: str) -> VestibularAssessment | None:
        result = await self.session.execute(
            self._base_query().where(VestibularAssessment.public_id == public_id),
        )
        return result.scalar_one_or_none()


class VestibularIdempotencyRepository(BaseRepository[VestibularRequestIdempotency]):
    model = VestibularRequestIdempotency

    async def get_by_key(self, key: str) -> VestibularRequestIdempotency | None:
        result = await self.session.execute(
            self._base_query().where(
                VestibularRequestIdempotency.idempotency_key == key,
            ),
        )
        return result.scalar_one_or_none()


class PositionalTestRepository(BaseRepository[PositionalTest]):
    model = PositionalTest

    async def list_for_assessment(self, assessment_id: int) -> list[PositionalTest]:
        result = await self.session.execute(
            self._base_query()
            .where(PositionalTest.vestibular_assessment_id == assessment_id)
            .order_by(PositionalTest.test, PositionalTest.side_tested),
        )
        return list(result.scalars().all())
