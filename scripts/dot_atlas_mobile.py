"""Mobile plate for DOT ATLAS — narrow column, same signal."""
from __future__ import annotations

import math

from dot_atlas_primitives import (
    BG, FADE, GHOST, INK, MONO, PLATE_LINE, SANS, TANGERINE, ULTRA, ZERO_DOT,
    alt_description, calendar_cell, circle, contrib_calendar, draw_specimen, esc,
    language_specimen, ledger_entries, line, month_ticks, plural, rect, snapshot_facts,
    svg_open, txt,
)

W = 480
M = 24
RIGHT = 456


def _desc(data: dict) -> str:
    return alt_description(data)


def _mini_value_size(value: str, base: float = 12.2) -> float:
    if len(value) <= 19:
        return base
    return max(9.6, base * 19 / len(value))


def render_mobile(data: dict) -> str:
    f = snapshot_facts(data)
    cal = f["cal"]
    body: list[str] = [rect(0, 0, W, 1, fill=BG)]

    # ------------------------------------------------------------------
    # Top rail
    # ------------------------------------------------------------------
    body.append(txt(M, 38, "AYMEN GUERROUF / DOT ATLAS", size=8.5, fill=INK, weight="700", spacing=1.2))
    body.append(txt(RIGHT, 38, f"@{f['username'].upper()} / {f['snapshot']}",
                    size=8.5, fill=INK, anchor="end", spacing=1.0))
    body.append(line(M, 50, RIGHT, 50, stroke=INK, width=1.0))

    # ------------------------------------------------------------------
    # Masthead
    # ------------------------------------------------------------------
    body.append(txt(M, 220, "aymen", size=156, fill=INK, spacing=-6))
    body.append(txt(RIGHT, 330, "guerrouf", size=112, fill=ULTRA, spacing=-5, anchor="end"))
    body.append(txt(M, 372, "One dot per day. One year of work, held in the space between.",
                    size=14, fill=INK, family=SANS))
    body.append(txt(RIGHT, 372, f"LAST-YEAR WINDOW / {f['window']}",
                    size=7.8, fill=GHOST, anchor="end", spacing=1.0))
    body.append(line(M, 394, RIGHT, 394, stroke=INK, width=1.0))

    # ------------------------------------------------------------------
    # 01 — Contribution field
    # ------------------------------------------------------------------
    y = 420.0
    body.append(txt(M, y, "01 — A YEAR, PLOTTED SPARSELY", size=9.5, fill=INK, weight="700", spacing=1.3))
    body.append(txt(RIGHT, y, f"{f['days']} DAYS · {cal['weeks']} WEEKS · {f['active_days']} ACTIVE",
                    size=8, fill=GHOST, anchor="end", spacing=1.0))

    # Big figure
    digits = len(str(f["total"]))
    big_size = min(112.0, 180.0 / (0.553 * max(1, digits)))
    big_base = 520.0
    body.append(txt(M, big_base, str(f["total"]), size=big_size, fill=INK, spacing=-big_size * 0.047))
    body.append(txt(M, big_base + 22, "CONTRIBUTIONS / LAST YEAR",
                    size=9.0, fill=INK, weight="700", spacing=1.2))
    body.append(line(M, big_base + 42, 200, big_base + 42, stroke=INK, width=1))

    mini_rows = [
        ("ALL-TIME", str(f["all_time"]), ULTRA),
        ("ACTIVE DAYS", str(f["active_days"]), TANGERINE),
        ("PEAK DAY", f"{f['peak_count']} · {f['peak_day']}{f['peak_extra']}", INK),
        ("LONGEST RUN", f"{plural(f['longest_days'], 'DAY')} · {f['longest_range']}" if f["longest_days"] else "—", INK),
        ("PEAK MONTH", f"{f['peak_month_count']} · {f['peak_month']}", INK),
    ]
    my = big_base + 64
    for label, value, color in mini_rows:
        body.append(txt(M, my, label, size=7.6, fill=GHOST, weight="700", spacing=1.0))
        body.append(txt(200, my, value, size=_mini_value_size(value, 10.5), fill=color, anchor="end", spacing=0.2))
        body.append(line(M, my + 8, 200, my + 8, stroke=FADE, width=0.7))
        my += 28

    # Dot field
    x_field0, x_field1 = 208.0, RIGHT - 8.0
    dx = (x_field1 - x_field0) / max(1, cal["weeks"] - 1)
    y0, dy = 428.0, 32.0
    grid_bottom = y0 + 6 * dy

    # Weekday letters
    for r, letter in enumerate(("M", "T", "W", "T", "F", "S", "S")):
        body.append(txt(x_field0 - 10, y0 + r * dy + 2, letter, size=6.8, fill=GHOST, anchor="end"))

    # Faint dots for zero days
    for iso, count in cal["entries"]:
        if count > 0:
            continue
        col, row = calendar_cell(cal, iso)
        body.append(circle(x_field0 + col * dx, y0 + row * dy, 0.8, fill=ZERO_DOT, opacity=0.8))

    # Active days
    peak_iso = data["contributions"]["peak_dates"][0] if data["contributions"]["peak_dates"] else None
    peak_xy: tuple[float, float, float] | None = None
    for iso, count in cal["active"]:
        col, row = calendar_cell(cal, iso)
        cx, cy = x_field0 + col * dx, y0 + row * dy
        r = 2.0 + 2.8 * math.sqrt(count)
        if iso == peak_iso:
            body.append(circle(cx, cy, r + 4.5, fill="none", stroke=TANGERINE, sw=1.2))
            body.append(circle(cx, cy, r, fill=TANGERINE))
            peak_xy = (cx, cy, r)
        else:
            body.append(circle(cx, cy, r, fill=ULTRA, opacity=0.9))

    if peak_xy:
        cx, cy, r = peak_xy
        label = str(f["peak_count"])
        sub = f"/ {f['peak_day']}"
        approx_w = len(label) * 7.5 + 4 + len(sub) * 5.0
        if cx + r + 6 + approx_w > x_field1:
            lx = cx - r - 6 - approx_w
            body.append(txt(lx, cy + 3, label, size=12, fill=TANGERINE, weight="700"))
            body.append(txt(lx + len(label) * 7.5 + 3, cy + 3, sub, size=8, fill=ULTRA, weight="700", spacing=0.5))
        else:
            lx = cx + r + 6
            body.append(txt(lx, cy + 3, label, size=12, fill=TANGERINE, weight="700"))
            body.append(txt(lx + len(label) * 7.5 + 1, cy + 3, sub, size=8, fill=ULTRA, weight="700", spacing=0.5))

    # Month ticks
    for tick in month_ticks(cal):
        mx = x_field0 + tick["col"] * dx
        body.append(line(mx, grid_bottom + 18, mx, grid_bottom + 22, stroke=GHOST, width=0.8))
        body.append(txt(mx, grid_bottom + 34, tick["label"], size=7.5, fill=INK, weight="700", spacing=0.4))

    # Footnotes
    foot_y = grid_bottom + 54
    body.append(txt(M, foot_y, f"{f['active_days']} ACTIVE DAYS / {f['days']} DAYS IN WINDOW",
                    size=7.4, fill=GHOST, spacing=0.5))
    body.append(txt(x_field0, foot_y,
                    "FAINT DOT = NO WORK / SOLID DOT = ACTIVE / SIZE SCALES WITH √COUNT / TANGERINE = PEAK",
                    size=7.4, fill=GHOST, spacing=0.5))

    # ------------------------------------------------------------------
    # 02 — Languages
    # ------------------------------------------------------------------
    div2 = foot_y + 18
    body.append(line(M, div2, RIGHT, div2, stroke=INK, width=1.0))
    header2 = div2 + 34
    body.append(txt(M, header2, "02 — LANGUAGES, SET BY REPOSITORY", size=9.5, fill=INK, weight="700", spacing=1.3))
    body.append(txt(RIGHT, header2,
                    f"{f['primary_total']} REPOS / {f['languages']} LANGUAGES / SIZE ∝ √COUNT",
                    size=8, fill=GHOST, anchor="end", spacing=1.0))

    rows = language_specimen(f["primary"], max_size=62, available=RIGHT - M, gap=22)
    spec_svg, spec_bottom = draw_specimen(rows, x_left=M, top=header2 + 34, gap=22, line_gap=14)
    body.append(spec_svg)

    lang_rule = spec_bottom + 22
    body.append(line(M, lang_rule, RIGHT, lang_rule, stroke=FADE, width=1))
    lang_foot = lang_rule + 18
    body.append(txt(M, lang_foot, "PRIMARY LANGUAGE BY GITHUB / ONE PER REPO",
                    size=7.4, fill=GHOST, spacing=0.7))
    body.append(txt(RIGHT, lang_foot, "REPO COUNT > BYTES",
                    size=7.4, fill=GHOST, anchor="end", spacing=0.7))

    # ------------------------------------------------------------------
    # Public ledger
    # ------------------------------------------------------------------
    y_ledger = lang_foot + 24
    body.append(line(M, y_ledger, RIGHT, y_ledger, stroke=INK, width=1.0))
    num_y = y_ledger + 36
    lab_y = num_y + 18
    for i, (value, label, color) in enumerate(ledger_entries(f)):
        lx = M + i * 86
        val_size = 36.0 if len(value) <= 3 else max(22.0, 36.0 * 3 / len(value))
        body.append(txt(lx, num_y, value, size=val_size, fill=color, spacing=-1.4))
        body.append(txt(lx, lab_y, label, size=7.2, fill=INK, weight="700", spacing=1.0))

    note_y = lab_y + 12
    body.append(txt(RIGHT, note_y, f["note_line"], size=7.0, fill=GHOST, anchor="end", spacing=0.6))

    # Footer
    rule_y = note_y + 12
    body.append(line(M, rule_y, RIGHT, rule_y, stroke=FADE, width=1))
    foot_base = rule_y + 16
    body.append(txt(M, foot_base, "DOT ATLAS — DATA / GITHUB REST + PUBLIC CONTRIBUTIONS API",
                    size=7.2, fill=GHOST, spacing=0.7))
    body.append(txt(RIGHT, foot_base, "AUTO-GENERATED / REFRESHED EVERY 6 H",
                    size=7.2, fill=GHOST, anchor="end", spacing=0.7))

    H = int(math.ceil(foot_base + 12))
    body[0] = rect(0, 0, W, H, fill=BG)
    header = svg_open(
        W, H,
        title=f"Dot Atlas — {f['username']} (mobile)",
        desc=_desc(data),
    )
    return header + "\n".join(body) + "\n</svg>\n"
