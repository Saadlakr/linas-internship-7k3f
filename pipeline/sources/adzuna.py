"""Adzuna API source (free key: https://developer.adzuna.com).

Enabled only when ADZUNA_APP_ID and ADZUNA_APP_KEY are set.
"""
from __future__ import annotations

import os

import requests

from ..normalize import job_id

SEARCH_URL = "https://api.adzuna.com/v1/api/jobs/fr/search/1"


def fetch(profile: dict, log=print) -> list[dict]:
    app_id = os.environ.get("ADZUNA_APP_ID")
    app_key = os.environ.get("ADZUNA_APP_KEY")
    if not app_id or not app_key:
        log("[adzuna] skipped (no API keys)")
        return []

    jobs: list[dict] = []
    for lane, cfg in profile["search"]["lanes"].items():
        params = {
            "app_id": app_id,
            "app_key": app_key,
            "what": cfg["queries"][0],
            "where": "Paris",
            "results_per_page": 30,
            "max_days_old": 21,
            "content-type": "application/json",
        }
        try:
            resp = requests.get(SEARCH_URL, params=params, timeout=30)
            resp.raise_for_status()
            results = resp.json().get("results", [])
        except Exception as exc:
            log(f"[adzuna] {lane} failed: {exc}")
            continue
        log(f"[adzuna] {lane}: {len(results)}")
        for item in results:
            title = item.get("title") or ""
            url = item.get("redirect_url") or ""
            if not title or not url:
                continue
            company = (item.get("company") or {}).get("display_name") or "Entreprise non précisée"
            jobs.append({
                "id": job_id(url, title, company),
                "title": title,
                "company": company,
                "location": (item.get("location") or {}).get("display_name") or "",
                "url": url,
                "description": (item.get("description") or "")[:1200],
                "date_posted": (item.get("created") or "")[:10],
                "contract": item.get("contract_time") or "",
                "source": "Adzuna",
                "lane_hint": lane,
            })
    return jobs
