"""P6-05 vestibular laboratory results integration."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select

from ent.core.db.session import get_session_factory
from ent.core.utils.ids import new_ulid
from ent.features.clinics.models import Clinic
from ent.main import create_app
from ent.seeds.terminology import seed_terminology
from ent.settings import get_settings
from tests.support.auth_seed import ensure_role, ensure_user_with_role
from tests.support.clinic_seed import seed_clinic_admin_fixtures
from tests.support.vestibular_lab_seed import ensure_caloric_system_setting


def _caloric_payload() -> dict[str, object]:
    return {
        "rightWarmSpv": 20,
        "rightCoolSpv": 10,
        "leftWarmSpv": 5,
        "leftCoolSpv": 5,
    }


@pytest.mark.integration
@pytest.mark.asyncio
async def test_caloric_create_list_threshold_and_tenant_404() -> None:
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
                email=f"vest-lab-other+{suffix}@test.entshifa.local",
                first_name="Other",
                last_name="Admin",
                password=fixtures["password"],
            )
            await seed_terminology(session)
            await ensure_caloric_system_setting(session)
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
        headers = {"Authorization": f"Bearer {login.json()['accessToken']}"}

        patient = await client.post(
            "/api/v1/patients",
            headers={**headers, "Idempotency-Key": new_ulid()},
            json={
                "firstName": "Lab",
                "lastName": f"Vest{suffix}",
                "birthDate": "1984-06-01",
                "sex": "female",
                "preferredLocale": "en",
            },
        )
        assert patient.status_code == 201, patient.text
        patient_id = patient.json()["publicId"]

        key = new_ulid()
        created = await client.post(
            "/api/v1/vestibular-lab-results",
            headers={**headers, "Idempotency-Key": key},
            json={
                "patientPublicId": patient_id,
                "performedAt": datetime(2026, 8, 1, 10, 0, tzinfo=UTC).isoformat(),
                "testType": "caloric",
                "payload": _caloric_payload(),
                "linkLatestAudiogram": False,
            },
        )
        assert created.status_code == 201, created.text
        body = created.json()
        assert body["testType"] == "caloric"
        assert float(body["unilateralWeaknessPct"]) == 50.0
        assert float(body["significanceThresholdPct"]) == 25.0
        result_id = body["publicId"]

        replay = await client.post(
            "/api/v1/vestibular-lab-results",
            headers={**headers, "Idempotency-Key": key},
            json={
                "patientPublicId": patient_id,
                "performedAt": datetime(2026, 8, 1, 10, 0, tzinfo=UTC).isoformat(),
                "testType": "caloric",
                "payload": _caloric_payload(),
                "linkLatestAudiogram": False,
            },
        )
        assert replay.status_code == 201
        assert replay.json()["publicId"] == result_id

        listing = await client.get(
            f"/api/v1/patients/{patient_id}/vestibular-lab-results",
            headers=headers,
        )
        assert listing.status_code == 200
        assert listing.json()["page"]["total"] >= 1

        threshold = await client.put(
            "/api/v1/settings/clinical",
            headers=headers,
            json={
                "items": [
                    {
                        "key": "caloric_significance_threshold_pct",
                        "value": {"threshold_pct": 40},
                    },
                ],
            },
        )
        assert threshold.status_code == 200, threshold.text

        patched = await client.patch(
            f"/api/v1/vestibular-lab-results/{result_id}",
            headers=headers,
            json={
                "version": body["version"],
                "payload": _caloric_payload(),
            },
        )
        assert patched.status_code == 200, patched.text
        updated = patched.json()
        assert float(updated["significanceThresholdPct"]) == 40.0
        flags = {item["code"]: item["detail"] for item in updated["metricsFlags"]}
        assert flags["unilateral_weakness_significant"]["met"] == "true"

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
        }
        isolated = await client.get(
            f"/api/v1/vestibular-lab-results/{result_id}",
            headers=other_headers,
        )
        assert isolated.status_code == 404
