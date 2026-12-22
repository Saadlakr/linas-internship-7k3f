import json
from datetime import date
from pathlib import Path

from pipeline.dedupe import dedupe, merge_with_cache
from pipeline.normalize import contains, fold, job_id
from pipeline.scoring import classify_lane, is_too_senior, rank_jobs, score_job

PROFILE = json.loads((Path(__file__).resolve().parent.parent / "profile" / "lina_profile.json").read_text(encoding="utf-8"))


def job(**kwargs):
    base = {"title": "", "company": "Acme", "location": "Paris, France", "description": "",
            "url": "https://example.com/1", "date_posted": date.today().isoformat()}
    base.update(kwargs)
    return base


def test_fold_removes_accents():
    assert fold("Île-de-France  Data") == "ile-de-france data"


def test_contains_is_word_bounded():
    assert contains("research team", "sea") is False
    assert contains("stage en marketing digital", "marketing digital") is True


def test_job_id_is_stable():
    a = job_id("https://x/1", "Stage Marketing", "Acme")
    b = job_id("https://x/1", "stage marketing", "acme")
    assert a == b


def test_classify_lane_marketing():
    lane, hits, _ = classify_lane(job(title="Stage marketing digital", description="campagnes CRM"), PROFILE)
    assert lane == "Marketing digital"
    assert hits > 0


def test_classify_lane_product():
    lane, _, _ = classify_lane(job(title="Stage Product Owner", description="backlog agile scrum"), PROFILE)
    assert lane == "Product management"


def test_too_senior_blocks_senior_titles():
    assert is_too_senior(job(title="Senior Product Manager")) is True
    assert is_too_senior(job(title="Stage product manager")) is False


def test_score_is_bounded_and_has_reasons():
    j = score_job(job(title="Stage marketing digital", description="Power BI et Google Analytics"), PROFILE)
    assert 0 <= j["score"] <= 100
    assert j["lane"] == "Marketing digital"
    assert "Power BI" in j["matched_skills"]
    assert j["reasons"]


def test_rank_jobs_drops_senior_and_sorts():
    jobs = [
        job(title="Senior Marketing Director", url="https://x/1"),
        job(title="Stage marketing digital", url="https://x/2"),
        job(title="Stage data analyst", url="https://x/3", description="SQL Power BI"),
    ]
    ranked = rank_jobs(jobs, PROFILE)
    assert all("Senior" not in j["title"] for j in ranked)
    assert ranked[0]["score"] >= ranked[-1]["score"]


def test_dedupe_keeps_richest_entry():
    jobs = [
        job(title="Stage Marketing", description="court"),
        job(title="stage marketing", description="une description beaucoup plus longue"),
    ]
    out = dedupe(jobs)
    assert len(out) == 1
    assert "longue" in out[0]["description"]


def test_merge_with_cache_keeps_recent_drops_old():
    today = date(2026, 12, 22)
    fresh = [{"id": "new", "title": "Nouveau", "last_seen": today.isoformat()}]
    cache = [
        {"id": "recent", "title": "Récent", "last_seen": (date(2026, 12, 10)).isoformat()},
        {"id": "old", "title": "Vieux", "last_seen": (date(2026, 10, 1)).isoformat()},
    ]
    merged = merge_with_cache(fresh, cache, today=today)
    ids = {j["id"] for j in merged}
    assert ids == {"new", "recent"}
