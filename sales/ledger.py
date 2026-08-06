#!/usr/bin/env python3
"""
Sales activity ledger — one per-institution record of every outreach touch,
across ALL channels (newsletter, lemlist, gmail, linkedin, deck, meeting, phone).

This is the single source of truth for "what have I sent each institution".

Usage:
  python sales/ledger.py init                 # create the table
  python sales/ledger.py ingest-newsletter    # pull data/sent/*.json into the ledger
  python sales/ledger.py add "College" "Contact" channel action "detail" [YYYY-MM-DD] [stage]
  python sales/ledger.py report               # regenerate sales/ACTIVITY-LEDGER.md
  python sales/ledger.py show "College"       # print one college's full history

Channels: newsletter | lemlist | gmail | linkedin | deck | meeting | phone | note
Actions : sent replied opened booked demo proposal interested not_interested unsubscribed in_progress won lost
Stages  : prospect | engaged | demo | proposal | pilot | won | dead
"""
import sqlite3, sys, json, glob, os, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB   = os.path.join(ROOT, "data", "pti-tracker.db")
OUT  = os.path.join(ROOT, "sales", "ACTIVITY-LEDGER.md")

def conn():
    return sqlite3.connect(DB)

def init():
    c = conn()
    c.execute("""CREATE TABLE IF NOT EXISTS outreach_activity(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        college TEXT,
        contact TEXT,
        contact_email TEXT,
        channel TEXT,
        action TEXT,
        detail TEXT,
        activity_date TEXT,
        stage TEXT,
        created_at TEXT
    )""")
    c.execute("CREATE INDEX IF NOT EXISTS idx_oa_college ON outreach_activity(college)")
    c.commit(); c.close()
    print("outreach_activity table ready in", DB)

def _email_to_college():
    """Build an email -> college_name map from the people table."""
    c = conn(); m = {}
    try:
        rows = c.execute("SELECT college_name, contact_email, personal_email FROM people").fetchall()
        for college, e1, e2 in rows:
            for e in (e1, e2):
                if e and college:
                    m[e.strip().lower()] = college
    except Exception as ex:
        print("warn: people map:", ex)
    c.close(); return m

def add(college, contact, channel, action, detail, date=None, stage=None, contact_email=None, commit=True, c=None):
    close = False
    if c is None:
        c = conn(); close = True
    date = date or datetime.date(2026, 8, 6).isoformat()
    c.execute("""INSERT INTO outreach_activity
        (college,contact,contact_email,channel,action,detail,activity_date,stage,created_at)
        VALUES(?,?,?,?,?,?,?,?,?)""",
        (college, contact, contact_email, channel, action, detail, date, stage, "2026-08-06"))
    if commit:
        c.commit()
    if close:
        c.close()

def ingest_newsletter():
    """Read data/sent/<date>.json (flat lists of recipient emails) into the ledger."""
    emap = _email_to_college()
    c = conn()
    # avoid double-ingest: clear prior newsletter rows first
    c.execute("DELETE FROM outreach_activity WHERE channel='newsletter'")
    n = 0
    for path in sorted(glob.glob(os.path.join(ROOT, "data", "sent", "*.json"))):
        date = os.path.splitext(os.path.basename(path))[0]
        try:
            emails = json.load(open(path, encoding="utf-8"))
        except Exception as ex:
            print("skip", path, ex); continue
        if not isinstance(emails, list):
            continue
        for e in emails:
            e = str(e).strip().lower()
            college = emap.get(e) or ("(" + e.split("@")[-1] + ")" if "@" in e else "(unknown)")
            add(college, None, "newsletter", "sent", "industry newsletter", date,
                contact_email=e, commit=False, c=c)
            n += 1
    c.commit(); c.close()
    print(f"ingested {n} newsletter sends")

def report():
    c = conn()
    rows = c.execute("""SELECT college,contact,contact_email,channel,action,detail,activity_date,stage
                        FROM outreach_activity ORDER BY college, activity_date DESC""").fetchall()
    c.close()
    by = {}
    for r in rows:
        by.setdefault(r[0], []).append(r)

    STAGE_ORDER = {"won":0,"pilot":1,"proposal":2,"demo":3,"engaged":4,"prospect":5,"dead":6,None:7}
    def college_stage(acts):
        stages = [a[7] for a in acts if a[7]]
        return min(stages, key=lambda s: STAGE_ORDER.get(s,7)) if stages else None
    def last_date(acts):
        return max((a[6] for a in acts if a[6]), default="")

    # Active (has any non-newsletter touch) first, then newsletter-only
    def is_active(acts):
        return any(a[3] != "newsletter" for a in acts)
    colleges = sorted(by.keys(), key=lambda k: (
        0 if is_active(by[k]) else 1,
        STAGE_ORDER.get(college_stage(by[k]),7),
        last_date(by[k]) and (9999999999 - int(last_date(by[k]).replace("-","")))  # newest first
    ))

    lines = []
    lines.append("# Sales Activity Ledger — per-institution\n")
    lines.append(f"_Generated {datetime.date(2026,8,6).isoformat()} from `outreach_activity` (master DB). "
                 f"Regenerate: `python sales/ledger.py report`._\n")
    active = [k for k in colleges if is_active(by[k])]
    nlonly = [k for k in colleges if not is_active(by[k])]
    lines.append(f"**{len(active)} actively-worked institutions · {len(nlonly)} newsletter-only · "
                 f"{len(rows)} total touches**\n")

    lines.append("## Actively worked\n")
    lines.append("| Institution | Stage | Last touch | Channels used |")
    lines.append("|---|---|---|---|")
    for k in active:
        acts = by[k]
        chans = sorted(set(a[3] for a in acts))
        lines.append(f"| {k} | {college_stage(acts) or '—'} | {last_date(acts)} | {', '.join(chans)} |")
    lines.append("")

    lines.append("## Detail — every touch, by institution\n")
    for k in active:
        acts = by[k]
        lines.append(f"### {k}  ·  _{college_stage(acts) or 'prospect'}_")
        for college,contact,email,channel,action,detail,date,stage in acts:
            who = f" ({contact})" if contact else ""
            lines.append(f"- **{date}** · `{channel}/{action}`{who} — {detail or ''}")
        lines.append("")

    # newsletter-only: summarize, don't dump every send
    lines.append("## Newsletter-only recipients (no other touch yet)\n")
    lines.append("_Warm list — got the weekly industry newsletter but no direct outreach._\n")
    lines.append(f"{len(nlonly)} recipients. Counts by send activity:\n")
    lines.append("| Recipient / domain | Newsletter sends | Dates |")
    lines.append("|---|---|---|")
    for k in sorted(nlonly, key=lambda k: -len(by[k]))[:80]:
        acts = by[k]
        dates = sorted(set(a[6] for a in acts))
        who = acts[0][2] or k
        lines.append(f"| {who} | {len(acts)} | {', '.join(dates)} |")
    if len(nlonly) > 80:
        lines.append(f"| …and {len(nlonly)-80} more | | |")
    lines.append("")

    open(OUT, "w", encoding="utf-8").write("\n".join(lines))
    print(f"wrote {OUT} — {len(active)} active, {len(nlonly)} newsletter-only, {len(rows)} touches")

def show(college):
    c = conn()
    rows = c.execute("""SELECT activity_date,channel,action,contact,detail,stage
        FROM outreach_activity WHERE college LIKE ? ORDER BY activity_date DESC""",
        ("%"+college+"%",)).fetchall()
    c.close()
    for r in rows:
        print(f"{r[0]}  {r[1]}/{r[2]}  {r[3] or ''}  — {r[4] or ''}  [{r[5] or ''}]")
    if not rows:
        print("no activity for", college)

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "report"
    if cmd == "init": init()
    elif cmd == "ingest-newsletter": ingest_newsletter()
    elif cmd == "report": report()
    elif cmd == "show": show(sys.argv[2])
    elif cmd == "add":
        a = sys.argv[2:]
        add(a[0], a[1] or None, a[2], a[3], a[4],
            a[5] if len(a) > 5 else None,
            a[6] if len(a) > 6 else None)
        print("added.")
    else:
        print(__doc__)
