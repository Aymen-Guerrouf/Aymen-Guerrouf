"""Mobile plate (480 × 2032): the same observatory, re-composed for a narrow column."""
from __future__ import annotations

from observatory_parts import helix_svg, legend_svg, primary_groups, primary_strip_svg, radial_dial_svg
from observatory_primitives import *  # noqa: F401,F403

W, H = 480, 2032


def _desc(data: dict) -> str:
    c = data["contributions"]
    langs = data["languages"][:2]
    return (f"Mobile edition of The Developer Observatory for {data['username']}: {c['last_year_total']} contributions in the last year, "
            f"{c['all_time_total']} all-time, {data['repos']['total']} public repositories, {data['commits_public']} public commits. "
            f"Top language bytes: {langs[0]['name']} {langs[0]['share']:.1f}%, {langs[1]['name']} {langs[1]['share']:.1f}%.")


def render_mobile(data: dict) -> str:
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
    current_range = f"OPEN · {fmt_day(c['window_end'])}" if current.get("days") else "NO ACTIVE RUN"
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
    parts.append(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="obs-m-title obs-m-desc">
<title id="obs-m-title">The Developer Observatory — {esc(data['username'])} (mobile plate)</title>
<desc id="obs-m-desc">{esc(_desc(data))}</desc>
<defs>{pattern_def("dotgrid-mobile", 24, dot=0.76)}</defs>
{background_svg(W, H, pattern_id="dotgrid-mobile", step=24, corner=11)}
''')

    # ---------------- Masthead ----------------
    parts.append('<g id="mobile-masthead">')
    parts.append(logo_svg(47, 51, 0.88))
    parts.append(txt(79, 46, "FIELD STATION / LIVE GITHUB TELEMETRY", size=12.2, fill=LIME, spacing=1.0, weight="700"))
    parts.append(txt(79, 67, f"OBSERVER / @{data['username']}", size=13.0, fill=TEXT, spacing=1.0))
    parts.append(f'<text x="24" y="140" font-family="{SERIF}" font-size="46" font-weight="700" fill="{TEXT}" letter-spacing="-0.4">DEVELOPER</text>')
    parts.append(f'<text x="24" y="190" font-family="{SERIF}" font-size="46" font-style="italic" font-weight="400" fill="{LIME}" letter-spacing="-0.4">OBSERVATORY</text>')
    parts.append(txt(456, 188, "PLATE 01", size=11.0, fill=FAINT, anchor="end", spacing=1.4))
    parts.append(txt(456, 202, plate_month, size=11.0, fill=FAINT, anchor="end", spacing=1.4))
    parts.append(f'<text x="24" y="226" font-family="{MONO}" font-size="12.3" fill="{DIM}" letter-spacing="0.6"><tspan fill="{LIME}">●</tspan> LIVE FEED · SYNCED {esc(synced)}</text>')
    parts.append(txt(24, 247, f"WINDOW {window}", size=12.0, fill=FAINT, spacing=1.0))
    parts.append('</g>')
    parts.append(line(24, 266, 456, 266, stroke=RULE, width=1))
    parts.append(line(24, 266, 74, 266, stroke=LIME, width=2))
    for x in range(90, 455, 32):
        parts.append(line(x, 266, x, 269.5, stroke="#2B3A3D", width=0.8))

    # ---------------- 01 Contribution Sky ----------------
    parts.append('<g id="mobile-contribution-sky">')
    parts.append(f'<text x="24" y="298" font-family="{MONO}" font-size="14.0" fill="{TEXT}" letter-spacing="1.25"><tspan fill="{LIME}" font-weight="700">01</tspan> / CONTRIBUTION SKY</text>')
    parts.append(txt(456, 298, "LAST YEAR", size=12.0, fill=FAINT, anchor="end", spacing=1.1))
    parts.append(txt(24, 318, "RADIAL CALENDAR · 53 WEEKS · AXIS SUN → SAT", size=11.8, fill=FAINT, spacing=0.9))

    center_spec = {
        "label": {"text": "CONTRIBUTIONS · LAST YEAR", "size": 10.4, "dy": -34, "spacing": 0.4, "fill": DIM},
        "total": {"text": str(total), "size": 62, "dy": 22, "spacing": -1.2, "fill": TEXT},
        "divider": {"dy": 32, "half": 10, "stroke": LIME},
        "meta": [
            {"text": f"{all_time} ALL-TIME", "size": 11.8, "dy": 49, "spacing": 0.7, "fill": DIM},
            {"text": f"{active} ACTIVE DAYS", "size": 11.8, "dy": 64, "spacing": 0.7, "fill": DIM},
        ],
    }
    parts.append(radial_dial_svg(data, cx=240, cy=544, r_inner=100, r_outer=164, label_r=192,
                                 month_size=12.0, month_spacing=0.9, anchor_zone=36, orbit_gap=6,
                                 week_tick_len=4, center_spec=center_spec, cell_pad_ang=0.42,
                                 cell_pad_r=0.55, hub_dash_r_inset=5))
    parts.append(legend_svg([("density", ""), ("streak", "LONGEST STREAK"), ("peak", "PEAK DAY")],
                            x=48, y=761, size=11.6, gap=10))
    parts.append('</g>')
    parts.append(line(24, 778, 456, 778, stroke=RULE, width=1))

    # Streak / peak callout strip
    parts.append('<g id="mobile-callouts">')
    parts.append(txt(24, 802, "LONGEST STREAK", size=12.2, fill=AMBER, spacing=0.75, weight="700"))
    parts.append(txt(24, 836, f"{longest['days']} day{'s' if longest['days'] != 1 else ''}", size=30.0, fill=TEXT, family=SERIF, weight="700"))
    parts.append(txt(24, 858, longest_range, size=11.6, fill=DIM, spacing=0.2))

    parts.append(txt(174, 802, "CURRENT STREAK", size=12.2, fill=LIME, spacing=0.75, weight="700"))
    parts.append(txt(174, 836, f"{current['days']} day{'s' if current['days'] != 1 else ''}", size=30.0, fill=LIME, family=SERIF, weight="700"))
    parts.append(txt(174, 858, current_range, size=11.4, fill=DIM, spacing=0.15))

    parts.append(txt(322, 802, "PEAK DAY", size=12.2, fill=BRIGHT, spacing=0.75, weight="700"))
    extra_peak = f" (+{len(c['peak_dates']) - 1})" if len(c["peak_dates"]) > 1 else ""
    parts.append(f'<text x="322" y="836" font-family="{SERIF}" font-weight="700" font-size="30" fill="{BRIGHT}">{peak_count}<tspan font-family="{SANS}" font-weight="400" font-size="11.2" fill="{DIM}"> contributions</tspan></text>')
    parts.append(txt(322, 858, f"{peak_day}{extra_peak}", size=11.6, fill=DIM, spacing=0.2))
    for x in (161, 308):
        parts.append(line(x, 794, x, 870, stroke=RULE_SOFT, width=1))
    parts.append('</g>')
    parts.append(line(24, 888, 456, 888, stroke=RULE, width=1))

    # ---------------- 02 Language DNA ----------------
    parts.append('<g id="mobile-language-dna">')
    parts.append(f'<text x="24" y="922" font-family="{MONO}" font-size="14.0" fill="{TEXT}" letter-spacing="1.25"><tspan fill="{LIME}" font-weight="700">02</tspan> / LANGUAGE DNA</text>')
    parts.append(txt(24, 943, f"BYTE-WEIGHTED GENOME · {repos['with_language_bytes']} NON-FORK REPOS", size=11.8, fill=FAINT, spacing=0.9))
    parts.append(helix_svg(helix_rows, cx=72, y0=978, y1=1320, amp=28, turns=2.6, phase=0.45,
                           strand_w=3.5, rung_step=8.4))
    parts.append(txt(72, 963, "5′", size=10.0, fill=FAINT, anchor="middle"))
    parts.append(txt(72, 1338, "3′", size=10.0, fill=FAINT, anchor="middle"))

    row_y = 996.0
    row_step = 56.0
    for row in shown:
        parts.append(rect(140, row_y - 15, 4.5, 37, fill=row["color"], rx=2.2))
        parts.append(txt(154, row_y, row["name"], size=17.4, fill=TEXT, family=SANS, weight="500"))
        parts.append(txt(456, row_y, fmt_pct(row["share"], 1), size=23.2, fill=row["color"], family=SERIF, weight="700", anchor="end", spacing=-0.4))
        parts.append(txt(154, row_y + 19.5, f"{fmt_bytes(row['bytes'])} · {row['repos']} repos", size=12.0, fill=DIM, spacing=0.45))
        row_y += row_step
    if footnote:
        parts.append(txt(154, 1318, footnote, size=10.8, fill=FAINT, spacing=0.5))
    parts.append(line(24, 1350, 456, 1350, stroke=RULE, width=1))

    parts.append(f'<text x="24" y="1376" font-family="{MONO}" font-size="12.0" fill="{DIM}" letter-spacing="0.85"><tspan fill="{LIME}" font-weight="700">WORKING GENOME</tspan> / {primary_total} PRIMARY-LANGUAGE REPOS</text>')
    parts.append(primary_strip_svg(groups, x=24, y=1389, tick_w=12, tick_h=15, tick_gap=2.5, group_gap=20.0,
                                   rx=3.0, label_dy=16.5, label_size=11.4, label_fill=FAINT))
    parts.append(txt(24, 1447, f"{top_primary['name']} is the primary language in {top_primary['repos']} of {primary_total} repos.",
                     size=15.0, fill=TEXT, family=SANS, spacing=0.05))
    parts.append('</g>')
    parts.append(line(24, 1474, 456, 1474, stroke=RULE, width=1))

    # ---------------- 03 Activity Ledger ----------------
    parts.append('<g id="mobile-activity-ledger">')
    parts.append(f'<text x="24" y="1508" font-family="{MONO}" font-size="14.0" fill="{TEXT}" letter-spacing="1.25"><tspan fill="{LIME}" font-weight="700">03</tspan> / ACTIVITY LEDGER</text>')
    parts.append(txt(456, 1508, "PUBLIC PROFILE", size=11.6, fill=FAINT, anchor="end", spacing=1.1))

    col1, col2 = 24, 254
    for x, number, label, sub, extra in (
        (col1, str(all_time), "CONTRIBUTIONS", f"ALL TIME · {span}", year_line),
        (col2, str(data["commits_public"]), "PUBLIC COMMITS", "AUTHORED · SEARCH INDEX", None),
    ):
        parts.append(txt(x, 1590, number, size=50, fill=TEXT, family=SERIF, weight="700", spacing=-1.2))
        parts.append(txt(x, 1614, label, size=13.0, fill=TEXT, spacing=1.05))
        parts.append(txt(x, 1632, sub, size=11.6, fill=DIM, spacing=0.15))
        if extra:
            parts.append(txt(x, 1649, extra, size=10.8, fill=FAINT, spacing=0.1))

    parts.append(line(24, 1668, 456, 1668, stroke=RULE_SOFT, width=1))
    for x, number, label, sub in (
        (col1, str(repos["total"]), "PUBLIC REPOSITORIES", f"{repos['sources']} SOURCE · {repos['forks']} FORKS · {repos['stars']} STARS"),
        (col2, str(data["pull_requests"]), "PULL REQUESTS", "OPENED · " + f"{data['profile']['followers']} FOLLOWERS"),
    ):
        parts.append(txt(x, 1722, number, size=50, fill=TEXT, family=SERIF, weight="700", spacing=-1.2))
        parts.append(txt(x, 1746, label, size=13.0, fill=TEXT, spacing=1.05))
        parts.append(txt(x, 1764, sub, size=11.0, fill=DIM, spacing=0.1))
    parts.append(line(238, 1538, 238, 1770, stroke=RULE_SOFT, width=1))

    parts.append(line(24, 1786, 456, 1786, stroke=RULE, width=1))
    sx, vx = 24, 92
    parts.append(txt(sx, 1812, "FIELD SUMMARY / LAST YEAR", size=13.0, fill=LIME, spacing=1.35, weight="700"))
    parts.append(txt(sx, 1838, "GENOME", size=10.6, fill=FAINT, spacing=0.8))
    parts.append(txt(vx, 1838, f"{top_primary['name']} leads {top_primary['repos']}/{primary_total} primary repos;", size=15.2, fill=TEXT, family=SANS))
    parts.append(txt(vx, 1859, f"{top_lang['name']} holds {top_lang['share']:.1f}% of bytes.", size=15.2, fill=TEXT, family=SANS))
    parts.append(txt(sx, 1885, "RHYTHM", size=10.6, fill=FAINT, spacing=0.8))
    parts.append(txt(vx, 1885, f"{pm['name']} peaks at {pm['count']} contributions;", size=15.2, fill=TEXT, family=SANS))
    parts.append(txt(vx, 1906, f"{active} active days across the year.", size=15.2, fill=TEXT, family=SANS))
    parts.append(txt(sx, 1932, "STREAK", size=10.6, fill=FAINT, spacing=0.8))
    streak_line = (f"Longest run {longest['days']} days, {fmt_long_range(longest['start'], longest['end'])}." if longest.get("days")
                   else "No multi-day run recorded this year.")
    parts.append(txt(vx, 1932, streak_line, size=15.2, fill=TEXT, family=SANS))
    parts.append('</g>')

    # ---------------- Footer ----------------
    parts.append(line(24, 1958, 456, 1958, stroke=RULE, width=1))
    parts.append(circle(27, 1980, 1.9, fill=LIME))
    parts.append(txt(34, 1983, "DATA / GITHUB REST + PUBLIC CONTRIBUTIONS API", size=11.0, fill=DIM, spacing=0.35))
    parts.append(txt(34, 2000, f"AUTO-GENERATED · REFRESHED EVERY 6 H · PLATE 01 / {plate_month}", size=11.0, fill=FAINT, spacing=0.35))
    parts.append('</svg>')
    return "\n".join(parts) + "\n"
