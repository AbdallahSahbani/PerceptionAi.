from __future__ import annotations

import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from .models import Entity, Document, CanonicalClaim, Claim, PolicyFact, Verdict, GapScore
from .canonicalize import canonical_id
from .extractors import extract_claims
from .nli import nli_verify, truth_label_from_nli
from .scoring import GapComponents, gap_score, TRUTH_PENALTY
from .config import settings

def utcnow():
    return datetime.now(timezone.utc)

def epoch(dt: datetime) -> int:
    return int(dt.timestamp())

def bucket_epoch(ts: datetime) -> int:
    b = settings.time_bucket_seconds
    e = epoch(ts)
    return e - (e % b)

@dataclass
class PipelineStats:
    ingested_docs: int = 0
    extracted_claims: int = 0
    verified_claims: int = 0
    scored_canonicals: int = 0

class Pipeline:
    def __init__(self, session: Session):
        self.s = session

    def upsert_entity(self, entity_id: str, name: str) -> Entity:
        ent = self.s.get(Entity, entity_id)
        if not ent:
            ent = Entity(id=entity_id, name=name, is_active=True)
            self.s.add(ent)
            self.s.commit()
        return ent

    def load_ground_truth(self, entity_id: str, facts: List[Dict]) -> None:
        # overwrite-by-id semantics for MVP
        for f in facts:
            pf = self.s.get(PolicyFact, f["id"])
            if not pf:
                pf = PolicyFact(
                    id=f["id"], entity_id=entity_id,
                    fact_statement=f["fact_statement"],
                    jurisdiction=f.get("jurisdiction",""),
                    source_url=f.get("source_url",""),
                    harm_weight=float(f.get("harm_weight", 1.0)),
                )
                self.s.add(pf)
            else:
                pf.fact_statement = f["fact_statement"]
                pf.harm_weight = float(f.get("harm_weight", pf.harm_weight))
        self.s.commit()

    def ingest_document(self, *, doc_id: str, entity_id: str, source: str, url: str, title: str,
                        raw_text: str, language: str, published_at: datetime,
                        influence_score: float, views_est: int) -> bool:
        existing = self.s.get(Document, doc_id)
        if existing:
            return False
        d = Document(
            id=doc_id, entity_id=entity_id, source=source, url=url, title=title,
            raw_text=raw_text, language=language,
            published_at=published_at, ingested_at=utcnow(),
            influence_score=float(influence_score), views_est=int(views_est)
        )
        self.s.add(d)
        self.s.commit()
        return True

    def extract_and_canonicalize(self, document: Document) -> int:
        claims = extract_claims(document.raw_text, max_claims=8)
        n = 0
        for ctext in claims:
            cid = canonical_id(ctext)
            cc = self.s.get(CanonicalClaim, cid)
            if not cc:
                cc = CanonicalClaim(
                    id=cid, entity_id=document.entity_id,
                    representative_text=ctext,
                    category="general",
                    truth_label="unverifiable",
                    updated_at=utcnow(),
                )
                self.s.add(cc)
                self.s.commit()

            claim_id = f"{document.id}:{cid}:{abs(hash(ctext))}"
            if self.s.get(Claim, claim_id):
                continue
            cl = Claim(id=claim_id, canonical_id=cid, document_id=document.id, claim_text=ctext)
            self.s.add(cl)
            n += 1
        self.s.commit()
        return n

    def verify_claims_for_canonical(self, entity_id: str, canonical_id_: str) -> int:
        facts = self.s.scalars(select(PolicyFact).where(PolicyFact.entity_id == entity_id)).all()
        if not facts:
            return 0

        claims = self.s.scalars(select(Claim).where(Claim.canonical_id == canonical_id_)).all()
        if not claims:
            return 0

        # Use representative claim text for verification (MVP)
        rep = self.s.get(CanonicalClaim, canonical_id_)
        hypothesis = rep.representative_text if rep else claims[0].claim_text

        best = None
        for f in facts:
            lab, prob = nli_verify(f.fact_statement, hypothesis)
            if best is None or prob > best[2]:
                best = (f, lab, prob)

        if not best:
            return 0

        fact, nli_lab, nli_prob = best
        truth = truth_label_from_nli(nli_lab, nli_prob)

        # update canonical
        if rep:
            rep.truth_label = truth
            rep.updated_at = utcnow()

        count = 0
        for cl in claims:
            if self.s.get(Verdict, cl.id):
                continue
            v = Verdict(
                id=cl.id,
                claim_id=cl.id,
                canonical_id=canonical_id_,
                fact_id=fact.id,
                nli_label=nli_lab,
                nli_prob=float(nli_prob),
                truth_label=truth,
                reason=f"NLI({nli_lab}, p={nli_prob:.2f}) vs fact:{fact.id}",
            )
            self.s.add(v)
            count += 1
        self.s.commit()
        return count

    def compute_gap_for_canonical(self, entity_id: str, canonical_id_: str) -> Optional[GapScore]:
        cc = self.s.get(CanonicalClaim, canonical_id_)
        if not cc:
            return None

        # belief mass = sum influence in lookback window (Riemann sum with constant bucket Δt)
        lookback = settings.lookback_days
        cutoff = utcnow().timestamp() - lookback * 86400

        q = (
            select(func.sum(Document.influence_score), func.count(func.distinct(Document.source)), func.count(func.distinct(Document.language)))
            .select_from(Claim)
            .join(Document, Claim.document_id == Document.id)
            .where(Claim.canonical_id == canonical_id_)
            .where(Document.entity_id == entity_id)
            .where(func.extract("epoch", Document.published_at) >= cutoff)
        )
        total_infl, n_sources, n_lang = self.s.execute(q).one()
        belief_mass = float(total_infl or 0.0)

        # growth: last bucket vs previous bucket
        bsz = settings.time_bucket_seconds
        nowb = bucket_epoch(utcnow())
        prevb = nowb - bsz

        def bucket_sum(bucket_start: int) -> float:
            q2 = (
                select(func.sum(Document.influence_score))
                .select_from(Claim)
                .join(Document, Claim.document_id == Document.id)
                .where(Claim.canonical_id == canonical_id_)
                .where(Document.entity_id == entity_id)
                .where(func.extract("epoch", Document.published_at) >= bucket_start)
                .where(func.extract("epoch", Document.published_at) < bucket_start + bsz)
            )
            return float(self.s.execute(q2).scalar() or 0.0)

        last = bucket_sum(nowb)
        prev = bucket_sum(prevb)
        growth = (last - prev) / max(1e-6, prev) if prev > 0 else (1.0 if last > 0 else 0.0)

        reach_factor = 1.0 + 0.15 * max(0, int(n_sources or 1) - 1) + 0.10 * max(0, int(n_lang or 1) - 1)

        # harm weight: take max from matched fact (MVP)
        harm_weight = 1.0
        v_any = self.s.scalars(select(Verdict).where(Verdict.canonical_id == canonical_id_).limit(1)).first()
        if v_any:
            pf = self.s.get(PolicyFact, v_any.fact_id)
            if pf:
                harm_weight = float(pf.harm_weight)

        tp = float(TRUTH_PENALTY.get(cc.truth_label, 0.2))
        comps = GapComponents(
            truth_penalty=tp,
            harm_weight=harm_weight,
            belief_mass=belief_mass,
            growth_rate=float(growth),
            reach_factor=float(reach_factor),
        )
        g = gap_score(comps)

        gs = GapScore(
            entity_id=entity_id,
            canonical_id=canonical_id_,
            time_bucket=nowb,
            belief_mass=belief_mass,
            growth_rate=float(growth),
            reach_factor=float(reach_factor),
            harm_weight=harm_weight,
            truth_penalty=tp,
            gap_score=float(g),
            computed_at=utcnow(),
        )
        self.s.add(gs)
        self.s.commit()
        return gs
