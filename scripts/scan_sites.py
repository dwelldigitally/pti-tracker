#!/usr/bin/env python3
"""
scan_sites.py — plain-HTTP website change detection for active schools.

Fetches each school's homepage, reduces it to visible text, and stores a hash.
When the hash for a school changes between two scans, *something* changed on their
site. That is a LOW-CONFIDENCE internal signal to go look — NOT newsletter copy.
A reworded homepage is not news (CLAUDE.md accuracy rule). The authoritative
"new program / tuition / status" facts come from the PTIRU diff, not from here.

No Firecrawl, no paid service — just urllib + a hash.

    python scripts/scan_sites.py                         # scan all active schools (Supabase)
    python scripts/scan_sites.py --segment fashion       # only a segment's schools
    python scripts/scan_sites.py --limit 10              # quick test
    python scripts/scan_sites.py --diff 2026-06-04 2026-06-11   # what changed between two scans

Re-running the same day is idempotent (PK = scan_date+institution+url).
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import re
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

import pti_data as D

UA = "Mozilla/5.0 (compatible; PTI-Tracker/1.0; market-intelligence)"
WORKERS = 8
TIMEOUT_S = 15

_SCRIPT_STYLE = re.compile(r"<(script|style)\b[^>]*>.*?</\1>", re.I | re.S)
_TAG = re.compile(r"<[^>]+>")
_WS = re.compile(r"\s+")


def visible_text(html: str) -> str:
    html = _SCRIPT_STYLE.sub(" ", html)
    text = _TAG.sub(" ", html)
    return _WS.sub(" ", text).strip()


def fetch_one(institution_num: str, url: str) -> dict:
    """Fetch one site; never raises — failures are recorded, not fatal."""
    row = {"institution_num": institution_num, "url": url,
           "http_status": None, "content_hash": None, "text_length": None, "error": None}
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=TIMEOUT_S) as r:
            raw = r.read(2_000_000)  # cap at 2 MB
            row["http_status"] = getattr(r, "status", None)
        text = visible_text(raw.decode("utf-8", "replace"))
        row["content_hash"] = hashlib.sha256(text.encode("utf-8")).hexdigest()
        row["text_length"] = len(text)
    except Exception as e:
        row["error"] = f"{type(e).__name__}: {e}"[:300]
    return row


def targets(db: D.Backend, segment: str | None, limit: int | None) -> list[dict]:
    """Distinct active schools with a website (optionally within one segment)."""
    snap = db.rows("SELECT MAX(snapshot_date) AS d FROM institutions")[0]["d"]
    if segment:
        sql = """SELECT DISTINCT i.institution_num, i.website AS url
                 FROM institutions i
                 JOIN institution_segments s
                   ON s.institution_num=i.institution_num AND s.snapshot_date=i.snapshot_date
                 WHERE i.snapshot_date=? AND i.is_active_certified=1
                   AND i.website IS NOT NULL AND i.website <> '' AND s.segment_key=?"""
        params = (snap, segment)
    else:
        sql = """SELECT DISTINCT institution_num, website AS url FROM institutions
                 WHERE snapshot_date=? AND is_active_certified=1
                   AND website IS NOT NULL AND website <> ''"""
        params = (snap,)
    rows = db.rows(sql + " ORDER BY institution_num", params)
    # one homepage per institution
    seen, out = set(), []
    for r in rows:
        if r["institution_num"] in seen:
            continue
        seen.add(r["institution_num"])
        out.append(r)
    return out[:limit] if limit else out


def scan(segment: str | None, limit: int | None, sqlite_path: Path | None) -> None:
    scan_date = date.today().isoformat()
    now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
    db = D.open_backend(sqlite_path)
    try:
        sites = targets(db, segment, limit)
        print(f"Scanning {len(sites)} site(s) for {scan_date}"
              f"{f' (segment={segment})' if segment else ''}...")
        results = []
        with cf.ThreadPoolExecutor(max_workers=WORKERS) as ex:
            futs = {ex.submit(fetch_one, s["institution_num"], s["url"]): s for s in sites}
            for fut in cf.as_completed(futs):
                results.append(fut.result())
        ok = sum(1 for r in results if r["content_hash"])
        rows = [(scan_date, r["institution_num"], r["url"], r["http_status"],
                 r["content_hash"], r["text_length"], r["error"], now_iso) for r in results]
        db.insert_ignore("site_snapshots",
                         ["scan_date", "institution_num", "url", "http_status",
                          "content_hash", "text_length", "error", "fetched_at"], rows)
        db.commit()
        print(f"  stored {len(rows)} rows | {ok} fetched OK | {len(rows)-ok} errors")
        print(f"  next: compare with the prior scan via --diff <prev> {scan_date}")
    finally:
        db.close()


def report_changes(date_from: str, date_to: str, sqlite_path: Path | None) -> None:
    db = D.open_backend(sqlite_path)
    try:
        rows = db.rows("""
            SELECT a.institution_num, a.url, a.content_hash AS old_hash, b.content_hash AS new_hash
            FROM site_snapshots a
            JOIN site_snapshots b
              ON a.institution_num=b.institution_num AND a.url=b.url
            WHERE a.scan_date=? AND b.scan_date=?
              AND a.content_hash IS NOT NULL AND b.content_hash IS NOT NULL
              AND a.content_hash <> b.content_hash""", (date_from, date_to))
        names = {r["institution_num"]: r["name"] for r in db.rows(
            "SELECT DISTINCT institution_num, name FROM institutions")}
        print(f"\nSite changes {date_from} -> {date_to}: {len(rows)} school(s) changed their homepage")
        print("(low-confidence signal — go look; not auto-newsletter)\n")
        for r in rows:
            print(f"  * {names.get(r['institution_num'], r['institution_num'])}  {r['url']}")
    finally:
        db.close()


def main() -> None:
    p = argparse.ArgumentParser(description="Website change detection (plain HTTP + hash).")
    p.add_argument("--segment", default=None, help="only scan schools in this segment")
    p.add_argument("--limit", type=int, default=None, help="cap number of sites (testing)")
    p.add_argument("--diff", nargs=2, metavar=("FROM", "TO"), default=None,
                   help="report which schools' homepages changed between two scan dates")
    p.add_argument("--sqlite", type=Path, default=None, help="use a local SQLite file instead of Supabase")
    args = p.parse_args()
    sqlite_path = args.sqlite.resolve() if args.sqlite else None
    if args.diff:
        report_changes(args.diff[0], args.diff[1], sqlite_path)
    else:
        scan(args.segment, args.limit, sqlite_path)


if __name__ == "__main__":
    main()
