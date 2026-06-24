#!/usr/bin/env python3
"""
export_colleges.py — export the authoritative BC private-college list for the
signup form's searchable dropdown.

The dropdown must offer the SAME institution_num values the registry uses, so the
id it submits to newsletter-signup matches exactly (no fuzzy guessing). This writes
the active certified institutions from the latest snapshot to data/bc-colleges.json
as [{ "id": institution_num, "name": name }, ...] sorted by name.

    python scripts/export_colleges.py
"""
from __future__ import annotations

import json
from pathlib import Path

import pti_data as D

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "bc-colleges.json"


def main() -> None:
    db = D.open_backend(None)
    try:
        latest = db.rows("SELECT MAX(snapshot_date) AS d FROM institutions "
                         "WHERE is_active_certified = 1")[0]["d"]
        rows = db.rows(
            "SELECT DISTINCT institution_num, name FROM institutions "
            "WHERE is_active_certified = 1 AND snapshot_date = ? ORDER BY name",
            (latest,))
        colleges = [{"id": r["institution_num"], "name": r["name"]} for r in rows if r["name"]]
        OUT.write_text(json.dumps(colleges, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Wrote {len(colleges)} colleges (snapshot {latest}) -> {OUT}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
