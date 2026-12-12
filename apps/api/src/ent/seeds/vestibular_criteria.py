"""Seed system Bárány criteria checklists (P6-04)."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ent.core.utils.ids import new_ulid
from ent.features.vestibular.constants import CRITERIA_LOCALES
from ent.features.vestibular.criteria_models import (
    VestibularCriteriaItem,
    VestibularCriteriaSet,
    VestibularCriteriaTranslation,
)
from ent.seeds.vestibular_criteria_specs import (
    CriteriaItemLaunch,
    CriteriaSetLaunch,
    launch_criteria_sets,
)

_VERSION_LABEL = "barany-2015-2022"


async def seed_vestibular_criteria(session: AsyncSession) -> int:
    created = 0
    for launch in launch_criteria_sets():
        if await _upsert_set(session, launch):
            created += 1
    await session.flush()
    return created


async def _upsert_set(session: AsyncSession, launch: CriteriaSetLaunch) -> bool:
    created = False
    row = await session.scalar(
        select(VestibularCriteriaSet)
        .where(
            VestibularCriteriaSet.code == launch.code,
            VestibularCriteriaSet.clinic_id.is_(None),
            VestibularCriteriaSet.deleted_at.is_(None),
        )
        .options(
            selectinload(VestibularCriteriaSet.items).selectinload(
                VestibularCriteriaItem.translations,
            ),
            selectinload(VestibularCriteriaSet.translations),
        ),
    )
    if row is None:
        row = VestibularCriteriaSet(
            public_id=new_ulid(),
            clinic_id=None,
            code=launch.code,
            criteria_version=_VERSION_LABEL,
            publication_year=launch.publication_year,
            citation=launch.citation,
            is_current=True,
            display_order=launch.display_order,
        )
        session.add(row)
        await session.flush()
        created = True
    else:
        row.criteria_version = _VERSION_LABEL
        row.publication_year = launch.publication_year
        row.citation = launch.citation
        row.is_current = True
        row.display_order = launch.display_order

    existing_items = {item.item_code: item for item in row.items}
    for item_launch in launch.items:
        item = existing_items.get(item_launch.item_code)
        if item is None:
            item = VestibularCriteriaItem(
                public_id=new_ulid(),
                criteria_set_id=int(row.id),
                item_code=item_launch.item_code,
                position=item_launch.position,
                evidence_rule=item_launch.evidence_rule,
            )
            session.add(item)
            await session.flush()
            existing_items[item_launch.item_code] = item
        else:
            item.position = item_launch.position
            item.evidence_rule = item_launch.evidence_rule
        await _sync_item_translations(session, row, item, item_launch)

    await _sync_set_title_translations(session, row, launch)
    return created


async def _sync_set_title_translations(
    session: AsyncSession,
    row: VestibularCriteriaSet,
    launch: CriteriaSetLaunch,
) -> None:
    by_locale = {
        tr.locale: tr
        for tr in row.translations
        if tr.criteria_item_id is None and tr.deleted_at is None
    }
    for locale in CRITERIA_LOCALES:
        text = launch.title.get(locale) or launch.title["en"]
        current = by_locale.get(locale)
        if current is None:
            session.add(
                VestibularCriteriaTranslation(
                    public_id=new_ulid(),
                    criteria_set_id=int(row.id),
                    criteria_item_id=None,
                    locale=locale,
                    text=text,
                ),
            )
        else:
            current.text = text


async def _sync_item_translations(
    session: AsyncSession,
    row: VestibularCriteriaSet,
    item: VestibularCriteriaItem,
    launch: CriteriaItemLaunch,
) -> None:
    by_locale = {tr.locale: tr for tr in item.translations if tr.deleted_at is None}
    for locale in CRITERIA_LOCALES:
        text = launch.translations.get(locale) or launch.translations["en"]
        current = by_locale.get(locale)
        if current is None:
            session.add(
                VestibularCriteriaTranslation(
                    public_id=new_ulid(),
                    criteria_set_id=int(row.id),
                    criteria_item_id=int(item.id),
                    locale=locale,
                    text=text,
                ),
            )
        else:
            current.text = text
