"""Structured vertigo history endpoints (P6-01)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Header, Query, status

from ent.core.schemas.base import PageSchema, PaginationParams
from ent.core.security.permissions import Permission
from ent.core.security.principal import CurrentUser
from ent.features.auth.dependencies import require
from ent.features.vestibular.dependencies import (
    get_content_locale,
    get_vestibular_service,
)
from ent.features.vestibular.lab_router import router as vestibular_lab_router
from ent.features.vestibular.schemas.exam import (
    CanalPatternConfirm,
    VestibularExamUpdate,
)
from ent.features.vestibular.schemas.requests import (
    VestibularAssessmentCreate,
    VestibularAssessmentUpdate,
)
from ent.features.vestibular.schemas.responses import (
    CriteriaChecklistsResponse,
    VestibularAssessmentRead,
)
from ent.features.vestibular.service import VestibularService

router = APIRouter(tags=["vestibular"])
router.include_router(vestibular_lab_router)


def _page(limit: int, offset: int) -> PaginationParams:
    return PaginationParams(limit=limit, offset=offset)


def _idempotency_key(
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> str | None:
    if idempotency_key is None:
        return None
    return idempotency_key[:80]


@router.post(
    "/api/v1/vestibular-assessments",
    response_model=VestibularAssessmentRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_vestibular_assessment(
    body: VestibularAssessmentCreate,
    user: CurrentUser = Depends(require(Permission.ENCOUNTER_WRITE)),
    service: VestibularService = Depends(get_vestibular_service),
    content_locale: str = Depends(get_content_locale),
    idempotency_key: str | None = Depends(_idempotency_key),
) -> VestibularAssessmentRead:
    return await service.create_assessment(
        user=user,
        body=body,
        content_locale=content_locale,
        idempotency_key=idempotency_key,
    )


@router.get(
    "/api/v1/patients/{patient_id}/vestibular-assessments",
    response_model=PageSchema[VestibularAssessmentRead],
)
async def list_vestibular_assessments(
    patient_id: str,
    encounter_id: str | None = Query(default=None),
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    user: CurrentUser = Depends(require(Permission.PATIENT_READ_CLINIC)),
    service: VestibularService = Depends(get_vestibular_service),
    content_locale: str = Depends(get_content_locale),
) -> PageSchema[VestibularAssessmentRead]:
    return await service.list_for_patient(
        user=user,
        patient_public_id=patient_id,
        encounter_public_id=encounter_id,
        page=_page(limit, offset),
        content_locale=content_locale,
    )


@router.get(
    "/api/v1/vestibular-assessments/{assessment_id}",
    response_model=VestibularAssessmentRead,
)
async def get_vestibular_assessment(
    assessment_id: str,
    user: CurrentUser = Depends(require(Permission.PATIENT_READ_CLINIC)),
    service: VestibularService = Depends(get_vestibular_service),
    content_locale: str = Depends(get_content_locale),
) -> VestibularAssessmentRead:
    return await service.get_assessment(
        user=user,
        public_id=assessment_id,
        content_locale=content_locale,
    )


@router.patch(
    "/api/v1/vestibular-assessments/{assessment_id}",
    response_model=VestibularAssessmentRead,
)
async def update_vestibular_assessment(
    assessment_id: str,
    body: VestibularAssessmentUpdate,
    user: CurrentUser = Depends(require(Permission.ENCOUNTER_WRITE)),
    service: VestibularService = Depends(get_vestibular_service),
    content_locale: str = Depends(get_content_locale),
) -> VestibularAssessmentRead:
    return await service.update_assessment(
        user=user,
        public_id=assessment_id,
        body=body,
        content_locale=content_locale,
    )


@router.post(
    "/api/v1/vestibular-assessments/{assessment_id}/canal-pattern/confirm",
    response_model=VestibularAssessmentRead,
)
async def confirm_vestibular_canal_pattern(
    assessment_id: str,
    body: CanalPatternConfirm,
    user: CurrentUser = Depends(require(Permission.ENCOUNTER_WRITE)),
    service: VestibularService = Depends(get_vestibular_service),
    content_locale: str = Depends(get_content_locale),
) -> VestibularAssessmentRead:
    return await service.confirm_canal_pattern(
        user=user,
        public_id=assessment_id,
        body=body,
        content_locale=content_locale,
    )


@router.get(
    "/api/v1/vestibular-assessments/{assessment_id}/criteria-checklists",
    response_model=CriteriaChecklistsResponse,
)
async def get_vestibular_criteria_checklists(
    assessment_id: str,
    user: CurrentUser = Depends(require(Permission.PATIENT_READ_CLINIC)),
    service: VestibularService = Depends(get_vestibular_service),
    content_locale: str = Depends(get_content_locale),
) -> CriteriaChecklistsResponse:
    return await service.get_criteria_checklists(
        user=user,
        public_id=assessment_id,
        content_locale=content_locale,
    )


@router.patch(
    "/api/v1/vestibular-assessments/{assessment_id}/exam",
    response_model=VestibularAssessmentRead,
)
async def update_vestibular_exam(
    assessment_id: str,
    body: VestibularExamUpdate,
    user: CurrentUser = Depends(require(Permission.ENCOUNTER_WRITE)),
    service: VestibularService = Depends(get_vestibular_service),
    content_locale: str = Depends(get_content_locale),
) -> VestibularAssessmentRead:
    return await service.update_exam(
        user=user,
        public_id=assessment_id,
        body=body,
        content_locale=content_locale,
    )
