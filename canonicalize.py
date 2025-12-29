from __future__ import annotations
import re, hashlib

def canonical_id(text: str) -> str:
    t = (text or "").lower()
    t = re.sub(r"[^a-z0-9\s]", "", t)
    t = re.sub(r"\s+", " ", t).strip()
    return hashlib.sha1(t.encode("utf-8")).hexdigest()
