from __future__ import annotations

import json
from datetime import datetime
from typing import Iterable, List

import requests

from .config import REMOTEOK_ENDPOINT
from .models import JobPosting


class JobSourceError(Exception):
    pass


def fetch_remoteok_jobs(keywords: Iterable[str], max_jobs: int = 20) -> List[JobPosting]:
    """Pull recent jobs from RemoteOK and score them against the keyword list."""
    response = requests.get(REMOTEOK_ENDPOINT, headers={"User-Agent": "autoapply/0.1"}, timeout=15)
    if response.status_code != 200:
        raise JobSourceError(f"RemoteOK responded with {response.status_code}")

    try:
        payload = response.json()
        rows = payload[1:]  # first row is metadata
    except json.JSONDecodeError as exc:  # pragma: no cover
        raise JobSourceError("Invalid JSON from RemoteOK") from exc

    keywords_l = [kw.lower() for kw in keywords if kw]

    scored: List[JobPosting] = []
    for row in rows:
        text_blob = " ".join([
            row.get("position", ""),
            row.get("company", ""),
            " ".join(row.get("tags", []) or []),
            row.get("description", ""),
        ]).lower()
        score = sum(text_blob.count(kw) for kw in keywords_l) + len(set(row.get("tags", []) or []) & set(keywords_l))
        if score == 0:
            continue
        job = JobPosting(
            source="remoteok",
            id=str(row.get("id")),
            title=row.get("position", "Unknown role"),
            company=row.get("company", "Unknown"),
            location=row.get("location"),
            url=row.get("url"),
            description=row.get("description", ""),
            tags=row.get("tags", []) or [],
            posted_at=_parse_unix(row.get("epoch")),
            score=float(score),
        )
        scored.append(job)

    scored.sort(key=lambda job: job.score, reverse=True)
    return scored[:max_jobs]


def _parse_unix(value) -> datetime | None:
    try:
        return datetime.fromtimestamp(int(value))
    except (TypeError, ValueError):  # pragma: no cover
        return None
