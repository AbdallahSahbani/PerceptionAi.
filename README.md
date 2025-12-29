# Perception Intel — Perception Intelligence Backend (MVP → Production Skeleton)

This repository implements a **bounded, influence-weighted, evidence-based** system that detects divergence between:
- **Public belief signals** (claims in public content, weighted by influence and integrated over time), and
- **Ground truth** provided/curated by each Entity.

It powers dashboard widgets like **Top Misconceptions**, **Contradictions**, **Pending Actions**, and **Pipeline Status**.

## What this is
- ✅ Configured sensor network (bounded ingestion)
- ✅ Claim extraction + canonical clustering
- ✅ NLI-style verification against entity ground truth
- ✅ GapScore using influence-weighted belief mass (Riemann sum) + growth + reach
- ✅ Auditable traces (document → claim → canonical → verdict → score)

## Quick start (local)
1) Copy env
```bash
cp .env.example .env
```

2) Start Postgres (and optional Redis)
```bash
docker compose up -d
```

3) Install + run API
```bash
python -m venv .venv && source .venv/bin/activate
pip install -e .
uvicorn perception_intel.api.main:app --reload
```

4) Run one pipeline cycle (uses RSS + optional Serper)
```bash
python scripts/run_pipeline.py --entity-config data/entity_config.example.json --ground-truth data/ground_truth.example.json
```

## Dashboard API
- `GET /api/overview`
- `GET /api/top-misconceptions?limit=10`
- `GET /api/recent-claims?limit=10`
- `GET /api/pipeline-status`

## Diagrams
- Mermaid: `docs/system_diagram.mmd`
- Notes: `docs/architecture_notes.md`

## CrewAI / LangGraph
- CrewAI runner: `scripts/run_crewai.py`
- LangGraph runner: `scripts/run_langgraph.py`

> Platform connectors (X/TikTok/Instagram) should use official APIs. This repo includes a working RSS connector + a Serper-based web search connector as a bounded ingestion example.
