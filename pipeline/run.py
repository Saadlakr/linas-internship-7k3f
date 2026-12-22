"""Daily refresh: collect -> dedupe -> merge cache -> rank -> build site."""
from __future__ import annotations

import json
from pathlib import Path

from .build_site import build
from .dedupe import dedupe, merge_with_cache
from .normalize import clean_contract, clean_location
from .scoring import rank_jobs
from .sources import SOURCES

ROOT = Path(__file__).resolve().parent.parent
PROFILE_PATH = ROOT / "profile" / "lina_profile.json"
CACHE_PATH = ROOT / "data" / "jobs_cache.json"


def load_profile() -> dict:
    return json.loads(PROFILE_PATH.read_text(encoding="utf-8"))


def load_cache() -> list[dict]:
    if not CACHE_PATH.exists():
        return []
    try:
        return json.loads(CACHE_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []


def save_cache(jobs: list[dict]) -> None:
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    CACHE_PATH.write_text(json.dumps(jobs, ensure_ascii=False, indent=1), encoding="utf-8")


def main(from_cache: bool = False) -> int:
    profile = load_profile()
    if from_cache:
        print("[run] rebuilding from cache (no scraping)")
        collected = load_cache()
    else:
        collected = []
        for source in SOURCES:
            collected.extend(source.fetch(profile))

    for job in collected:
        job["location"] = clean_location(job.get("location"))
        job["contract"] = clean_contract(job.get("contract"))

    fresh = dedupe(collected)
    merged = merge_with_cache(fresh, load_cache())
    ranked = rank_jobs(merged, profile)
    kept = ranked[: int(profile["search"].get("max_kept", 120))]

    save_cache(kept)
    out = build(kept, profile)
    print(f"[run] fresh={len(fresh)} merged={len(merged)} kept={len(kept)} -> {out}")
    return 0


if __name__ == "__main__":
    import sys
    raise SystemExit(main(from_cache="--from-cache" in sys.argv))
