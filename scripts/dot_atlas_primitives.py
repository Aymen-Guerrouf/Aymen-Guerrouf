"""Shared palette, typography, formatting and SVG primitives for DOT ATLAS."""
from __future__ import annotations

import html
import math
from datetime import date, datetime, timedelta, timezone

# --------------------------------------------------------------------------
# Palette — lavender field, deep ink, ultramarine and tangerine
# --------------------------------------------------------------------------
BG = "#DED8F4"
INK = "#171229"
ULTRA = "#3822E6"
TANGERINE = "#FF5F2E"
GHOST = "#766CA3"
FADE = "#AFA5D6"
ZERO_DOT = "#B4AAD9"
PLATE_LINE = "#C7BEE6"

MONO = "'Liberation Mono', 'SFMono-Regular', Menlo, Consolas, 'DejaVu Sans Mono', 'Courier New', monospace"
SANS = "'Helvetica Neue', Helvetica, Arial, 'Noto Sans', 'Liberation Sans', sans-serif"

MONTHS_3 = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
MONTHS_FULL = ["JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", "JULY",
               "AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER"]

# Editorial accents by primary-language rank; color is decorative, not data-bearing.
_SPECIMEN_ACCENTS = (INK, ULTRA, TANGERINE, INK, INK, ULTRA)


def specimen_color(rank: int) -> str:
    return _SPECIMEN_ACCENTS[rank % len(_SPECIMEN_ACCENTS)]


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def num(value: float | int) -> str:
    if isinstance(value, int):
        return str(value)
    if abs(value - round(value)) < 0.005:
        return str(int(round(value)))
    return f"{value:.2f}".rstrip("0").rstrip(".")


def txt(x: float, y: float, content: object, *, size: float = 11, fill: str = INK,
        family: str = MONO, weight: str | None = None, anchor: str | None = None,
        spacing: float | None = None, opacity: float | None = None,
        style: str | None = None, extra: str = "") -> str:
    attrs = [f'x="{num(x)}"', f'y="{num(y)}"', f'font-family="{family}"',
             f'font-size="{num(size)}"', f'fill="{fill}"']
    if weight:
        attrs.append(f'font-weight="{weight}"')
    if anchor:
        attrs.append(f'text-anchor="{anchor}"')
    if spacing is not None:
        attrs.append(f'letter-spacing="{num(spacing)}"')
    if opacity is not None:
        attrs.append(f'opacity="{num(opacity)}"')
    if style:
        attrs.append(f'font-style="{style}"')
    if extra:
        attrs.append(extra)
    return f'<text {" ".join(attrs)}>{esc(content)}</text>'


def line(x1: float, y1: float, x2: float, y2: float, *, stroke: str = INK, width: float = 1,
         opacity: float | None = None, dash: str | None = None, cap: str | None = None) -> str:
    attrs = [f'x1="{num(x1)}"', f'y1="{num(y1)}"', f'x2="{num(x2)}"', f'y2="{num(y2)}"',
             f'stroke="{stroke}"', f'stroke-width="{num(width)}"']
    if opacity is not None:
        attrs.append(f'opacity="{num(opacity)}"')
    if dash:
        attrs.append(f'stroke-dasharray="{dash}"')
    if cap:
        attrs.append(f'stroke-linecap="{cap}"')
    return f'<line {" ".join(attrs)}/>'


def rect(x: float, y: float, w: float, h: float, *, fill: str = "none",
         stroke: str | None = None, sw: float = 1, rx: float | None = None,
         opacity: float | None = None) -> str:
    attrs = [f'x="{num(x)}"', f'y="{num(y)}"', f'width="{num(w)}"', f'height="{num(h)}"',
             f'fill="{fill}"']
    if stroke:
        attrs.append(f'stroke="{stroke}"')
        attrs.append(f'stroke-width="{num(sw)}"')
    if rx is not None:
        attrs.append(f'rx="{num(rx)}"')
    if opacity is not None:
        attrs.append(f'opacity="{num(opacity)}"')
    return f'<rect {" ".join(attrs)}/>'


def circle(cx: float, cy: float, r: float, *, fill: str = "none",
           stroke: str | None = None, sw: float = 1, opacity: float | None = None) -> str:
    attrs = [f'cx="{num(cx)}"', f'cy="{num(cy)}"', f'r="{num(r)}"', f'fill="{fill}"']
    if stroke:
        attrs.append(f'stroke="{stroke}"')
        attrs.append(f'stroke-width="{num(sw)}"')
    if opacity is not None:
        attrs.append(f'opacity="{num(opacity)}"')
    return f'<circle {" ".join(attrs)}/>'


def svg_open(width: int, height: int, *, title: str, desc: str,
             title_id: str = "dot-atlas-title", desc_id: str = "dot-atlas-desc") -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="{title_id} {desc_id}">\n'
            f'<title id="{title_id}">{esc(title)}</title>\n'
            f'<desc id="{desc_id}">{esc(desc)}</desc>\n')


# --------------------------------------------------------------------------
# Formatting helpers
# --------------------------------------------------------------------------

def _utc(iso_stamp: str) -> datetime:
    parsed = datetime.fromisoformat(iso_stamp)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def fmt_snapshot(iso_stamp: str) -> str:
    """17.12.2026"""
    return _utc(iso_stamp).strftime("%d.%m.%Y")


def fmt_synced(iso_stamp: str) -> str:
    """2026-12-17 23:09 UTC"""
    return _utc(iso_stamp).strftime("%Y-%m-%d %H:%M UTC")


def fmt_window(start: str, end: str) -> str:
    a, b = date.fromisoformat(start), date.fromisoformat(end)
    return f"{a.day} {MONTHS_3[a.month - 1]} {a.year} → {b.day} {MONTHS_3[b.month - 1]} {b.year}"


def fmt_day_compact(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.day} {MONTHS_3[d.month - 1]}"


def fmt_range_compact(start: str | None, end: str | None) -> str:
    if not start or not end:
        return "—"
    a, b = date.fromisoformat(start), date.fromisoformat(end)
    if a == b:
        return f"{a.day} {MONTHS_3[a.month - 1]}"
    if a.year == b.year and a.month == b.month:
        return f"{a.day}—{b.day} {MONTHS_3[b.month - 1]}"
    if a.year == b.year:
        return f"{a.day} {MONTHS_3[a.month - 1]}—{b.day} {MONTHS_3[b.month - 1]}"
    return f"{a.day} {MONTHS_3[a.month - 1]} {a.year}—{b.day} {MONTHS_3[b.month - 1]} {b.year}"


def fmt_month_short(month_name: str) -> str:
    return month_name.split()[0].upper() if month_name else "—"


def plural(count: int, singular: str, plural_form: str | None = None) -> str:
    if count == 1:
        return f"{count} {singular}"
    return f"{count} {plural_form or singular + 's'}"


# --------------------------------------------------------------------------
# Contribution calendar geometry
# --------------------------------------------------------------------------

def contrib_calendar(calendar: list[list]) -> dict:
    """Build Monday-first week geometry from the snapshot's [iso, count] calendar."""
    entries = sorted(((str(iso), int(count)) for iso, count in calendar), key=lambda pair: pair[0])
    if not entries:
        raise ValueError("contribution calendar is empty")
    start = date.fromisoformat(entries[0][0])
    end = date.fromisoformat(entries[-1][0])
    grid_start = start - timedelta(days=start.weekday())  # Monday on/before window start
    grid_end = end + timedelta(days=(6 - end.weekday()))  # Sunday on/after window end
    weeks = (grid_end - grid_start).days // 7 + 1
    counts = dict(entries)
    return {
        "entries": entries,
        "active": [(iso, c) for iso, c in entries if c > 0],
        "counts": counts,
        "start": start,
        "end": end,
        "grid_start": grid_start,
        "grid_end": grid_end,
        "weeks": weeks,
    }


def calendar_cell(cal: dict, iso: str) -> tuple[int, int]:
    day = date.fromisoformat(iso)
    col = (day - cal["grid_start"]).days // 7
    row = day.weekday()  # Monday = 0 … Sunday = 6
    return col, row


def month_ticks(cal: dict) -> list[dict]:
    """One tick per calendar month touched by the window, at its first week column."""
    seen: set[tuple[int, int]] = set()
    ticks: list[dict] = []
    for iso, _ in cal["entries"]:
        y, m = int(iso[:4]), int(iso[5:7])
        if (y, m) in seen:
            continue
        seen.add((y, m))
        first = max(date(y, m, 1), cal["start"])
        col = (first - cal["grid_start"]).days // 7
        ticks.append({"col": col, "label": MONTHS_3[m - 1], "year": y, "month": m})
    return ticks


# --------------------------------------------------------------------------
# Primary-language specimen
# --------------------------------------------------------------------------

def language_specimen(languages: list[dict], *, max_size: float, available: float,
                      width_factor: float = 0.58, gap: float = 30.0,
                      min_size: float = 12.0) -> list[list[dict]]:
    """Pack proportional lowercase language names into rows.

    Each name's size scales with sqrt(repo count); rows are greedily packed
    against a conservative monospace advance so every SVG font fallback fits.
    """
    if not languages:
        return []
    max_count = max(int(x["repos"]) for x in languages) or 1
    items: list[dict] = []
    for rank, entry in enumerate(languages):
        count = int(entry["repos"])
        name = str(entry["name"]).lower()
        size = max(min_size, max_size * math.sqrt(count / max_count))
        spacing = -size * 0.045
        sup_size = max(12.0, size * 0.24)
        word_adv = len(name) * (0.6 * size + spacing)
        sup_x = word_adv + size * 0.12
        item_width = word_adv + size * 0.12 + len(str(count)) * width_factor * sup_size
        items.append({
            "name": name, "count": count, "size": size, "spacing": spacing,
            "sup_size": sup_size, "sup_dx": sup_x, "width": item_width,
            "color": specimen_color(rank),
            "box_width": word_adv + size * 0.12 + len(str(count)) * 0.6 * sup_size,
        })

    rows: list[list[dict]] = []
    current: list[dict] = []
    used = 0.0
    for item in items:
        addition = item["width"] + (gap if current else 0.0)
        if current and used + addition > available:
            rows.append(current)
            current = [item]
            used = item["width"]
        else:
            current.append(item)
            used += addition
    if current:
        rows.append(current)

    # A single oversized word (e.g. a long language name with a huge count) is
    # proportionally reduced so it can never bleed past the column.
    for row in rows:
        total = sum(x["width"] for x in row) + gap * (len(row) - 1)
        if total > available:
            factor = (available - gap * (len(row) - 1)) / (total - gap * (len(row) - 1))
            factor = max(0.2, factor)
            for x in row:
                x["size"] *= factor
                x["spacing"] = -x["size"] * 0.045
                x["sup_size"] = max(12.0, x["size"] * 0.24)
                word_adv = len(x["name"]) * (0.6 * x["size"] + x["spacing"])
                x["sup_dx"] = word_adv + x["size"] * 0.12
                x["width"] = word_adv + x["size"] * 0.12 + len(str(x["count"])) * width_factor * x["sup_size"]
    return rows


def draw_specimen(rows: list[list[dict]], *, x_left: float, top: float, gap: float = 30.0,
                  line_gap: float = 18.0) -> tuple[str, float]:
    """Append proportional language words; return (svg, bottom_y)."""
    if not rows:
        return txt(x_left, top + 42, "no primary language recorded", size=30, fill=GHOST, spacing=-0.5), top + 54.0
    parts: list[str] = []
    cursor = top
    last_baseline = top
    last_max = 0.0
    for row in rows:
        row_max = max(x["size"] for x in row)
        baseline = cursor + row_max * 0.78
        x = x_left
        for item in row:
            size = item["size"]
            parts.append(txt(x, baseline, item["name"], size=size, fill=item["color"],
                             family=MONO, spacing=item["spacing"]))
            parts.append(txt(x + item["sup_dx"], baseline - size * 0.62, str(item["count"]),
                             size=item["sup_size"], fill=item["color"], family=MONO,
                             weight="700", spacing=0.4))
            x += item["width"] + gap
        last_baseline = baseline
        last_max = row_max
        cursor = baseline + row_max * 0.24 + line_gap
    bottom = last_baseline + last_max * 0.26
    return "\n".join(parts), bottom


# --------------------------------------------------------------------------
# Snapshot facts shared by both plates
# --------------------------------------------------------------------------

def snapshot_facts(data: dict) -> dict:
    c = data["contributions"]
    repos = data["repos"]
    profile = data["profile"]
    cal = contrib_calendar(c["calendar"])
    longest = c["longest_streak"]
    current = c["current_streak"]
    peak_dates = c["peak_dates"]
    primary = data["primary_languages"]
    primary_total = int(repos.get("with_primary_language", sum(int(x["repos"]) for x in primary)))
    languages = len(primary)
    peak_month = c["peak_month"]

    return {
        "cal": cal,
        "total": int(c["last_year_total"]),
        "all_time": int(c["all_time_total"]),
        "active_days": int(c["active_days"]),
        "days": int(c["days"]),
        "peak_count": int(c["peak_count"]),
        "peak_day": fmt_day_compact(peak_dates[0]) if peak_dates else "—",
        "peak_extra": f" +{len(peak_dates) - 1}" if len(peak_dates) > 1 else "",
        "longest_days": int(longest.get("days") or 0),
        "longest_range": fmt_range_compact(longest.get("start"), longest.get("end")) if longest.get("days") else "—",
        "current_days": int(current.get("days") or 0),
        "current_day": fmt_day_compact(current["end"]) if current.get("days") and current.get("end") else "—",
        "peak_month": fmt_month_short(peak_month.get("name", "")),
        "peak_month_count": int(peak_month.get("count") or 0),
        "window": fmt_window(c["window_start"], c["window_end"]),
        "window_start": c["window_start"],
        "window_end": c["window_end"],
        "snapshot": fmt_snapshot(data["generated_at"]),
        "synced": fmt_synced(data["generated_at"]),
        "username": str(data["username"]),
        "repos_total": int(repos["total"]),
        "repos_sources": int(repos["sources"]),
        "repos_forks": int(repos["forks"]),
        "repos_stars": int(repos["stars"]),
        "commits": int(data["commits_public"]),
        "pull_requests": int(data["pull_requests"]),
        "issues": int(data["issues"]),
        "followers": int(profile["followers"]),
        "following": int(profile["following"]),
        "primary": primary,
        "primary_total": primary_total,
        "languages": languages,
        "top_language": primary[0] if primary else None,
        "note_line": (f"{repos['sources']} SOURCE · {repos['forks']} FORKS · "
                      f"{data['issues']} ISSUES · FOLLOWING {profile['following']}"),
        "longest_line": (f"{plural(int(longest.get('days') or 0), 'day')} · {fmt_range_compact(longest.get('start'), longest.get('end'))}"
                         if longest.get("days") else "—"),
    }


def ledger_entries(facts: dict) -> list[tuple[str, str, str]]:
    """(value, label, color) for the five-figure public ledger."""
    return [
        (str(facts["repos_total"]), "PUBLIC REPOS", INK),
        (str(facts["commits"]), "PUBLIC COMMITS", ULTRA),
        (str(facts["pull_requests"]), "PULL REQUESTS", INK),
        (str(facts["repos_stars"]), "STARS", TANGERINE),
        (str(facts["followers"]), "FOLLOWERS", INK),
    ]


def alt_description(data: dict) -> str:
    f = snapshot_facts(data)
    primary_bits = ", ".join(f"{x['name']} {x['repos']}" for x in f["primary"])
    return (
        f"Dot Atlas for {f['username']}: {f['total']} contributions in the last year across "
        f"{f['active_days']} active days, {f['all_time']} all-time, peak day {f['peak_count']} on "
        f"{f['peak_day']}{f['peak_extra']}, longest streak {f['longest_days']} days "
        f"({f['longest_range']}), peak month {f['peak_month']} with {f['peak_month_count']}. "
        f"Dot field covers {f['cal']['weeks']} weeks × 7 days ({f['days']} days); active days are scaled circles. "
        f"Primary languages by repository ({f['primary_total']} repos, {f['languages']} languages): "
        f"{primary_bits}. Public ledger: {f['repos_total']} public repos, {f['commits']} public commits, "
        f"{f['pull_requests']} pull requests, {f['repos_stars']} stars, {f['followers']} followers."
    )
