"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}

TRACKING_PARAMS = {"ref", "source", "fbclid", "gclid", "mc_cid", "mc_eid"}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    if not city:
        return ""
    c = " ".join(str(city).strip().split())
    return CITY_ALIASES.get(c.lower(), c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if experience is None:
        return None
    e = str(experience).lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1


def _canonical_url(url):
    if not url:
        return ""
    parts = urlsplit(str(url).strip())
    kept = [
        (k, v)
        for k, v in parse_qsl(parts.query, keep_blank_values=True)
        if not k.lower().startswith("utm_") and k.lower() not in TRACKING_PARAMS
    ]
    return urlunsplit((
        parts.scheme.lower(),
        parts.netloc.lower(),
        parts.path.rstrip("/"),
        urlencode(sorted(kept)),
        "",
    ))


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city or same canonical URL)."""
    seen_keys, seen_urls, out = set(), set(), []
    for j in jobs:
        k = (
            " ".join(str(j.get("company", "")).strip().lower().split()),
            " ".join(str(j.get("title", "")).strip().lower().split()),
            normalize_city(j.get("city", "")).lower(),
        )
        u = _canonical_url(j.get("url", ""))
        if k in seen_keys or (u and u in seen_urls):
            continue
        seen_keys.add(k)
        if u:
            seen_urls.add(u)
        out.append(j)
    return out


def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Clean, deduplicate, filter, and sort jobs newest first."""
    cleaned = [dict(j, city=normalize_city(j.get("city", ""))) for j in dedupe(jobs)]
    if fresher_only:
        cleaned = [j for j in cleaned if is_fresher(j)]
    if city and str(city).strip():
        target_city = normalize_city(city).lower()
        cleaned = [j for j in cleaned if j["city"].lower() == target_city]
    if role_contains and str(role_contains).strip():
        needle = str(role_contains).strip().lower()
        cleaned = [j for j in cleaned if needle in str(j.get("title", "")).lower()]
    cleaned.sort(key=lambda j: str(j.get("posted_on", "")), reverse=True)
    return cleaned
