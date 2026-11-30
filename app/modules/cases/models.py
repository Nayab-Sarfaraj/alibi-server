"""Case persistence models."""

from datetime import datetime
from enum import StrEnum
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import (
    ARRAY,
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Integer,
    String,
    Table,
    Text,
    TypeDecorator,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy import (
    Enum as SQLEnum,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.engine import Dialect
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

case_pack_cases = Table(
    "case_pack_cases",
    Base.metadata,
    Column(
        "case_pack_id",
        Uuid(as_uuid=True),
        ForeignKey("case_packs.id"),
        primary_key=True,
    ),
    Column(
        "case_id",
        Uuid(as_uuid=True),
        ForeignKey("cases.id"),
        primary_key=True,
    ),
)


class RecommendedDifficulty(StrEnum):
    ROOKIE = "rookie"
    INTERMEDIATE = "intermediate"
    EXPERT = "expert"


class CaseCategory(StrEnum):
    TRADITIONAL_CRIME = "TRADITIONAL_CRIME"
    SOCIAL_EVERYDAY = "SOCIAL_EVERYDAY"
    PSYCHOLOGICAL_THRILLER = "PSYCHOLOGICAL_THRILLER"


class PublicationState(StrEnum):
    DRAFT = "draft"
    PUBLISHED = "published"
    RETIRED = "retired"


class PlayerRole(StrEnum):
    GUILTY = "guilty"
    INNOCENT = "innocent"


class EvidenceType(StrEnum):
    WITNESS_STATEMENT = "WITNESS_STATEMENT"
    CCTV = "CCTV"
    PHOTOGRAPH = "PHOTOGRAPH"
    DOCUMENT = "DOCUMENT"
    CALL_RECORD = "CALL_RECORD"
    MESSAGE = "MESSAGE"
    TRANSACTION_RECORD = "TRANSACTION_RECORD"
    FORENSIC_REPORT = "FORENSIC_REPORT"


class FactType(StrEnum):
    PERSON = "PERSON"
    LOCATION = "LOCATION"
    EVENT = "EVENT"
    ACTION = "ACTION"
    MOTIVE = "MOTIVE"
    RELATIONSHIP = "RELATIONSHIP"
    OBJECT = "OBJECT"
    CIRCUMSTANCE = "CIRCUMSTANCE"


class VisibilityClass(StrEnum):
    CANONICAL_ONLY = "CANONICAL_ONLY"
    DETECTIVE_ONLY = "DETECTIVE_ONLY"
    PLAYER_ONLY = "PLAYER_ONLY"
    SHARED = "SHARED"


class InitialVisibility(StrEnum):
    HIDDEN = "HIDDEN"
    DETECTIVE_ONLY = "DETECTIVE_ONLY"
    PLAYER_ONLY = "PLAYER_ONLY"
    SHARED = "SHARED"


class ReliabilityClass(StrEnum):
    VERIFIED = "VERIFIED"
    RELIABLE = "RELIABLE"
    UNCERTAIN = "UNCERTAIN"
    UNRELIABLE = "UNRELIABLE"


class EvidenceTypeText(TypeDecorator[EvidenceType]):
    impl = Text
    cache_ok = True

    def process_bind_param(
        self,
        value: EvidenceType | str | None,
        dialect: Dialect,
    ) -> str | None:
        if value is None:
            return None
        return EvidenceType(value).value

    def process_result_value(
        self,
        value: str | None,
        dialect: Dialect,
    ) -> EvidenceType | None:
        if value is None:
            return None
        return EvidenceType(value)


class Case(Base):
    __tablename__ = "cases"

    id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    categories: Mapped[list[CaseCategory]] = mapped_column(
        ARRAY(
            SQLEnum(
                CaseCategory,
                name="case_category",
                values_callable=lambda enum: [item.value for item in enum],
                native_enum=False,
                create_constraint=False,
            ),
        ),
        nullable=False,
    )
    active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )
    recommended_difficulty: Mapped[RecommendedDifficulty] = mapped_column(
        SQLEnum(
            RecommendedDifficulty,
            name="recommended_difficulty",
            values_callable=lambda enum: [item.value for item in enum],
        ),
        nullable=False,
        default=RecommendedDifficulty.ROOKIE,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
    case_variations: Mapped[list["CaseVariation"]] = relationship(
        back_populates="case",
    )
    case_packs: Mapped[list["CasePack"]] = relationship(
        back_populates="cases",
        secondary=case_pack_cases,
    )


class CasePack(Base):
    __tablename__ = "case_packs"

    id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    code: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )
    cases: Mapped[list["Case"]] = relationship(
        back_populates="case_packs",
        secondary=case_pack_cases,
    )


class CaseVariation(Base):
    __tablename__ = "case_variations"
    __table_args__ = (
        CheckConstraint("version > 0", name="version_positive"),
        UniqueConstraint(
            "case_id",
            "variant_key",
            "version",
            name="uq_case_variations_case_id_variant_key_version",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    case_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("cases.id"),
        nullable=False,
    )
    variant_key: Mapped[str] = mapped_column(Text, nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    publication_status: Mapped[PublicationState] = mapped_column(
        SQLEnum(
            PublicationState,
            name="publication_status",
            values_callable=lambda enum: [item.value for item in enum],
        ),
        nullable=False,
        default=PublicationState.DRAFT,
    )
    player_role: Mapped[PlayerRole] = mapped_column(
        SQLEnum(
            PlayerRole,
            name="player_role",
            values_callable=lambda enum: [item.value for item in enum],
        ),
        nullable=False,
        default=PlayerRole.GUILTY,
    )
    introduction: Mapped[str] = mapped_column(Text, nullable=False)
    public_briefing: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    player_private_briefing: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
    )
    detective_investigation_briefing: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
    )
    published_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    content_checksum: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
    case: Mapped["Case"] = relationship(back_populates="case_variations")
    canonical_facts: Mapped[list["CanonicalFact"]] = relationship(
        back_populates="case_variation",
    )
    evidences: Mapped[list["Evidence"]] = relationship(
        back_populates="case_variation",
    )
    evidence_fact_links: Mapped[list["EvidenceFactLink"]] = relationship(
        back_populates="case_variation",
        primaryjoin="CaseVariation.id == EvidenceFactLink.case_variation_id",
        foreign_keys="EvidenceFactLink.case_variation_id",
    )


class CanonicalFact(Base):
    __tablename__ = "canonical_facts"
    __table_args__ = (
        UniqueConstraint(
            "case_variation_id",
            "fact_code",
            name="uq_canonical_facts_case_variation_id_fact_code",
        ),
        UniqueConstraint(
            "case_variation_id",
            "id",
            name="uq_canonical_facts_case_variation_id_id",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    case_variation_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("case_variations.id"),
        nullable=False,
    )
    fact_code: Mapped[str] = mapped_column(Text, nullable=False)
    fact_type: Mapped[FactType] = mapped_column(
        SQLEnum(
            FactType,
            name="case_fact_type",
            values_callable=lambda enum: [item.value for item in enum],
        ),
        nullable=False,
    )
    fact_statement: Mapped[str] = mapped_column(Text, nullable=False)
    structured_details: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
    )
    visibility_class: Mapped[VisibilityClass] = mapped_column(
        SQLEnum(
            VisibilityClass,
            name="case_visibility_class",
            values_callable=lambda enum: [item.value for item in enum],
        ),
        nullable=False,
    )
    case_variation: Mapped["CaseVariation"] = relationship(
        back_populates="canonical_facts",
    )
    evidence_links: Mapped[list["EvidenceFactLink"]] = relationship(
        back_populates="fact",
        primaryjoin=(
            "and_(CanonicalFact.id == EvidenceFactLink.fact_id, "
            "CanonicalFact.case_variation_id == EvidenceFactLink.case_variation_id)"
        ),
        foreign_keys="EvidenceFactLink.fact_id",
    )


class Evidence(Base):
    __tablename__ = "evidence"
    __table_args__ = (
        UniqueConstraint(
            "case_variation_id",
            "evidence_code",
            name="uq_evidence_case_variation_id_evidence_code",
        ),
        UniqueConstraint(
            "case_variation_id",
            "id",
            name="uq_evidence_case_variation_id_id",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    case_variation_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("case_variations.id"),
        nullable=False,
    )
    evidence_code: Mapped[str] = mapped_column(Text, nullable=False)
    evidence_type: Mapped[EvidenceType] = mapped_column(
        EvidenceTypeText(), nullable=False
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
    content_metadata: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    initial_visibility: Mapped[InitialVisibility] = mapped_column(
        SQLEnum(
            InitialVisibility,
            name="case_initial_visibility",
            values_callable=lambda enum: [item.value for item in enum],
        ),
        nullable=False,
    )
    reliability_class: Mapped[ReliabilityClass] = mapped_column(
        SQLEnum(
            ReliabilityClass,
            name="case_reliability_class",
            values_callable=lambda enum: [item.value for item in enum],
        ),
        nullable=False,
    )
    case_variation: Mapped["CaseVariation"] = relationship(
        back_populates="evidences",
    )
    fact_links: Mapped[list["EvidenceFactLink"]] = relationship(
        back_populates="evidence",
        primaryjoin=(
            "and_(Evidence.id == EvidenceFactLink.evidence_id, "
            "Evidence.case_variation_id == EvidenceFactLink.case_variation_id)"
        ),
        foreign_keys="EvidenceFactLink.evidence_id",
    )


class EvidenceFactLink(Base):
    __tablename__ = "evidence_fact_links"
    __table_args__ = (
        ForeignKeyConstraint(
            ["case_variation_id", "evidence_id"],
            ["evidence.case_variation_id", "evidence.id"],
            name="fk_evidence_fact_links_evidence_same_variation",
        ),
        ForeignKeyConstraint(
            ["case_variation_id", "fact_id"],
            ["canonical_facts.case_variation_id", "canonical_facts.id"],
            name="fk_evidence_fact_links_fact_same_variation",
        ),
        CheckConstraint(
            "relation_type IN ('SUPPORTS', 'CONTRADICTS', 'CONTEXT')",
            name="relation_type",
        ),
    )

    case_variation_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("case_variations.id"),
        primary_key=True,
    )
    evidence_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
    )
    fact_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
    )
    relation_type: Mapped[str] = mapped_column(Text, nullable=False)
    case_variation: Mapped["CaseVariation"] = relationship(
        back_populates="evidence_fact_links",
        primaryjoin="CaseVariation.id == EvidenceFactLink.case_variation_id",
        foreign_keys=[case_variation_id],
    )
    evidence: Mapped["Evidence"] = relationship(
        back_populates="fact_links",
        primaryjoin=(
            "and_(Evidence.id == EvidenceFactLink.evidence_id, "
            "Evidence.case_variation_id == EvidenceFactLink.case_variation_id)"
        ),
        foreign_keys=[evidence_id],
    )
    fact: Mapped["CanonicalFact"] = relationship(
        back_populates="evidence_links",
        primaryjoin=(
            "and_(CanonicalFact.id == EvidenceFactLink.fact_id, "
            "CanonicalFact.case_variation_id == EvidenceFactLink.case_variation_id)"
        ),
        foreign_keys=[fact_id],
    )
