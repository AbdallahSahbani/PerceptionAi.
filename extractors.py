from __future__ import annotations
import re
from typing import List

CLAIM_PATTERNS = [
    r"\b(is|are)\s+(completely\s+)?(banned|illegal|not allowed)\b",
    r"\b(you\s+can('t|not)|cannot)\b",
    r"\b(will\s+be\s+arrested|go\s+to\s+jail)\b",
    r"\b(always|never|everywhere)\b",
]

def split_sentences(text: str) -> List[str]:
    return re.split(r"(?<=[.!?])\s+", (text or "").strip())

def extract_claims(text: str, max_claims: int = 8) -> List[str]:
    if not text:
        return []
    sents = split_sentences(text)
    out: List[str] = []
    for s in sents:
        s2 = re.sub(r"\s+", " ", s).strip()
        if len(s2) < 15:
            continue
        if any(re.search(p, s2, flags=re.I) for p in CLAIM_PATTERNS):
            out.append(s2)
        if len(out) >= max_claims:
            break
    return out
