"""Render site/template.html + job data into site/index.html."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "site" / "template.html"
OUTPUT = ROOT / "site" / "index.html"


def _json_for_script(data) -> str:
    text = json.dumps(data, ensure_ascii=False, indent=None)
    return text.replace("</", "<\\/")


def build(jobs: list[dict], profile: dict, generated_at: datetime | None = None) -> Path:
    generated_at = generated_at or datetime.now(timezone.utc)
    template = TEMPLATE.read_text(encoding="utf-8")
    html = (template
            .replace("__JOBS_JSON__", _json_for_script(jobs))
            .replace("__PROFILE_JSON__", _json_for_script(profile))
            .replace("__GENERATED_AT__", generated_at.isoformat(timespec="minutes")))
    OUTPUT.write_text(html, encoding="utf-8")
    return OUTPUT


if __name__ == "__main__":
    print("Use pipeline.run instead.")
