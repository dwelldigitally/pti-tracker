#!/usr/bin/env python3
"""
LearnLynk outbound personalization engine (the "Clay replacement").

Reads outreach-input.csv (287 BC private colleges with program/tuition/segment/competitor data),
calls Claude to write a custom email opener + subject + LinkedIn note per school,
and writes outreach-ready.csv (lemlist-ready).

Usage:
  1. pip install anthropic
  2. set your key:  setx ANTHROPIC_API_KEY "sk-ant-..."   (then reopen the terminal)
  3. python personalize.py                 # all schools
     python personalize.py --segment competitor   # only competitor-clients
     python personalize.py --limit 5       # test on 5 first

It is resume-safe: re-running skips schools already in outreach-ready.csv.
"""
import csv, os, sys, json, time, argparse

MODEL = "claude-haiku-4-5-20251001"   # cheap+fast, fine for one-line openers. Swap to "claude-sonnet-4-6" for max quality.
IN_FILE = os.path.join(os.path.dirname(__file__), "outreach-input.csv")
OUT_FILE = os.path.join(os.path.dirname(__file__), "outreach-ready.csv")

# Segment -> the angle the opener should take (kept short; the model writes the actual sentence).
SEGMENT_ANGLE = {
    "competitor": "They run a competitor system ({competitor}). Name it and point to a concrete gap: it can't generate PTIRU enrolment contracts, run the tuition-refund schedule, or (for generic CRMs like HubSpot/Zoho) do anything education-specific. AmpEducator/CampusLogin/Classe365/MySIS/ClassTrack/Orbund/SunRaye have no AI copilot and no Canadian PTIRU compliance.",
    "lms_only": "They have an LMS ({competitor}) for courses but no dedicated admissions CRM/SIS in front of it. The lead-to-enrolment side is the gap.",
    "custom": "They maintain a home-grown/in-house student portal ({competitor}). Angle: stop being a software company; get a supported, PTIRU-compliant platform.",
    "greenfield": "No real system detected — likely spreadsheets, email, and Word contracts. Generalize ('most colleges your size still run admissions by hand'); do NOT assert it as fact.",
    "unknown": "System unknown. Stay neutral; lead with the program/compliance insight, ask a light discovery question.",
}

SYSTEM = """You write cold-outreach openers for LearnLynk, a Canadian admissions+enrolment-contract+payments+PTIRU-compliance platform purpose-built for BC private career colleges (NOT a generic CRM with education bolted on). The founder (Tushar) is the sender.

Voice: founder-to-owner. Plain, specific, concrete. No hype, no buzzwords, no exclamation marks, no em-dashes. Prove you understand their business in the first sentence. British/Canadian spelling (enrolment, programme->program).

You will get one school's data. Return STRICT JSON with exactly these keys:
- "email_subject": <= 5 words, lowercase, no hype, references the school or its program/renewal. No dollar figures.
- "email_opener": 2 short sentences. Sentence 1 = the segment-specific insight using their REAL data (program name, tuition, tech stack). Sentence 2 = one line on what LearnLynk does for a school like theirs. Under 55 words total.
- "linkedin_note": <= 300 characters, a connection-request note referencing their school + a specific program. Warm, not salesy.

Never invent facts. If a field is blank, work around it. Never state an inferred thing ("you're on spreadsheets") as certain — generalize instead."""

def build_user(row):
    seg = row.get("segment", "unknown")
    angle = SEGMENT_ANGLE.get(seg, SEGMENT_ANGLE["unknown"]).format(competitor=row.get("competitor") or "their current tool")
    tuition = row.get("flagship_tuition")
    tuition_s = f"${int(float(tuition)):,}" if tuition else "(unknown)"
    return f"""SCHOOL DATA
- Name: {row.get('school')}
- City: {row.get('city')}, BC
- Designation: {row.get('cert_type')} (PTIRU)
- Programs offered: {row.get('program_count')} approved programs
- Flagship program: {row.get('flagship_program') or '(unknown)'}
- Flagship tuition (domestic): {tuition_s} per student
- PTIRU certificate renews: {row.get('cert_expiry') or '(unknown)'}
- Detected tech stack / segment: {seg} {('('+row.get('competitor')+')') if row.get('competitor') else ''}
- Enforcement action on file: {row.get('enforcement') or 'no'}

SEGMENT ANGLE FOR THE OPENER: {angle}

Write the JSON now."""

def call_claude(client, row):
    msg = client.messages.create(
        model=MODEL, max_tokens=400, system=SYSTEM,
        messages=[{"role": "user", "content": build_user(row)}],
    )
    text = "".join(b.text for b in msg.content if b.type == "text").strip()
    # strip code fences if present
    if text.startswith("```"):
        text = text.split("```")[1].lstrip("json").strip()
    return json.loads(text)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--segment", help="only this segment (competitor/lms_only/custom/greenfield/unknown)")
    ap.add_argument("--limit", type=int)
    args = ap.parse_args()

    try:
        from anthropic import Anthropic
    except ImportError:
        sys.exit("Run:  pip install anthropic")
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        sys.exit("Set ANTHROPIC_API_KEY first (setx ANTHROPIC_API_KEY \"sk-ant-...\", then reopen terminal).")
    client = Anthropic(api_key=key)

    rows = list(csv.DictReader(open(IN_FILE, encoding="utf-8")))
    if args.segment:
        rows = [r for r in rows if r["segment"] == args.segment]
    if args.limit:
        rows = rows[: args.limit]

    done = set()
    if os.path.exists(OUT_FILE):
        done = {r["pti_id"] for r in csv.DictReader(open(OUT_FILE, encoding="utf-8"))}

    out_cols = list(rows[0].keys()) + ["email_subject", "email_opener", "linkedin_note"]
    new_file = not os.path.exists(OUT_FILE)
    with open(OUT_FILE, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=out_cols)
        if new_file:
            w.writeheader()
        for i, row in enumerate(rows, 1):
            if row["pti_id"] in done:
                continue
            for attempt in range(4):
                try:
                    p = call_claude(client, row)
                    row.update({
                        "email_subject": p.get("email_subject", ""),
                        "email_opener": p.get("email_opener", ""),
                        "linkedin_note": p.get("linkedin_note", ""),
                    })
                    w.writerow(row); f.flush()
                    print(f"[{i}/{len(rows)}] {row['school'][:40]:40} | {p.get('email_subject','')}")
                    break
                except Exception as e:
                    wait = 2 * (attempt + 1)
                    print(f"  retry {row['school'][:30]} ({e}) in {wait}s")
                    time.sleep(wait)
    print(f"\nDone -> {OUT_FILE}")

if __name__ == "__main__":
    main()
