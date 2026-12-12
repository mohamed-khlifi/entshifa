"""Tenant-scoped vestibular assessment queries."""

from __future__ import annotations

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ent.core.repository.base import BaseRepository
from ent.core.repository.pagination import Page, normalize_pagination
from ent.core.schemas.base import PaginationParams
from ent.features.vestibular.criteria_models import (
    VestibularCriteriaItem,
    VestibularCriteriaSet,
)
from ent.features.vestibular.models import (
    PositionalTest,
    VestibularAssessment,
    VestibularRequestIdempotency,
)

_CRITERIA_LOAD = (
    selectinload(VestibularCriteriaSet.items).selectinload(
        VestibularCriteriaItem.translations,
    ),
    selectinload(VestibularCriteriaSet.translations),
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


class VestibularCriteriaRepository:
    """Loads effective Bárány criteria sets for a clinic (system + overrides)."""

    def __init__(self, session: AsyncSession, clinic_id: int) -> None:
        self.session = session
        self.clinic_id = clinic_id

    async def list_current_sets(self) -> list[VestibularCriteriaSet]:
        stmt = (
            select(VestibularCriteriaSet)
            .where(
                VestibularCriteriaSet.deleted_at.is_(None),
                VestibularCriteriaSet.is_current.is_(True),
                or_(
                    VestibularCriteriaSet.clinic_id.is_(None),
                    VestibularCriteriaSet.clinic_id == self.clinic_id,
                ),
            )
            .options(*_CRITERIA_LOAD)
            .order_by(VestibularCriteriaSet.display_order)
        )
        rows = list((await self.session.scalars(stmt)).unique().all())
        by_code: dict[str, VestibularCriteriaSet] = {}
        for row in rows:
            current = by_code.get(row.code)
            if current is None:
                by_code[row.code] = row
            elif row.clinic_id is not None and current.clinic_id is None:
                by_code[row.code] = row
        return sorted(by_code.values(), key=lambda item: item.display_order)


class PositionalTestRepository(BaseRepository[PositionalTest]):
    model = PositionalTest

    async def list_for_assessment(self, assessment_id: int) -> list[PositionalTest]:
        result = await self.session.execute(
            self._base_query()
            .where(PositionalTest.vestibular_assessment_id == assessment_id)
            .order_by(PositionalTest.test, PositionalTest.side_tested),
        )
        return list(result.scalars().all())
