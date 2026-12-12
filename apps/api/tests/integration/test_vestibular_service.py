"""P6-01 structured vertigo history integration."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest
from httpx import ASGITransport, AsyncClient

from ent.core.db.session import get_session_factory
from ent.core.utils.ids import new_ulid
from ent.main import create_app
from ent.seeds.terminology import seed_terminology
from ent.seeds.vestibular_criteria import seed_vestibular_criteria
from ent.settings import get_settings
from tests.support.clinic_seed import seed_clinic_admin_fixtures


def _history_payload(patient_id: str) -> dict[str, object]:
    return {
        "patientPublicId": patient_id,
        "performedAt": datetime(2026, 6, 15, 9, 0, tzinfo=UTC).isoformat(),
        "character": "spinning",
        "timingPattern": "recurrent",
        "episodeDuration": "seconds",
        "triggers": ["head_position"],
        "auditorySymptoms": [],
        "neuroSymptoms": [],
        "migraineFeatures": [],
        "associatedFeatures": ["nausea_vomiting"],
        "cardiovascularHistory": [],
    }


@pytest.mark.integration
@pytest.mark.asyncio
async def test_create_list_and_version_conflict() -> None:
    app = create_app(settings=get_settings())
    factory = get_session_factory()
    suffix = new_ulid()[:6].lower()
    async with factory() as session:
        try:
            fixtures = await seed_clinic_admin_fixtures(session)
            await seed_terminology(session)
            await seed_vestibular_criteria(session)
            await session.commit()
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
                "firstName": "Vertigo",
                "lastName": f"Case{suffix}",
                "birthDate": "1985-03-10",
                "sex": "female",
                "preferredLocale": "en",
            },
        )
        assert patient.status_code == 201, patient.text
        patient_id = patient.json()["publicId"]
        key = new_ulid()
        created = await client.post(
            "/api/v1/vestibular-assessments",
            headers={**headers, "Idempotency-Key": key},
            json=_history_payload(patient_id),
        )
        assert created.status_code == 201, created.text
        body = created.json()
        assert body["summary"]["locale"] == "en"
        assert "Recurrent episodes lasting seconds" in body["summary"]["text"]
        assessment_id = body["publicId"]
        replay = await client.post(
            "/api/v1/vestibular-assessments",
            headers={**headers, "Idempotency-Key": key},
            json=_history_payload(patient_id),
        )
        assert replay.status_code == 201
        assert replay.json()["publicId"] == assessment_id

        listing = await client.get(
            f"/api/v1/patients/{patient_id}/vestibular-assessments",
            headers=headers,
        )
        assert listing.status_code == 200
        assert listing.json()["page"]["total"] >= 1

        update_body = _history_payload(patient_id)
        update_body.pop("patientPublicId", None)
        update_body["version"] = body["version"]
        update_body["triggers"] = ["spontaneous"]
        patched = await client.patch(
            f"/api/v1/vestibular-assessments/{assessment_id}",
            headers=headers,
            json=update_body,
        )
        assert patched.status_code == 200
        assert patched.json()["version"] == body["version"] + 1

        stale = dict(update_body)
        stale["version"] = body["version"]
        conflict = await client.patch(
            f"/api/v1/vestibular-assessments/{assessment_id}",
            headers=headers,
            json=stale,
        )
        assert conflict.status_code == 409

        current = patched.json()["version"]
        exam = await client.patch(
            f"/api/v1/vestibular-assessments/{assessment_id}/exam",
            headers=headers,
            json={
                "version": current,
                "hitRight": "overt",
                "hitLeft": "no_saccade",
                "skew": "absent",
                "spontaneousNystagmusPresent": "present",
                "spontaneousNystagmusDirection": "horizontal",
                "positionalTests": [
                    {
                        "test": "dix_hallpike",
                        "sideTested": "right",
                        "nystagmusPresent": True,
                        "direction": "upbeating_torsional",
                        "latencyS": 5,
                        "durationS": 20,
                        "fatigable": True,
                        "reversalOnSitting": False,
                    }
                ],
            },
        )
        assert exam.status_code == 200, exam.text
        hints = exam.json()["hints"]["text"]
        assert "Head impulse right" in hints
        assert "central" not in hints.casefold()
        assert exam.json()["positionalTests"][0]["latencyS"] == 5
        canal = exam.json()["canalPattern"]
        assert canal["suggestedPattern"] == "posterior_right"
        assert "Pattern consistent with right posterior canal" in (
            canal["suggestedText"] or ""
        )
        assert canal["confirmedPattern"] is None

        confirm = await client.post(
            f"/api/v1/vestibular-assessments/{assessment_id}/canal-pattern/confirm",
            headers=headers,
            json={
                "version": exam.json()["version"],
                "confirmedPattern": "posterior_right",
            },
        )
        assert confirm.status_code == 200, confirm.text
        assert confirm.json()["canalPattern"]["confirmedPattern"] == "posterior_right"
        assert confirm.json()["canalPattern"]["isOverridden"] is False

        override = await client.post(
            f"/api/v1/vestibular-assessments/{assessment_id}/canal-pattern/confirm",
            headers=headers,
            json={
                "version": confirm.json()["version"],
                "confirmedPattern": "indeterminate",
            },
        )
        assert override.status_code == 200, override.text
        assert override.json()["canalPattern"]["isOverridden"] is True

        exam_version = override.json()["version"]
        reshaped = await client.patch(
            f"/api/v1/vestibular-assessments/{assessment_id}/exam",
            headers=headers,
            json={
                "version": exam_version,
                "hitRight": "overt",
                "hitLeft": "no_saccade",
                "skew": "absent",
                "spontaneousNystagmusPresent": "present",
                "spontaneousNystagmusDirection": "horizontal",
                "positionalTests": [
                    {
                        "test": "dix_hallpike",
                        "sideTested": "left",
                        "nystagmusPresent": True,
                        "direction": "upbeating_torsional",
                        "latencyS": 4,
                        "durationS": 18,
                        "fatigable": True,
                        "reversalOnSitting": False,
                    }
                ],
            },
        )
        assert reshaped.status_code == 200, reshaped.text
        assert reshaped.json()["canalPattern"]["suggestedPattern"] == "posterior_left"
        assert reshaped.json()["canalPattern"]["confirmedPattern"] is None

        invalid_pattern = await client.post(
            f"/api/v1/vestibular-assessments/{assessment_id}/canal-pattern/confirm",
            headers=headers,
            json={
                "version": reshaped.json()["version"],
                "confirmedPattern": "not_a_pattern",
            },
        )
        assert invalid_pattern.status_code == 422
