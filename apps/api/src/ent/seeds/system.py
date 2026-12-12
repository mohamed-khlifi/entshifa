"""System reference data required in every environment (architecture §28)."""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from ent.features.documents.seed import (
    ensure_clinical_templates,
    ensure_patient_summary_template,
)
from ent.seeds.encounter_templates import seed_encounter_templates
from ent.seeds.formulary import seed_formulary
from ent.seeds.identity import ensure_all_permissions
from ent.seeds.instruments import seed_instruments
from ent.seeds.protocols import seed_protocols
from ent.seeds.reference_data import record_reference_data_version
from ent.seeds.terminology import TerminologySeedReport, seed_terminology
from ent.seeds.versions import (
    ENCOUNTER_TEMPLATES_VERSION,
    FORMULARY_VERSION,
    INSTRUMENTS_VERSION,
    PERMISSIONS_VERSION,
    PROTOCOLS_VERSION,
    TEMPLATES_VERSION,
    TERMINOLOGY_VERSION,
    VESTIBULAR_CRITERIA_VERSION,
)
from ent.seeds.vestibular_criteria import seed_vestibular_criteria


@dataclass(frozen=True, slots=True)
class SystemSeedReport:
    permissions_created: int
    terminology: TerminologySeedReport
    reference_rows_created: int


async def seed_system(session: AsyncSession) -> SystemSeedReport:
    """Permissions, terminology, and system templates. Idempotent."""

    permissions_created = await ensure_all_permissions(session)
    terminology = await seed_terminology(session)
    await ensure_patient_summary_template(session)
    await ensure_clinical_templates(session)
    encounter_templates_created = await seed_encounter_templates(session)
    await seed_formulary(session)
    protocols_created = await seed_protocols(session)
    instruments_created = await seed_instruments(session)
    criteria_created = await seed_vestibular_criteria(session)
    created = 0
    if await record_reference_data_version(
        session,
        dataset="permissions",
        version=PERMISSIONS_VERSION,
        notes="seed_system permissions",
    ):
        created += 1
    if await record_reference_data_version(
        session,
        dataset="terminology",
        version=TERMINOLOGY_VERSION,
        notes="seed_system terminology",
    ):
        created += 1
    if await record_reference_data_version(
        session,
        dataset="templates",
        version=TEMPLATES_VERSION,
        notes="seed_system patient summary and visit document templates",
    ):
        created += 1
    if await record_reference_data_version(
        session,
        dataset="encounter_templates",
        version=ENCOUNTER_TEMPLATES_VERSION,
        notes=f"seed_system encounter templates ({encounter_templates_created} created)",
    ):
        created += 1
    if await record_reference_data_version(
        session,
        dataset="formulary",
        version=FORMULARY_VERSION,
        notes="seed_system drug catalog without dosing rules",
    ):
        created += 1
    if await record_reference_data_version(
        session,
        dataset="protocols",
        version=PROTOCOLS_VERSION,
        notes=f"seed_system procedure recall protocols ({protocols_created} created)",
    ):
        created += 1
    if await record_reference_data_version(
        session,
        dataset="instruments",
        version=INSTRUMENTS_VERSION,
        notes=f"seed_system launch instruments ({instruments_created} created)",
    ):
        created += 1
    if await record_reference_data_version(
        session,
        dataset="vestibular_criteria",
        version=VESTIBULAR_CRITERIA_VERSION,
        notes=f"seed_system vestibular criteria ({criteria_created} created)",
    ):
        created += 1
    return SystemSeedReport(
        permissions_created=permissions_created,
        terminology=terminology,
        reference_rows_created=created,
    )
