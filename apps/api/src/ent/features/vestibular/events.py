"""Vestibular domain events (past tense)."""

from __future__ import annotations

from ent.core.events.events import DomainEvent

VESTIBULAR_ASSESSMENT_CREATED = "vestibular_assessment.created"
VESTIBULAR_ASSESSMENT_UPDATED = "vestibular_assessment.updated"
VESTIBULAR_EXAM_RECORDED = "vestibular_exam.recorded"
VESTIBULAR_CANAL_PATTERN_CONFIRMED = "vestibular_canal_pattern.confirmed"


def vestibular_created_event(
    *,
    assessment_public_id: str,
    patient_public_id: str,
    clinic_id: int,
) -> DomainEvent:
    return DomainEvent(
        name=VESTIBULAR_ASSESSMENT_CREATED,
        payload={
            "assessment_public_id": assessment_public_id,
            "patient_public_id": patient_public_id,
            "clinic_id": clinic_id,
        },
    )


def vestibular_exam_recorded_event(
    *,
    assessment_public_id: str,
    patient_public_id: str,
    clinic_id: int,
) -> DomainEvent:
    return DomainEvent(
        name=VESTIBULAR_EXAM_RECORDED,
        payload={
            "assessment_public_id": assessment_public_id,
            "patient_public_id": patient_public_id,
            "clinic_id": clinic_id,
        },
    )


def vestibular_canal_pattern_confirmed_event(
    *,
    assessment_public_id: str,
    patient_public_id: str,
    clinic_id: int,
    confirmed_pattern: str,
) -> DomainEvent:
    return DomainEvent(
        name=VESTIBULAR_CANAL_PATTERN_CONFIRMED,
        payload={
            "assessment_public_id": assessment_public_id,
            "patient_public_id": patient_public_id,
            "clinic_id": clinic_id,
            "confirmed_pattern": confirmed_pattern,
        },
    )


def vestibular_updated_event(
    *,
    assessment_public_id: str,
    patient_public_id: str,
    clinic_id: int,
) -> DomainEvent:
    return DomainEvent(
        name=VESTIBULAR_ASSESSMENT_UPDATED,
        payload={
            "assessment_public_id": assessment_public_id,
            "patient_public_id": patient_public_id,
            "clinic_id": clinic_id,
        },
    )
