#!/usr/bin/env python3
"""Refresh THE DEVELOPER OBSERVATORY data snapshot and both SVG plates.

Live data comes from the GitHub REST/search APIs and the public contribution
calendar API. If a live request fails, the last committed snapshot is rendered
instead, keeping the date stamp honest.

    GITHUB_TOKEN=... python scripts/generate_observatory.py
    python scripts/generate_observatory.py --render-only
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from observatory_data import DATA_PATH, load_or_collect
from observatory_desktop import render_desktop
from observatory_mobile import render_mobile

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
DESKTOP = ASSETS / "observatory-desktop.svg"
MOBILE = ASSETS / "observatory-mobile.svg"


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate the live Developer Observatory plates.")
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
    print(f"[observatory] {'LIVE' if fresh else 'CACHED'} snapshot {data['generated_at']} for @{data['username']}")
    print(f"[observatory] last year: {c['last_year_total']} contributions · {c['active_days']} active days · "
          f"peak {c['peak_count']} on {c['peak_dates'][0]} · streak {c['longest_streak']['days']}d "
          f"({c['longest_streak']['start']} → {c['longest_streak']['end']}) · all-time {c['all_time_total']}")
    print(f"[observatory] repos {data['repos']['total']} · commits {data['commits_public']} · PRs {data['pull_requests']} · "
          f"top languages {', '.join(f'{x['name']} {x['share']:.1f}%' for x in data['languages'][:3])}")
    print(f"[observatory] wrote {DESKTOP.relative_to(ROOT)} ({len(desktop):,} bytes) and {MOBILE.relative_to(ROOT)} ({len(mobile):,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
