"""Bárány criteria reference tables (feature spec §9.4, P6-04)."""

from __future__ import annotations

from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Computed,
    ForeignKey,
    Index,
    SmallInteger,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ent.core.db.base import Base
from ent.core.db.mixins import (
    AuditMixin,
    GlobalRecordMixin,
    PublicIdMixin,
    SoftDeleteMixin,
    SurrogatePkMixin,
    TimestampMixin,
    VersionMixin,
)
from ent.core.db.mysql_types import mysql_json, unsigned_bigint

_LOCALE_SQL = "locale IN ('en','fr','ar')"


class VestibularCriteriaSet(GlobalRecordMixin, Base):
    """Versioned Bárány-style checklist definition (system or clinic-owned)."""

    __tablename__ = "vestibular_criteria_set"
    __table_args__ = (
        UniqueConstraint(
            "scope_clinic_id",
            "code",
            name="uq_vestibular_criteria_set__scope_code",
        ),
        Index("ix_vestibular_criteria_set__code", "code"),
        Index(
            "ix_vestibular_criteria_set__clinic_current",
            "clinic_id",
            "is_current",
        ),
    )

    clinic_id: Mapped[int | None] = mapped_column(
        unsigned_bigint(),
        ForeignKey("clinic.id", ondelete="RESTRICT", onupdate="RESTRICT"),
        nullable=True,
    )
    scope_clinic_id: Mapped[int] = mapped_column(
        unsigned_bigint(),
        Computed("ifnull(clinic_id, 0)", persisted=True),
        nullable=False,
    )
    code: Mapped[str] = mapped_column(
        String(50, collation="utf8mb4_0900_as_cs"),
        nullable=False,
    )
    criteria_version: Mapped[str] = mapped_column(String(20), nullable=False)
    publication_year: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    citation: Mapped[str] = mapped_column(String(300), nullable=False)
    is_current: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("1"),
    )
    display_order: Mapped[int] = mapped_column(SmallInteger, nullable=False)

    items: Mapped[list[VestibularCriteriaItem]] = relationship(
        "VestibularCriteriaItem",
        back_populates="criteria_set",
        order_by="VestibularCriteriaItem.position",
    )
    translations: Mapped[list[VestibularCriteriaTranslation]] = relationship(
        "VestibularCriteriaTranslation",
        back_populates="criteria_set",
        foreign_keys="VestibularCriteriaTranslation.criteria_set_id",
    )


class VestibularCriteriaItem(
    SurrogatePkMixin,
    PublicIdMixin,
    TimestampMixin,
    AuditMixin,
    SoftDeleteMixin,
    VersionMixin,
    Base,
):
    """One checklist line with machine-readable evidence rule."""

    __tablename__ = "vestibular_criteria_item"
    __table_args__ = (
        UniqueConstraint(
            "criteria_set_id",
            "item_code",
            name="uq_vestibular_criteria_item__set_code",
        ),
        Index("ix_vestibular_criteria_item__set", "criteria_set_id"),
    )

    criteria_set_id: Mapped[int] = mapped_column(
        unsigned_bigint(),
        ForeignKey(
            "vestibular_criteria_set.id",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        nullable=False,
    )
    item_code: Mapped[str] = mapped_column(String(60), nullable=False)
    position: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    evidence_rule: Mapped[dict[str, Any]] = mapped_column(mysql_json(), nullable=False)

    criteria_set: Mapped[VestibularCriteriaSet] = relationship(
        "VestibularCriteriaSet",
        back_populates="items",
    )
    translations: Mapped[list[VestibularCriteriaTranslation]] = relationship(
        "VestibularCriteriaTranslation",
        back_populates="criteria_item",
        foreign_keys="VestibularCriteriaTranslation.criteria_item_id",
    )


class VestibularCriteriaTranslation(
    SurrogatePkMixin,
    PublicIdMixin,
    TimestampMixin,
    AuditMixin,
    SoftDeleteMixin,
    VersionMixin,
    Base,
):
    """Locale text for a criteria set title or item."""

    __tablename__ = "vestibular_criteria_translation"
    __table_args__ = (
        CheckConstraint(_LOCALE_SQL, name="ck_vestibular_criteria_tr__locale"),
        UniqueConstraint(
            "criteria_set_id",
            "criteria_item_id",
            "locale",
            name="uq_vestibular_criteria_tr__set_item_locale",
        ),
        Index("ix_vestibular_criteria_tr__set", "criteria_set_id"),
    )

    criteria_set_id: Mapped[int] = mapped_column(
        unsigned_bigint(),
        ForeignKey(
            "vestibular_criteria_set.id",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        nullable=False,
    )
    criteria_item_id: Mapped[int | None] = mapped_column(
        unsigned_bigint(),
        ForeignKey(
            "vestibular_criteria_item.id",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        nullable=True,
    )
    locale: Mapped[str] = mapped_column(String(10), nullable=False)
    text: Mapped[str] = mapped_column(String(500), nullable=False)

    criteria_set: Mapped[VestibularCriteriaSet] = relationship(
        "VestibularCriteriaSet",
        back_populates="translations",
        foreign_keys=[criteria_set_id],
    )
    criteria_item: Mapped[VestibularCriteriaItem | None] = relationship(
        "VestibularCriteriaItem",
        back_populates="translations",
        foreign_keys=[criteria_item_id],
    )
