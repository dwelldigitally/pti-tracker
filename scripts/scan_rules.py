#!/usr/bin/env python3
"""
scan_rules.py — monitor a fixed list of govt/PTIRU rule pages for changes.

Loads the editable watch list (data/rule-sources.csv), fetches each page, hashes
its visible text, and stores a dated snapshot. A changed hash between two scans
flags a possible rule change that applies to EVERY subscriber (the newsletter's
global "PTIRU/regulatory update" section). High-signal, but a human verifies the
actual wording before it goes in a director-facing email (CLAUDE.md accuracy rule).

    python scripts/scan_rules.py                         # load watch list + scan (Supabase)
    python scripts/scan_rules.py --no-reload             # scan without reloading the CSV
    python scripts/scan_rules.py --diff 2026-06-11 2026-06-18   # which rule pages changed
    python scripts/scan_rules.py --sqlite data/pti-tracker.db

No Firecrawl — plain HTTP + hash.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

import pti_data as D
from scan_sites import visible_text  # shared visible-text extraction

ROOT = Path(__file__).resolve().parent.parent
SOURCES_CSV = ROOT / "data" / "rule-sources.csv"
UA = "Mozilla/5.0 (compatible; PTI-Tracker/1.0; market-intelligence)"
TIMEOUT_S = 20


def load_sources(db: D.Backend) -> int:
    with SOURCES_CSV.open(encoding="utf-8") as fh:
        rows = [(r["source_key"], r["label"], r["url"], r.get("category"))
                for r in csv.DictReader(fh)]
    db.execute("DELETE FROM rule_sources")
    db.executemany(
        "INSERT INTO rule_sources (source_key, label, url, category) VALUES (?,?,?,?)", rows)
    db.commit()
    return len(rows)


def fetch_hash(url: str) -> dict:
    out = {"http_status": None, "content_hash": None, "text_length": None, "error": None}
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=TIMEOUT_S) as r:
            raw = r.read(3_000_000)
            out["http_status"] = getattr(r, "status", None)
        text = visible_text(raw.decode("utf-8", "replace"))
        out["content_hash"] = hashlib.sha256(text.encode("utf-8")).hexdigest()
        out["text_length"] = len(text)
    except Exception as e:
        out["error"] = f"{type(e).__name__}: {e}"[:300]
    return out


def scan(reload_csv: bool, sqlite_path: Path | None) -> None:
    scan_date = date.today().isoformat()
    now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
    db = D.open_backend(sqlite_path)
    try:
        if reload_csv:
            print(f"  loaded {load_sources(db)} rule sources from {SOURCES_CSV.name}")
        sources = db.rows("SELECT source_key, label, url FROM rule_sources ORDER BY source_key")
        if not sources:
            raise SystemExit("No rule_sources. Remove --no-reload to load the CSV first.")
        rows, ok = [], 0
        for s in sources:
            res = fetch_hash(s["url"])
            ok += 1 if res["content_hash"] else 0
            status = res["http_status"] if res["content_hash"] else res["error"]
            print(f"  {s['source_key']:<24} {status}")
            rows.append((scan_date, s["source_key"], res["http_status"],
                         res["content_hash"], res["text_length"], res["error"], now_iso))
        db.insert_ignore("rule_snapshots",
                         ["scan_date", "source_key", "http_status", "content_hash",
                          "text_length", "error", "fetched_at"], rows)
        db.commit()
        print(f"\nScanned {len(rows)} rule pages for {scan_date} ({ok} OK).")
        print(f"Next week: --diff <prev> {scan_date} to see what changed.")
    finally:
        db.close()


def report_changes(date_from: str, date_to: str, sqlite_path: Path | None) -> None:
    db = D.open_backend(sqlite_path)
    try:
        rows = db.rows("""
            SELECT r.label, r.url, a.content_hash AS old_h, b.content_hash AS new_h
            FROM rule_snapshots a
            JOIN rule_snapshots b ON a.source_key=b.source_key
            JOIN rule_sources r ON r.source_key=a.source_key
            WHERE a.scan_date=? AND b.scan_date=?
              AND a.content_hash IS NOT NULL AND b.content_hash IS NOT NULL
              AND a.content_hash <> b.content_hash
            ORDER BY r.label""", (date_from, date_to))
        print(f"\nRule-page changes {date_from} -> {date_to}: {len(rows)} page(s) changed")
        print("(verify the actual wording before publishing)\n")
        for r in rows:
            print(f"  * {r['label']}\n    {r['url']}")
        if not rows:
            print("  none")
    finally:
        db.close()


def main() -> None:
    p = argparse.ArgumentParser(description="Monitor govt/PTIRU rule pages for changes.")
    p.add_argument("--no-reload", action="store_true", help="don't reload the watch-list CSV")
    p.add_argument("--diff", nargs=2, metavar=("FROM", "TO"), default=None,
                   help="report which rule pages changed between two scan dates")
    p.add_argument("--sqlite", type=Path, default=None, help="use a local SQLite file instead of Supabase")
    args = p.parse_args()
    sqlite_path = args.sqlite.resolve() if args.sqlite else None
    if args.diff:
        report_changes(args.diff[0], args.diff[1], sqlite_path)
    else:
        scan(not args.no_reload, sqlite_path)


if __name__ == "__main__":
    main()
