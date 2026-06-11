#!/usr/bin/env python3
"""
scan_news.py — pull free Google-News RSS per segment into the news_items table.

For each segment that has a news_query (set in data/segments/segments.csv), this
hits Google News' free RSS endpoint, parses the latest headlines, and stores new
ones tagged by segment. No API key, no cost. A fashion director's newsletter then
pulls news_items WHERE segment_key='fashion'.

    python scripts/scan_news.py                       # Supabase, all segments
    python scripts/scan_news.py --segment fashion     # one segment
    python scripts/scan_news.py --sqlite data/pti-tracker.db --max 10

Re-runnable: already-seen articles are skipped (dedupe on segment_key + url).
"""
from __future__ import annotations

import argparse
import sys
import time
import urllib.parse
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

# defusedxml hardens against XXE / billion-laughs (RSS is untrusted external data)
import defusedxml.ElementTree as ET

import pti_data as D

RSS = "https://news.google.com/rss/search?q={q}&hl=en-CA&gl=CA&ceid=CA:en"
UA = "Mozilla/5.0 (compatible; PTI-Tracker/1.0; market-intelligence)"
MAX_PER_SEGMENT = 15
POLITE_DELAY_S = 1.0


def fetch_rss(query: str, days: int, timeout: int = 20) -> bytes:
    # Google News supports a 'when:Nd' recency operator — keep the newsletter fresh.
    full_query = f"{query} when:{days}d" if days else query
    url = RSS.format(q=urllib.parse.quote(full_query))
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def parse_items(xml_bytes: bytes, limit: int) -> list[dict]:
    root = ET.fromstring(xml_bytes)
    items = []
    for item in root.findall(".//item")[:limit]:
        src = item.find("source")
        items.append({
            "title": (item.findtext("title") or "").strip(),
            "url": (item.findtext("link") or "").strip(),
            "source": (src.text.strip() if src is not None and src.text else None),
            "published": (item.findtext("pubDate") or "").strip() or None,
        })
    return [i for i in items if i["url"]]


def scan(segment_filter: str | None, sqlite_path: Path | None, max_per: int, days: int) -> None:
    scan_date = date.today().isoformat()
    now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
    db = D.open_backend(sqlite_path)
    try:
        sql = "SELECT segment_key, label, news_query FROM segments WHERE news_query IS NOT NULL AND news_query <> ''"
        params: tuple = ()
        if segment_filter:
            sql += " AND segment_key = ?"
            params = (segment_filter,)
        segments = db.rows(sql + " ORDER BY segment_key", params)
        if not segments:
            sys.exit("No segments with a news_query found. Run load_segments.py first.")

        total_new = 0
        for s in segments:
            try:
                items = parse_items(fetch_rss(s["news_query"], days), max_per)
            except Exception as e:  # one bad segment shouldn't kill the run
                print(f"  {s['segment_key']:<22} FETCH FAILED: {type(e).__name__}: {e}")
                continue
            rows = [(s["segment_key"], i["url"], i["title"], i["source"],
                     i["published"], scan_date, now_iso) for i in items]
            before = db.rows("SELECT COUNT(*) AS c FROM news_items WHERE segment_key=?",
                             (s["segment_key"],))[0]["c"]
            db.insert_ignore("news_items",
                             ["segment_key", "url", "title", "source", "published", "scan_date", "fetched_at"],
                             rows)
            db.commit()
            after = db.rows("SELECT COUNT(*) AS c FROM news_items WHERE segment_key=?",
                            (s["segment_key"],))[0]["c"]
            new = after - before
            total_new += new
            print(f"  {s['segment_key']:<22} {len(rows):>2} fetched, {new:>2} new")
            time.sleep(POLITE_DELAY_S)
        print(f"\nDone. {total_new} new article(s) stored for scan {scan_date}.")
    finally:
        db.close()


def main() -> None:
    p = argparse.ArgumentParser(description="Pull Google-News RSS per segment.")
    p.add_argument("--segment", default=None, help="only scan one segment_key")
    p.add_argument("--max", type=int, default=MAX_PER_SEGMENT, help="max headlines per segment")
    p.add_argument("--days", type=int, default=30, help="recency window (Google News when:Nd); 0 = no limit")
    p.add_argument("--sqlite", type=Path, default=None, help="use a local SQLite file instead of Supabase")
    args = p.parse_args()
    scan(args.segment, args.sqlite.resolve() if args.sqlite else None, args.max, args.days)


if __name__ == "__main__":
    main()
