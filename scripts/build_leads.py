#!/usr/bin/env python3
"""Build a clean `leads` master table in pti-tracker.db — one row per college,
joining institution + flagship program + segment + enforcement. This is the
COLLEGE layer of the lead list (source of truth). The PERSON layer (named
decision-maker, email, LinkedIn) is merged in a second pass from lemlist.

  python scripts/build_leads.py

Re-runnable: drops and rebuilds the `leads` table each time.
"""
import sqlite3, json, re
from pathlib import Path

DB = Path(__file__).resolve().parents[1] / "data" / "pti-tracker.db"

def norm_name(s):
    """normalized company name for cross-source matching"""
    s = (s or "").lower()
    s = re.sub(r"&amp;", "&", s)
    s = re.sub(r"\b(inc|ltd|incorporated|limited|the|college|institute|academy|school|centre|center|of|and|&)\b", " ", s)
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return re.sub(r"\s+", " ", s)

def main():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row

    # one row per college (institution_num); pick the primary location row
    insts = {}
    for r in c.execute("""
        SELECT institution_num, name, legal_name, certificate_type, certificate_status,
               city, region, accredited, enforcement_flag, is_active_certified,
               email, phone, website, address, cert_expiry, program_count
        FROM institutions WHERE institution_num IS NOT NULL
        ORDER BY (address IS NULL), length(COALESCE(address,''))  DESC
    """):
        k = r["institution_num"]
        if k not in insts:            # first (best-address) row wins
            insts[k] = dict(r)

    # flagship = highest domestic-tuition program; also size/range stats
    flagship = {}
    for r in c.execute("""
        SELECT institution_num, program_name, credential, domestic_tuition, intl_tuition
        FROM programs WHERE domestic_tuition > 0 ORDER BY domestic_tuition DESC
    """):
        k = r["institution_num"]
        if k not in flagship:
            flagship[k] = dict(r)
    tuition_stats = {}
    for r in c.execute("""
        SELECT institution_num, COUNT(*) n, MAX(domestic_tuition) mx,
               ROUND(AVG(domestic_tuition)) av, MAX(CASE WHEN intl_tuition>0 THEN 1 ELSE 0 END) has_intl
        FROM programs WHERE domestic_tuition > 0 GROUP BY institution_num
    """):
        tuition_stats[r["institution_num"]] = dict(r)

    # primary market segment = the one with the most programs
    segment = {}
    seg_label = {r["segment_key"]: r["label"] for r in c.execute("SELECT segment_key, label FROM segments")}
    for r in c.execute("""
        SELECT institution_num, segment_key, program_count
        FROM institution_segments ORDER BY program_count DESC
    """):
        k = r["institution_num"]
        if k not in segment:
            segment[k] = seg_label.get(r["segment_key"], r["segment_key"])

    # latest enforcement action per college
    enf = {}
    for r in c.execute("""
        SELECT institution_num, action_type, action_date, details
        FROM enforcement ORDER BY action_date DESC
    """):
        k = r["institution_num"]
        if k not in enf:
            enf[k] = dict(r)

    # tech stack / current systems
    tech = {}
    for r in c.execute("SELECT institution_num, sis_lms, competitor_systems, tech_stack FROM tech_signals"):
        def first_list(s):
            try:
                v = json.loads(s) if s else []
                return ", ".join(v) if isinstance(v, list) else (s or "")
            except Exception:
                return s or ""
        tech[r["institution_num"]] = {
            "current_systems": first_list(r["sis_lms"]) or first_list(r["competitor_systems"]),
            "tech_stack": first_list(r["tech_stack"]),
        }

    # ---- assemble + write the leads table ----
    c.execute("DROP TABLE IF EXISTS leads")
    c.execute("""
        CREATE TABLE leads (
            pti_id TEXT, college_name TEXT, legal_name TEXT, name_key TEXT,
            city TEXT, region TEXT, address TEXT, website TEXT,
            college_email TEXT, college_phone TEXT,
            cert_type TEXT, cert_status TEXT, cert_expiry TEXT, is_active_certified INTEGER,
            segment TEXT, program_count INTEGER,
            flagship_program TEXT, flagship_credential TEXT, flagship_tuition REAL,
            flagship_intl_tuition REAL, max_tuition REAL, avg_tuition REAL, has_intl INTEGER,
            current_systems TEXT, tech_stack TEXT,
            has_enforcement INTEGER, enforcement_type TEXT, enforcement_date TEXT, enforcement_detail TEXT,
            -- person layer (filled from lemlist in pass 2)
            first_name TEXT, last_name TEXT, contact_email TEXT, linkedin_url TEXT, job_title TEXT, source TEXT
        )
    """)
    rows = []
    for k, ins in insts.items():
        fl = flagship.get(k, {}); ts = tuition_stats.get(k, {}); en = enf.get(k, {}); tc = tech.get(k, {})
        rows.append((
            k, ins["name"], ins.get("legal_name"), norm_name(ins["name"]),
            ins.get("city"), ins.get("region"), ins.get("address"), ins.get("website"),
            ins.get("email"), ins.get("phone"),
            ins.get("certificate_type"), ins.get("certificate_status"), ins.get("cert_expiry"),
            ins.get("is_active_certified"),
            segment.get(k), ins.get("program_count"),
            fl.get("program_name"), fl.get("credential"), fl.get("domestic_tuition"),
            fl.get("intl_tuition"), ts.get("mx"), ts.get("av"), ts.get("has_intl"),
            tc.get("current_systems"), tc.get("tech_stack"),
            1 if en else 0, en.get("action_type"), en.get("action_date"), (en.get("details") or "").replace("\n", " ")[:300],
            None, None, None, None, None, None,
        ))
    c.executemany(f"INSERT INTO leads VALUES ({','.join(['?']*35)})", rows)
    c.commit()

    n = c.execute("SELECT COUNT(*) FROM leads").fetchone()[0]
    active = c.execute("SELECT COUNT(*) FROM leads WHERE is_active_certified=1").fetchone()[0]
    enf_n = c.execute("SELECT COUNT(*) FROM leads WHERE has_enforcement=1").fetchone()[0]
    print(f"built leads table: {n} colleges  ({active} active-certified, {enf_n} with enforcement)")
    print("\nsample rows:")
    for r in c.execute("""SELECT college_name, city, cert_expiry, segment, flagship_program,
                          flagship_tuition, has_enforcement FROM leads
                          WHERE flagship_tuition > 0 ORDER BY flagship_tuition DESC LIMIT 6"""):
        print(f"  {r[0][:34]:34} | {str(r[1])[:12]:12} | exp {str(r[2])[:18]:18} | {str(r[4])[:28]:28} ${r[5] and int(r[5])} | enf={r[6]}")
    c.close()

if __name__ == "__main__":
    main()
