"""JobSpy source: Indeed + LinkedIn around Paris."""
from __future__ import annotations

import sys

from ..normalize import clean_contract, clean_location, job_id


def _clean(value) -> str:
    if value is None:
        return ""
    text = str(value).strip()
    return "" if text.lower() in ("nan", "none", "nat") else text


def _contract(value) -> str:
    return clean_contract(_clean(value))


def fetch(profile: dict, log=print) -> list[dict]:
    try:
        from jobspy import scrape_jobs
    except Exception as exc:  # pragma: no cover
        log(f"[jobspy] not installed: {exc}")
        return []

    search = profile["search"]
    location = search["locations"][0]
    hours_old = int(search.get("hours_old", 504))
    wanted = int(search.get("results_per_query", 30))
    jobs: list[dict] = []

    for lane, cfg in search["lanes"].items():
        for query in cfg["queries"]:
            try:
                df = scrape_jobs(
                    site_name=["indeed", "linkedin"],
                    search_term=query,
                    location=location,
                    results_wanted=wanted,
                    country_indeed=search.get("country_indeed", "france"),
                    hours_old=hours_old,
                    linkedin_fetch_description=False,
                    verbose=0,
                )
            except Exception as exc:
                log(f"[jobspy] {query!r} failed: {exc}")
                continue
            if df is None or len(df) == 0:
                log(f"[jobspy] {query!r}: 0")
                continue
            log(f"[jobspy] {query!r}: {len(df)}")
            for _, row in df.iterrows():
                title = _clean(row.get("title"))
                company = _clean(row.get("company"))
                url = _clean(row.get("job_url"))
                if not title or not url:
                    continue
                jobs.append({
                    "id": job_id(url, title, company),
                    "title": title,
                    "company": company or "Entreprise non précisée",
                    "location": clean_location(row.get("location")),
                    "url": url,
                    "description": _clean(row.get("description"))[:1200],
                    "date_posted": _clean(row.get("date_posted"))[:10],
                    "contract": _contract(row.get("job_type")),
                    "source": _clean(row.get("site")).capitalize() or "Job board",
                    "lane_hint": lane,
                })
    return jobs
