"""
LangGraph implementation (conceptual runner).
Install: pip install -e .[langgraph]
"""
from __future__ import annotations
import json
from typing import TypedDict, Any

from perception_intel.db import init_db, SessionLocal
from perception_intel.pipeline import Pipeline
from perception_intel.workers import IngestionWorker, ProcessingWorker

def build_graph():
    try:
        from langgraph.graph import StateGraph, END  # type: ignore
    except Exception:
        raise SystemExit("LangGraph not installed. pip install -e .[langgraph]")

    class State(TypedDict, total=False):
        entity_cfg: dict
        gt: dict
        ingested: int
        processed: dict

    def load_state(state: State) -> State:
        return state

    def ingest_node(state: State) -> State:
        with SessionLocal() as s:
            p = Pipeline(s)
            ec = state["entity_cfg"]
            p.upsert_entity(ec["entity_id"], ec.get("entity_name", ec["entity_id"]))
            p.load_ground_truth(ec["entity_id"], state["gt"]["facts"])
            ing = IngestionWorker(p)
            state["ingested"] = ing.ingest_entity(ec)
        return state

    def process_node(state: State) -> State:
        with SessionLocal() as s:
            proc = ProcessingWorker(s)
            stats = proc.run_once(state["entity_cfg"]["entity_id"])
            state["processed"] = stats.__dict__
        return state

    g = StateGraph(State)
    g.add_node("load", load_state)
    g.add_node("ingest", ingest_node)
    g.add_node("process", process_node)
    g.set_entry_point("load")
    g.add_edge("load", "ingest")
    g.add_edge("ingest", "process")
    g.add_edge("process", END)
    return g.compile()

if __name__ == "__main__":
    init_db()
    ec = json.load(open("data/entity_config.example.json", "r", encoding="utf-8"))
    gt = json.load(open("data/ground_truth.example.json", "r", encoding="utf-8"))
    app = build_graph()
    result = app.invoke({"entity_cfg": ec, "gt": gt})
    print(result)
