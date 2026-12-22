"""Text helpers shared by sources, scoring and the site builder."""
from __future__ import annotations

import hashlib
import re
import unicodedata

_WS = re.compile(r"\s+")


def strip_accents(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    return "".join(c for c in text if not unicodedata.combining(c))


def fold(text: str) -> str:
    """Lowercase, accent-free, whitespace-collapsed text for matching."""
    if not text:
        return ""
    return _WS.sub(" ", strip_accents(str(text)).lower()).strip()


def contains(haystack: str, needle: str) -> bool:
    """Word-ish containment: 'sea' should not match 'research'."""
    hay = fold(haystack)
    nee = fold(needle)
    if not nee:
        return False
    return re.search(r"(?<![a-z0-9])" + re.escape(nee) + r"(?![a-z0-9])", hay) is not None


def clean_location(value) -> str:
    """Indeed encodes Île-de-France as 'A8' in its location strings."""
    if value is None:
        return ""
    text = str(value).strip()
    if text.lower() in ("nan", "none", "nat"):
        return ""
    return text.replace(", A8,", ", Île-de-France,").replace(", A8", ", Île-de-France")


CONTRACT_LABELS = {"internship": "Stage", "fulltime": "CDI", "parttime": "Temps partiel",
                   "contract": "Freelance", "temporary": "Intérim", "volunteer": "Bénévolat"}


def clean_contract(value) -> str:
    raw = str(value or "").strip()
    if raw.lower() in ("nan", "none", "nat"):
        return ""
    parts = [p.strip() for p in raw.split(",") if p.strip()]
    mapped = [CONTRACT_LABELS.get(p.lower(), p) for p in parts]
    return " · ".join(dict.fromkeys(mapped))


def job_id(url: str, title: str, company: str) -> str:
    seed = (url or "") + "|" + fold(title) + "|" + fold(company)
    return hashlib.sha1(seed.encode("utf-8")).hexdigest()[:12]
