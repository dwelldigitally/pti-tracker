#!/usr/bin/env python3
"""
import_subscribers.py — load decision-makers from a contacts CSV into subscribers.

Matches each person to their school's institution_num (by website domain first,
then exact normalized name) so their brief is scoped to the right segments and
competitors. Defaults to status='implied' (CASL implied consent, cold start).

    python scripts/import_subscribers.py --csv "<path>/MASTER-database.csv"          # dry run (no write)
    python scripts/import_subscribers.py --csv "<path>/MASTER-database.csv" --load    # write to subscribers

Reports the match rate and lists what didn't match so nothing is silently wrong.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import pti_data as D


def domain(url: str | None) -> str | None:
    if not url:
        return None
    d = re.sub(r"^https?://", "", url.strip().lower()).split("/")[0]
    d = re.sub(r"^www\.", "", d)
    return d or None


def norm_name(name: str | None) -> str:
    if not name:
        return ""
    n = re.sub(r"&amp;", "&", name.lower())
    n = re.sub(r"[^a-z0-9]+", " ", n)
    return re.sub(r"\s+", " ", n).strip()


def build_lookup(db: D.Backend) -> tuple[dict, dict]:
    snap = db.rows("SELECT MAX(snapshot_date) AS d FROM institutions")[0]["d"]
    rows = db.rows("""SELECT institution_num, name, website FROM institutions
                      WHERE snapshot_date=? AND is_active_certified=1""", (snap,))
    by_domain, by_name = {}, {}
    for r in rows:
        dom = domain(r["website"])
        if dom:
            by_domain.setdefault(dom, r["institution_num"])
        by_name.setdefault(norm_name(r["name"]), r["institution_num"])
    return by_domain, by_name


def pick_email(row: dict) -> str | None:
    for key in ("personal_email", "email", "institute_email"):
        v = (row.get(key) or "").strip()
        if v and "@" in v:
            return v.lower()
    return None


def email_set(path: Path | None) -> set[str]:
    if not path:
        return set()
    with path.open(encoding="utf-8-sig") as f:
        return {e for r in csv.DictReader(f) if (e := pick_email(r))}


def run(csv_path: Path, load: bool, allow: set[str], block: set[str], replace: bool) -> None:
    db = D.open_backend()
    try:
        by_domain, by_name = build_lookup(db)
        with csv_path.open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))

        matched, unmatched, no_email, seen = [], [], 0, set()
        skipped_allow = skipped_block = 0
        for row in rows:
            email = pick_email(row)
            if not email:
                no_email += 1
                continue
            if block and email in block:        # quarantined wrong-person email
                skipped_block += 1
                continue
            if allow and email not in allow:     # not on the verified send-list
                skipped_allow += 1
                continue
            num = by_domain.get(domain(row.get("website"))) or by_name.get(norm_name(row.get("institute")))
            if not num:
                unmatched.append(row.get("institute", "?"))
                continue
            if email in seen:
                continue
            seen.add(email)
            name = (row.get("full_name") or row.get("firstName") or "").strip() or None
            matched.append((email, num, name))

        print(f"CSV rows: {len(rows)} | with email: {len(rows)-no_email} | "
              f"on verified list: kept (allow-skipped {skipped_allow}, blocked {skipped_block}) | "
              f"matched to a school: {len(matched)} | unmatched: {len(unmatched)}")
        if unmatched:
            print(f"\nUnmatched institutes ({len(unmatched)}) — first 15:")
            for u in sorted(set(unmatched))[:15]:
                print(f"  - {u}")

        if not load:
            print("\nDry run — nothing written. Re-run with --load to write to subscribers.")
            return

        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if replace:
            db.execute("DELETE FROM subscribers")
            print("  cleared existing subscribers (--replace)")
        db.executemany(
            """INSERT INTO subscribers (email, institution_num, contact_name, status, created_at, updated_at)
               VALUES (?,?,?,'implied',?,?)
               ON CONFLICT (email) DO UPDATE SET institution_num=EXCLUDED.institution_num,
                 contact_name=EXCLUDED.contact_name, updated_at=EXCLUDED.updated_at""",
            [(e, n, nm, now, now) for e, n, nm in matched])
        db.commit()
        total = db.rows("SELECT COUNT(*) c FROM subscribers")[0]["c"]
        print(f"\nLoaded {len(matched)} subscribers. subscribers table now: {total}")
    finally:
        db.close()


def main() -> None:
    p = argparse.ArgumentParser(description="Import decision-makers into subscribers.")
    p.add_argument("--csv", type=Path, required=True, help="source CSV with website/institute for matching")
    p.add_argument("--allowlist", type=Path, default=None, help="CSV of verified emails to include (others skipped)")
    p.add_argument("--blocklist", type=Path, default=None, help="CSV of quarantined emails to never include")
    p.add_argument("--replace", action="store_true", help="delete all subscribers before loading (clean resync)")
    p.add_argument("--load", action="store_true", help="write to the subscribers table (default: dry run)")
    args = p.parse_args()
    if not args.csv.exists():
        sys.exit(f"CSV not found: {args.csv}")
    run(args.csv.resolve(), args.load,
        email_set(args.allowlist.resolve() if args.allowlist else None),
        email_set(args.blocklist.resolve() if args.blocklist else None),
        args.replace)


if __name__ == "__main__":
    main()
