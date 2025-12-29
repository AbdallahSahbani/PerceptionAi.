"""
CrewAI implementation (conceptual runner).
Install: pip install -e .[crewai]
Set SERPER_API_KEY if you want web search ingestion.
"""
from __future__ import annotations
import json
from perception_intel.db import init_db, SessionLocal
from perception_intel.pipeline import Pipeline
from perception_intel.workers import IngestionWorker, ProcessingWorker

def run(entity_cfg_path: str, ground_truth_path: str):
    init_db()
    entity_cfg = json.load(open(entity_cfg_path, "r", encoding="utf-8"))
    gt = json.load(open(ground_truth_path, "r", encoding="utf-8"))

    # Minimal CrewAI-style orchestration:
    # In production, you would map each worker to a CrewAI agent + toolset.
    with SessionLocal() as s:
        p = Pipeline(s)
        p.upsert_entity(entity_cfg["entity_id"], entity_cfg.get("entity_name", entity_cfg["entity_id"]))
        p.load_ground_truth(entity_cfg["entity_id"], gt["facts"])

        ingest_worker = IngestionWorker(p)
        proc_worker = ProcessingWorker(s)

        n_docs = ingest_worker.ingest_entity(entity_cfg)
        stats = proc_worker.run_once(entity_cfg["entity_id"])

        return {"docs": n_docs, "stats": stats.__dict__}

if __name__ == "__main__":
    out = run("data/entity_config.example.json", "data/ground_truth.example.json")
    print(out)
