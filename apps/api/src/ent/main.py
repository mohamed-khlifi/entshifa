"""FastAPI application factory."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from ent.core.audit.hooks import install_audit_listeners
from ent.core.audit.middleware import RequestContextMiddleware
from ent.core.db.session import dispose_engine
from ent.core.errors.handlers import register_exception_handlers
from ent.features.attachments.router import router as attachments_router
from ent.features.audiology.router import router as audiology_router
from ent.features.auth.router import router as auth_router
from ent.features.calculators.router import router as calculators_router
from ent.features.clinics.router import router as clinics_router
from ent.features.diagnoses.router import router as diagnoses_router
from ent.features.documents.router import router as documents_router
from ent.features.encounters.router import router as encounters_router
from ent.features.encounters.templates.router import (
    router as encounter_templates_router,
)
from ent.features.endoscopy.router import router as endoscopy_router
from ent.features.health.router import router as health_router
from ent.features.laryngoscopy.router import router as laryngoscopy_router
from ent.features.narrative.router import router as narrative_router
from ent.features.observations.router import router as observations_router
from ent.features.office_procedures.router import router as office_procedures_router
from ent.features.otology.router import router as otology_router
from ent.features.patients.router import router as patients_router
from ent.features.prescriptions.router import router as prescriptions_router
from ent.features.procedures.router import router as procedures_router
from ent.features.questionnaires.flow_router import router as questionnaire_flow_router
from ent.features.questionnaires.public_router import (
    router as questionnaire_public_router,
)
from ent.features.questionnaires.router import router as questionnaires_router
from ent.features.recalls.router import router as recalls_router
from ent.features.scheduling.router import router as scheduling_router
from ent.features.terminology.router import router as terminology_router
from ent.features.users.router import router as users_router
from ent.features.vestibular.router import router as vestibular_router
from ent.integrations.redis import close_redis
from ent.jobs.wiring import wire_event_handlers
from ent.settings import Settings, load_settings


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    install_audit_listeners()
    wire_event_handlers()
    yield
    await dispose_engine()
    await close_redis()


def create_app(settings: Settings | None = None) -> FastAPI:
    install_audit_listeners()
    wire_event_handlers()
    resolved = settings or load_settings()
    app = FastAPI(
        title="EntShifa API",
        version="0.0.0",
        lifespan=lifespan,
    )
    app.state.settings = resolved

    # Starlette runs last-added middleware outermost; CORS should wrap responses.
    app.add_middleware(RequestContextMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=resolved.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)

    app.include_router(health_router)
    app.include_router(auth_router)
    app.include_router(clinics_router)
    app.include_router(users_router)
    app.include_router(terminology_router)
    app.include_router(patients_router)
    app.include_router(scheduling_router)
    app.include_router(attachments_router)
    app.include_router(documents_router)
    app.include_router(observations_router)
    app.include_router(narrative_router)
    app.include_router(encounters_router)
    app.include_router(encounter_templates_router)
    app.include_router(diagnoses_router)
    app.include_router(prescriptions_router)
    app.include_router(recalls_router)
    app.include_router(audiology_router)
    app.include_router(procedures_router)
    app.include_router(endoscopy_router)
    app.include_router(laryngoscopy_router)
    app.include_router(otology_router)
    app.include_router(office_procedures_router)
    app.include_router(calculators_router)
    app.include_router(questionnaires_router)
    app.include_router(questionnaire_flow_router)
    app.include_router(questionnaire_public_router)
    app.include_router(vestibular_router)
    return app
