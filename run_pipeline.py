from __future__ import annotations
import argparse, json
from perception_intel.db import init_db, SessionLocal
from perception_intel.pipeline import Pipeline
from perception_intel.workers import IngestionWorker, ProcessingWorker

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--entity-config", required=True)
    ap.add_argument("--ground-truth", required=True)
    args = ap.parse_args()

    init_db()

    entity_cfg = json.load(open(args.entity_config, "r", encoding="utf-8"))
    gt = json.load(open(args.ground_truth, "r", encoding="utf-8"))

    with SessionLocal() as s:
        p = Pipeline(s)
        p.upsert_entity(entity_cfg["entity_id"], entity_cfg.get("entity_name", entity_cfg["entity_id"]))
        p.load_ground_truth(entity_cfg["entity_id"], gt["facts"])

        ingest = IngestionWorker(p)
        n = ingest.ingest_entity(entity_cfg)
        print(f"Ingested {n} documents")

        proc = ProcessingWorker(s)
        stats = proc.run_once(entity_cfg["entity_id"])
        print(stats)

if __name__ == "__main__":
    main()
