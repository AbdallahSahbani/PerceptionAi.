from __future__ import annotations

from sqlalchemy import String, Boolean, Float, Integer, DateTime, ForeignKey, Text, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timezone
from .db import Base

def utcnow():
    return datetime.now(timezone.utc)

class Entity(Base):
    __tablename__ = "entities"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

class Document(Base):
    __tablename__ = "documents"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    entity_id: Mapped[str] = mapped_column(ForeignKey("entities.id"), index=True)
    source: Mapped[str] = mapped_column(String, index=True)  # rss/news/reddit/x/etc
    url: Mapped[str] = mapped_column(String, index=True)
    title: Mapped[str] = mapped_column(String, default="")
    language: Mapped[str] = mapped_column(String, default="unknown")
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    ingested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    raw_text: Mapped[str] = mapped_column(Text, default="")
    influence_score: Mapped[float] = mapped_column(Float, default=0.0)
    views_est: Mapped[int] = mapped_column(Integer, default=0)

    claims = relationship("Claim", back_populates="document")

class CanonicalClaim(Base):
    __tablename__ = "canonical_claims"
    id: Mapped[str] = mapped_column(String, primary_key=True)  # canonical hash
    entity_id: Mapped[str] = mapped_column(ForeignKey("entities.id"), index=True)
    representative_text: Mapped[str] = mapped_column(Text, default="")
    category: Mapped[str] = mapped_column(String, default="general")
    truth_label: Mapped[str] = mapped_column(String, default="unverifiable")  # correct/incorrect/misleading/outdated/unverifiable
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

class Claim(Base):
    __tablename__ = "claims"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    canonical_id: Mapped[str] = mapped_column(ForeignKey("canonical_claims.id"), index=True)
    document_id: Mapped[str] = mapped_column(ForeignKey("documents.id"), index=True)
    claim_text: Mapped[str] = mapped_column(Text, nullable=False)
    extracted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    document = relationship("Document", back_populates="claims")

class PolicyFact(Base):
    __tablename__ = "policy_facts"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    entity_id: Mapped[str] = mapped_column(ForeignKey("entities.id"), index=True)
    fact_statement: Mapped[str] = mapped_column(Text, nullable=False)
    jurisdiction: Mapped[str] = mapped_column(String, default="")
    source_url: Mapped[str] = mapped_column(String, default="")
    harm_weight: Mapped[float] = mapped_column(Float, default=1.0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

class Verdict(Base):
    __tablename__ = "verdicts"
    id: Mapped[str] = mapped_column(String, primary_key=True)  # claim_id
    claim_id: Mapped[str] = mapped_column(ForeignKey("claims.id"), index=True)
    canonical_id: Mapped[str] = mapped_column(ForeignKey("canonical_claims.id"), index=True)
    fact_id: Mapped[str] = mapped_column(ForeignKey("policy_facts.id"), index=True)

    nli_label: Mapped[str] = mapped_column(String, default="neutral")  # entail/contradict/neutral
    nli_prob: Mapped[float] = mapped_column(Float, default=0.0)
    truth_label: Mapped[str] = mapped_column(String, default="unverifiable")
    reason: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

class GapScore(Base):
    __tablename__ = "gap_scores"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    entity_id: Mapped[str] = mapped_column(ForeignKey("entities.id"), index=True)
    canonical_id: Mapped[str] = mapped_column(ForeignKey("canonical_claims.id"), index=True)
    time_bucket: Mapped[int] = mapped_column(Integer, index=True)  # epoch bucket start
    belief_mass: Mapped[float] = mapped_column(Float, default=0.0)
    growth_rate: Mapped[float] = mapped_column(Float, default=0.0)
    reach_factor: Mapped[float] = mapped_column(Float, default=1.0)
    harm_weight: Mapped[float] = mapped_column(Float, default=1.0)
    truth_penalty: Mapped[float] = mapped_column(Float, default=0.0)
    gap_score: Mapped[float] = mapped_column(Float, default=0.0)
    computed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

Index("ix_gap_entity_canon_time", GapScore.entity_id, GapScore.canonical_id, GapScore.time_bucket)
