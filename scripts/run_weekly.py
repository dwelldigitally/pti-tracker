#!/usr/bin/env python3
"""
run_weekly.py — the weekly orchestrator. Runs the whole data pipeline in order,
ending with the per-recipient payloads ready for the newsletter send step.

This is what GitHub Actions runs every Saturday. Each step is an existing,
tested script; running them as subprocesses keeps the logs clear and matches how
you'd run them by hand.

    python scripts/run_weekly.py                 # full run (Supabase)
    python scripts/run_weekly.py --skip-scan     # reuse today's snapshot (testing)
    python scripts/run_weekly.py --sites         # also scan competitor websites (slow)

Pipeline: scan PTIRU -> load -> segments -> news -> rule pages -> diff -> assemble.
The MailerLite send is a separate step (added once the account/template exist).
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import date
from pathlib import Path

import pti_data as D

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable


def step(title: str, script: str, *args: str) -> None:
    print(f"\n{'='*60}\n▶ {title}\n{'='*60}", flush=True)
    cmd = [PY, str(ROOT / "scripts" / script), *args]
    result = subprocess.run(cmd, cwd=ROOT)
    if result.returncode != 0:
        sys.exit(f"STEP FAILED: {script} (exit {result.returncode})")


def previous_snapshot(current: str) -> str | None:
    db = D.open_backend()
    try:
        rows = db.rows("SELECT snapshot_date FROM snapshots ORDER BY snapshot_date DESC")
    finally:
        db.close()
    dates = [r["snapshot_date"] for r in rows if r["snapshot_date"] != current]
    return dates[0] if dates else None


def main() -> None:
    p = argparse.ArgumentParser(description="Run the weekly PTI Tracker pipeline.")
    p.add_argument("--date", default=None, help="snapshot label (default: today)")
    p.add_argument("--skip-scan", action="store_true", help="reuse an existing snapshot for --date")
    p.add_argument("--sites", action="store_true", help="also run the (slow) competitor website scan")
    args = p.parse_args()
    snap = args.date or date.today().isoformat()
    snap_dir = ROOT / "snapshots" / snap

    print(f"PTI Tracker weekly run — snapshot '{snap}'")

    if not args.skip_scan:
        step("Scan PTIRU", "scan.py", "--date", snap)
    step("Load snapshot into Supabase", "load_supabase.py", "--source", str(snap_dir), "--date", snap)
    step("Refresh segment links", "load_segments.py", "--date", snap)
    step("Scan industry news", "scan_news.py")
    step("Scan govt/PTIRU rule pages", "scan_rules.py")
    if args.sites:
        step("Scan competitor websites", "scan_sites.py")

    prev = previous_snapshot(snap)
    if prev:
        print(f"\nDiffing against previous snapshot: {prev}")
        step("Diff vs previous week", "diff.py", "--from", prev, "--to", snap,
             "--json", "data/diff-latest.json")
        step("Assemble per-recipient payloads", "draft.py", "--from", prev, "--to", snap,
             "--out", "data/newsletter-payloads.json")
    else:
        print("\nNo previous snapshot — baseline mode (roster + news, no change detection).")
        step("Assemble per-recipient payloads", "draft.py", "--out", "data/newsletter-payloads.json")

    # render the briefs as a DRY RUN (no send) — this is what you review before approving
    step("Render briefs for review (dry run)", "send.py")

    print(f"\n{'='*60}\n✓ Weekly run complete for '{snap}'.")
    print("  Briefs to review: data/newsletters/<today>/index.html")
    print("  To send after review: run the 'Send Newsletter' workflow (or: python scripts/send.py --send)")


if __name__ == "__main__":
    main()
