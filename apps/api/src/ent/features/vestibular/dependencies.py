"""Vestibular FastAPI dependencies."""

from __future__ import annotations

from fastapi import Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession

from ent.core.db.session import get_session
from ent.core.i18n.content_locale import content_locale_from_accept_language
from ent.features.vestibular.lab_service import VestibularLabService
from ent.features.vestibular.service import VestibularService


def get_vestibular_service(
    session: AsyncSession = Depends(get_session),
) -> VestibularService:
    return VestibularService(session=session)


def get_vestibular_lab_service(
    session: AsyncSession = Depends(get_session),
) -> VestibularLabService:
    return VestibularLabService(session=session)


def get_content_locale(
    accept_language: str | None = Header(default=None, alias="Accept-Language"),
) -> str:
    return content_locale_from_accept_language(accept_language)
