from __future__ import annotations

import json
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import requests

import config
from core.schemas import Paper


def _load_prompt(name: str) -> str:
    path = config.PROMPTS_DIR / f"{name}.txt"
    return path.read_text(encoding="utf-8")


def format_literature_context(papers: list[Paper]) -> str:
    if not papers:
        return (
            "(No relevant literature was retrieved. "
            "Reason carefully from established scientific knowledge.)"
        )

    blocks: list[str] = []
    for index, paper in enumerate(papers, start=1):
        abstract = paper.abstract[:600] if paper.abstract else "No abstract"
        blocks.append(
            f"[{index}] {paper.title} ({paper.year or 'N/A'})\n"
            f"Abstract: {abstract}\n"
            f"URL: {paper.url or 'N/A'}"
        )
    return "\n\n".join(blocks)


def _search_semantic_scholar(query: str, limit: int) -> list[Paper]:
    url = "https://api.semanticscholar.org/graph/v1/paper/search"
    params = {
        "query": query,
        "limit": limit,
        "fields": "paperId,title,abstract,year,citationCount,url",
    }
    headers: dict[str, str] = {}
    if config.SEMANTIC_SCHOLAR_API_KEY:
        headers["x-api-key"] = config.SEMANTIC_SCHOLAR_API_KEY

    response = requests.get(url, params=params, headers=headers, timeout=30)
    response.raise_for_status()
    data = response.json().get("data", [])

    papers: list[Paper] = []
    for item in data:
        papers.append(
            Paper(
                paper_id=item.get("paperId") or item.get("title", "unknown"),
                title=item.get("title") or "Untitled",
                abstract=item.get("abstract") or "",
                year=item.get("year"),
                citation_count=item.get("citationCount"),
                url=item.get("url") or "",
            )
        )
    return papers


def _search_pubmed(query: str, limit: int) -> list[Paper]:
    search_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    search_params = {
        "db": "pubmed",
        "term": query,
        "retmax": limit,
        "retmode": "json",
        "tool": "ai-coscientist",
        "email": config.NCBI_EMAIL,
    }
    if config.NCBI_API_KEY:
        search_params["api_key"] = config.NCBI_API_KEY

    search_resp = requests.get(search_url, params=search_params, timeout=30)
    search_resp.raise_for_status()
    pmids = search_resp.json().get("esearchresult", {}).get("idlist", [])
    if not pmids:
        return []

    time.sleep(0.35)
    fetch_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
    fetch_params = {
        "db": "pubmed",
        "id": ",".join(pmids),
        "retmode": "xml",
        "tool": "ai-coscientist",
        "email": config.NCBI_EMAIL,
    }
    if config.NCBI_API_KEY:
        fetch_params["api_key"] = config.NCBI_API_KEY

    fetch_resp = requests.get(fetch_url, params=fetch_params, timeout=30)
    fetch_resp.raise_for_status()
    root = ET.fromstring(fetch_resp.text)

    papers: list[Paper] = []
    for article in root.findall(".//PubmedArticle"):
        pmid = article.findtext(".//PMID") or "unknown"
        title = article.findtext(".//ArticleTitle") or "Untitled"
        abstract_parts = [
            node.text or ""
            for node in article.findall(".//AbstractText")
        ]
        abstract = " ".join(part.strip() for part in abstract_parts if part).strip()
        year_text = article.findtext(".//PubDate/Year")
        year = int(year_text) if year_text and year_text.isdigit() else None
        papers.append(
            Paper(
                paper_id=f"PMID:{pmid}",
                title=title,
                abstract=abstract,
                year=year,
                url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
            )
        )
    return papers


def _load_cached_papers(cache_key: str) -> list[Paper]:
    cache_path = config.PAPER_CACHE_DIR / f"{cache_key}_papers.json"
    if not cache_path.exists():
        return []

    raw_items = json.loads(cache_path.read_text(encoding="utf-8"))
    papers: list[Paper] = []
    for item in raw_items:
        papers.append(
            Paper(
                paper_id=item.get("paperId") or item.get("paper_id") or item["title"],
                title=item["title"],
                abstract=item.get("abstract", ""),
                year=item.get("year"),
                citation_count=item.get("citationCount") or item.get("citation_count"),
                url=item.get("url", ""),
            )
        )
    return papers


def search_literature(
    query: str,
    limit: int | None = None,
    cache_key: str | None = None,
    offline: bool = False,
) -> list[Paper]:
    limit = limit or config.PAPERS_PER_SEARCH

    if offline and cache_key:
        cached = _load_cached_papers(cache_key)
        if cached:
            return cached[:limit]

    if not offline:
        try:
            papers = _search_semantic_scholar(query, limit)
            if papers:
                return papers
        except requests.RequestException:
            pass

        try:
            papers = _search_pubmed(query, limit)
            if papers:
                return papers
        except requests.RequestException:
            pass

    if cache_key:
        cached = _load_cached_papers(cache_key)
        if cached:
            return cached[:limit]

    return []


def load_demo_cases() -> list[dict]:
    path = config.DATA_DIR / "demo_cases.json"
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))
