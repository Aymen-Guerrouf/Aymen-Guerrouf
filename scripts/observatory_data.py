"""Data layer for THE DEVELOPER OBSERVATORY.

Pulls public GitHub telemetry (profile, repositories, language bytes, commit /
PR search counts and the public contribution calendar) and derives the handful
of signals the SVG plates render. Standard library only.

If any live request fails, the caller falls back to the last committed
data/observatory.json snapshot so the plate can never show half-fresh data.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

SCHEMA = 1
GITHUB_API = "https://api.github.com"
CONTRIB_API = "https://github-contributions-api.jogruber.de/v4"
USER_AGENT = "developer-observatory/1.0 (+https://github.com/Aymen-Guerrouf)"
ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "observatory.json"


class FetchError(RuntimeError):
    pass


def now_utc() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def _request_json(url: str, headers: dict[str, str], timeout: int = 25) -> dict:
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def get_json(url: str, headers: dict[str, str] | None = None, timeout: int = 25,
             attempts: int = 3) -> dict:
    final_headers = {"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"}
    if headers:
        final_headers.update(headers)
    last_error: Exception | None = None
    for attempt in range(attempts):
        try:
            return _request_json(url, final_headers, timeout=timeout)
        except urllib.error.HTTPError as exc:
            last_error = exc
            if exc.code in (403, 429) and attempt + 1 < attempts:
                retry_after = exc.headers.get("Retry-After")
                wait = float(retry_after) if retry_after and retry_after.isdigit() else 4.0 * (attempt + 1)
                time.sleep(min(wait, 20.0))
                continue
            if exc.code >= 500 and attempt + 1 < attempts:
                time.sleep(2.0 * (attempt + 1))
                continue
            raise FetchError(f"GET {url} failed with HTTP {exc.code}") from exc
        except Exception as exc:  # timeouts, DNS, malformed JSON
            last_error = exc
            if attempt + 1 < attempts:
                time.sleep(2.0 * (attempt + 1))
    raise FetchError(f"GET {url} failed: {last_error}")


def _github_headers(username: str) -> dict[str, str]:
    headers: dict[str, str] = {}
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _fetch_repos(username: str, headers: dict[str, str]) -> list[dict]:
    repos: list[dict] = []
    page = 1
    while page <= 10:
        query = urllib.parse.urlencode(
            {"per_page": 100, "page": page, "type": "owner", "sort": "pushed"}
        )
        batch = get_json(f"{GITHUB_API}/users/{urllib.parse.quote(username)}/repos?{query}", headers)
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return repos


def _fetch_languages(repos: list[dict], headers: dict[str, str]) -> dict[str, dict[str, int]]:
    def one(repo: dict) -> tuple[str, dict[str, int]]:
        payload = get_json(repo["languages_url"], headers)
        return repo["name"], {str(k): int(v) for k, v in payload.items()}

    out: dict[str, dict[str, int]] = {}
    with ThreadPoolExecutor(max_workers=6) as pool:
        for name, langs in pool.map(one, repos):
            out[name] = langs
    return out


def _search_total(query: str, headers: dict[str, str], kind: str = "issues") -> int:
    qs = urllib.parse.urlencode({"q": query, "per_page": 1})
    endpoint = "search/commits" if kind == "commits" else "search/issues"
    payload = get_json(f"{GITHUB_API}/{endpoint}?{qs}", headers)
    return int(payload.get("total_count", 0))


def _streaks(entries: list[tuple[str, int]]) -> tuple[dict, dict]:
    """Return (longest, current) streaks for date-sorted (iso, count) entries."""
    best = {"days": 0, "start": None, "end": None}
    run = 0
    run_start = None
    prev: date | None = None
    for iso, count in entries:
        day = date.fromisoformat(iso)
        if count > 0:
            if prev is not None and (day - prev).days == 1:
                run += 1
            else:
                run = 1
                run_start = iso
            if run > best["days"]:
                best = {"days": run, "start": run_start, "end": iso}
            prev = day
        else:
            run = 0
            run_start = None
            prev = None

    current_days = 0
    current_end = None
    if entries and entries[-1][1] > 0:
        cursor = date.fromisoformat(entries[-1][0])
        lookup = {iso: count for iso, count in entries}
        while lookup.get(cursor.isoformat(), 0) > 0:
            if current_end is None:
                current_end = cursor.isoformat()
            current_days += 1
            cursor -= timedelta(days=1)
    return best, {"days": current_days, "end": current_end}


def _derive_contributions(all_payload: dict, last_payload: dict) -> dict:
    last_entries = sorted(
        ((str(x["date"]), int(x["count"])) for x in last_payload.get("contributions", [])),
        key=lambda pair: pair[0],
    )
    if not last_entries:
        raise FetchError("contribution calendar returned no days")
    window_start = date.fromisoformat(last_entries[0][0])
    window_end = date.fromisoformat(last_entries[-1][0])
    counts = dict(last_entries)

    all_entries = sorted(
        ((str(x["date"]), int(x["count"])) for x in all_payload.get("contributions", [])),
        key=lambda pair: pair[0],
    )
    if not all_entries:
        all_entries = last_entries
    year_counts: dict[str, int] = defaultdict(int)
    all_time = 0
    for iso, count in all_entries:
        if date.fromisoformat(iso) <= window_end:
            year_counts[iso[:4]] += count
            all_time += count
    # The API's all-time payload can include future zero-filled days; counts are unaffected.
    year_totals = [{"year": y, "count": year_counts[y]} for y in sorted(year_counts) if year_counts[y] > 0 or y == str(window_end.year)]

    total = sum(counts.values())
    active_days = sum(1 for _, count in last_entries if count > 0)
    peak = max(count for _, count in last_entries)
    peak_dates = [iso for iso, count in last_entries if count == peak]
    peak_dates.sort()
    longest, current = _streaks(last_entries)

    month_counts: dict[str, int] = defaultdict(int)
    for iso, count in last_entries:
        month_counts[iso[:7]] += count
    peak_month_key, peak_month_count = max(month_counts.items(), key=lambda kv: (kv[1], -int(kv[0].replace("-", ""))))
    peak_month_date = date.fromisoformat(peak_month_key + "-01")

    return {
        "window_start": window_start.isoformat(),
        "window_end": window_end.isoformat(),
        "days": len(last_entries),
        "last_year_total": total,
        "active_days": active_days,
        "peak_count": peak,
        "peak_dates": peak_dates,
        "longest_streak": longest,
        "current_streak": current,
        "peak_month": {
            "key": peak_month_key,
            "name": peak_month_date.strftime("%B %Y"),
            "count": peak_month_count,
        },
        "all_time_total": all_time,
        "year_totals": year_totals,
        "calendar": [[iso, count] for iso, count in last_entries],
    }


def fetch_contributions(username: str) -> dict:
    base = f"{CONTRIB_API}/{urllib.parse.quote(username)}"
    public_headers = {"Accept": "application/json"}
    all_payload = get_json(base + "?y=all", public_headers, timeout=35)
    last_payload = get_json(base + "?y=last", public_headers, timeout=35)
    return _derive_contributions(all_payload, last_payload)


def collect_live(username: str) -> dict:
    """Fetch every piece of live telemetry. Raises FetchError on any gap."""
    headers = _github_headers(username)
    profile = get_json(f"{GITHUB_API}/users/{urllib.parse.quote(username)}", headers)
    repos = _fetch_repos(username, headers)
    source_repos = [r for r in repos if not r.get("fork")]
    lang_repos = [r for r in source_repos if r.get("languages_url")]
    languages_by_repo = _fetch_languages(lang_repos, headers)

    bytes_by_lang: Counter[str] = Counter()
    repos_by_lang: Counter[str] = Counter()
    for langs in languages_by_repo.values():
        for name, size in langs.items():
            if size > 0:
                bytes_by_lang[name] += size
                repos_by_lang[name] += 1
    total_bytes = sum(bytes_by_lang.values())
    if not total_bytes:
        raise FetchError("language aggregation returned zero bytes")
    languages = [
        {
            "name": name,
            "bytes": size,
            "share": size / total_bytes * 100.0,
            "repos": repos_by_lang[name],
        }
        for name, size in bytes_by_lang.most_common()
    ]
    primary = Counter(r["language"] for r in source_repos if r.get("language"))
    primary_languages = [{"name": name, "repos": count} for name, count in primary.most_common()]

    # Explicitly public: a PAT can otherwise surface private-repo activity,
    # while the workflow's GITHUB_TOKEN only sees public data.
    commits = _search_total(f"author:{username} is:public", headers, kind="commits")
    pull_requests = _search_total(f"author:{username} is:public type:pr", headers)
    issues = _search_total(f"author:{username} is:public type:issue", headers)
    contributions = fetch_contributions(username)

    data = {
        "schema": SCHEMA,
        "username": username,
        "generated_at": now_utc().isoformat(),
        "profile": {
            "login": profile.get("login", username),
            "name": profile.get("name"),
            "public_repos": int(profile.get("public_repos", len(repos))),
            "followers": int(profile.get("followers", 0)),
            "following": int(profile.get("following", 0)),
            "created_at": profile.get("created_at"),
        },
        "repos": {
            "total": len(repos),
            "sources": len(source_repos),
            "with_language_bytes": sum(1 for langs in languages_by_repo.values() if langs),
            "with_primary_language": sum(primary.values()),
            "forks": sum(1 for r in repos if r.get("fork")),
            "archived": sum(1 for r in repos if r.get("archived")),
            "stars": sum(int(r.get("stargazers_count", 0)) for r in repos),
            "forks_count": sum(int(r.get("forks_count", 0)) for r in repos),
        },
        "commits_public": commits,
        "pull_requests": pull_requests,
        "issues": issues,
        "total_language_bytes": total_bytes,
        "languages": languages,
        "primary_languages": primary_languages,
        "contributions": contributions,
    }
    return data


def load_cache(path: Path = DATA_PATH) -> dict | None:
    if not path.exists():
        return None
    try:
        cached = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None
    return cached if cached.get("schema") == SCHEMA else None


def save_cache(data: dict, path: Path = DATA_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def load_or_collect(username: str, render_only: bool = False) -> tuple[dict, bool]:
    """Return (data, is_fresh). Falls back to the committed snapshot on failure."""
    cached = load_cache()
    if render_only:
        if cached is None:
            raise SystemExit("No cached data/observatory.json to render from.")
        return cached, False
    try:
        data = collect_live(username)
        save_cache(data)
        return data, True
    except Exception as exc:
        if cached is None:
            raise
        print(f"[observatory] live collection failed ({exc}); keeping cached snapshot from {cached.get('generated_at')}", file=sys.stderr)
        return cached, False
