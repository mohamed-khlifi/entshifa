"""Vestibular laboratory result HTTP routes (P6-05)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Header, Query, status

from ent.core.schemas.base import PageSchema, PaginationParams
from ent.core.security.permissions import Permission
from ent.core.security.principal import CurrentUser
from ent.features.auth.dependencies import require
from ent.features.vestibular.dependencies import get_vestibular_lab_service
from ent.features.vestibular.lab_service import VestibularLabService
from ent.features.vestibular.schemas.lab import (
    VestibularLabResultCreate,
    VestibularLabResultRead,
    VestibularLabResultUpdate,
)

router = APIRouter(tags=["vestibular"])


def _page(limit: int, offset: int) -> PaginationParams:
    return PaginationParams(limit=limit, offset=offset)


def _idempotency_key(
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> str | None:
    if idempotency_key is None:
        return None
    return idempotency_key[:80]


@router.post(
    "/api/v1/vestibular-lab-results",
    response_model=VestibularLabResultRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_vestibular_lab_result(
    body: VestibularLabResultCreate,
    user: CurrentUser = Depends(require(Permission.ENCOUNTER_WRITE)),
    service: VestibularLabService = Depends(get_vestibular_lab_service),
    idempotency_key: str | None = Depends(_idempotency_key),
) -> VestibularLabResultRead:
    return await service.create_lab_result(
        user=user,
        body=body,
        idempotency_key=idempotency_key,
    )


@router.get(
    "/api/v1/patients/{patient_id}/vestibular-lab-results",
    response_model=PageSchema[VestibularLabResultRead],
)
async def list_vestibular_lab_results(
    patient_id: str,
    encounter_id: str | None = Query(default=None),
    test_type: str | None = Query(default=None),
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    user: CurrentUser = Depends(require(Permission.PATIENT_READ_CLINIC)),
    service: VestibularLabService = Depends(get_vestibular_lab_service),
) -> PageSchema[VestibularLabResultRead]:
    return await service.list_lab_results(
        user=user,
        patient_public_id=patient_id,
        page=_page(limit, offset),
        encounter_public_id=encounter_id,
        test_type=test_type,
    )


@router.get(
    "/api/v1/vestibular-lab-results/{result_id}",
    response_model=VestibularLabResultRead,
)
async def get_vestibular_lab_result(
    result_id: str,
    user: CurrentUser = Depends(require(Permission.PATIENT_READ_CLINIC)),
    service: VestibularLabService = Depends(get_vestibular_lab_service),
) -> VestibularLabResultRead:
    return await service.get_lab_result(user=user, public_id=result_id)


@router.patch(
    "/api/v1/vestibular-lab-results/{result_id}",
    response_model=VestibularLabResultRead,
)
async def update_vestibular_lab_result(
    result_id: str,
    body: VestibularLabResultUpdate,
    user: CurrentUser = Depends(require(Permission.ENCOUNTER_WRITE)),
    service: VestibularLabService = Depends(get_vestibular_lab_service),
) -> VestibularLabResultRead:
    return await service.update_lab_result(
        user=user,
        public_id=result_id,
        body=body,
    )
