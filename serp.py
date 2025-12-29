from __future__ import annotations
from dataclasses import dataclass
from typing import List
import os, requests

@dataclass
class SerpItem:
    url: str
    title: str
    source: str

def serper_search(query: str, limit: int = 8) -> List[SerpItem]:
    key = os.getenv("SERPER_API_KEY", "")
    if not key:
        return []
    r = requests.post(
        "https://google.serper.dev/search",
        headers={"X-API-KEY": key, "Content-Type": "application/json"},
        json={"q": query, "num": limit},
        timeout=20,
    )
    r.raise_for_status()
    data = r.json()
    out: List[SerpItem] = []
    for item in (data.get("organic") or [])[:limit]:
        out.append(SerpItem(
            url=item.get("link", ""),
            title=item.get("title", ""),
            source="serp"
        ))
    return out
