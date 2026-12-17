"""Data-driven SVG instruments: language helix, radial contribution dial, primary strip."""
from __future__ import annotations

import math
from datetime import date, timedelta

from observatory_primitives import *  # noqa: F401,F403


# --------------------------------------------------------------------------
# Year grid (53 weeks, Sunday -> Saturday columns, mapped around the dial)
# --------------------------------------------------------------------------

def build_year_grid(data: dict) -> tuple[date, list[list[tuple[str, int | None]]]]:
    contrib = data["contributions"]
    counts = {iso: int(count) for iso, count in contrib["calendar"]}
    start = date.fromisoformat(contrib["window_start"])
    end = date.fromisoformat(contrib["window_end"])
    grid_start = start - timedelta(days=(start.weekday() + 1) % 7)  # Sunday on/before start
    n_weeks = math.ceil(((end - grid_start).days + 1) / 7)
    weeks: list[list[tuple[str, int | None]]] = []
    for w in range(n_weeks):
        week: list[tuple[str, int | None]] = []
        for d in range(7):
            day = grid_start + timedelta(days=w * 7 + d)
            iso = day.isoformat()
            if day > end:
                week.append((iso, None))
            else:
                week.append((iso, counts.get(iso, 0)))
        weeks.append(week)
    return grid_start, weeks


def _level_color(count: int) -> str:
    if count <= 0:
        return ZERO
    if count <= 3:
        return LIME_L1
    if count <= 7:
        return LIME_L2
    if count <= 12:
        return LIME_L3
    return LIME_L4


def annular_sector(cx: float, cy: float, r0: float, r1: float, a0_deg: float, a1_deg: float) -> str:
    """Annular sector; angles clockwise from 12 o'clock in degrees."""
    def pt(r: float, deg: float) -> tuple[float, float]:
        rad = math.radians(deg)
        return cx + r * math.sin(rad), cy - r * math.cos(rad)

    p0, p1 = pt(r1, a0_deg), pt(r1, a1_deg)
    p2, p3 = pt(r0, a1_deg), pt(r0, a0_deg)
    return (f"M{p0[0]:.2f} {p0[1]:.2f} A{num(r1)} {num(r1)} 0 0 1 {p1[0]:.2f} {p1[1]:.2f} "
            f"L{p2[0]:.2f} {p2[1]:.2f} A{num(r0)} {num(r0)} 0 0 0 {p3[0]:.2f} {p3[1]:.2f} Z")


def radial_dial_svg(data: dict, *, cx: float, cy: float, r_inner: float, r_outer: float,
                    label_r: float, month_size: float = 9.5, month_spacing: float = 1.3,
                    anchor_zone: float = 46, orbit_gap: float = 8, week_tick_len: float = 5,
                    center_spec: dict, cell_pad_ang: float = 0.44, cell_pad_r: float = 0.72,
                    hub_dash_r_inset: float = 6) -> str:
    """The contribution sky: 53 weeks around, 7 days deep, plus annotations at the core."""
    grid_start, weeks = build_year_grid(data)
    n_weeks = len(weeks)
    step = 360.0 / n_weeks
    row_step = (r_outer - r_inner) / 7.0
    orbit_r = r_outer + orbit_gap
    out: list[str] = []

    # Faint orbital guide rings & spokes behind the calendar
    out.append(circle(cx, cy, orbit_r + week_tick_len + 7, stroke=RULE_SOFT, sw=1))
    out.append(circle(cx, cy, orbit_r + week_tick_len + 13, stroke=RULE_SOFT, sw=1, dash="1 7"))

    # Outer orbit + tiny weekly ruler ticks
    out.append(circle(cx, cy, orbit_r, stroke=ORBIT, sw=1))
    for w in range(n_weeks):
        ang = math.radians((w + 0.5) * step)
        x1, y1 = cx + orbit_r * math.sin(ang), cy - orbit_r * math.cos(ang)
        x2, y2 = cx + (orbit_r + week_tick_len) * math.sin(ang), cy - (orbit_r + week_tick_len) * math.cos(ang)
        out.append(line(x1, y1, x2, y2, stroke="#2A3A3D", width=0.9))

    # Month ticks + labels
    month_starts: list[tuple[date, int]] = []
    for week in weeks:
        for iso, count in week:
            if count is None:
                continue
            day = date.fromisoformat(iso)
            if not month_starts or (day.year, day.month) != (month_starts[-1][0].year, month_starts[-1][0].month):
                month_starts.append((day, (day - grid_start).days // 7))
    tick_start = orbit_r + week_tick_len + 2
    tick_end = tick_start + 6
    for day, week_idx in month_starts:
        ang_deg = (week_idx + 0.5) * step
        ang = math.radians(ang_deg)
        sx, sy = cx + tick_start * math.sin(ang), cy - tick_start * math.cos(ang)
        ex, ey = cx + tick_end * math.sin(ang), cy - tick_end * math.cos(ang)
        out.append(line(sx, sy, ex, ey, stroke="#3B4C4F", width=1))
        lx = cx + label_r * math.sin(ang)
        ly = cy - label_r * math.cos(ang) + month_size * 0.34
        if lx > cx + anchor_zone:
            anchor = "start"
        elif lx < cx - anchor_zone:
            anchor = "end"
        else:
            anchor = "middle"
        out.append(txt(lx, ly, MONTHS_3[day.month - 1], size=month_size, fill=FAINT, anchor=anchor,
                       spacing=month_spacing, weight="700"))

    # Highlighted streaks / peak: outlines sit behind the cells
    index: dict[str, tuple[int, int]] = {}
    for w, week in enumerate(weeks):
        for d, (iso, count) in enumerate(week):
            if count is not None:
                index[iso] = (w, d)

    def outline(iso: str, stroke: str, width: float) -> None:
        """Draw a ring in the gap just outside a cell (call after the cells)."""
        if iso not in index:
            return
        w, d = index[iso]
        grow_r, grow_ang = 0.95, 0.4
        r0 = r_inner + d * row_step + cell_pad_r - grow_r
        r1 = r_inner + (d + 1) * row_step - cell_pad_r + grow_r
        a0 = w * step + cell_pad_ang - grow_ang
        a1 = (w + 1) * step - cell_pad_ang + grow_ang
        out.append(path(annular_sector(cx, cy, r0, r1, a0, a1), fill="none", stroke=stroke, sw=width,
                        extra='stroke-linejoin="round"'))

    # Contribution cells
    for w, week in enumerate(weeks):
        a0 = w * step + cell_pad_ang
        a1 = (w + 1) * step - cell_pad_ang
        for d, (iso, count) in enumerate(week):
            r0 = r_inner + d * row_step + cell_pad_r
            r1 = r_inner + (d + 1) * row_step - cell_pad_r
            fill = FUTURE if count is None else _level_color(int(count))
            out.append(path(annular_sector(cx, cy, r0, r1, a0, a1), fill=fill))

    # Highlight rings sit in the grout around noteworthy days
    for iso in data["contributions"]["peak_dates"][:1]:
        outline(iso, BRIGHT, 1.9)
    for iso in _streak_dates(data):
        outline(iso, AMBER, 1.8)

    # Inner observation hub
    out.append(circle(cx, cy, r_inner, fill=PANEL, stroke="#2C3B3E", sw=1.1))
    out.append(circle(cx, cy, r_inner - hub_dash_r_inset, stroke="#314245", sw=1.3, dash="0.6 5.4",
                      extra='stroke-linecap="round"'))
    out.append(circle(cx, cy, r_inner - 16, stroke=RULE_SOFT, sw=1))

    label = center_spec["label"]
    out.append(txt(cx, cy + label["dy"], label["text"], size=label["size"], fill=label.get("fill", DIM),
                   anchor="middle", spacing=label.get("spacing", 1.6)))
    total = center_spec["total"]
    out.append(txt(cx, cy + total["dy"], total["text"], size=total["size"], fill=total.get("fill", TEXT),
                   family=SERIF, weight="700", anchor="middle", spacing=total.get("spacing", -1.5)))
    divider = center_spec["divider"]
    if divider:
        out.append(line(cx - divider["half"], cy + divider["dy"], cx + divider["half"], cy + divider["dy"],
                        stroke=divider.get("stroke", LIME), width=1.4))
    for meta in center_spec.get("meta", []):
        out.append(txt(cx, cy + meta["dy"], meta["text"], size=meta["size"], fill=meta.get("fill", DIM),
                       anchor="middle", spacing=meta.get("spacing", 1.2)))
    return "\n".join(out)


def _streak_dates(data: dict) -> list[str]:
    longest = data["contributions"]["longest_streak"]
    if not longest.get("days") or not longest.get("start") or not longest.get("end"):
        return []
    a, b = date.fromisoformat(longest["start"]), date.fromisoformat(longest["end"])
    return [(a + timedelta(days=i)).isoformat() for i in range((b - a).days + 1)]


# --------------------------------------------------------------------------
# Language DNA helix
# --------------------------------------------------------------------------

def helix_svg(rows: list[dict], *, cx: float, y0: float, y1: float, amp: float,
              turns: float = 2.55, phase: float = 0.4, strand_w: float = 3.2,
              rung_step: float = 7.0) -> str:
    total = sum(max(0.0, r["share"]) for r in rows)
    if total <= 0:
        return ""

    def color_at(t: float) -> str:
        pos = t * total
        acc = 0.0
        for row in rows:
            acc += max(0.0, row["share"])
            if pos <= acc + 1e-9:
                return row["color"]
        return rows[-1]["color"]

    out: list[str] = []
    # Central axis — a quiet ruler
    out.append(line(cx, y0 - 3, cx, y1 + 3, stroke=RULE, width=1, dash="1 6"))
    # Base-pair rungs behind the strands
    n_rungs = int(round((y1 - y0) / rung_step))
    for i in range(1, n_rungs):
        t = i / n_rungs
        y = y0 + (y1 - y0) * t
        theta = 2 * math.pi * turns * t + phase
        dx = amp * math.sin(theta)
        opacity = 0.24 + 0.5 * abs(math.cos(theta))
        out.append(line(cx - dx, y, cx + dx, y, stroke=color_at(t), width=max(0.95, strand_w * 0.36), opacity=opacity))
    # Two phosphor strands, colored by cumulative language share
    n_seg = max(48, int(round((y1 - y0) / 4.0)))
    for sign, sw in ((1, strand_w), (-1, strand_w * 0.78)):
        for i in range(n_seg):
            t0, t1 = i / n_seg, (i + 1) / n_seg
            ya, yb = y0 + (y1 - y0) * t0, y0 + (y1 - y0) * t1
            xa = cx + sign * amp * math.sin(2 * math.pi * turns * t0 + phase)
            xb = cx + sign * amp * math.sin(2 * math.pi * turns * t1 + phase)
            out.append(line(xa, ya, xb, yb, stroke=color_at((t0 + t1) / 2), width=sw, cap="round"))
    # End ticks
    for x in (cx - 7, cx, cx + 7):
        out.append(line(x, y0 - 4, x, y0 - 9, stroke="#39494C", width=1))
        out.append(line(x, y1 + 4, x, y1 + 9, stroke="#39494C", width=1))
    return "\n".join(out)


def primary_strip_svg(groups: list[dict], *, x: float, y: float, tick_w: float, tick_h: float,
                      tick_gap: float, group_gap: float, rx: float, label_dy: float,
                      label_size: float, label_fill: str = FAINT) -> str:
    out: list[str] = []
    cursor = x
    for gi, group in enumerate(groups):
        start = cursor
        for _ in range(group["repos"]):
            out.append(rect(cursor, y, tick_w, tick_h, fill=group["color"], rx=rx))
            cursor += tick_w + tick_gap
        end = cursor - tick_gap
        center = (start + end) / 2
        out.append(txt(center, y + tick_h + label_dy, f"{group['short']} {group['repos']}", size=label_size,
                       fill=label_fill, anchor="middle", spacing=0.1))
        cursor += group_gap if gi < len(groups) - 1 else 0
    return "\n".join(out)


def legend_svg(keys: list[tuple[str, str]], *, x: float, y: float, size: float = 8.5,
               gap: float = 14) -> str:
    """Render a small legend. keys = [(kind, label)]; kind in density|streak|peak."""
    out: list[str] = []
    cursor = x
    sw = size + 0.5
    for kind, label in keys:
        if kind == "density":
            out.append(txt(cursor, y + size * 0.32, "LESS", size=size, fill=FAINT, spacing=1.2))
            cursor += size * 0.62 * 4 + 7
            for color in (ZERO, LIME_L1, LIME_L2, LIME_L3, LIME_L4):
                out.append(rect(cursor, y - sw * 0.62, sw, sw, fill=color, rx=1.4))
                cursor += sw + 3.0
            cursor += 3
            out.append(txt(cursor, y + size * 0.32, "MORE", size=size, fill=FAINT, spacing=1.2))
            cursor += size * 0.62 * 4 + gap
        elif kind == "streak":
            out.append(rect(cursor, y - sw, sw, sw, stroke=AMBER, sw=1.4, rx=1.6, fill="none"))
            cursor += sw + 5
            out.append(txt(cursor, y + size * 0.32, label, size=size, fill=DIM, spacing=1.2))
            cursor += len(label) * (size * 0.63 + 1.2) + gap
        elif kind == "peak":
            out.append(rect(cursor, y - sw, sw, sw, stroke=BRIGHT, sw=1.4, rx=1.6, fill="none"))
            cursor += sw + 5
            out.append(txt(cursor, y + size * 0.32, label, size=size, fill=DIM, spacing=1.2))
            cursor += len(label) * (size * 0.63 + 1.2) + gap
    return "\n".join(out)
