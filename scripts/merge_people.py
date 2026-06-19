#!/usr/bin/env python3
"""Merge the person layer (decision-makers + LinkedIn URLs) onto the college
master `leads` table, producing a `people` table: one row per decision-maker
with their college's full data attached (flagship program, tuition, segment,
cert expiry, enforcement, current systems).

Input : data/leads/linkedin_leads.tsv  (first, last, company, linkedin_url)
Output: `people` table in pti-tracker.db + data/leads/master-leads.csv

  python scripts/merge_people.py
"""
import sqlite3, csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "pti-tracker.db"
LI = ROOT / "data" / "leads" / "linkedin_leads.tsv"
OUT_CSV = ROOT / "data" / "leads" / "master-leads.csv"

# manual aliases: lemlist company name -> a substring that uniquely hits the
# registry college_name (for international-language colleges the registry uses
# a different legal name than LinkedIn shows).
ALIASES = {
    "kaplan international languages": "kaplan",
    "cornerstone international community college of canada": "cornerstone",
    "language studies international": "language studies",
    "canada international royal arts college": "royal arts",
    "vgc international college": "vgc",
}

def norm(s):
    s = (s or "").lower()
    s = re.sub(r"&amp;", "&", s)
    s = re.sub(r"\b(inc|ltd|incorporated|limited|corp|the|college|institute|academy|"
               r"school|centre|center|of|and|&|bc|british columbia|canada|canadian|international|ltée)\b", " ", s)
    s = re.sub(r"\([^)]*\)", " ", s)
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return re.sub(r"\s+", " ", s)

def main():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row

    # index college leads by normalized name (and a looser first-3-words key)
    by_name = {}
    for r in c.execute("SELECT * FROM leads"):
        d = dict(r)
        by_name.setdefault(d["name_key"], d)
    # full-text college_name index for alias substring hits
    by_fulltext = [(dict(r)["college_name"].lower(), dict(r)) for r in c.execute("SELECT * FROM leads")]
    def find_college(company):
        alias = ALIASES.get(company.lower().strip())
        if alias:
            for full, v in by_fulltext:
                if alias in full:
                    return v
        nk = norm(company)
        if nk in by_name: return by_name[nk]
        toks = nk.split()
        for k, v in by_name.items():
            kt = k.split()
            if toks[:3] and kt[:3] and toks[:3] == kt[:3]:
                return v
        for k, v in by_name.items():            # substring either direction
            if nk and (nk in k or k in nk) and abs(len(nk) - len(k)) < 12:
                return v
        return None

    # build people table
    c.execute("DROP TABLE IF EXISTS people")
    cols = [d[1] for d in c.execute("PRAGMA table_info(leads)")]
    extra = ["p_first", "p_last", "p_linkedin", "matched_college", "match_status"]
    c.execute(f"CREATE TABLE people ({', '.join(f'{x} TEXT' for x in extra+cols)})")

    rows = []; matched = unmatched = 0
    seen = set()
    for line in LI.read_text(encoding="utf-8").splitlines():
        if not line.strip(): continue
        parts = line.split("\t")
        if len(parts) < 4: continue
        first, last, company, url = parts[0], parts[1], parts[2], parts[3]
        key = url.strip().lower()
        if key in seen: continue
        seen.add(key)
        col = find_college(company)
        if col: matched += 1
        else: unmatched += 1
        base = [first, last, url, company, "matched" if col else "unmatched"]
        colvals = [(col.get(cn) if col else None) for cn in cols]
        rows.append(base + colvals)

    c.executemany(f"INSERT INTO people VALUES ({','.join(['?']*(len(extra)+len(cols)))})", rows)
    c.commit()

    # export a clean CSV (the campaign-ready columns)
    export_cols = ["p_first", "p_last", "p_linkedin", "college_name", "college_email",
                   "city", "website", "cert_type", "cert_expiry", "segment", "program_count",
                   "flagship_program", "flagship_tuition", "current_systems",
                   "has_enforcement", "enforcement_type", "enforcement_date", "match_status"]
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(export_cols)
        for r in c.execute(f"SELECT {','.join(export_cols)} FROM people"):
            w.writerow(list(r))

    print(f"people table: {matched+unmatched} decision-makers  ({matched} matched to a college, {unmatched} unmatched)")
    print(f"exported {OUT_CSV.relative_to(ROOT)}")
    withmail = c.execute("SELECT COUNT(*) FROM people WHERE college_email IS NOT NULL AND college_email!=''").fetchone()[0]
    print(f"with a college email: {withmail}/{matched+unmatched}")
    if unmatched:
        print("\nunmatched companies (need a manual alias):")
        for r in c.execute("SELECT DISTINCT matched_college FROM people WHERE match_status='unmatched' LIMIT 15"):
            print("   -", r[0])
    c.close()

if __name__ == "__main__":
    main()
