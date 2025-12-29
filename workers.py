from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from typing import Dict, List, Optional

from sqlalchemy.orm import Session
from sqlalchemy import select

from .pipeline import Pipeline, PipelineStats
from .models import Document, CanonicalClaim
from .scoring import compute_influence
from .connectors.rss import fetch_rss, fetch_article_text
from .connectors.serp import serper_search

def utcnow():
    return datetime.now(timezone.utc)

def stable_id(s: str) -> str:
    return hashlib.sha1(s.encode("utf-8")).hexdigest()

class IngestionWorker:
    def __init__(self, pipeline: Pipeline):
        self.p = pipeline

    def ingest_entity(self, entity_cfg: Dict) -> int:
        entity_id = entity_cfg["entity_id"]
        entity_name = entity_cfg.get("entity_name", entity_id)
        self.p.upsert_entity(entity_id, entity_name)

        ingested = 0

        # RSS feeds
        for feed in entity_cfg.get("rss_feeds", []):
            for item in fetch_rss(feed, limit=entity_cfg.get("rss_limit", 15)):
                if not item.url:
                    continue
                try:
                    text = fetch_article_text(item.url)
                except Exception:
                    continue

                views = entity_cfg.get("default_views_est", 5000)
                infl = compute_influence(views=views)
                if views < entity_cfg.get("min_views_est", 0):
                    continue

                doc_id = stable_id(f"rss:{item.url}")
                ok = self.p.ingest_document(
                    doc_id=doc_id, entity_id=entity_id, source="rss",
                    url=item.url, title=item.title or "",
                    raw_text=text, language=entity_cfg.get("default_language", "en"),
                    published_at=utcnow(),
                    influence_score=infl, views_est=int(views),
                )
                if ok:
                    ingested += 1

        # SERP search (bounded)
        for q in entity_cfg.get("serp_queries", []):
            for si in serper_search(q, limit=entity_cfg.get("serp_limit", 6)):
                if not si.url:
                    continue
                try:
                    text = fetch_article_text(si.url)
                except Exception:
                    continue
                views = entity_cfg.get("default_views_est", 8000)
                infl = compute_influence(views=views)
                doc_id = stable_id(f"serp:{si.url}")
                ok = self.p.ingest_document(
                    doc_id=doc_id, entity_id=entity_id, source="news",
                    url=si.url, title=si.title or "",
                    raw_text=text, language=entity_cfg.get("default_language", "en"),
                    published_at=utcnow(),
                    influence_score=infl, views_est=int(views),
                )
                if ok:
                    ingested += 1

        return ingested

class ProcessingWorker:
    def __init__(self, session: Session):
        self.s = session
        self.p = Pipeline(session)

    def run_once(self, entity_id: str) -> PipelineStats:
        stats = PipelineStats()

        docs = self.s.scalars(select(Document).where(Document.entity_id == entity_id)).all()

        for d in docs:
            # extract claims if none exist
            if not d.claims:
                stats.extracted_claims += self.p.extract_and_canonicalize(d)

        canonicals = self.s.scalars(select(CanonicalClaim).where(CanonicalClaim.entity_id == entity_id)).all()

        for cc in canonicals:
            stats.verified_claims += self.p.verify_claims_for_canonical(entity_id, cc.id)
            gs = self.p.compute_gap_for_canonical(entity_id, cc.id)
            if gs:
                stats.scored_canonicals += 1

        return stats
