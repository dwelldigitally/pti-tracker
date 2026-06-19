#!/usr/bin/env python3
"""Export the merged `people` master as a lemlist-import-ready CSV.

Column names follow lemlist conventions (firstName, lastName, email,
linkedinUrl, companyName) so it imports cleanly; the rest become custom
variables usable as {{varName}} in email/LinkedIn copy.

  python scripts/export_lemlist.py
Output: data/leads/lemlist-import.csv
"""
import sqlite3, csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "pti-tracker.db"
OUT = ROOT / "data" / "leads" / "lemlist-import.csv"

# people-table column -> lemlist column / custom-variable name
FIELDS = [
    ("p_first",            "firstName"),
    ("p_last",             "lastName"),
    ("best_email",         "email"),          # personal where known, else college
    ("p_linkedin",         "linkedinUrl"),
    ("college_name",       "companyName"),
    ("city",               "city"),
    ("website",            "website"),
    ("cert_type",          "certType"),
    ("cert_expiry",        "certExpiry"),
    ("segment",            "segment"),
    ("program_count",      "programCount"),
    ("flagship_program",   "flagshipProgram"),
    ("flagship_tuition",   "flagshipTuition"),
    ("current_systems",    "currentSystems"),
    ("has_enforcement",    "hasEnforcement"),
    ("enforcement_type",   "enforcementType"),
    ("enforcement_date",   "enforcementDate"),
]

def money(v):
    try: return "$" + format(int(float(v)), ",")
    except Exception: return ""

def main():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    # best_email = personal where we have it, else the college registry email
    c.execute("DROP VIEW IF EXISTS people_export")
    c.execute("""CREATE VIEW people_export AS
                 SELECT *, COALESCE(NULLIF(personal_email,''), college_email) AS best_email
                 FROM people""")
    src = [f[0] for f in FIELDS]
    hdr = [f[1] for f in FIELDS]
    rows = []
    for r in c.execute(f"SELECT {','.join(src)} FROM people_export ORDER BY college_name, p_last"):
        d = dict(r)
        d["flagship_tuition"] = money(d.get("flagship_tuition"))
        d["hasEnforcement"] = "yes" if str(d.get("has_enforcement")) == "1" else "no"
        d["has_enforcement"] = "yes" if str(d.get("has_enforcement")) == "1" else "no"
        rows.append([("" if d.get(s) is None else d.get(s)) for s in src])
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(hdr); w.writerows(rows)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(rows)} leads, {len(hdr)} columns")
    print("columns:", ", ".join(hdr))

if __name__ == "__main__":
    main()
