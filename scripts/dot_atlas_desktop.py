"""Desktop plate for DOT ATLAS — a public year in numbers, plotted sparsely."""
from __future__ import annotations

import math

from dot_atlas_primitives import (
    BG, FADE, GHOST, INK, MONO, PLATE_LINE, SANS, TANGERINE, ULTRA, ZERO_DOT,
    alt_description, calendar_cell, circle, contrib_calendar, draw_specimen, esc,
    language_specimen, ledger_entries, line, month_ticks, plural, rect, snapshot_facts,
    svg_open, txt,
)

W = 1200
M = 64
RIGHT = 1136


def _desc(data: dict) -> str:
    return alt_description(data)


def _mini_value_size(value: str, base: float = 12.2) -> float:
    if len(value) <= 19:
        return base
    return max(9.6, base * 19 / len(value))


def render_desktop(data: dict) -> str:
    f = snapshot_facts(data)
    cal = f["cal"]
    body: list[str] = [rect(0, 0, W, 1, fill=BG)]  # placeholder, resized after layout

    # ------------------------------------------------------------------
    # Top rail
    # ------------------------------------------------------------------
    body.append(txt(M, 45, "AYMEN GUERROUF / DOT ATLAS", size=9.5, fill=INK, weight="700", spacing=1.7))
    body.append(txt(600, 45, "A PUBLIC YEAR IN NUMBERS", size=9.5, fill=INK, anchor="middle", spacing=1.7))
    body.append(txt(RIGHT, 45, f"@{f['username'].upper()} / SNAPSHOT {f['snapshot']}",
                    size=9.5, fill=INK, anchor="end", spacing=1.2))
    body.append(line(M, 64, RIGHT, 64, stroke=INK, width=1.1))

    # ------------------------------------------------------------------
    # Masthead
    # ------------------------------------------------------------------
    body.append(txt(52, 322, "aymen", size=252, fill=INK, spacing=-10))
    body.append(txt(RIGHT, 532, "guerrouf", size=190, fill=ULTRA, spacing=-8, anchor="end"))
    body.append(txt(M, 596, "One dot per day. One year of work, held in the space between.",
                    size=20, fill=INK, family=SANS))
    body.append(txt(RIGHT, 596, f"LAST-YEAR WINDOW / {f['window']}",
                    size=9.2, fill=GHOST, anchor="end", spacing=1.2))
    body.append(line(M, 622, RIGHT, 622, stroke=INK, width=1.1))

    # ------------------------------------------------------------------
    # 01 — Contribution field
    # ------------------------------------------------------------------
    y = 664.0
    body.append(txt(M, y, "01 — A YEAR, PLOTTED SPARSELY", size=10.5, fill=INK, weight="700", spacing=1.6))
    body.append(txt(RIGHT, y, f"{f['days']} DAYS · {cal['weeks']} WEEK COLUMNS · {f['active_days']} ACTIVE",
                    size=9, fill=GHOST, anchor="end", spacing=1.1))

    x_field0, x_field1 = 352.0, RIGHT
    right_pad = 8.0
    dx = (x_field1 - right_pad - x_field0) / max(1, cal["weeks"] - 1)
    y0, dy = 754.0, 42.0
    grid_bottom = y0 + 6 * dy

    # Big figure, left column
    digits = len(str(f["total"]))
    big_size = min(148.0, 250.0 / (0.553 * max(1, digits)))
    big_base = 812.0
    body.append(txt(56, big_base, str(f["total"]), size=big_size, fill=INK, spacing=-big_size * 0.047))
    body.append(txt(M, big_base + 28, "CONTRIBUTIONS / LAST YEAR",
                    size=10.5, fill=INK, weight="700", spacing=1.4))
    body.append(line(M, big_base + 50, 300, big_base + 50, stroke=INK, width=1))

    mini_rows = [
        ("ALL-TIME", str(f["all_time"]), ULTRA),
        ("ACTIVE DAYS", str(f["active_days"]), TANGERINE),
        ("PEAK DAY", f"{f['peak_count']} · {f['peak_day']}{f['peak_extra']}", INK),
        ("LONGEST RUN", f"{plural(f['longest_days'], 'DAY')} · {f['longest_range']}" if f["longest_days"] else "—", INK),
        ("PEAK MONTH", f"{f['peak_month_count']} · {f['peak_month']}", INK),
    ]
    my = big_base + 78
    for i, (label, value, color) in enumerate(mini_rows):
        body.append(txt(M, my, label, size=8.4, fill=GHOST, weight="700", spacing=1.1))
        body.append(txt(300, my, value, size=_mini_value_size(value), fill=color, anchor="end", spacing=0.2))
        body.append(line(M, my + 10, 300, my + 10, stroke=FADE, width=0.8))
        my += 34

    # Weekday letters
    for r, letter in enumerate(("M", "T", "W", "T", "F", "S", "S")):
        body.append(txt(x_field0 - 16, y0 + r * dy + 3, letter, size=8.0, fill=GHOST, anchor="end"))

    # Faint dots for zero days inside the window
    for iso, count in cal["entries"]:
        if count > 0:
            continue
        col, row = calendar_cell(cal, iso)
        body.append(circle(x_field0 + col * dx, y0 + row * dy, 1.05, fill=ZERO_DOT, opacity=0.85))

    # Active days
    peak_iso = data["contributions"]["peak_dates"][0] if data["contributions"]["peak_dates"] else None
    peak_xy: tuple[float, float, float] | None = None
    for iso, count in cal["active"]:
        col, row = calendar_cell(cal, iso)
        cx, cy = x_field0 + col * dx, y0 + row * dy
        r = 2.6 + 3.4 * math.sqrt(count)
        if iso == peak_iso:
            body.append(circle(cx, cy, r + 5.5, fill="none", stroke=TANGERINE, sw=1.4))
            body.append(circle(cx, cy, r, fill=TANGERINE))
            peak_xy = (cx, cy, r)
        else:
            body.append(circle(cx, cy, r, fill=ULTRA, opacity=0.9))

    if peak_xy:
        cx, cy, r = peak_xy
        label = str(f["peak_count"])
        sub = f"/ {f['peak_day']}"
        approx_w = len(label) * 9.2 + 6 + len(sub) * 6.1
        if cx + r + 6 + approx_w > x_field1:
            lx = cx - r - 6 - approx_w
            body.append(txt(lx, cy + 4, label, size=15, fill=TANGERINE, weight="700"))
            body.append(txt(lx + len(label) * 9.2 + 4, cy + 4, sub, size=9.5, fill=ULTRA, weight="700", spacing=0.6))
        else:
            lx = cx + r + 8
            body.append(txt(lx, cy + 4, label, size=15, fill=TANGERINE, weight="700"))
            body.append(txt(lx + len(label) * 9.2 + 1, cy + 4, sub, size=9.5, fill=ULTRA, weight="700", spacing=0.6))

    # Month ticks and labels
    for tick in month_ticks(cal):
        mx = x_field0 + tick["col"] * dx
        body.append(line(mx, grid_bottom + 24, mx, grid_bottom + 30, stroke=GHOST, width=0.9))
        body.append(txt(mx, grid_bottom + 46, tick["label"], size=8.8, fill=INK, weight="700", spacing=0.5))

    # Footnotes under the field
    foot_y = grid_bottom + 70
    body.append(txt(M, foot_y, f"{f['active_days']} ACTIVE DAYS / {f['days']} DAYS IN WINDOW",
                    size=8.4, fill=GHOST, spacing=0.6))
    body.append(txt(x_field0, foot_y,
                    "FAINT DOT = NO WORK / SOLID DOT = ACTIVE DAY / SIZE SCALES WITH √CONTRIBUTIONS / TANGERINE = PEAK",
                    size=8.4, fill=GHOST, spacing=0.55))

    # ------------------------------------------------------------------
    # 02 — Languages, set by repository
    # ------------------------------------------------------------------
    div2 = foot_y + 22
    body.append(line(M, div2, RIGHT, div2, stroke=INK, width=1.1))
    header2 = div2 + 42
    body.append(txt(M, header2, "02 — LANGUAGES, SET BY REPOSITORY", size=10.5, fill=INK, weight="700", spacing=1.6))
    body.append(txt(RIGHT, header2,
                    f"{f['primary_total']} REPOS / {f['languages']} LANGUAGES / TYPE SIZE SCALES WITH √COUNT",
                    size=9, fill=GHOST, anchor="end", spacing=1.1))

    rows = language_specimen(f["primary"], max_size=102, available=RIGHT - M, gap=30)
    spec_svg, spec_bottom = draw_specimen(rows, x_left=M, top=header2 + 46, gap=30, line_gap=18)
    body.append(spec_svg)

    lang_rule = spec_bottom + 30
    body.append(line(M, lang_rule, RIGHT, lang_rule, stroke=FADE, width=1))
    lang_foot = lang_rule + 22
    body.append(txt(M, lang_foot, "PRIMARY LANGUAGE RECORDED BY GITHUB / ONE LANGUAGE PER REPOSITORY",
                    size=8.4, fill=GHOST, spacing=0.8))
    body.append(txt(RIGHT, lang_foot, "PREFERS REPOSITORY COUNT OVER BYTES",
                    size=8.4, fill=GHOST, anchor="end", spacing=0.8))

    # ------------------------------------------------------------------
    # Public ledger
    # ------------------------------------------------------------------
    y_ledger = lang_foot + 30
    body.append(line(M, y_ledger, RIGHT, y_ledger, stroke=INK, width=1.1))
    num_y = y_ledger + 48
    lab_y = num_y + 22
    for i, (value, label, color) in enumerate(ledger_entries(f)):
        lx = M + i * 220
        val_size = 46.0 if len(value) <= 3 else max(28.0, 46.0 * 3 / len(value))
        body.append(txt(lx, num_y, value, size=val_size, fill=color, spacing=-1.8))
        body.append(txt(lx, lab_y, label, size=8.6, fill=INK, weight="700", spacing=1.3))

    note_y = lab_y + 14
    body.append(txt(RIGHT, note_y, f["note_line"], size=8.2, fill=GHOST, anchor="end", spacing=0.8))

    # Footer
    rule_y = note_y + 14
    body.append(line(M, rule_y, RIGHT, rule_y, stroke=FADE, width=1))
    foot_base = rule_y + 19
    body.append(txt(M, foot_base, "DOT ATLAS — DATA / GITHUB REST + PUBLIC CONTRIBUTIONS API",
                    size=8.3, fill=GHOST, spacing=0.8))
    body.append(txt(RIGHT, foot_base, "AUTO-GENERATED / REFRESHED EVERY 6 H",
                    size=8.3, fill=GHOST, anchor="end", spacing=0.8))

    H = int(math.ceil(foot_base + 15))
    body[0] = rect(0, 0, W, H, fill=BG)
    header = svg_open(
        W, H,
        title=f"Dot Atlas — {f['username']}",
        desc=_desc(data),
    )
    return header + "\n".join(body) + "\n</svg>\n"
