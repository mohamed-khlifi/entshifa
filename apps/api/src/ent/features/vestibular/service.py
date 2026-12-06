"""Vestibular assessment use cases (P6-01)."""

from __future__ import annotations

import hashlib
import json
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from ent.core.audit.recorder import AuditRecorder
from ent.core.context import set_clinic_id, set_user_id
from ent.core.errors.exceptions import NotFoundError
from ent.core.events.bus import get_event_bus
from ent.core.schemas.base import PageSchema, PaginationParams
from ent.core.security.principal import CurrentUser
from ent.core.utils.ids import new_ulid
from ent.engines.vestibular.summary import build_vertigo_summary
from ent.features.encounters.repository import EncounterRepository
from ent.features.patients.models import Patient
from ent.features.patients.policies import created_by_scope
from ent.features.patients.repository import PatientRepository
from ent.features.procedures.mapping import to_utc_naive
from ent.features.questionnaires.flow_repository import QuestionnaireResponseRepository
from ent.features.questionnaires.models import QuestionnaireResponse
from ent.features.questionnaires.repository import (
    InstrumentRepository,
    InstrumentVersionRepository,
)
from ent.features.users.models import User
from ent.features.vestibular.constants import CONTENT_LOCALES, DHI_INSTRUMENT_CODE
from ent.features.vestibular.events import (
    vestibular_created_event,
    vestibular_updated_event,
)
from ent.features.vestibular.exceptions import (
    VestibularAssessmentNotFoundError,
    VestibularIdempotencyMismatchError,
    VestibularVersionConflictError,
)
from ent.features.vestibular.mapping import (
    auditory_to_json,
    dhi_summary,
    summary_input_from_row,
    summary_read,
    to_assessment_read,
    to_page,
)
from ent.features.vestibular.models import (
    VestibularAssessment,
    VestibularRequestIdempotency,
)
from ent.features.vestibular.repository import (
    VestibularAssessmentRepository,
    VestibularIdempotencyRepository,
)
from ent.features.vestibular.rules import validate_history_payload
from ent.features.vestibular.schemas.requests import (
    VestibularAssessmentCreate,
    VestibularAssessmentUpdate,
)
from ent.features.vestibular.schemas.responses import VestibularAssessmentRead

WriteBody = VestibularAssessmentCreate | VestibularAssessmentUpdate


class VestibularService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._audit = AuditRecorder(session)

    async def create_assessment(
        self,
        *,
        user: CurrentUser,
        body: VestibularAssessmentCreate,
        content_locale: str,
        idempotency_key: str | None,
    ) -> VestibularAssessmentRead:
        self._bind(user)
        locale = _locale(content_locale)
        replay = await self._replay(user, idempotency_key, body)
        if replay is not None:
            return replay
        validate_history_payload(body)
        patient = await self._patient(user, body.patient_public_id)
        encounter_id = await self._encounter_id(
            user,
            body.encounter_public_id,
            patient_id=int(patient.id),
        )
        dhi_row = await self._resolve_dhi(
            user,
            patient_id=int(patient.id),
            response_public_id=body.dhi_response_public_id,
        )
        if dhi_row is None:
            dhi_row = await self._latest_dhi(user, patient_id=int(patient.id))
        summary_input = _summary_from_body(body, dhi=dhi_row)
        summary_result = build_vertigo_summary(summary_input, locale=locale)
        row = VestibularAssessment(
            public_id=new_ulid(),
            clinic_id=user.clinic_id,
            patient_id=int(patient.id),
            encounter_id=encounter_id,
            performed_at=to_utc_naive(body.performed_at),
            performed_by_id=user.user_id,
            character=body.character,
            timing_pattern=body.timing_pattern,
            episode_duration=body.episode_duration,
            first_episode_onset_date=body.first_episode_onset_date,
            current_episode_onset_date=body.current_episode_onset_date,
            triggers=list(body.triggers),
            auditory_symptoms=auditory_to_json(body.auditory_symptoms),
            neuro_symptoms=list(body.neuro_symptoms),
            migraine_features=list(body.migraine_features),
            associated_features=list(body.associated_features),
            cardiovascular_history=list(body.cardiovascular_history),
            dhi_response_id=int(dhi_row.id) if dhi_row is not None else None,
            summary_text=summary_result.value,
            summary_locale=locale,
            created_by_id=user.user_id,
            updated_by_id=user.user_id,
        )
        await self._assessments(user).add(row)
        self._audit.record_write(
            action="create",
            entity=row,
            clinic_id=user.clinic_id,
            patient_id=row.patient_id,
        )
        await self._store_idempotency(user, idempotency_key, body, row.public_id)
        await self._session.commit()
        await get_event_bus().publish(
            vestibular_created_event(
                assessment_public_id=row.public_id,
                patient_public_id=patient.public_id,
                clinic_id=user.clinic_id,
            ),
        )
        read = await self._present(
            user,
            row.public_id,
            content_locale=locale,
        )
        self._audit.record_access(
            action="get",
            entity_type="vestibular_assessment",
            clinic_id=user.clinic_id,
            entity_id=row.id,
            entity_public_id=row.public_id,
            patient_id=row.patient_id,
        )
        await self._session.commit()
        return read

    async def update_assessment(
        self,
        *,
        user: CurrentUser,
        public_id: str,
        body: VestibularAssessmentUpdate,
        content_locale: str,
    ) -> VestibularAssessmentRead:
        self._bind(user)
        locale = _locale(content_locale)
        validate_history_payload(body)
        row = await self._require(user, public_id)
        if row.version != body.version:
            raise VestibularVersionConflictError(
                server_version=row.version,
                client_version=body.version,
            )
        dhi_row = await self._resolve_dhi(
            user,
            patient_id=row.patient_id,
            response_public_id=body.dhi_response_public_id,
        )
        if dhi_row is None and body.dhi_response_public_id is None:
            dhi_row = await self._load_dhi(user, row.dhi_response_id)
        summary_input = _summary_from_body(body, dhi=dhi_row)
        summary_result = build_vertigo_summary(summary_input, locale=locale)
        row.character = body.character
        row.timing_pattern = body.timing_pattern
        row.episode_duration = body.episode_duration
        row.first_episode_onset_date = body.first_episode_onset_date
        row.current_episode_onset_date = body.current_episode_onset_date
        row.triggers = list(body.triggers)
        row.auditory_symptoms = auditory_to_json(body.auditory_symptoms)
        row.neuro_symptoms = list(body.neuro_symptoms)
        row.migraine_features = list(body.migraine_features)
        row.associated_features = list(body.associated_features)
        row.cardiovascular_history = list(body.cardiovascular_history)
        row.dhi_response_id = int(dhi_row.id) if dhi_row is not None else None
        row.summary_text = summary_result.value
        row.summary_locale = locale
        row.version = row.version + 1
        row.updated_by_id = user.user_id
        if body.performed_at is not None:
            row.performed_at = to_utc_naive(body.performed_at)
        self._audit.record_write(
            action="update",
            entity=row,
            clinic_id=user.clinic_id,
            patient_id=row.patient_id,
        )
        await self._session.commit()
        patient_row = await PatientRepository(
            self._session,
            clinic_id=user.clinic_id,
        ).get(int(row.patient_id))
        if patient_row is not None:
            await get_event_bus().publish(
                vestibular_updated_event(
                    assessment_public_id=row.public_id,
                    patient_public_id=patient_row.public_id,
                    clinic_id=user.clinic_id,
                ),
            )
        return await self._present(user, row.public_id, content_locale=locale)

    async def get_assessment(
        self,
        *,
        user: CurrentUser,
        public_id: str,
        content_locale: str,
    ) -> VestibularAssessmentRead:
        self._bind(user)
        row = await self._require(user, public_id)
        self._audit.record_access(
            action="get",
            entity_type="vestibular_assessment",
            clinic_id=user.clinic_id,
            entity_id=row.id,
            entity_public_id=row.public_id,
            patient_id=row.patient_id,
        )
        await self._session.commit()
        return await self._present(
            user,
            public_id,
            content_locale=_locale(content_locale),
        )

    async def list_for_patient(
        self,
        *,
        user: CurrentUser,
        patient_public_id: str,
        encounter_public_id: str | None,
        page: PaginationParams,
        content_locale: str,
    ) -> PageSchema[VestibularAssessmentRead]:
        self._bind(user)
        patient = await self._patient(user, patient_public_id)
        encounter_id = await self._encounter_id(
            user,
            encounter_public_id,
            patient_id=int(patient.id),
        )
        locale = _locale(content_locale)
        result = await self._assessments(user).list_for_patient(
            patient_id=int(patient.id),
            encounter_id=encounter_id,
            page=page,
        )
        items: list[VestibularAssessmentRead] = []
        for row in result.items:
            items.append(
                await self._present_row(user, row, content_locale=locale),
            )
        self._audit.record_access(
            action="list",
            entity_type="vestibular_assessment",
            clinic_id=user.clinic_id,
            patient_id=int(patient.id),
        )
        await self._session.commit()
        return to_page(result, page=page, items=items)

    async def _present(
        self,
        user: CurrentUser,
        public_id: str,
        *,
        content_locale: str,
    ) -> VestibularAssessmentRead:
        row = await self._require(user, public_id)
        return await self._present_row(user, row, content_locale=content_locale)

    async def _present_row(
        self,
        user: CurrentUser,
        row: VestibularAssessment,
        *,
        content_locale: str,
    ) -> VestibularAssessmentRead:
        patient = await PatientRepository(
            self._session,
            clinic_id=user.clinic_id,
        ).get(int(row.patient_id))
        if patient is None:
            raise VestibularAssessmentNotFoundError(public_id=row.public_id)
        encounter_public_id = None
        if row.encounter_id is not None:
            encounter = await EncounterRepository(
                self._session,
                clinic_id=user.clinic_id,
            ).get(int(row.encounter_id))
            encounter_public_id = encounter.public_id if encounter else None
        performer_public_id = await self._user_public_id(row.performed_by_id)
        dhi_row = await self._load_dhi(user, row.dhi_response_id)
        summary_input = summary_input_from_row(row, dhi=dhi_row)
        summary_result = build_vertigo_summary(summary_input, locale=content_locale)
        return to_assessment_read(
            row,
            patient_public_id=patient.public_id,
            encounter_public_id=encounter_public_id,
            performed_by_public_id=performer_public_id,
            summary=summary_read(summary_result, locale=content_locale),
            dhi=dhi_summary(dhi_row),
        )

    async def _require(
        self,
        user: CurrentUser,
        public_id: str,
    ) -> VestibularAssessment:
        row = await self._assessments(user).get_by_public_id(public_id)
        if row is None:
            raise VestibularAssessmentNotFoundError(public_id=public_id)
        return row

    async def _encounter_id(
        self,
        user: CurrentUser,
        encounter_public_id: str | None,
        *,
        patient_id: int,
    ) -> int | None:
        if encounter_public_id is None:
            return None
        encounter = await EncounterRepository(
            self._session,
            clinic_id=user.clinic_id,
        ).get_by_public_id(encounter_public_id)
        if encounter is None or int(encounter.patient_id) != patient_id:
            raise NotFoundError(resource="encounter", publicId=encounter_public_id)
        return int(encounter.id)

    async def _patient(self, user: CurrentUser, public_id: str) -> Patient:
        patient = await PatientRepository(
            self._session,
            clinic_id=user.clinic_id,
        ).get_visible(public_id, created_by_id=created_by_scope(user))
        if patient is None:
            raise NotFoundError(resource="patient", public_id=public_id)
        return patient

    async def _user_public_id(self, user_id: int) -> str:
        user_row = await self._session.get(User, user_id)
        return user_row.public_id if user_row is not None else ""

    async def _resolve_dhi(
        self,
        user: CurrentUser,
        *,
        patient_id: int,
        response_public_id: str | None,
    ) -> QuestionnaireResponse | None:
        if response_public_id is None:
            return None
        row = await QuestionnaireResponseRepository(
            self._session,
            clinic_id=user.clinic_id,
        ).get_detail(response_public_id)
        if row is None or int(row.patient_id) != patient_id:
            raise NotFoundError(
                resource="questionnaire_response", publicId=response_public_id
            )
        return row

    async def _load_dhi(
        self,
        user: CurrentUser,
        response_id: int | None,
    ) -> QuestionnaireResponse | None:
        if response_id is None:
            return None
        repo = QuestionnaireResponseRepository(
            self._session,
            clinic_id=user.clinic_id,
        )
        row = await repo.get(int(response_id))
        return row

    async def _latest_dhi(
        self,
        user: CurrentUser,
        *,
        patient_id: int,
    ) -> QuestionnaireResponse | None:
        instrument = await InstrumentRepository(
            self._session,
            clinic_id=user.clinic_id,
        ).get_by_code(DHI_INSTRUMENT_CODE)
        if instrument is None:
            return None
        version = await InstrumentVersionRepository(self._session).get_current(
            int(instrument.id),
        )
        if version is None:
            return None
        return await QuestionnaireResponseRepository(
            self._session,
            clinic_id=user.clinic_id,
        ).latest_for_patient_version(
            patient_id=patient_id,
            instrument_version_id=int(version.id),
        )

    async def _replay(
        self,
        user: CurrentUser,
        key: str | None,
        body: VestibularAssessmentCreate,
    ) -> VestibularAssessmentRead | None:
        if not key:
            return None
        existing = await VestibularIdempotencyRepository(
            self._session,
            clinic_id=user.clinic_id,
        ).get_by_key(key)
        if existing is None:
            return None
        if existing.request_hash != _hash(body):
            raise VestibularIdempotencyMismatchError()
        return await self.get_assessment(
            user=user,
            public_id=existing.resource_public_id,
            content_locale="en",
        )

    async def _store_idempotency(
        self,
        user: CurrentUser,
        key: str | None,
        body: VestibularAssessmentCreate,
        resource_public_id: str,
    ) -> None:
        if not key:
            return
        await VestibularIdempotencyRepository(
            self._session,
            clinic_id=user.clinic_id,
        ).add(
            VestibularRequestIdempotency(
                public_id=new_ulid(),
                clinic_id=user.clinic_id,
                idempotency_key=key,
                request_hash=_hash(body),
                resource_public_id=resource_public_id,
            ),
        )

    def _assessments(self, user: CurrentUser) -> VestibularAssessmentRepository:
        return VestibularAssessmentRepository(
            self._session,
            clinic_id=user.clinic_id,
        )

    def _bind(self, user: CurrentUser) -> None:
        set_user_id(user.user_id)
        set_clinic_id(user.clinic_id)


def _locale(value: str) -> str:
    return value if value in CONTENT_LOCALES else "en"


def _summary_from_body(
    body: WriteBody,
    *,
    dhi: QuestionnaireResponse | None,
) -> Any:
    from ent.engines.vestibular.types import VertigoHistorySummaryInput

    auditory_items = tuple(item.symptom for item in body.auditory_symptoms)
    return VertigoHistorySummaryInput(
        character=body.character,
        timing_pattern=body.timing_pattern,
        episode_duration=body.episode_duration,
        triggers=tuple(body.triggers),
        auditory_symptoms=auditory_items,
        neuro_symptoms=tuple(body.neuro_symptoms),
        dhi_total=dhi.total_score if dhi is not None else None,
        dhi_severity_band=dhi.severity_band if dhi is not None else None,
    )


def _hash(body: VestibularAssessmentCreate) -> str:
    raw = json.dumps(
        body.model_dump(mode="json"),
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()
