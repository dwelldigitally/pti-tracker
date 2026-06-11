#!/usr/bin/env python3
"""
build_db.py — load one PTIRU snapshot into a LOCAL SQLite DB (offline dev / testing).

For the live Supabase database, use load_supabase.py instead. This SQLite path is
handy for working offline or testing the diff without touching the cloud project.
Both loaders share the same parsing layer (pti_data.py), so the data is identical.

    python scripts/build_db.py                                   # baseline -> data/pti-tracker.db
    python scripts/build_db.py --source snapshots/2026-06-14 --date 2026-06-14
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

import pti_data as D

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT / "data" / "pti-tracker.db"
SCHEMA = ROOT / "scripts" / "schema.sql"

INSERTS = {
    "institutions": """INSERT INTO institutions (
        snapshot_date, location_id, institution_num, name, name_and_street,
        certificate_type, certificate_status, city, region, dt_row_id, accredited,
        enforcement_flag, previous_operating_name, legal_names, is_active_certified,
        email, phone, fax, website, address, legal_name, cert_expiry, program_count
    ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
    "programs": """INSERT OR IGNORE INTO programs (
        snapshot_date, institution_num, program_pid, program_name, cip, noc,
        credential, hours, weeks_ft, delivery, domestic_tuition, intl_tuition,
        domestic_app_fee
    ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
    "enforcement": """INSERT OR IGNORE INTO enforcement (
        snapshot_date, institution_num, action_type, action_date, details, source, event_key
    ) VALUES (?,?,?,?,?,?,?)""",
    "tech_signals": """INSERT OR REPLACE INTO tech_signals (
        snapshot_date, institution_num, tech_stack, tech_segment,
        competitor_systems, competitors, sis_lms, evidence
    ) VALUES (?,?,?,?,?,?,?,?)""",
}


def build(source: Path, snapshot_date: str, db_path: Path) -> None:
    print(f"Loading snapshot '{snapshot_date}' from {source}")
    print(f"SQLite database: {db_path}\n")

    data = D.build_rows(source, snapshot_date)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        conn.executescript(SCHEMA.read_text(encoding="utf-8"))
        conn.execute("DELETE FROM snapshots WHERE snapshot_date = ?", (snapshot_date,))
        conn.execute(
            "INSERT INTO snapshots (snapshot_date, loaded_at, source_dir, notes) VALUES (?,?,?,?)",
            (snapshot_date, datetime.now(timezone.utc).isoformat(timespec="seconds"),
             str(source), f"loaded by build_db.py from {source.name}"),
        )
        for table, insert in INSERTS.items():
            conn.executemany(insert, data[table])
            print(f"  {table}: {len(data[table])} rows")
        conn.execute(
            "UPDATE snapshots SET institution_count=?, program_count=? WHERE snapshot_date=?",
            (len(data["institutions"]), len(data["programs"]), snapshot_date),
        )
        conn.commit()
    finally:
        conn.close()
    print(f"\nDone ({data['active_count']} active certified). Snapshot '{snapshot_date}' -> {db_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Load a PTIRU snapshot into local SQLite.")
    parser.add_argument("--source", type=Path, default=D.DEFAULT_SOURCE)
    parser.add_argument("--date", default=None)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    args = parser.parse_args()

    source = args.source.resolve()
    if not source.is_dir():
        sys.exit(f"ERROR: source folder not found: {source}")
    build(source, args.date or D.derive_date(source), args.db.resolve())


if __name__ == "__main__":
    main()
