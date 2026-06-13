#!/usr/bin/env python3
"""
load_supabase.py — load one PTIRU snapshot into the Supabase (Postgres) database.

This is the production loader. It connects over a normal Postgres connection
string, so it runs headless inside n8n / cron (unlike the interactive MCP).

Connection: set DATABASE_URL, either in the environment or in a .env file at the
repo root (gitignored). Get it from the Supabase dashboard:
    Project Settings -> Database -> Connection string -> URI (Session pooler)
It looks like:
    postgresql://postgres.<ref>:<PASSWORD>@<host>.pooler.supabase.com:5432/postgres

Usage:
    python scripts/load_supabase.py                                   # baseline (2026-06)
    python scripts/load_supabase.py --source snapshots/2026-06-14 --date 2026-06-14

Idempotent: re-running for the same --date replaces that snapshot's rows (the
DELETE cascades to the child tables).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import psycopg

import pti_data as D

ROOT = Path(__file__).resolve().parent.parent

INSERTS = {
    "institutions": """INSERT INTO institutions (
        snapshot_date, location_id, institution_num, name, name_and_street,
        certificate_type, certificate_status, city, region, dt_row_id, accredited,
        enforcement_flag, previous_operating_name, legal_names, is_active_certified,
        email, phone, fax, website, address, legal_name, cert_expiry, program_count
    ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    ON CONFLICT DO NOTHING""",
    "programs": """INSERT INTO programs (
        snapshot_date, institution_num, program_pid, program_name, cip, noc,
        credential, hours, weeks_ft, delivery, domestic_tuition, intl_tuition,
        domestic_app_fee
    ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    ON CONFLICT DO NOTHING""",
    "enforcement": """INSERT INTO enforcement (
        snapshot_date, institution_num, action_type, action_date, details, source, event_key
    ) VALUES (%s,%s,%s,%s,%s,%s,%s)
    ON CONFLICT DO NOTHING""",
    # the 5 array columns are jsonb -> cast the json strings produced by pti_data
    "tech_signals": """INSERT INTO tech_signals (
        snapshot_date, institution_num, tech_stack, tech_segment,
        competitor_systems, competitors, sis_lms, evidence
    ) VALUES (%s,%s,%s::jsonb,%s,%s::jsonb,%s::jsonb,%s::jsonb,%s::jsonb)
    ON CONFLICT DO NOTHING""",
    "program_locations": """INSERT INTO program_locations (
        snapshot_date, institution_num, program_id, program_name, status, city
    ) VALUES (%s,%s,%s,%s,%s,%s)
    ON CONFLICT DO NOTHING""",
}


def build(source: Path, snapshot_date: str, database_url: str) -> None:
    print(f"Loading snapshot '{snapshot_date}' from {source} into Supabase\n")
    data = D.build_rows(source, snapshot_date)

    with psycopg.connect(database_url, autocommit=False) as conn:
        with conn.cursor() as cur:
            # idempotent reload (cascade clears children)
            cur.execute("DELETE FROM snapshots WHERE snapshot_date = %s", (snapshot_date,))
            cur.execute(
                "INSERT INTO snapshots (snapshot_date, source_dir, notes) VALUES (%s,%s,%s)",
                (snapshot_date, str(source), f"loaded by load_supabase.py from {source.name}"),
            )
            for table, insert in INSERTS.items():
                cur.executemany(insert, data[table])
                print(f"  {table}: {len(data[table])} rows")
            cur.execute(
                "UPDATE snapshots SET institution_count=%s, program_count=%s WHERE snapshot_date=%s",
                (len(data["institutions"]), len(data["programs"]), snapshot_date),
            )
        conn.commit()
    print(f"\nDone ({data['active_count']} active certified). Snapshot '{snapshot_date}' in Supabase.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Load a PTIRU snapshot into Supabase.")
    parser.add_argument("--source", type=Path, default=D.DEFAULT_SOURCE)
    parser.add_argument("--date", default=None)
    args = parser.parse_args()

    source = args.source.resolve()
    if not source.is_dir():
        sys.exit(f"ERROR: source folder not found: {source}")
    build(source, args.date or D.derive_date(source), D.database_url())


if __name__ == "__main__":
    main()
