"""Idempotency helpers for vestibular lab result creates."""

from __future__ import annotations

import hashlib
import json

from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ent.core.security.principal import CurrentUser
from ent.core.utils.ids import new_ulid
from ent.features.vestibular.constants import LAB_RESOURCE_CREATE
from ent.features.vestibular.exceptions import VestibularIdempotencyMismatchError
from ent.features.vestibular.models import VestibularRequestIdempotency
from ent.features.vestibular.repository import VestibularIdempotencyRepository


def hash_lab_body(body: BaseModel) -> str:
    payload = {
        "resource_type": LAB_RESOURCE_CREATE,
        **body.model_dump(mode="json"),
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


async def replay_lab_idempotent(
    session: AsyncSession,
    user: CurrentUser,
    *,
    key: str | None,
    body: BaseModel,
) -> str | None:
    if not key:
        return None
    existing = await VestibularIdempotencyRepository(
        session,
        clinic_id=user.clinic_id,
    ).get_by_key(key)
    if existing is None:
        return None
    if existing.request_hash != hash_lab_body(body):
        raise VestibularIdempotencyMismatchError()
    return existing.resource_public_id


async def store_lab_idempotent(
    session: AsyncSession,
    user: CurrentUser,
    *,
    key: str | None,
    body: BaseModel,
    resource_public_id: str,
) -> None:
    if not key:
        return
    await VestibularIdempotencyRepository(session, clinic_id=user.clinic_id).add(
        VestibularRequestIdempotency(
            public_id=new_ulid(),
            clinic_id=user.clinic_id,
            idempotency_key=key,
            request_hash=hash_lab_body(body),
            resource_public_id=resource_public_id,
        ),
    )
