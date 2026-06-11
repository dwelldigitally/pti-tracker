#!/usr/bin/env python3
"""
load_segments.py — load the segment taxonomy and derive institution -> segment links.

Reads the two editable artifacts produced by segmentize.py:
    data/segments/segments.csv          segment_key, label, news_query
    data/segments/cip_segment_map.csv   cip_label, segment_key, ... (UNMAPPED skipped)

Then derives institution_segments for a snapshot by joining programs.cip through
the map. Run it after load_supabase.py (or build_db.py) for the same snapshot.

    python scripts/load_segments.py --date 2026-06                 # Supabase
    python scripts/load_segments.py --date 2026-06 --sqlite data/pti-tracker.db

Re-run any time you edit the CSVs; it replaces the taxonomy and re-derives links.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import pti_data as D

ROOT = Path(__file__).resolve().parent.parent
SEG_CSV = ROOT / "data" / "segments" / "segments.csv"
MAP_CSV = ROOT / "data" / "segments" / "cip_segment_map.csv"


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load(date: str, sqlite_path: Path | None) -> None:
    segments = read_csv(SEG_CSV)
    mappings = [m for m in read_csv(MAP_CSV) if m["segment_key"] != "UNMAPPED"]
    seg_keys = {s["segment_key"] for s in segments}
    # safety: every mapped segment must be a defined segment
    orphan = {m["segment_key"] for m in mappings} - seg_keys
    if orphan:
        raise SystemExit(f"ERROR: cip_segment_map references unknown segments: {orphan}")

    db = D.open_backend(sqlite_path)
    try:
        # taxonomy is global (not per-snapshot): refresh it wholesale
        db.execute("DELETE FROM cip_segment_map")
        db.execute("DELETE FROM segments")
        db.executemany(
            "INSERT INTO segments (segment_key, label, news_query) VALUES (?,?,?)",
            [(s["segment_key"], s["label"], s.get("news_query") or None) for s in segments],
        )
        db.executemany(
            "INSERT INTO cip_segment_map (cip_label, segment_key) VALUES (?,?)",
            [(m["cip_label"], m["segment_key"]) for m in mappings],
        )
        print(f"  segments: {len(segments)} | cip_segment_map: {len(mappings)}")

        # derive institution_segments for this snapshot
        db.execute("DELETE FROM institution_segments WHERE snapshot_date = ?", (date,))
        db.execute(
            """INSERT INTO institution_segments (snapshot_date, institution_num, segment_key, program_count)
               SELECT p.snapshot_date, p.institution_num, m.segment_key, COUNT(*)
               FROM programs p
               JOIN cip_segment_map m
                 ON lower(trim(p.cip)) = lower(trim(m.cip_label))
               WHERE p.snapshot_date = ?
               GROUP BY p.snapshot_date, p.institution_num, m.segment_key""",
            (date,),
        )
        n = db.rows(
            "SELECT COUNT(*) AS c FROM institution_segments WHERE snapshot_date = ?", (date,))[0]["c"]
        print(f"  institution_segments for '{date}': {n} links")
        db.commit()
    finally:
        db.close()
    print("Done.")


def main() -> None:
    p = argparse.ArgumentParser(description="Load segment taxonomy + derive institution links.")
    p.add_argument("--date", required=True, help="snapshot_date to derive links for (e.g. 2026-06)")
    p.add_argument("--sqlite", type=Path, default=None, help="use a local SQLite file instead of Supabase")
    args = p.parse_args()
    load(args.date, args.sqlite.resolve() if args.sqlite else None)


if __name__ == "__main__":
    main()
