"""De-duplication and cache merging for job lists."""
from __future__ import annotations

from datetime import date, datetime, timedelta

from .normalize import fold

CACHE_DAYS = 30


def _key(job: dict) -> str:
    return fold(job.get("title") or "") + "::" + fold(job.get("company") or "")


def dedupe(jobs: list[dict]) -> list[dict]:
    """Keep one entry per title+company, preferring richer, older postings."""
    best: dict[str, dict] = {}
    for job in jobs:
        k = _key(job)
        if not k.strip(":"):
            continue
        current = best.get(k)
        if current is None:
            best[k] = job
            continue
        better = (
            len(str(job.get("description") or "")) > len(str(current.get("description") or ""))
            or (not current.get("date_posted") and job.get("date_posted"))
        )
        if better:
            best[k] = job
    return list(best.values())


def merge_with_cache(fresh: list[dict], cache: list[dict], today: date | None = None) -> list[dict]:
    """Fresh jobs win; cached ones stay for CACHE_DAYS after last sighting."""
    today = today or date.today()
    cutoff = (today - timedelta(days=CACHE_DAYS)).isoformat()
    by_id = {j["id"]: j for j in cache if j.get("id")}
    for job in fresh:
        job.setdefault("first_seen", today.isoformat())
        job["last_seen"] = today.isoformat()
        by_id[job["id"]] = job
    kept = []
    for job in by_id.values():
        last = job.get("last_seen") or job.get("first_seen") or ""
        if last >= cutoff:
            kept.append(job)
    return kept
