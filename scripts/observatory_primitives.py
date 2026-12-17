"""Shared palette, typography, formatting and tiny SVG primitives."""
from __future__ import annotations

import html
import math
from datetime import date, datetime

# --------------------------------------------------------------------------
# Palette — deep charcoal, warm ivory, electric lime + muted amber
# --------------------------------------------------------------------------
BG = "#0A0D0F"
PANEL = "#0C1113"
ZERO = "#1A2528"
FUTURE = "#121A1D"
RULE = "#263337"
RULE_SOFT = "#192327"
GRID = "#1C272A"
DOT = "#1B2629"
TEXT = "#EAE6DA"
BRIGHT = "#F5F1E6"
DIM = "#8D9993"
FAINT = "#5F6D69"
LIME = "#C8F36B"
LIME_L1 = "#415A3A"
LIME_L2 = "#6E9145"
LIME_L3 = "#9BC657"
LIME_L4 = "#C8F36B"
AMBER = "#E0A458"
CLAY = "#B7654A"
TEAL = "#7FD4C1"
SLATE = "#7B98C0"
STONE = "#9BA79B"
OTHER = "#3C494C"
ORBIT = "#1E2B2E"

SERIF = "Georgia, 'Times New Roman', 'Liberation Serif', serif"
MONO = "'SFMono-Regular', 'Cascadia Mono', 'Roboto Mono', Menlo, Consolas, 'Liberation Mono', 'Courier New', monospace"
SANS = "'Helvetica Neue', Helvetica, Arial, 'Liberation Sans', sans-serif"

MONTHS_3 = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
MONTHS_FULL = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

LANG_COLORS = {
    "Jupyter Notebook": AMBER,
    "HTML": CLAY,
    "Python": LIME,
    "JavaScript": TEAL,
    "TypeScript": SLATE,
    "Shell": STONE,
    "CSS": "#8E7DB8",
    "Dockerfile": "#5C9BB8",
    "PowerShell": "#6A8FBA",
    "Smarty": "#D7B56D",
    "C++": "#C77D8E",
    "PLpgSQL": "#8FA1C7",
    "Procfile": "#7E8B7A",
}
SHORT_LANG = {
    "JavaScript": "JS",
    "Jupyter Notebook": "JUP",
    "Python": "PY",
    "HTML": "HTML",
    "Shell": "SH",
    "TypeScript": "TS",
    "CSS": "CSS",
    "Dockerfile": "DOCKER",
    "Other": "OTHER",
}


def lang_color(name: str) -> str:
    if name in LANG_COLORS:
        return LANG_COLORS[name]
    fallback = ["#8E7DB8", "#5C9BB8", "#D7B56D", "#C77D8E", "#8FA1C7"]
    return fallback[sum(ord(ch) for ch in name) % len(fallback)]


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def num(value: float | int) -> str:
    if isinstance(value, int):
        return str(value)
    if abs(value - round(value)) < 0.005:
        return str(int(round(value)))
    return f"{value:.2f}".rstrip("0").rstrip(".")


def txt(x: float, y: float, content: object, *, size: float = 11, fill: str = TEXT,
        family: str = MONO, weight: str | None = None, anchor: str | None = None,
        spacing: float | None = None, opacity: float | None = None, extra: str = "") -> str:
    attrs = [f'x="{num(x)}"', f'y="{num(y)}"', f'font-family="{family}"', f'font-size="{num(size)}"', f'fill="{fill}"']
    if weight:
        attrs.append(f'font-weight="{weight}"')
    if anchor:
        attrs.append(f'text-anchor="{anchor}"')
    if spacing is not None:
        attrs.append(f'letter-spacing="{num(spacing)}"')
    if opacity is not None:
        attrs.append(f'opacity="{num(opacity)}"')
    if extra:
        attrs.append(extra)
    return f'<text {" ".join(attrs)}>{esc(content)}</text>'


def line(x1: float, y1: float, x2: float, y2: float, *, stroke: str = RULE, width: float = 1,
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


def rect(x: float, y: float, w: float, h: float, *, fill: str = "none", stroke: str | None = None,
         sw: float = 1, rx: float | None = None, opacity: float | None = None, extra: str = "") -> str:
    attrs = [f'x="{num(x)}"', f'y="{num(y)}"', f'width="{num(w)}"', f'height="{num(h)}"', f'fill="{fill}"']
    if stroke:
        attrs.append(f'stroke="{stroke}"')
        attrs.append(f'stroke-width="{num(sw)}"')
    if rx is not None:
        attrs.append(f'rx="{num(rx)}"')
    if opacity is not None:
        attrs.append(f'opacity="{num(opacity)}"')
    if extra:
        attrs.append(extra)
    return f'<rect {" ".join(attrs)}/>'


def circle(cx: float, cy: float, r: float, *, fill: str = "none", stroke: str | None = None,
           sw: float = 1, opacity: float | None = None, dash: str | None = None, extra: str = "") -> str:
    attrs = [f'cx="{num(cx)}"', f'cy="{num(cy)}"', f'r="{num(r)}"', f'fill="{fill}"']
    if stroke:
        attrs.append(f'stroke="{stroke}"')
        attrs.append(f'stroke-width="{num(sw)}"')
    if opacity is not None:
        attrs.append(f'opacity="{num(opacity)}"')
    if dash:
        attrs.append(f'stroke-dasharray="{dash}"')
    if extra:
        attrs.append(extra)
    return f'<circle {" ".join(attrs)}/>'


def path(d: str, *, fill: str = "none", stroke: str | None = None, sw: float = 1,
         opacity: float | None = None, extra: str = "") -> str:
    attrs = [f'd="{d}"', f'fill="{fill}"']
    if stroke:
        attrs.append(f'stroke="{stroke}"')
        attrs.append(f'stroke-width="{num(sw)}"')
    if opacity is not None:
        attrs.append(f'opacity="{num(opacity)}"')
    if extra:
        attrs.append(extra)
    return f'<path {" ".join(attrs)}/>'


# --------------------------------------------------------------------------
# Formatting helpers
# --------------------------------------------------------------------------

def fmt_bytes(size: int | float) -> str:
    if size >= 1_000_000_000:
        return f"{size / 1_000_000_000:.2f} GB"
    if size >= 1_000_000:
        return f"{size / 1_000_000:.1f} MB" if size >= 10_000_000 else f"{size / 1_000_000:.2f} MB"
    if size >= 1_000:
        return f"{size / 1_000:.0f} KB"
    return f"{int(size)} B"


def fmt_pct(share: float, digits: int = 1) -> str:
    return f"{share:.{digits}f}%"


def fmt_ts(iso_stamp: str) -> str:
    dt = datetime.fromisoformat(iso_stamp).astimezone()
    # Render in UTC so the plate is stable regardless of runner timezone.
    from datetime import timezone as _tz
    dt = datetime.fromisoformat(iso_stamp).astimezone(_tz.utc)
    return dt.strftime("%Y-%m-%d · %H:%M UTC")


def _short_date(iso: str, *, year: bool = False) -> str:
    d = date.fromisoformat(iso)
    text = f"{d.day} {MONTHS_3[d.month - 1]}"
    return f"{text} {d.year}" if year else text


def fmt_day(iso: str) -> str:
    return _short_date(iso, year=True)


def fmt_range(start: str, end: str) -> str:
    a, b = date.fromisoformat(start), date.fromisoformat(end)
    if a.year == b.year:
        if a.month == b.month:
            return f"{a.day}—{b.day} {MONTHS_3[b.month - 1]} {b.year}"
        return f"{a.day} {MONTHS_3[a.month - 1]} — {b.day} {MONTHS_3[b.month - 1]} {b.year}"
    return f"{a.day} {MONTHS_3[a.month - 1]} {a.year} — {b.day} {MONTHS_3[b.month - 1]} {b.year}"


def fmt_window(start: str, end: str) -> str:
    a, b = date.fromisoformat(start), date.fromisoformat(end)
    if a.year == b.year:
        return f"{a.day} {MONTHS_3[a.month - 1]} — {b.day} {MONTHS_3[b.month - 1]} {b.year}"
    return f"{a.day} {MONTHS_3[a.month - 1]} {a.year} → {b.day} {MONTHS_3[b.month - 1]} {b.year}"


def fmt_long_range(start: str, end: str) -> str:
    a, b = date.fromisoformat(start), date.fromisoformat(end)
    if a.year == b.year and a.month == b.month:
        return f"{a.day}–{b.day} {MONTHS_3[b.month - 1]} {b.year}"
    if a.year == b.year:
        return f"{a.day} {MONTHS_3[a.month - 1]} – {b.day} {MONTHS_3[b.month - 1]} {b.year}"
    return f"{a.day} {MONTHS_3[a.month - 1]} {a.year} – {b.day} {MONTHS_3[b.month - 1]} {b.year}"


# --------------------------------------------------------------------------
# Data presentation helpers (pure, no I/O)
# --------------------------------------------------------------------------

def genome_rows(data: dict, limit: int = 6) -> tuple[list[dict], list[dict]]:
    """Return (helix rows incl. Other, listed top rows as displayed in the ledger)."""
    langs = data["languages"]
    listed = langs[:limit]
    shown = [{"name": x["name"], "share": x["share"], "bytes": x["bytes"], "repos": x["repos"],
              "color": lang_color(x["name"])} for x in listed]
    rest = langs[limit:]
    helix = list(shown)
    if rest:
        helix.append({"name": "Other", "share": sum(x["share"] for x in rest),
                      "bytes": sum(x["bytes"] for x in rest), "repos": 0, "color": OTHER})
    return helix, rest


def primary_groups(data: dict, limit: int = 6) -> list[dict]:
    prim = data["primary_languages"]
    groups = [{"name": x["name"], "short": SHORT_LANG.get(x["name"], x["name"][:4].upper()),
               "repos": x["repos"], "color": lang_color(x["name"])} for x in prim[:limit]]
    rest = prim[limit:]
    if rest:
        groups.append({"name": "Other", "short": "OTHER", "repos": sum(x["repos"] for x in rest), "color": OTHER})
    return groups


# --------------------------------------------------------------------------
# Reusable ornament
# --------------------------------------------------------------------------

def background_svg(width: int, height: int, *, pattern_id: str, step: int = 26, corner: int = 14) -> str:
    parts = [
        f'<rect width="{width}" height="{height}" fill="{BG}"/>',
        f'<rect width="{width}" height="{height}" fill="url(#{pattern_id})" opacity="0.62"/>',
    ]
    m = 22
    for x, y, sx, sy in ((m, m, 1, 1), (width - m, m, -1, 1), (m, height - m, 1, -1), (width - m, height - m, -1, -1)):
        parts.append(
            f'<path d="M{num(x)} {num(y + sy * corner)} V{num(y)} H{num(x + sx * corner)}" fill="none" stroke="#324145" stroke-width="1"/>'
        )
    return "\n".join(parts)


def pattern_def(pattern_id: str, step: int = 26, dot: float = 0.82, color: str = DOT) -> str:
    return (f'<pattern id="{pattern_id}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
            f'<circle cx="1" cy="1" r="{num(dot)}" fill="{color}"/></pattern>')


def logo_svg(cx: float, cy: float, scale: float = 1.0, *, ident: str = "logo") -> str:
    """Observation reticle with one amber satellite."""
    return f'''<g transform="translate({num(cx)} {num(cy)}) scale({num(scale)})">
  <circle r="23" fill="#0D1315" stroke="#2C3B3E" stroke-width="1"/>
  <circle r="15" fill="none" stroke="{LIME}" stroke-width="1.5" stroke-dasharray="66 29" transform="rotate(-48)"/>
  <circle r="5.6" fill="none" stroke="{TEXT}" stroke-width="1.2"/>
  <circle r="1.9" fill="{LIME}"/>
  <path d="M-31 0 H-19 M19 0 H31 M0 -31 V-19 M0 19 V31" stroke="#62736F" stroke-width="1" fill="none"/>
  <circle cx="15.5" cy="-15.5" r="2.3" fill="{AMBER}"/>
</g>'''
