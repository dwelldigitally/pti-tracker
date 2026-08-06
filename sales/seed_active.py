#!/usr/bin/env python3
"""Seed the outreach ledger with the actively-worked deals & contacts (as of 2026-08-06).
Re-runnable: clears prior non-newsletter rows first. Newsletter rows come from ingest-newsletter."""
import sqlite3, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "data", "pti-tracker.db")

# (college, contact, channel, action, detail, date, stage)
ROWS = [
    # ---- LIVE / HOT DEALS ----
    ("Excel Career College", "Bisman Arora", "linkedin", "replied", "gave exec@excelcareercollege.com intro", "2026-07-01", "engaged"),
    ("Excel Career College", "Sukhmani", "meeting", "demo", "product demo (team) — discovery: incumbents classTrack (SIS) + HubSpot (CRM) + Square", "2026-08-05", "demo"),
    ("Excel Career College", "Sukhmani", "gmail", "proposal", "sent LearnLynk product overview deck for management review", "2026-08-06", "demo"),
    ("Focus College", "Umar Durrani", "linkedin", "replied", "asked to send info to udurrani@focuscollege.com", "2026-07-14", "engaged"),
    ("Focus College", "Umar Durrani", "gmail", "proposal", "sent Focus College overview deck (multi-campus angle)", "2026-07-19", "proposal"),
    ("Focus College", "Umar Durrani", "gmail", "sent", "follow-up on the deck", "2026-07-23", "proposal"),
    ("ISS Language & Career College (LCC)", "Arina Tanase", "linkedin", "booked", "demo in motion; sent invite", "2026-07-14", "demo"),
    ("ISS Language & Career College (LCC)", "Arina Tanase", "deck", "proposal", "LCC pilot proposal deck built (non-profit / newcomer angle)", "2026-07-16", "demo"),
    ("Eton College", "Divya S", "linkedin", "in_progress", "Divya reached out for a demo; needs compliance material for officer", "2026-07-10", "demo"),
    ("Eton College", "Divya S", "deck", "proposal", "Eton compliance deck built (recert/enforcement angle)", "2026-06-19", "demo"),
    ("Discovery Community College", "Zoe Chopra", "linkedin", "replied", "'happy to connect'; sent founder context", "2026-07-03", "engaged"),
    ("Pacific Rim College", "James Christian", "linkedin", "replied", "'interested... what works for a meeting?'", "2026-06-30", "engaged"),
    ("Pacific Rim College", "James Christian", "linkedin", "in_progress", "booking nudge queued (paste-ready)", "2026-08-06", "engaged"),
    # ---- WARM (booking nudges out) ----
    ("Canadian College of Performing Arts (CCPA)", "Erin Gavaghan", "email", "replied", "'interested in checking out your platform'", "2026-07-10", "engaged"),
    ("Canadian College of Performing Arts (CCPA)", "Erin Gavaghan", "gmail", "sent", "booking nudge drafted (Gmail draft, ready to send)", "2026-08-06", "engaged"),
    ("Cambria College", "Varun Kaura", "email", "replied", "asked 'would it extend to LMS & SIS?'", "2026-07-31", "engaged"),
    ("Cambria College", "Varun Kaura", "gmail", "sent", "booking nudge drafted (Gmail draft, ready to send)", "2026-08-06", "engaged"),
    ("Vancouver Acting School", "Scott Gamble", "email", "replied", "gave feedback on the competitor map", "2026-06-26", "engaged"),
    ("Vancouver Acting School", "Scott Gamble", "gmail", "sent", "booking nudge drafted (Gmail draft, ready to send)", "2026-08-06", "engaged"),
    ("(Cheikh Tow — college TBC)", "Cheikh Tow", "linkedin", "replied", "'that sounds interesting, let's have a demo'", "2026-07-14", "engaged"),
    ("(Cheikh Tow — college TBC)", "Cheikh Tow", "linkedin", "in_progress", "booking nudge queued (paste-ready)", "2026-08-06", "engaged"),
    ("(Supneet Kaur Chawla — college TBC)", "Supneet Kaur Chawla", "linkedin", "replied", "'let's connect in August' — trigger now due", "2026-06-25", "prospect"),
    ("(Christine Hansen / registrar Lee-Ann)", "Lee-Ann Bainbridge", "linkedin", "replied", "registrar referral (via Christine Hansen); long note on ERP/transformation experience — your turn", "2026-07-05", "engaged"),
    # ---- MAP-REQUESTERS (engaged-lite, went quiet — nurture) ----
    ("Ashton College", "Jane Chang", "email", "replied", "requested map; COO", "2026-07-14", "prospect"),
    ("Cornerstone International Community College (CICCC)", "Cynthia Cardim Horton", "email", "replied", "requested map", "2026-07-17", "prospect"),
    ("Western Community College (WCC)", "Daren Hancott", "email", "replied", "requested map", "2026-07-27", "prospect"),
    ("Western Community College (WCC)", "Vandana Khetarpal", "email", "replied", "gave tool feedback; tool updated", "2026-07-10", "prospect"),
    ("CSBA Whistler", "Shiro Nakajima", "email", "replied", "requested map", "2026-07-25", "prospect"),
    ("Sprott Shaw College", "Isabella Song", "email", "replied", "requested map", "2026-06-22", "prospect"),
    # ---- REFERRALS / GATEKEEPERS ----
    ("(Marissa Nash — college TBC)", "Marissa Nash", "linkedin", "replied", "pointed to VP of compliance; intro pending", "2026-07-10", "prospect"),
    ("(Nathan Medd — college TBC)", "Nathan", "linkedin", "replied", "passing to registrar + marketing head", "2026-06-22", "prospect"),
    # ---- DECLINES / DEAD / UNSUB (hygiene) ----
    ("Omni College", "Ron Burke", "email", "not_interested", "'not interested thanks'", "2026-07-15", "dead"),
    ("Blanche Macdonald Centre", "Barbara Johnston", "email", "unsubscribed", "'well versed, unsubscribe me'", "2026-07-06", "dead"),
    ("Blanche Macdonald Centre", "Lise Graham", "email", "not_interested", "'no thank you'", "2026-07-02", "dead"),
    ("M.C. College", "Cheryl Harrison", "email", "not_interested", "'Kelowna only, no competitors' (COO/VP)", "2026-08-06", "dead"),
    ("LaSalle College Vancouver", "Carolina B", "email", "unsubscribed", "unsubscribe", "2026-07-20", "dead"),
    ("Alison / Alvis College", "Abdus Sattar Chaudhry", "email", "in_progress", "forwarded to BC college managers", "2026-07-07", "prospect"),
    ("Vancouver College of Dental Sciences", "Himanshu Laul", "email", "unsubscribed", "unsubscribe", "2026-08-04", "dead"),
]

c = sqlite3.connect(DB)
c.execute("CREATE TABLE IF NOT EXISTS outreach_activity(id INTEGER PRIMARY KEY AUTOINCREMENT, college TEXT, contact TEXT, contact_email TEXT, channel TEXT, action TEXT, detail TEXT, activity_date TEXT, stage TEXT, created_at TEXT)")
c.execute("DELETE FROM outreach_activity WHERE channel!='newsletter'")  # re-seed cleanly
for college, contact, channel, action, detail, date, stage in ROWS:
    c.execute("""INSERT INTO outreach_activity(college,contact,channel,action,detail,activity_date,stage,created_at)
                 VALUES(?,?,?,?,?,?,?,?)""",
              (college, contact, channel, action, detail, date, stage, "2026-08-06"))
c.commit()
print(f"seeded {len(ROWS)} active-deal touches across {len(set(r[0] for r in ROWS))} institutions")
c.close()
