"""Tenant-scoped vestibular laboratory result queries."""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from ent.core.repository.base import BaseRepository
from ent.core.repository.pagination import Page, apply_pagination, normalize_pagination
from ent.core.schemas.base import PaginationParams
from ent.features.vestibular.lab_models import VestibularLabResult

_LOAD = (
    selectinload(VestibularLabResult.patient),
    selectinload(VestibularLabResult.encounter),
    selectinload(VestibularLabResult.vestibular_assessment),
    selectinload(VestibularLabResult.performed_by),
    selectinload(VestibularLabResult.audiogram),
    selectinload(VestibularLabResult.imaging_attachment),
)


class VestibularLabResultRepository(BaseRepository[VestibularLabResult]):
    model = VestibularLabResult

    async def get_detail(self, public_id: str) -> VestibularLabResult | None:
        result = await self.session.scalars(
            self._base_query()
            .where(VestibularLabResult.public_id == public_id)
            .options(*_LOAD),
        )
        return result.one_or_none()

    async def list_for_patient(
        self,
        page: PaginationParams,
        *,
        patient_id: int,
        encounter_id: int | None = None,
        test_type: str | None = None,
    ) -> Page[VestibularLabResult]:
        resolved = normalize_pagination(page)
        filtered = self._base_query().where(
            VestibularLabResult.patient_id == patient_id
        )
        if encounter_id is not None:
            filtered = filtered.where(VestibularLabResult.encounter_id == encounter_id)
        if test_type is not None:
            filtered = filtered.where(VestibularLabResult.test_type == test_type)
        total_value = (
            await self.session.execute(
                select(func.count()).select_from(filtered.subquery()),
            )
        ).scalar_one()
        rows = list(
            (
                await self.session.scalars(
                    apply_pagination(
                        filtered.options(*_LOAD).order_by(
                            VestibularLabResult.performed_at.is_(None),
                            VestibularLabResult.performed_at.desc(),
                            VestibularLabResult.id.desc(),
                        ),
                        resolved,
                    ),
                )
            ).all(),
        )
        return Page(
            items=rows,
            total=int(total_value or 0),
            limit=resolved.limit,
            offset=resolved.offset,
        )
