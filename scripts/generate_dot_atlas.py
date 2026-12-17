#!/usr/bin/env python3
"""Refresh DOT ATLAS data snapshot and both SVG plates.

Live data comes from the GitHub REST/search APIs and the public contribution
calendar API. If a live request fails, the last committed snapshot is rendered
instead, keeping the date stamp honest.

    GITHUB_TOKEN=... python scripts/generate_dot_atlas.py
    python scripts/generate_dot_atlas.py --render-only
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from dot_atlas_data import DATA_PATH, load_or_collect
from dot_atlas_desktop import render_desktop
from dot_atlas_mobile import render_mobile

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
DESKTOP = ASSETS / "dot-atlas-desktop.svg"
MOBILE = ASSETS / "dot-atlas-mobile.svg"


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate the live Dot Atlas plates.")
    parser.add_argument("--username", default=os.environ.get("GH_LOGIN", "Aymen-Guerrouf"))
    parser.add_argument("--render-only", action="store_true", help="skip network calls; render the committed snapshot")
    args = parser.parse_args()

    data, fresh = load_or_collect(args.username, render_only=args.render_only)
    ASSETS.mkdir(parents=True, exist_ok=True)
    desktop = render_desktop(data)
    mobile = render_mobile(data)
    DESKTOP.write_text(desktop, encoding="utf-8")
    MOBILE.write_text(mobile, encoding="utf-8")

    c = data["contributions"]
    f = data["primary_languages"]
    print(f"[dot-atlas] {'LIVE' if fresh else 'CACHED'} snapshot {data['generated_at']} for @{data['username']}")
    print(f"[dot-atlas] last year: {c['last_year_total']} contributions · {c['active_days']} active days · "
          f"peak {c['peak_count']} on {c['peak_dates'][0]} · streak {c['longest_streak']['days']}d "
          f"({c['longest_streak']['start']} → {c['longest_streak']['end']}) · all-time {c['all_time_total']}")
    print(f"[dot-atlas] repos {data['repos']['total']} · commits {data['commits_public']} · PRs {data['pull_requests']} · "
          f"primary: {', '.join(f'{x['name']} {x['repos']}' for x in f)}")
    print(f"[dot-atlas] wrote {DESKTOP.relative_to(ROOT)} ({len(desktop):,} bytes) and {MOBILE.relative_to(ROOT)} ({len(mobile):,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
