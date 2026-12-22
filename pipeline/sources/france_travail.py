"""France Travail (ex Pôle emploi) official API source.

Enabled only when FRANCE_TRAVAIL_CLIENT_ID and FRANCE_TRAVAIL_CLIENT_SECRET
are set. Free registration: https://francetravail.io
"""
from __future__ import annotations

import os
from datetime import date

import requests

from ..normalize import job_id

TOKEN_URL = ("https://entreprise.francetravail.fr/connexion/oauth2/access_token"
             "?realm=%2Fpartenaire")
SEARCH_URL = "https://api.francetravail.io/partenaire/offresdemploi/v2/offres/search"
DEPARTEMENTS = "75,92,93,94,77,78,91,95"


def _token(session: requests.Session) -> str:
    resp = session.post(TOKEN_URL, data={
        "grant_type": "client_credentials",
        "client_id": os.environ["FRANCE_TRAVAIL_CLIENT_ID"],
        "client_secret": os.environ["FRANCE_TRAVAIL_CLIENT_SECRET"],
        "scope": "api_offresdemploi",
    })
    resp.raise_for_status()
    return resp.json()["access_token"]


def fetch(profile: dict, log=print) -> list[dict]:
    if not os.environ.get("FRANCE_TRAVAIL_CLIENT_ID") or not os.environ.get("FRANCE_TRAVAIL_CLIENT_SECRET"):
        log("[france-travail] skipped (no API keys)")
        return []

    session = requests.Session()
    try:
        token = _token(session)
    except Exception as exc:
        log(f"[france-travail] auth failed: {exc}")
        return []

    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    jobs: list[dict] = []
    for lane, cfg in profile["search"]["lanes"].items():
        keys = " ".join(cfg["keywords"][:3])
        params = {
            "motsCles": keys,
            "departement": DEPARTEMENTS,
            "typeContrat": "E2,MIS",  # mission intérim / stage
            "range": "0-39",
        }
        try:
            resp = session.get(SEARCH_URL, headers=headers, params=params, timeout=30)
            if resp.status_code == 204:
                continue
            resp.raise_for_status()
            results = resp.json().get("resultats", [])
        except Exception as exc:
            log(f"[france-travail] {lane} failed: {exc}")
            continue
        log(f"[france-travail] {lane}: {len(results)}")
        for item in results:
            title = item.get("intitule") or ""
            url = (item.get("origineOffre") or {}).get("urlOrigine") or ""
            if not title or not url:
                continue
            lieu = (item.get("lieuTravail") or {}).get("libelle") or ""
            entreprise = (item.get("entreprise") or {}).get("nom") or "Entreprise non précisée"
            jobs.append({
                "id": job_id(url, title, entreprise),
                "title": title,
                "company": entreprise,
                "location": lieu,
                "url": url,
                "description": (item.get("description") or "")[:1200],
                "date_posted": (item.get("dateCreation") or "")[:10],
                "contract": item.get("typeContratLibelle") or "",
                "source": "France Travail",
                "lane_hint": lane,
            })
    return jobs
