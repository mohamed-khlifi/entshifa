"""P6-04 criteria checklists integration."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select

from ent.core.db.session import get_session_factory
from ent.core.utils.ids import new_ulid
from ent.features.clinics.models import Clinic
from ent.main import create_app
from ent.seeds.identity import ensure_role, ensure_user_with_role
from ent.seeds.terminology import seed_terminology
from ent.seeds.vestibular_criteria import seed_vestibular_criteria
from ent.settings import get_settings
from tests.support.clinic_seed import seed_clinic_admin_fixtures


@pytest.mark.integration
@pytest.mark.asyncio
async def test_criteria_checklists_endpoint_and_tenant_isolation() -> None:
    app = create_app(settings=get_settings())
    factory = get_session_factory()
    suffix = new_ulid()[:6].lower()
    async with factory() as session:
        try:
            fixtures = await seed_clinic_admin_fixtures(session)
            other_clinic = await session.scalar(
                select(Clinic).where(
                    Clinic.public_id == fixtures["other_clinic_public_id"],
                ),
            )
            assert other_clinic is not None
            other_role = await ensure_role(
                session,
                clinic=other_clinic,
                code="clinic_admin",
                name_key="role.clinic_admin",
            )
            other_admin = await ensure_user_with_role(
                session,
                clinic=other_clinic,
                role=other_role,
                email=f"criteria-other+{suffix}@test.entshifa.local",
                first_name="Other",
                last_name="Admin",
                password=fixtures["password"],
            )
            await seed_terminology(session)
            await seed_vestibular_criteria(session)
            await session.commit()
            other_admin_email = other_admin.email
        except Exception as exc:
            pytest.skip(f"Database not ready: {exc}")

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        login = await client.post(
            "/api/v1/auth/login",
            json={
                "email": fixtures["admin_email"],
                "password": fixtures["password"],
            },
        )
        if login.status_code != 200:
            pytest.skip("Login failed against database")
        headers = {
            "Authorization": f"Bearer {login.json()['accessToken']}",
            "Accept-Language": "en",
        }
        patient = await client.post(
            "/api/v1/patients",
            headers={**headers, "Idempotency-Key": new_ulid()},
            json={
                "firstName": "Criteria",
                "lastName": f"Check{suffix}",
                "birthDate": "1980-04-02",
                "sex": "female",
                "preferredLocale": "en",
            },
        )
        assert patient.status_code == 201, patient.text
        patient_id = patient.json()["publicId"]
        created = await client.post(
            "/api/v1/vestibular-assessments",
            headers={**headers, "Idempotency-Key": new_ulid()},
            json={
                "patientPublicId": patient_id,
                "performedAt": datetime(2026, 6, 15, 9, 0, tzinfo=UTC).isoformat(),
                "character": "spinning",
                "timingPattern": "recurrent",
                "episodeDuration": "seconds",
                "triggers": ["head_position"],
                "auditorySymptoms": [],
                "neuroSymptoms": [],
                "migraineFeatures": [],
                "associatedFeatures": [],
                "cardiovascularHistory": [],
            },
        )
        assert created.status_code == 201, created.text
        assessment_id = created.json()["publicId"]

        checklists = await client.get(
            f"/api/v1/vestibular-assessments/{assessment_id}/criteria-checklists",
            headers=headers,
        )
        assert checklists.status_code == 200, checklists.text
        body = checklists.json()
        assert body["assessmentId"] == assessment_id
        assert len(body["checklists"]) == 9
        bppv = next(c for c in body["checklists"] if c["code"] == "bppv_posterior")
        documented = {item["itemCode"]: item["status"] for item in bppv["items"]}
        assert documented["positional_vertigo"] == "documented"

        fr_headers = {**headers, "Accept-Language": "fr"}
        french = await client.get(
            f"/api/v1/vestibular-assessments/{assessment_id}/criteria-checklists",
            headers=fr_headers,
        )
        assert french.status_code == 200
        fr_bppv = next(
            c for c in french.json()["checklists"] if c["code"] == "bppv_posterior"
        )
        assert "VPPB" in fr_bppv["title"]

        other_login = await client.post(
            "/api/v1/auth/login",
            json={
                "email": other_admin_email,
                "password": fixtures["password"],
            },
        )
        assert other_login.status_code == 200
        other_headers = {
            "Authorization": f"Bearer {other_login.json()['accessToken']}",
            "Accept-Language": "en",
        }
        isolated = await client.get(
            f"/api/v1/vestibular-assessments/{assessment_id}/criteria-checklists",
            headers=other_headers,
        )
        assert isolated.status_code == 404
