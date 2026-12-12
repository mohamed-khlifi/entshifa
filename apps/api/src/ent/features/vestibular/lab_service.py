"""Vestibular laboratory result use cases (P6-05)."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from ent.core.audit.recorder import AuditRecorder
from ent.core.context import set_clinic_id, set_user_id
from ent.core.errors.exceptions import NotFoundError, ValidationError
from ent.core.schemas.base import PageSchema, PaginationParams
from ent.core.security.principal import CurrentUser
from ent.core.utils.ids import new_ulid
from ent.features.attachments.repository import AttachmentRepository
from ent.features.audiology.mapping import to_page
from ent.features.audiology.references import AudiologyReferences
from ent.features.audiology.repository import AudiogramRepository
from ent.features.procedures.mapping import blank_to_none, to_utc_naive
from ent.features.vestibular.exceptions import (
    VestibularAssessmentNotFoundError,
    VestibularLabResultNotFoundError,
    VestibularVersionConflictError,
)
from ent.features.vestibular.lab_idempotency_util import (
    replay_lab_idempotent,
    store_lab_idempotent,
)
from ent.features.vestibular.lab_mapping import compute_lab_metrics, lab_read
from ent.features.vestibular.lab_models import VestibularLabResult
from ent.features.vestibular.lab_repository import VestibularLabResultRepository
from ent.features.vestibular.lab_settings import resolve_caloric_threshold_pct
from ent.features.vestibular.repository import VestibularAssessmentRepository
from ent.features.vestibular.schemas.lab import (
    VestibularLabResultCreate,
    VestibularLabResultRead,
    VestibularLabResultUpdate,
)


class VestibularLabService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._audit = AuditRecorder(session)
        self._audio_refs = AudiologyReferences(session)

    async def create_lab_result(
        self,
        *,
        user: CurrentUser,
        body: VestibularLabResultCreate,
        idempotency_key: str | None,
    ) -> VestibularLabResultRead:
        self._bind(user)
        replay = await replay_lab_idempotent(
            self._session,
            user,
            key=idempotency_key,
            body=body,
        )
        if replay is not None:
            return await self.get_lab_result(user=user, public_id=replay)
        patient = await self._audio_refs.patient(user, body.patient_public_id)
        encounter_id = await self._audio_refs.encounter_id(
            user,
            body.encounter_public_id,
            patient_id=int(patient.id),
        )
        assessment_id = await self._assessment_id(
            user,
            body.vestibular_assessment_public_id,
            patient_id=int(patient.id),
        )
        performed_at = body.performed_at or datetime.now(UTC).replace(tzinfo=None)
        performer_public_id = body.performed_by_public_id or user.user_public_id
        performer_id = await self._audio_refs.member_id(user, performer_public_id)
        threshold = await resolve_caloric_threshold_pct(self._session, user)
        metrics = compute_lab_metrics(
            test_type=body.test_type,
            payload=body.payload,
            caloric_threshold_pct=threshold,
        )
        audiogram_id = await self._resolve_audiogram_id(
            user,
            patient_id=int(patient.id),
            audiogram_public_id=body.audiogram_public_id,
            link_latest=body.link_latest_audiogram and body.audiogram_public_id is None,
        )
        imaging_attachment_id = await self._resolve_attachment_id(
            user,
            patient_id=int(patient.id),
            public_id=body.imaging_attachment_public_id,
        )
        row = VestibularLabResult(
            public_id=new_ulid(),
            clinic_id=user.clinic_id,
            patient_id=int(patient.id),
            encounter_id=encounter_id,
            vestibular_assessment_id=assessment_id,
            performed_at=to_utc_naive(performed_at),
            performed_by_id=performer_id,
            test_type=body.test_type,
            payload=metrics.payload,
            unilateral_weakness_pct=metrics.unilateral_weakness_pct,
            directional_preponderance_pct=metrics.directional_preponderance_pct,
            vemp_asymmetry_ratio_pct=metrics.vemp_asymmetry_ratio_pct,
            significance_threshold_pct=metrics.significance_threshold_pct,
            engine_version=metrics.engine_version,
            audiogram_id=audiogram_id,
            imaging_attachment_id=imaging_attachment_id,
            interpretation=blank_to_none(body.interpretation),
            interpretation_locale=body.interpretation_locale,
            metrics_flags=metrics.metrics_flags,
            created_by_id=user.user_id,
            updated_by_id=user.user_id,
        )
        await self._repo(user).add(row)
        await store_lab_idempotent(
            self._session,
            user,
            key=idempotency_key,
            body=body,
            resource_public_id=row.public_id,
        )
        await self._session.commit()
        return await self.get_lab_result(user=user, public_id=row.public_id)

    async def get_lab_result(
        self,
        *,
        user: CurrentUser,
        public_id: str,
    ) -> VestibularLabResultRead:
        self._bind(user)
        row = await self._require(user, public_id)
        self._audit.record_access(
            action="get",
            entity_type="vestibular_lab_result",
            clinic_id=user.clinic_id,
            entity_id=int(row.id),
            entity_public_id=row.public_id,
            patient_id=int(row.patient_id),
        )
        await self._session.commit()
        loaded = await self._repo(user).get_detail(public_id)
        if loaded is None:
            raise VestibularLabResultNotFoundError(public_id=public_id)
        return lab_read(loaded)

    async def list_lab_results(
        self,
        *,
        user: CurrentUser,
        patient_public_id: str,
        page: PaginationParams,
        encounter_public_id: str | None = None,
        test_type: str | None = None,
    ) -> PageSchema[VestibularLabResultRead]:
        self._bind(user)
        patient = await self._audio_refs.patient(user, patient_public_id)
        encounter_id = await self._audio_refs.encounter_id(
            user,
            encounter_public_id,
            patient_id=int(patient.id),
        )
        result = await self._repo(user).list_for_patient(
            page,
            patient_id=int(patient.id),
            encounter_id=encounter_id,
            test_type=test_type,
        )
        items = [lab_read(row) for row in result.items]
        self._audit.record_access(
            action="list",
            entity_type="vestibular_lab_result",
            clinic_id=user.clinic_id,
            patient_id=int(patient.id),
        )
        await self._session.commit()
        return to_page(
            items,
            total=result.total,
            limit=result.limit,
            offset=result.offset,
        )

    async def update_lab_result(
        self,
        *,
        user: CurrentUser,
        public_id: str,
        body: VestibularLabResultUpdate,
    ) -> VestibularLabResultRead:
        self._bind(user)
        row = await self._require(user, public_id)
        self._check_version(row, body.version)
        if body.encounter_public_id is not None:
            row.encounter_id = await self._audio_refs.encounter_id(
                user,
                body.encounter_public_id,
                patient_id=int(row.patient_id),
            )
        if "vestibular_assessment_public_id" in body.model_fields_set:
            row.vestibular_assessment_id = await self._assessment_id(
                user,
                body.vestibular_assessment_public_id,
                patient_id=int(row.patient_id),
            )
        if body.performed_at is not None:
            row.performed_at = to_utc_naive(body.performed_at)
        if body.performed_by_public_id is not None:
            row.performed_by_id = await self._audio_refs.member_id(
                user,
                body.performed_by_public_id,
            )
        if "audiogram_public_id" in body.model_fields_set:
            row.audiogram_id = await self._resolve_audiogram_id(
                user,
                patient_id=int(row.patient_id),
                audiogram_public_id=body.audiogram_public_id,
                link_latest=False,
            )
        if "imaging_attachment_public_id" in body.model_fields_set:
            row.imaging_attachment_id = await self._resolve_attachment_id(
                user,
                patient_id=int(row.patient_id),
                public_id=body.imaging_attachment_public_id,
            )
        if "interpretation" in body.model_fields_set:
            row.interpretation = blank_to_none(body.interpretation)
        if "interpretation_locale" in body.model_fields_set:
            row.interpretation_locale = body.interpretation_locale
        if body.payload is not None:
            threshold = await resolve_caloric_threshold_pct(self._session, user)
            metrics = compute_lab_metrics(
                test_type=row.test_type,  # type: ignore[arg-type]
                payload=body.payload,
                caloric_threshold_pct=threshold,
            )
            row.payload = metrics.payload
            row.unilateral_weakness_pct = metrics.unilateral_weakness_pct
            row.directional_preponderance_pct = metrics.directional_preponderance_pct
            row.vemp_asymmetry_ratio_pct = metrics.vemp_asymmetry_ratio_pct
            row.significance_threshold_pct = metrics.significance_threshold_pct
            row.engine_version = metrics.engine_version
            row.metrics_flags = metrics.metrics_flags
        row.updated_by_id = user.user_id
        row.version = int(row.version) + 1
        await self._session.commit()
        return await self.get_lab_result(user=user, public_id=row.public_id)

    async def _require(
        self,
        user: CurrentUser,
        public_id: str,
    ) -> VestibularLabResult:
        row = await self._repo(user).get_detail(public_id)
        if row is None:
            raise VestibularLabResultNotFoundError(public_id=public_id)
        return row

    async def _assessment_id(
        self,
        user: CurrentUser,
        public_id: str | None,
        *,
        patient_id: int,
    ) -> int | None:
        if public_id is None:
            return None
        row = await VestibularAssessmentRepository(
            self._session,
            clinic_id=user.clinic_id,
        ).get_by_public_id(public_id)
        if row is None:
            raise VestibularAssessmentNotFoundError(public_id=public_id)
        if int(row.patient_id) != patient_id:
            raise ValidationError(reason="assessment_patient", assessmentId=public_id)
        return int(row.id)

    async def _resolve_audiogram_id(
        self,
        user: CurrentUser,
        *,
        patient_id: int,
        audiogram_public_id: str | None,
        link_latest: bool,
    ) -> int | None:
        if audiogram_public_id is not None:
            row = await self._audio_refs.baseline_audiogram(
                user,
                audiogram_public_id,
                patient_id=patient_id,
            )
            return int(row.id) if row is not None else None
        if not link_latest:
            return None
        page = PaginationParams(limit=1, offset=0)
        listing = await AudiogramRepository(
            self._session,
            clinic_id=user.clinic_id,
        ).list_audiograms(page, patient_id=patient_id)
        if not listing.items:
            return None
        return int(listing.items[0].id)

    async def _resolve_attachment_id(
        self,
        user: CurrentUser,
        *,
        patient_id: int,
        public_id: str | None,
    ) -> int | None:
        if public_id is None:
            return None
        attachment = await AttachmentRepository(
            self._session,
            clinic_id=user.clinic_id,
        ).get_by_public_id_with_variants(public_id)
        if attachment is None:
            raise NotFoundError(resource="attachment", publicId=public_id)
        if attachment.patient_id is None or int(attachment.patient_id) != patient_id:
            raise ValidationError(reason="attachment_patient", attachmentId=public_id)
        return int(attachment.id)

    def _repo(self, user: CurrentUser) -> VestibularLabResultRepository:
        return VestibularLabResultRepository(
            self._session,
            clinic_id=user.clinic_id,
        )

    def _bind(self, user: CurrentUser) -> None:
        set_user_id(user.user_id)
        set_clinic_id(user.clinic_id)

    @staticmethod
    def _check_version(row: VestibularLabResult, client_version: int) -> None:
        server_version = int(row.version)
        if client_version != server_version:
            raise VestibularVersionConflictError(
                server_version=server_version,
                client_version=client_version,
            )
