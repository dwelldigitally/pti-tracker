#!/usr/bin/env python3
"""
pti_data.py — pure data layer for the PTI Tracker.

Reads a folder of PTIRU JSON pulls and turns them into clean, snapshot-stamped
rows. No database here — both the SQLite loader (build_db.py) and the Supabase
loader (load_supabase.py) import these functions so the parsing lives in one place.
"""
from __future__ import annotations

import html
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE = ROOT / "data" / "baseline-2026-06"


def load_dotenv(root: Path = ROOT) -> None:
    """Minimal .env reader (KEY=VALUE) so we don't add a dependency."""
    env = root / ".env"
    if not env.exists():
        return
    for line in env.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


def database_url() -> str:
    """Resolve DATABASE_URL from the environment or the repo-root .env file."""
    load_dotenv()
    url = os.environ.get("DATABASE_URL")
    if not url:
        sys.exit(
            "ERROR: DATABASE_URL not set.\n"
            "Add it to a .env file at the repo root (gitignored), e.g.:\n"
            "  DATABASE_URL=postgresql://postgres:<PASSWORD>@db.<ref>.supabase.co:5432/postgres\n"
            "Get it from Supabase: Project Settings -> Database -> Connection string -> URI."
        )
    return url


class Backend:
    """One adapter so scripts run unchanged on Supabase (default) or local SQLite.

    Queries are written with the '?' placeholder; the Postgres backend rewrites
    them to '%s'. .rows() returns a list of plain dicts.
    """

    def __init__(self, kind: str, conn):
        self.kind = kind
        self.conn = conn

    def _sql(self, sql: str) -> str:
        return sql.replace("?", "%s") if self.kind == "postgres" else sql

    def rows(self, sql: str, params: tuple = ()) -> list[dict]:
        sql = self._sql(sql)
        if self.kind == "postgres":
            with self.conn.cursor() as cur:
                cur.execute(sql, params)
                return list(cur.fetchall())
        return [dict(r) for r in self.conn.execute(sql, params)]

    def execute(self, sql: str, params: tuple = ()) -> None:
        sql = self._sql(sql)
        if self.kind == "postgres":
            with self.conn.cursor() as cur:
                cur.execute(sql, params)
        else:
            self.conn.execute(sql, params)

    def executemany(self, sql: str, seq) -> None:
        sql = self._sql(sql)
        if self.kind == "postgres":
            with self.conn.cursor() as cur:
                cur.executemany(sql, list(seq))
        else:
            self.conn.executemany(sql, list(seq))

    def insert_ignore(self, table: str, columns: list[str], rows) -> int:
        """Bulk insert, skipping rows that collide with the primary key.

        Dialect-aware: SQLite 'INSERT OR IGNORE' vs Postgres 'ON CONFLICT DO NOTHING'.
        Returns the number of rows submitted (not necessarily inserted).
        """
        rows = list(rows)
        if not rows:
            return 0
        cols = ", ".join(columns)
        ph = ", ".join("?" * len(columns))
        if self.kind == "postgres":
            sql = f"INSERT INTO {table} ({cols}) VALUES ({ph}) ON CONFLICT DO NOTHING"
        else:
            sql = f"INSERT OR IGNORE INTO {table} ({cols}) VALUES ({ph})"
        self.executemany(sql, rows)
        return len(rows)

    def commit(self):
        self.conn.commit()

    def close(self):
        self.conn.close()


def open_backend(sqlite_path: Path | None = None) -> Backend:
    """Open the live Supabase DB (default) or a local SQLite file (offline)."""
    if sqlite_path:
        import sqlite3
        if not sqlite_path.exists():
            sys.exit(f"ERROR: SQLite DB not found: {sqlite_path}\nRun scripts/build_db.py first.")
        conn = sqlite3.connect(sqlite_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return Backend("sqlite", conn)
    import psycopg
    from psycopg.rows import dict_row
    return Backend("postgres", psycopg.connect(database_url(), row_factory=dict_row))

# Each logical dataset -> the filename suffix to look for in the source folder.
# Weekly scans should write the same suffixes (any prefix is fine).
FILE_SUFFIXES = {
    "registry": "registry-raw.json",
    "contacts": "contacts-raw.json",
    "programs_enf": "programs-enforcement-raw.json",
    "tuition": "tuition-raw.json",
    "techstack": "techstack-raw.json",
    "competitors": "competitors-raw.json",
    "portal": "portal-full.json",
    "extras": "extras-raw.json",
    "program_locations": "program-locations-raw.json",
}

_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")


def clean_text(value):
    """Strip HTML tags + entities from a PTIRU field and collapse whitespace.

    The registry crams markup into some fields (e.g. certificate_type =
    'Not Certified </br> <small>Previously Designated</small>'). Left raw, that
    noise breaks GROUP BY and invents phantom diffs. We flatten it to a single
    clean string ('Not Certified - Previously Designated') that diffs reliably.
    """
    if value is None:
        return None
    text = _TAG_RE.sub(" - ", str(value))
    text = html.unescape(text)
    text = _WS_RE.sub(" ", text).strip()
    text = re.sub(r"(\s*-\s*)+", " - ", text)
    return text.strip(" -") or None


def as_bool_int(value) -> int:
    return 1 if value else 0


def to_number(value):
    """Coerce '' / None / junk to None, otherwise a float."""
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def find_file(source: Path, suffix: str) -> Path | None:
    matches = sorted(source.glob(f"*{suffix}"))
    return matches[0] if matches else None


def load_json(source: Path, key: str, required: bool = True, log=print):
    suffix = FILE_SUFFIXES[key]
    path = find_file(source, suffix)
    if path is None:
        if required:
            raise FileNotFoundError(f"required file *{suffix} not found in {source}")
        log(f"  (optional) *{suffix} not found - skipping")
        return None
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def derive_date(source: Path) -> str:
    """Best-effort snapshot label from the folder name (e.g. baseline-2026-06)."""
    name = source.name
    return name.replace("baseline-", "") if name.startswith("baseline-") else name


def build_rows(source: Path, snapshot_date: str, log=print) -> dict:
    """Read every dataset and return all snapshot-stamped rows + counts.

    Returns a dict with keys: institutions, programs, enforcement, tech_signals
    (each a list of tuples in column order) and active_count.
    Each tech_signals row carries JSON *strings* for the array columns; the
    Postgres loader casts them to jsonb, the SQLite loader stores them as text.
    """
    registry = load_json(source, "registry", log=log)
    contacts = load_json(source, "contacts", log=log)
    programs_enf = load_json(source, "programs_enf", log=log)
    tuition = load_json(source, "tuition", log=log)
    techstack = load_json(source, "techstack", required=False, log=log) or []
    competitors = load_json(source, "competitors", required=False, log=log) or []
    portal = load_json(source, "portal", required=False, log=log) or []
    extras = load_json(source, "extras", required=False, log=log) or {}
    program_locations = load_json(source, "program_locations", required=False, log=log) or []

    contacts_by_id = {c["id"]: c for c in contacts}
    prog_enf_by_id = {p["id"]: p for p in programs_enf}
    techstack_by_id = {t["id"]: t for t in techstack}
    competitors_by_id = {c["id"]: c for c in competitors}
    portal_by_id = {p["id"]: p for p in portal}
    active_ids = set(contacts_by_id)

    return {
        "institutions": _institution_rows(
            snapshot_date, registry, contacts_by_id, prog_enf_by_id, active_ids),
        "programs": _program_rows(snapshot_date, tuition),
        "enforcement": _enforcement_rows(snapshot_date, prog_enf_by_id, extras),
        "tech_signals": _tech_rows(
            snapshot_date, active_ids, techstack_by_id, competitors_by_id, portal_by_id),
        "program_locations": _program_location_rows(snapshot_date, program_locations),
        "active_count": len(active_ids),
    }


def _program_location_rows(snapshot_date, program_locations):
    """One row per (program, campus-city). Dedupes repeated cities; drops blanks.
    'Distance' is kept — PTIRU lists distance delivery as a pseudo-location."""
    rows = []
    for inst in program_locations:
        num = inst.get("id")
        for p in inst.get("programs", []):
            pid = p.get("programID")
            if not pid:
                continue
            name = clean_text(p.get("program"))
            status = clean_text(p.get("status"))
            seen = set()
            for city in (p.get("offeredAt") or []):
                city = (city or "").strip()
                if not city or city in seen:
                    continue
                seen.add(city)
                rows.append((snapshot_date, num, pid, name, status, city))
    return rows


def _institution_rows(snapshot_date, registry, contacts_by_id, prog_enf_by_id, active_ids):
    rows = []
    seen_locs = set()
    for idx, r in enumerate(registry):
        num = r.get("institutionNum")
        if not num:
            continue
        loc = r.get("locationId") or f"{num}#{r.get('DT_RowId') or idx}"
        if loc in seen_locs:
            loc = f"{loc}#{idx}"
        seen_locs.add(loc)
        contact = contacts_by_id.get(num)
        prog_enf = prog_enf_by_id.get(num)
        rows.append((
            snapshot_date,
            loc,
            num,
            clean_text(r.get("institutionName")),
            r.get("institutionNameAndStreet"),
            clean_text(r.get("certificateType")),
            clean_text(r.get("certificateStatus")),
            r.get("city"),
            r.get("region"),
            r.get("DT_RowId"),
            clean_text(r.get("accredited")),
            as_bool_int(r.get("enforcement")),
            clean_text(r.get("PreviousOperatingName")),
            clean_text(r.get("legalNames")),
            1 if num in active_ids else 0,
            contact.get("email") if contact else None,
            contact.get("phone") if contact else None,
            contact.get("fax") if contact else None,
            contact.get("website") if contact else None,
            contact.get("address") if contact else None,
            clean_text(contact.get("legal")) if contact else None,
            contact.get("expiry") if contact else None,
            prog_enf.get("programCount") if prog_enf else None,
        ))
    return rows


def _program_rows(snapshot_date, tuition):
    rows = []
    for t in tuition:
        num = t.get("code")
        pid = t.get("pid")
        if not num or not pid:
            continue
        rows.append((
            snapshot_date, num, pid, t.get("program"), t.get("cip"), t.get("noc"),
            t.get("credential"), to_number(t.get("hours")), to_number(t.get("weeksFT")),
            t.get("delivery"), to_number(t.get("domesticTuition")),
            to_number(t.get("intlTuition")), to_number(t.get("domesticAppFee")),
        ))
    return rows


def _enforcement_rows(snapshot_date, prog_enf_by_id, extras):
    seen = set()
    rows = []

    def add(num, action_type, action_date, details, source):
        if not num:
            return
        key = f"{num}|{action_date or ''}|{(action_type or '').strip()}"
        if (num, key) in seen:
            return
        seen.add((num, key))
        rows.append((snapshot_date, num, action_type, action_date, details, source, key))

    for num, p in prog_enf_by_id.items():
        for e in p.get("enforcement") or []:
            add(num, e.get("type"), e.get("date"), e.get("details"), "programs-enforcement")
    for e in extras.get("enforcementFeed") or []:
        add(e.get("institutionNum"), e.get("enforcement"), e.get("date"),
            e.get("details"), "enforcement-feed")
    return rows


def _tech_rows(snapshot_date, active_ids, techstack_by_id, competitors_by_id, portal_by_id):
    rows = []
    for num in sorted(active_ids):
        tech = techstack_by_id.get(num, {})
        comp = competitors_by_id.get(num, {})
        port = portal_by_id.get(num, {})
        rows.append((
            snapshot_date,
            num,
            json.dumps(tech.get("stack", [])),
            tech.get("segment"),
            json.dumps(comp.get("systems", [])),
            json.dumps(comp.get("competitors", [])),
            json.dumps(port.get("sis_lms", [])),
            json.dumps(comp.get("evidence", []) or port.get("evidence", [])),
        ))
    return rows
