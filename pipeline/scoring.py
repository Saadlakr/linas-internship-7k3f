"""Scoring and lane classification for a job against Lina's profile."""
from __future__ import annotations

from datetime import date, datetime

from .normalize import contains, fold

SENIOR_WORDS = ["senior", "directeur", "director", "head of", " vp", "vice president",
                "principal", "partner", "lead ", "responsable", "manager", "expert"]
JUNIOR_WORDS = ["stage", "stagiaire", "intern", "internship", "alternance", "apprenti",
                "junior", "graduate", "trainee", "assistant", "assistante"]

LANE_COLORS = {
    "Marketing digital": "#f7a8c4",
    "Transformation digitale": "#c9b8f0",
    "Product management": "#9fd4c4",
    "Data marketing & BI": "#f2c48d",
}


def _text(job: dict) -> str:
    return " ".join(str(job.get(k) or "") for k in ("title", "description", "company"))


def classify_lane(job: dict, profile: dict) -> tuple[str, int, list[str]]:
    """Return (strongest lane, hit count, lanes hit)."""
    text = _text(job)
    title = str(job.get("title") or "")
    lanes = profile["search"]["lanes"]
    best, best_hits, hit_lanes = "Marketing digital", -1, []
    for lane, cfg in lanes.items():
        hits = 0
        matched = []
        for kw in cfg["keywords"]:
            if contains(title, kw):
                hits += 3
                matched.append(kw)
            elif contains(text, kw):
                hits += 1
                matched.append(kw)
        if lane == job.get("lane_hint"):
            hits += 2
        if hits:
            hit_lanes.append(lane)
        if hits > best_hits:
            best, best_hits = lane, hits
    return best, max(best_hits, 0), hit_lanes


def matched_skills(job: dict, profile: dict) -> list[str]:
    text = _text(job)
    found: list[str] = []
    for skills in profile["skills"].values():
        for skill in skills:
            if contains(text, skill):
                found.append(skill)
    return found


def days_old(job: dict, today: date | None = None) -> int | None:
    posted = job.get("date_posted")
    if not posted:
        return None
    today = today or date.today()
    try:
        d = datetime.strptime(str(posted)[:10], "%Y-%m-%d").date()
    except ValueError:
        return None
    return max((today - d).days, 0)


def is_too_senior(job: dict) -> bool:
    title = fold(job.get("title") or "")
    has_senior = any(w in title for w in SENIOR_WORDS)
    has_junior = any(w in title for w in JUNIOR_WORDS)
    return has_senior and not has_junior


def score_job(job: dict, profile: dict, today: date | None = None) -> dict:
    """Attach score, lane, reasons to a job and return it."""
    lane, lane_hits, _ = classify_lane(job, profile)
    skills = matched_skills(job, profile)
    title = fold(job.get("title") or "")
    location = fold(job.get("location") or "")

    score = 18.0
    score += min(lane_hits * 5, 30)
    score += min(len(skills) * 3, 21)

    is_junior = any(w in title for w in JUNIOR_WORDS)
    if is_junior:
        score += 8
    if is_too_senior(job):
        score -= 35

    if any(w in location for w in ("paris", "ile-de-france", "idf", "75", "92", "93", "94")):
        score += 8
    elif "remote" in location or "teletravail" in location:
        score += 4

    age = days_old(job, today)
    if age is not None:
        score += 8 if age <= 3 else 5 if age <= 7 else 2 if age <= 14 else 0

    job["score"] = int(max(0, min(100, round(score))))
    job["lane"] = lane
    job["lane_color"] = LANE_COLORS.get(lane, "#f7a8c4")
    job["matched_skills"] = skills[:6]
    job["days_old"] = age

    reasons = []
    if is_junior:
        reasons.append("Poste junior / stage")
    reasons.append(lane)
    reasons += skills[:4]
    if "paris" in location or "ile-de-france" in location:
        reasons.append("À Paris / IDF")
    if age is not None and age <= 7:
        reasons.append("Publié récemment")
    job["reasons"] = reasons
    return job


def rank_jobs(jobs: list[dict], profile: dict, today: date | None = None) -> list[dict]:
    scored = [score_job(j, profile, today) for j in jobs if not is_too_senior(j)]
    return sorted(scored, key=lambda j: (-j["score"], j.get("date_posted") or "", j.get("title") or ""))
