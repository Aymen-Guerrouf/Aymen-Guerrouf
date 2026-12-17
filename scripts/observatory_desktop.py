"""Desktop plate (1200 × 1040): THE DEVELOPER OBSERVATORY."""
from __future__ import annotations

from observatory_parts import (build_year_grid, helix_svg, legend_svg, primary_groups,
                              primary_strip_svg, radial_dial_svg, _streak_dates)
from observatory_primitives import *  # noqa: F401,F403

W, H = 1200, 1040


def _desc(data: dict) -> str:
    c = data["contributions"]
    langs = data["languages"][:2]
    return (f"Live GitHub telemetry for {data['username']}: {c['last_year_total']} contributions in the last year, "
            f"{c['all_time_total']} all-time, {data['repos']['total']} public repositories, "
            f"{data['commits_public']} public commits, {data['pull_requests']} pull requests. "
            f"Languages by byte share: {langs[0]['name']} {langs[0]['share']:.1f}%, {langs[1]['name']} {langs[1]['share']:.1f}%.")


def render_desktop(data: dict) -> str:
    c = data["contributions"]
    repos = data["repos"]
    helix_rows, rest = genome_rows(data, 6)
    shown = helix_rows[:6]
    groups = primary_groups(data, 6)
    total = c["last_year_total"]
    all_time = c["all_time_total"]
    active = c["active_days"]
    longest = c["longest_streak"]
    current = c["current_streak"]
    peak_count = c["peak_count"]
    peak_day = fmt_day(c["peak_dates"][0]) if c["peak_dates"] else "—"
    longest_range = fmt_long_range(longest["start"], longest["end"]).upper() if longest.get("days") else "NO RUN YET"
    current_range = f"OPEN · {fmt_day(c['window_end'])}" if current.get("days") else f"NO ACTIVE RUN"
    synced = fmt_ts(data["generated_at"])
    window = fmt_window(c["window_start"], c["window_end"])
    years = [str(y["year"]) for y in c["year_totals"]]
    span = f"{years[0]}—{years[-1]}" if len(years) > 1 else years[0]
    year_line = " · ".join(f"’{str(y['year'])[-2:]} {y['count']}" for y in c["year_totals"])
    top_primary = data["primary_languages"][0] if data["primary_languages"] else {"name": "—", "repos": 0}
    primary_total = repos["with_primary_language"]
    top_lang = data["languages"][0]
    pm = c["peak_month"]
    plate_month = data["generated_at"][:7]

    other_names = ", ".join(x["name"].upper() for x in rest[:2])
    if len(rest) > 2:
        other_names += f" +{len(rest) - 2}"
    other_share = sum(x["share"] for x in rest)
    footnote = f"OTHER {other_share:.2f}% / {other_names}" if rest else ""

    parts: list[str] = []
    parts.append(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="obs-title obs-desc">
<title id="obs-title">The Developer Observatory — {esc(data['username'])}</title>
<desc id="obs-desc">{esc(_desc(data))}</desc>
<defs>{pattern_def("dotgrid-desktop", 26)}</defs>
{background_svg(W, H, pattern_id="dotgrid-desktop")}
''')

    # ---------------- Header rail ----------------
    parts.append('<g id="masthead">')
    parts.append(logo_svg(68, 69, 1.0))
    parts.append(txt(104, 56, "FIELD STATION / LIVE GITHUB TELEMETRY", size=11.2, fill=LIME, spacing=1.8, weight="700"))
    parts.append(f'<text x="102" y="108" font-family="{SERIF}" font-size="45" font-weight="700" fill="{TEXT}" letter-spacing="0.1">DEVELOPER <tspan font-style="italic" font-weight="400" fill="{LIME}">OBSERVATORY</tspan></text>')
    parts.append(txt(1154, 54, f"OBSERVER / @{data['username']}", size=12.2, fill=TEXT, anchor="end", spacing=1.3))
    parts.append(f'<text x="1154" y="77" text-anchor="end" font-family="{MONO}" font-size="10.8" fill="{DIM}" letter-spacing="0.7"><tspan fill="{LIME}">●</tspan> LIVE FEED · SYNCED {esc(synced)}</text>')
    parts.append(txt(1154, 98, f"WINDOW {window}", size=10.2, fill=FAINT, anchor="end", spacing=1.2))
    parts.append('</g>')

    parts.append(line(46, 132, 1154, 132, stroke=RULE, width=1))
    parts.append(line(46, 132, 104, 132, stroke=LIME, width=2))
    for x in range(132, 1150, 46):
        parts.append(line(x, 132, x, 136, stroke="#2B3A3D", width=0.8))

    # Column divider
    parts.append(line(472, 156, 472, 750, stroke=RULE_SOFT, width=1))
    parts.append(line(467, 160, 477, 160, stroke="#334447", width=1))
    parts.append(line(467, 746, 477, 746, stroke="#334447", width=1))

    # ---------------- Left: Language DNA ----------------
    parts.append('<g id="language-dna">')
    parts.append(f'<text x="46" y="160" font-family="{MONO}" font-size="12.4" fill="{TEXT}" letter-spacing="1.7"><tspan fill="{LIME}" font-weight="700">01</tspan> / LANGUAGE DNA</text>')
    parts.append(txt(46, 178, f"BYTE-WEIGHTED GENOME · {repos['with_language_bytes']} NON-FORK REPOS", size=10.0, fill=FAINT, spacing=1.2))
    parts.append(txt(46, 393, f"GENOME LENGTH · {fmt_bytes(data['total_language_bytes'])}", size=8.8, fill=FAINT,
                     anchor="middle", spacing=1.3, extra='transform="rotate(-90 58 393)"'))
    parts.append(helix_svg(helix_rows, cx=112, y0=224, y1=560, amp=31, turns=2.55, phase=0.45,
                           strand_w=3.3, rung_step=7.2))
    parts.append(txt(112, 208, "5′", size=8.6, fill=FAINT, anchor="middle"))
    parts.append(txt(112, 578, "3′", size=8.6, fill=FAINT, anchor="middle"))

    row_y = 238.0
    row_step = 48.5
    for row in shown:
        parts.append(rect(184, row_y - 13, 4, 32, fill=row["color"], rx=2))
        parts.append(txt(196, row_y, row["name"], size=15.2, fill=TEXT, family=SANS, weight="500"))
        parts.append(txt(458, row_y, fmt_pct(row["share"], 1), size=22, fill=row["color"], family=SERIF, weight="700", anchor="end", spacing=-0.4))
        parts.append(txt(196, row_y + 16.5, f"{fmt_bytes(row['bytes'])} · {row['repos']} repos", size=9.8, fill=DIM, spacing=0.4))
        row_y += row_step
    if footnote:
        parts.append(txt(196, 523, footnote, size=8.8, fill=FAINT, spacing=0.55))

    parts.append(line(46, 582, 458, 582, stroke=RULE, width=1))
    parts.append(f'<text x="46" y="603" font-family="{MONO}" font-size="10.0" fill="{DIM}" letter-spacing="1.05"><tspan fill="{LIME}" font-weight="700">WORKING GENOME</tspan> / PRIMARY LANGUAGE BY REPO</text>')
    parts.append(txt(458, 603, f"{primary_total} REPOS", size=9.0, fill=FAINT, anchor="end", spacing=1.1))
    parts.append(primary_strip_svg(groups, x=46, y=616, tick_w=9, tick_h=14, tick_gap=2.4, group_gap=22.0,
                                   rx=2.2, label_dy=16.5, label_size=8.5, label_fill=FAINT))
    parts.append(txt(46, 674, f"{top_primary['name']} is the primary language in {top_primary['repos']} of {primary_total} repos.",
                     size=14.0, fill=TEXT, family=SANS, spacing=0.1))
    parts.append('</g>')

    # ---------------- Right: Contribution Sky ----------------
    parts.append('<g id="contribution-sky">')
    parts.append(f'<text x="492" y="160" font-family="{MONO}" font-size="12.4" fill="{TEXT}" letter-spacing="1.7"><tspan fill="{LIME}" font-weight="700">02</tspan> / CONTRIBUTION SKY</text>')
    parts.append(txt(492, 178, "RADIAL CALENDAR · 53 WEEKS AROUND · 7 DAYS DEEP", size=10.0, fill=FAINT, spacing=1.15))
    parts.append(txt(1154, 178, window, size=10.0, fill=FAINT, anchor="end", spacing=1.15))

    # Streak callout (top-left of instrument bay)
    parts.append(txt(492, 203, "STREAK SIGNAL / LAST YEAR", size=10.0, fill=AMBER, spacing=1.6, weight="700"))
    parts.append(txt(492, 225, "LONGEST", size=9.0, fill=DIM, spacing=1.0))
    parts.append(txt(562, 225, f"{longest['days']} day{'s' if longest['days'] != 1 else ''}", size=19.5, fill=TEXT, family=SERIF, weight="700"))
    parts.append(txt(648, 225, longest_range, size=9.2, fill=DIM, spacing=0.4))
    parts.append(txt(492, 247, "CURRENT", size=9.0, fill=DIM, spacing=1.0))
    parts.append(txt(562, 247, f"{current['days']} day{'s' if current['days'] != 1 else ''}", size=19.5, fill=LIME, family=SERIF, weight="700"))
    parts.append(txt(648, 247, current_range, size=9.2, fill=DIM, spacing=0.4))

    # Peak callout (top-right of instrument bay)
    parts.append(txt(1154, 203, "PEAK DAY / LAST YEAR", size=10.0, fill=BRIGHT, spacing=1.6, weight="700", anchor="end"))
    extra_peak = f" (+{len(c['peak_dates']) - 1})" if len(c["peak_dates"]) > 1 else ""
    parts.append(f'<text x="1154" y="228" text-anchor="end" font-family="{SERIF}" font-weight="700" font-size="27" fill="{BRIGHT}">{peak_count}<tspan font-family="{SANS}" font-weight="400" font-size="11.0" fill="{DIM}" letter-spacing="0.3"> contributions</tspan></text>')
    parts.append(txt(1154, 247, f"{peak_day}{extra_peak} · {active} ACTIVE DAYS", size=9.2, fill=DIM, anchor="end", spacing=0.4))

    center_spec = {
        "label": {"text": "CONTRIBUTIONS · LAST YEAR", "size": 10.0, "dy": -42, "spacing": 1.25, "fill": DIM},
        "total": {"text": str(total), "size": 80, "dy": 27, "fill": TEXT, "spacing": -1.5},
        "divider": {"dy": 42, "half": 14, "stroke": LIME},
        "meta": [{"text": f"{all_time} ALL-TIME · {active} ACTIVE DAYS", "size": 9.7, "dy": 59, "spacing": 0.35, "fill": DIM}],
    }
    parts.append(radial_dial_svg(data, cx=823, cy=496, r_inner=116, r_outer=204, label_r=233,
                                 month_size=9.6, month_spacing=1.1, anchor_zone=46, orbit_gap=8,
                                 week_tick_len=5, center_spec=center_spec))
    parts.append(legend_svg([("density", ""), ("streak", "LONGEST STREAK"), ("peak", "PEAK DAY")],
                            x=492, y=748, size=8.9, gap=14))
    parts.append(txt(1154, 748, "RING AXIS / SUN → SAT", size=8.9, fill=FAINT, anchor="end", spacing=1.2))
    parts.append('</g>')

    # ---------------- Bottom: Activity Ledger ----------------
    parts.append(line(46, 764, 1154, 764, stroke=RULE, width=1))
    parts.append('<g id="activity-ledger">')
    parts.append(f'<text x="46" y="793" font-family="{MONO}" font-size="12.4" fill="{TEXT}" letter-spacing="1.7"><tspan fill="{LIME}" font-weight="700">03</tspan> / ACTIVITY LEDGER</text>')
    parts.append(txt(1154, 793, "PUBLIC PROFILE · SOURCE GITHUB API", size=10.0, fill=FAINT, anchor="end", spacing=1.2))

    stats = [
        (46, str(all_time), "CONTRIBUTIONS", f"ALL TIME · {span}", year_line),
        (244, str(data["commits_public"]), "PUBLIC COMMITS", "AUTHORED · SEARCH INDEX", None),
        (442, str(repos["total"]), "PUBLIC REPOSITORIES",
         f"{repos['sources']} SOURCE · {repos['forks']} FORKS · {repos['stars']} STARS", None),
        (634, str(data["pull_requests"]), "PULL REQUESTS",
         f"OPENED · {data['profile']['followers']} FOLLOWERS", None),
    ]
    for x, number, label, sub, extra in stats:
        parts.append(txt(x, 870, number, size=52, fill=TEXT, family=SERIF, weight="700", spacing=-1.2))
        parts.append(txt(x, 894, label, size=11.2, fill=TEXT, spacing=1.3))
        parts.append(txt(x, 911, sub, size=9.0, fill=DIM, spacing=0.08))
        if extra:
            parts.append(txt(x, 927, extra, size=8.9, fill=FAINT, spacing=0.08))
    for x in (222, 420, 612, 792):
        parts.append(line(x, 812, x, 930, stroke=RULE_SOFT, width=1))

    # Field summary — the compact overview
    sx, vx = 816, 880
    parts.append(txt(sx, 824, "FIELD SUMMARY / LAST YEAR", size=10.0, fill=LIME, spacing=1.5, weight="700"))
    parts.append(txt(sx, 848, "GENOME", size=8.8, fill=FAINT, spacing=1.0))
    parts.append(txt(vx, 848, f"{top_primary['name']} leads {top_primary['repos']}/{primary_total} primary repos;", size=13.0, fill=TEXT, family=SANS))
    parts.append(txt(vx, 866, f"{top_lang['name']} holds {top_lang['share']:.1f}% of bytes.", size=13.0, fill=TEXT, family=SANS))
    parts.append(txt(sx, 890, "RHYTHM", size=8.8, fill=FAINT, spacing=1.0))
    parts.append(txt(vx, 890, f"{pm['name']} peaks at {pm['count']} contributions;", size=13.0, fill=TEXT, family=SANS))
    parts.append(txt(vx, 908, f"{active} active days across the year.", size=13.0, fill=TEXT, family=SANS))
    parts.append(txt(sx, 932, "STREAK", size=8.8, fill=FAINT, spacing=1.0))
    streak_line = (f"Longest run {longest['days']} days, {fmt_long_range(longest['start'], longest['end'])}." if longest.get("days")
                   else "No multi-day run recorded this year.")
    parts.append(txt(vx, 932, streak_line, size=13.0, fill=TEXT, family=SANS))
    parts.append('</g>')

    # ---------------- Footer ----------------
    parts.append(line(46, 968, 1154, 968, stroke=RULE, width=1))
    parts.append(circle(50, 991, 2.1, fill=LIME))
    parts.append(txt(58, 994, "DATA / GITHUB REST + PUBLIC CONTRIBUTIONS API · LINGUIST BYTE WEIGHTS", size=9.0, fill=DIM, spacing=0.6))
    parts.append(txt(1154, 994, f"AUTO-GENERATED · REFRESHED EVERY 6 H · PLATE 01 / {plate_month}", size=9.0, fill=FAINT, anchor="end", spacing=0.6))
    parts.append('</svg>')
    return "\n".join(parts) + "\n"
