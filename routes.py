from __future__ import annotations
from fastapi import APIRouter, Query
from sqlalchemy import select, func, desc
from ..db import SessionLocal
from ..models import Claim, CanonicalClaim, Document, GapScore, Verdict

router = APIRouter()

@router.get("/overview")
def overview():
    with SessionLocal() as s:
        total_claims = s.execute(select(func.count(Claim.id))).scalar() or 0
        entities_tracked = s.execute(select(func.count(func.distinct(Document.entity_id)))).scalar() or 0
        contradictions = s.execute(select(func.count(func.distinct(CanonicalClaim.id))).where(CanonicalClaim.truth_label == "incorrect")).scalar() or 0
        pending_actions = s.execute(select(func.count(func.distinct(CanonicalClaim.id))).where(CanonicalClaim.truth_label.in_(["incorrect", "misleading", "outdated"]))).scalar() or 0
        return {
            "total_claims": int(total_claims),
            "entities_tracked": int(entities_tracked),
            "contradictions": int(contradictions),
            "pending_actions": int(pending_actions),
        }

@router.get("/recent-claims")
def recent_claims(limit: int = Query(10, ge=1, le=100)):
    with SessionLocal() as s:
        q = (
            select(Claim.id, Claim.claim_text, CanonicalClaim.truth_label, Document.source, Document.url, Document.influence_score)
            .join(CanonicalClaim, Claim.canonical_id == CanonicalClaim.id)
            .join(Document, Claim.document_id == Document.id)
            .order_by(desc(Claim.extracted_at))
            .limit(limit)
        )
        rows = s.execute(q).all()
        return [{"id": r[0], "claim": r[1], "truth": r[2], "source": r[3], "url": r[4], "influence": float(r[5])} for r in rows]

@router.get("/top-misconceptions")
def top_misconceptions(limit: int = Query(10, ge=1, le=100)):
    with SessionLocal() as s:
        # latest score per canonical
        sub = (
            select(
                GapScore.canonical_id.label("cid"),
                func.max(GapScore.time_bucket).label("tb")
            )
            .group_by(GapScore.canonical_id)
            .subquery()
        )
        q = (
            select(GapScore.canonical_id, GapScore.gap_score, GapScore.belief_mass, GapScore.growth_rate, GapScore.reach_factor, CanonicalClaim.representative_text, CanonicalClaim.truth_label)
            .join(sub, (GapScore.canonical_id == sub.c.cid) & (GapScore.time_bucket == sub.c.tb))
            .join(CanonicalClaim, CanonicalClaim.id == GapScore.canonical_id)
            .where(CanonicalClaim.truth_label != "correct")
            .order_by(desc(GapScore.gap_score))
            .limit(limit)
        )
        rows = s.execute(q).all()
        return [{
            "canonical_id": r[0],
            "gap_score": float(r[1]),
            "belief_mass": float(r[2]),
            "growth_rate": float(r[3]),
            "reach_factor": float(r[4]),
            "claim": r[5],
            "truth": r[6],
        } for r in rows]

@router.get("/pipeline-status")
def pipeline_status():
    with SessionLocal() as s:
        docs = s.execute(select(func.count(Document.id))).scalar() or 0
        claims = s.execute(select(func.count(Claim.id))).scalar() or 0
        verdicts = s.execute(select(func.count(Verdict.id))).scalar() or 0
        scores = s.execute(select(func.count(GapScore.id))).scalar() or 0
        return {"documents": int(docs), "claims": int(claims), "verdicts": int(verdicts), "gap_scores": int(scores)}
