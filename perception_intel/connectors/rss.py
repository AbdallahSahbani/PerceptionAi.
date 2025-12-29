from __future__ import annotations
from dataclasses import dataclass
from typing import List
import feedparser
import requests
from bs4 import BeautifulSoup

@dataclass
class RSSItem:
    url: str
    title: str
    published: str

def fetch_rss(feed_url: str, limit: int = 20) -> List[RSSItem]:
    d = feedparser.parse(feed_url)
    items: List[RSSItem] = []
    for e in d.entries[:limit]:
        items.append(RSSItem(
            url=getattr(e, "link", ""),
            title=getattr(e, "title", ""),
            published=getattr(e, "published", "") or getattr(e, "updated", "")
        ))
    return items

def fetch_article_text(url: str, timeout: int = 15) -> str:
    r = requests.get(url, timeout=timeout, headers={"User-Agent": "PerceptionIntel/0.1"})
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    article = soup.find("article")
    if article:
        return article.get_text(" ", strip=True)
    paras = soup.find_all("p")
    return " ".join(p.get_text(" ", strip=True) for p in paras[:60])
