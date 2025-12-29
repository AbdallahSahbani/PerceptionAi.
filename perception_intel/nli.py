from __future__ import annotations
from typing import Tuple

def nli_verify(premise: str, hypothesis: str) -> Tuple[str, float]:
    """
    Returns (label, prob), label ∈ {entail, contradict, neutral}.
    Uses transformers MNLI if installed; else a conservative heuristic fallback.
    """
    premise = (premise or "").strip()
    hypothesis = (hypothesis or "").strip()

    # Try transformers if available
    try:
        from transformers import pipeline  # type: ignore
        clf = pipeline("text-classification", model="roberta-large-mnli")
        out = clf({"text": premise, "text_pair": hypothesis}, top_k=3)
        best = max(out, key=lambda x: float(x["score"]))
        lab = str(best["label"]).lower()
        if "entail" in lab:
            return "entail", float(best["score"])
        if "contrad" in lab:
            return "contradict", float(best["score"])
        return "neutral", float(best["score"])
    except Exception:
        p = premise.lower()
        h = hypothesis.lower()

        # contradiction cues (very conservative)
        if ("permitted" in p or "allowed" in p) and ("banned" in h or "illegal" in h or "not allowed" in h):
            return "contradict", 0.78
        if ("banned" in p or "illegal" in p or "not allowed" in p) and ("allowed" in h or "permitted" in h):
            return "contradict", 0.78

        # entail cues
        if ("banned" in p or "illegal" in p or "not allowed" in p) and ("banned" in h or "illegal" in h or "not allowed" in h):
            return "entail", 0.62

        return "neutral", 0.55

def truth_label_from_nli(label: str, prob: float) -> str:
    if label == "entail" and prob >= 0.70:
        return "correct"
    if label == "contradict" and prob >= 0.70:
        return "incorrect"
    return "unverifiable"
