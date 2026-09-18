#!/usr/bin/env python3
"""
draft.py — assemble each subscriber's personalized, accuracy-filtered payload.

For every subscriber it gathers, scoped to the segments their school teaches:
  * their OWN school's PTIRU changes        (when a diff window is given)
  * their competitors' changes per segment  (when a diff window is given)
  * their competitor roster per segment      (always — the cold-start value)
  * recent industry news per segment

The output is structured JSON — the facts, accuracy-filtered — that n8n hands to
the LLM (Claude) to write prose, then to MailerLite/MailerSend to send. This step
is deterministic and director-safe: only verifiable PTIRU facts + segment news.
NO tech-stack/CRM claims ever (see CLAUDE.md).

    python scripts/draft.py                                   # baseline mode (roster + news)
    python scripts/draft.py --from 2026-06 --to 2026-06-14    # include what changed
    python scripts/draft.py --sqlite data/pti-tracker.db --out payloads.json
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import pti_data as D
import diff as diffmod

COMPETITORS_PER_SEGMENT = 25
NEWS_PER_SEGMENT = 5
# Don't send a director a brief unless their market saw at least this many genuine
# PTIRU changes this cycle (scan weekly, send only when there's real substance).
MIN_GENUINE_CHANGES = 3


def latest_snapshot(db: D.Backend) -> str:
    row = db.rows("SELECT MAX(snapshot_date) AS d FROM institutions")[0]
    if not row["d"]:
        sys.exit("ERROR: no snapshots loaded. Run load_supabase.py first.")
    return row["d"]


def school_row(db: D.Backend, snap: str, num: str) -> dict | None:
    rows = db.rows(
        """SELECT institution_num, name, city, region, certificate_type, certificate_status, website
           FROM institutions WHERE snapshot_date=? AND institution_num=? LIMIT 1""",
        (snap, num))
    return rows[0] if rows else None


def school_segments(db: D.Backend, snap: str, num: str) -> list[dict]:
    return db.rows(
        """SELECT s.segment_key, s.label, iseg.program_count
           FROM institution_segments iseg JOIN segments s ON s.segment_key=iseg.segment_key
           WHERE iseg.snapshot_date=? AND iseg.institution_num=?
           ORDER BY iseg.program_count DESC""", (snap, num))


def segment_competitors(db: D.Backend, snap: str, segment_key: str, exclude_num: str) -> list[dict]:
    rows = db.rows(
        """SELECT iseg.institution_num, i.name, i.city, iseg.program_count
           FROM institution_segments iseg
           JOIN institutions i ON i.institution_num=iseg.institution_num AND i.snapshot_date=iseg.snapshot_date
           WHERE iseg.snapshot_date=? AND iseg.segment_key=? AND i.is_active_certified=1
             AND iseg.institution_num <> ?
           ORDER BY iseg.program_count DESC""", (snap, segment_key, exclude_num))
    # collapse the per-campus rows to one per institution
    seen, out = set(), []
    for r in rows:
        if r["institution_num"] in seen:
            continue
        seen.add(r["institution_num"])
        out.append(r)
    return out


def segment_news(db: D.Backend, segment_key: str) -> list[dict]:
    return db.rows(
        """SELECT title, source, url, published FROM news_items
           WHERE segment_key=? ORDER BY fetched_at DESC, scan_date DESC LIMIT ?""",
        (segment_key, NEWS_PER_SEGMENT))


# Newsletter editorial policy (set by the founder, 2026-09-17): the brief carries
# positive/neutral market intelligence ONLY. No suspensions, enforcement actions,
# penalties, cancellations, or closures — "the industry doesn't like it." The raw diff
# stays a complete, honest internal record; we simply don't PUBLISH the negatives.
_NEGATIVE_TYPES = {"enforcement_action", "removed_institution", "closed_campus"}
_NEGATIVE_WORDS = ("suspend", "cancel", "revok", "not certified",
                   "no longer", "previously", "closure", "closed")


def is_negative_change(change: dict) -> bool:
    """True for a change we must not publish (suspension/penalty/closure/exit)."""
    ctype = change.get("change_type") or change.get("type")
    summary = (change.get("summary") or "").lower()
    if ctype in _NEGATIVE_TYPES:
        return True
    if ctype in ("cert_status_change", "cert_type_change"):
        return any(w in summary for w in _NEGATIVE_WORDS)
    return False


def index_changes(db: D.Backend, date_from: str, date_to: str) -> tuple[dict, list]:
    """Run the diff once. Return (changes bucketed by institution_num, all changes).

    Applies the positive-only editorial filter (see is_negative_change): negatives are
    dropped here, the single choke point feeding both per-recipient and regulatory bands.
    """
    result = diffmod.run(db, date_from, date_to)
    published = [c for c in result["changes"] if not is_negative_change(c)]
    dropped = len(result["changes"]) - len(published)
    if dropped:
        print(f"  (draft: filtered {dropped} negative change(s) — not published per policy)")
    by_num: dict[str, list] = defaultdict(list)
    for ch in published:
        by_num[ch["institution_num"]].append({
            "type": ch["change_type"], "summary": ch["summary"], "cip": ch.get("cip")})
    return by_num, published


# Program-level changes belong in ONE market card (the program's segment).
PROGRAM_TYPES = {"new_program", "removed_program", "tuition_change"}
# Sector-wide events for the GLOBAL band (shown once, not per market card).
REGULATORY_TYPES = {"enforcement_action", "removed_institution", "new_institution",
                    "cert_type_change", "cert_status_change", "new_campus", "closed_campus"}


def cip_segment_lookup(db: D.Backend) -> dict:
    """Map a program-field (CIP) label -> its segment_key, for routing a program
    change to the single market it actually belongs to."""
    return {r["cip_label"].strip().lower(): r["segment_key"]
            for r in db.rows("SELECT cip_label, segment_key FROM cip_segment_map")}


def regulatory_updates(db: D.Backend, all_changes: list) -> list[dict]:
    """Build the GLOBAL 'Regulatory & PTIRU updates' section (same for everyone):
    PTIRU rule-page changes + sector-wide enforcement / closures / certification moves."""
    items: list[dict] = []

    # 1. PTIRU rule-page changes (compare the two most recent rule scans)
    scans = [r["scan_date"] for r in db.rows(
        "SELECT DISTINCT scan_date FROM rule_snapshots ORDER BY scan_date DESC")]
    if len(scans) >= 2:
        newer, older = scans[0], scans[1]
        for r in db.rows("""
            SELECT s.label, s.url FROM rule_snapshots a
            JOIN rule_snapshots b ON a.source_key=b.source_key
            JOIN rule_sources s ON s.source_key=a.source_key
            WHERE a.scan_date=? AND b.scan_date=? AND a.content_hash IS NOT NULL
              AND b.content_hash IS NOT NULL AND a.content_hash <> b.content_hash""",
            (older, newer)):
            items.append({"kind": "rule", "title": "PTIRU page updated",
                          "summary": r["label"], "url": r["url"]})

    # 2. sector-wide enforcement, closures, new entrants, certification changes
    PRIORITY = {"enforcement_action": 0, "removed_institution": 1, "cert_status_change": 2,
                "cert_type_change": 3, "new_institution": 4}
    sector = [ch for ch in all_changes if ch["change_type"] in REGULATORY_TYPES]
    for ch in sorted(sector, key=lambda c: PRIORITY.get(c["change_type"], 9)):
        items.append({"kind": "ptiru", "title": ch["name"], "summary": ch["summary"]})
    return items


def build_payload(db, snap, sub, changes_by_num, cip_seg) -> dict:
    num = sub["institution_num"]
    school = school_row(db, snap, num) or {"name": f"(unknown {num})", "city": None}
    payload = {
        "email": sub["email"],
        "contact_name": sub.get("contact_name"),
        "institution_num": num,
        "school_name": school["name"],
        "city": school.get("city"),
        "website": school.get("website"),
        "snapshot": snap,
        "your_school_changes": changes_by_num.get(num, []),
        "segments": [],
    }
    for seg in school_segments(db, snap, num):
        sk = seg["segment_key"]
        competitors = segment_competitors(db, snap, sk, num)
        comp_ids = {c["institution_num"] for c in competitors}
        comp_changes = []
        for cid in comp_ids:
            cname = next((c["name"] for c in competitors if c["institution_num"] == cid), cid)
            for ch in changes_by_num.get(cid, []):
                # Only PROGRAM changes belong in a market card, and only in the
                # market the program is actually in (so one new program isn't
                # pasted across every segment the competitor happens to share).
                if ch["type"] not in PROGRAM_TYPES:
                    continue
                if cip_seg.get((ch.get("cip") or "").strip().lower()) != sk:
                    continue
                comp_changes.append({"school": cname, **ch})
        payload["segments"].append({
            "segment_key": sk,
            "label": seg["label"],
            "your_program_count": seg["program_count"],
            "competitor_total": len(competitors),
            "competitors": [
                {"name": c["name"], "city": c["city"], "program_count": c["program_count"]}
                for c in competitors[:COMPETITORS_PER_SEGMENT]
            ],
            "competitor_changes": comp_changes,
            "news": segment_news(db, seg["segment_key"]),
        })
    # Quality bar: only send a director their brief when there are enough GENUINE
    # PTIRU changes (competitor moves + their own) to be worth their time. We scan
    # weekly but send per-recipient only when this clears MIN_GENUINE_CHANGES.
    genuine = sum(len(s["competitor_changes"]) for s in payload["segments"]) \
        + len(payload["your_school_changes"])
    payload["genuine_changes"] = genuine
    payload["sendable"] = genuine >= MIN_GENUINE_CHANGES
    return payload


def preview(payload: dict) -> None:
    print(f"\n=== PREVIEW: {payload['school_name']} <{payload['email']}> ===")
    chg = payload["your_school_changes"]
    print(f"Your school: {len(chg)} change(s) this period" + (":" if chg else ""))
    for c in chg:
        print(f"    - {c['summary']}")
    for seg in payload["segments"]:
        print(f"\n  [{seg['label']}]  you run {seg['your_program_count']} program(s); "
              f"{seg['competitor_total']} competitor school(s)")
        for c in seg["competitors"][:5]:
            print(f"     vs {c['name']} ({c['city']}) - {c['program_count']} programs")
        if seg["competitor_total"] > 5:
            print(f"     ...and {seg['competitor_total']-5} more")
        for cc in seg["competitor_changes"]:
            print(f"     * CHANGE @ {cc['school']}: {cc['summary']}")
        for n in seg["news"][:3]:
            print(f"     news: {n['title']} ({n['source']})")


def run(date_from, date_to, sqlite_path, out_path) -> None:
    db = D.open_backend(sqlite_path)
    try:
        snap = date_to or latest_snapshot(db)
        if date_from and date_to:
            changes_by_num, all_changes = index_changes(db, date_from, date_to)
        else:
            changes_by_num, all_changes = {}, []
        regulatory = regulatory_updates(db, all_changes)
        cip_seg = cip_segment_lookup(db)
        subs = db.rows(
            "SELECT email, institution_num, contact_name FROM subscribers "
            "WHERE status NOT IN ('unsubscribed', 'bounced')")
        if not subs:
            sys.exit("No active subscribers. Add rows to the subscribers table first.")
        payloads = [build_payload(db, snap, s, changes_by_num, cip_seg) for s in subs]
    finally:
        db.close()

    out_path.write_text(json.dumps({
        "snapshot": snap,
        "diff_window": {"from": date_from, "to": date_to} if date_from else None,
        "recipient_count": len(payloads),
        "regulatory": regulatory,
        "payloads": payloads,
    }, indent=2), encoding="utf-8")
    sendable = sum(1 for p in payloads if p.get("sendable"))
    print(f"Regulatory/PTIRU updates this period: {len(regulatory)}")
    print(f"Assembled {len(payloads)} payload(s); {sendable} sendable, "
          f"{len(payloads)-sendable} too thin to send this week -> {out_path}")
    if payloads:
        preview(payloads[0])


def main() -> None:
    p = argparse.ArgumentParser(description="Assemble per-recipient newsletter payloads.")
    p.add_argument("--from", dest="date_from", default=None, help="earlier snapshot (enables change detection)")
    p.add_argument("--to", dest="date_to", default=None, help="later snapshot")
    p.add_argument("--out", type=Path, default=Path("data/newsletter-payloads.json"))
    p.add_argument("--sqlite", type=Path, default=None, help="use a local SQLite file instead of Supabase")
    args = p.parse_args()
    if bool(args.date_from) != bool(args.date_to):
        sys.exit("Provide both --from and --to, or neither (auto-detect).")
    sqlite_path = args.sqlite.resolve() if args.sqlite else None
    date_from, date_to = args.date_from, args.date_to
    # auto-detect: diff the two most recent snapshots (so weekly + send stay consistent)
    if not date_from and not date_to:
        db = D.open_backend(sqlite_path)
        try:
            snaps = [r["snapshot_date"] for r in db.rows(
                "SELECT snapshot_date FROM snapshots ORDER BY snapshot_date DESC")]
        finally:
            db.close()
        if len(snaps) >= 2:
            date_to, date_from = snaps[0], snaps[1]
            print(f"Auto window: {date_from} -> {date_to}")
    run(date_from, date_to, sqlite_path, args.out.resolve())


if __name__ == "__main__":
    main()
