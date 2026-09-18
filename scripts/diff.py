#!/usr/bin/env python3
"""
diff.py — compare two snapshots in the PTI Tracker DB and list what changed.

This is the engine that turns "a pile of current facts" into "this week's news".
It reads two snapshot_dates from data/pti-tracker.db and reports MATERIAL changes
only, grouped by institution, ready to feed the per-segment newsletter draft.

    python scripts/diff.py --from 2026-06 --to 2026-06-14
    python scripts/diff.py --from 2026-06 --to 2026-06-14 --json changes.json

Director-SAFE change types (verifiable PTIRU facts — newsletter-eligible):
    new_institution, removed_institution, cert_type_change, cert_status_change,
    enforcement_action, new_program, removed_program, tuition_change,
    program_count_change,
    new_campus, closed_campus            (an existing school opens/closes a location)
    program_to_new_campus, program_off_campus
                                         (a program spreads to / leaves a campus)

INTERNAL-ONLY (never in a director-facing email — homepage pixels lie):
    tech_signal_change  (reported separately, flagged, off by default)

See CLAUDE.md guardrail #1 (accuracy) and #3 (snapshot+diff model).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import pti_data as D

ROOT = Path(__file__).resolve().parent.parent

# Ignore tuition wobble below this many dollars (rounding / fee reclassification).
TUITION_MIN_DELTA = 1.0
# A larger-than-this relative swing over one weekly cycle is almost always a bad
# scrape (deposit vs full tuition, units) rather than a real price change — suppress.
TUITION_MAX_PCT = 0.30


from pti_data import Backend, open_backend


def _benign_certified(status: str | None) -> bool:
    """A school in good standing — 'Certified' or 'Certified, renewing'. The flip
    between these is routine renewal-cycle paperwork, not news."""
    s = (status or "").lower()
    return "certified" in s and not any(
        w in s for w in ("not certified", "closure", "cancel", "suspend",
                         "expired", "previously", "revoked"))


def _renewal_churn(old: str | None, new: str | None) -> bool:
    """True when a status change is just renewal churn between good-standing states
    (e.g. 'Certified' <-> 'Certified, renewing') — suppress it from the diff."""
    return _benign_certified(old) and _benign_certified(new)


def require_snapshot(db: Backend, date: str) -> None:
    if db.rows("SELECT 1 FROM snapshots WHERE snapshot_date=?", (date,)):
        return
    have = [r["snapshot_date"] for r in db.rows(
        "SELECT snapshot_date FROM snapshots ORDER BY snapshot_date")]
    sys.exit(f"ERROR: snapshot '{date}' not in DB. Available: {', '.join(have) or '(none)'}")


def fetch_institutions(db: Backend, date: str) -> dict:
    """Keyed by location_id (the registry grain)."""
    rows = db.rows("""
        SELECT location_id, institution_num, name, city, region, certificate_type,
               certificate_status, is_active_certified, program_count
        FROM institutions WHERE snapshot_date=?""", (date,))
    return {r["location_id"]: r for r in rows}


def fetch_programs(db: Backend, date: str) -> dict:
    rows = db.rows("""
        SELECT institution_num, program_pid, program_name, credential, cip,
               domestic_tuition, intl_tuition
        FROM programs WHERE snapshot_date=?""", (date,))
    return {(r["institution_num"], r["program_pid"]): r for r in rows}


def fetch_enforcement(db: Backend, date: str) -> dict:
    rows = db.rows("""
        SELECT institution_num, event_key, action_type, action_date, details
        FROM enforcement WHERE snapshot_date=?""", (date,))
    return {(r["institution_num"], r["event_key"]): r for r in rows}


def _left_registry(cert_type: str, cert_status: str) -> bool:
    """True when the certificate type/status describes a school that has left the
    certified registry (no longer certified / previously certified)."""
    blob = f"{cert_type} {cert_status}".lower()
    return ("not certified" in blob or "no longer required" in blob
            or "previously certified" in blob or "previously designated" in blob
            or "previously registered" in blob)


def _city_presence(d: dict) -> set:
    """(institution_num, city) pairs — which schools operate in which cities."""
    return {(v["institution_num"], (v.get("city") or "").strip().lower()) for v in d.values()}


def diff_institutions(old: dict, new: dict) -> list[dict]:
    changes = []
    # institution_num sets tell us whether a new/removed campus belongs to a
    # school we already knew (campus event) or a brand-new/departed school.
    old_nums = {o["institution_num"] for o in old.values()}
    new_nums = {n["institution_num"] for n in new.values()}
    # A school with several locations in ONE city that opens/closes one of them has
    # not entered or left that market. Saying "Closed its Surrey campus" while three
    # Surrey locations remain is flatly false — and a false fact to a director costs
    # the whole newsletter its credibility. So campus events only fire when the
    # school's presence in that CITY actually starts or ends.
    old_cities = _city_presence(old)
    new_cities = _city_presence(new)
    for loc, n in new.items():
        if loc not in old:
            if n["institution_num"] in old_nums:
                if not (n.get("city") or "").strip():
                    continue  # blank-city row = incomplete registry data, not a confirmed campus
                city_key = (n["institution_num"], (n.get("city") or "").strip().lower())
                if city_key in old_cities:
                    continue  # already operated in this city — a relocation, not market entry
                changes.append(_change(n, "new_campus", f"Opened a new campus in {n['city']}"))
            else:
                changes.append(_change(n, "new_institution",
                                       f"New registry entry: {n['name']} ({n['certificate_type']}) in {n['city']}"))
            continue
        o = old[loc]
        o_type, n_type = (o["certificate_type"] or ""), (n["certificate_type"] or "")
        o_status, n_status = (o["certificate_status"] or ""), (n["certificate_status"] or "")
        # A school leaving the certified registry flips BOTH type and status to jargon
        # ('Not Certified - Previously Designated', 'no longer required to be certified').
        # Report that as ONE plain line, not two confusing ones.
        if _left_registry(n_type, n_status) and not _left_registry(o_type, o_status):
            changes.append(_change(n, "cert_status_change",
                                   f"No longer a certified BC private institution (was {o_type or 'certified'})"))
        else:
            if o_type != n_type:
                changes.append(_change(n, "cert_type_change",
                                       f"Certificate type: '{o_type}' -> '{n_type}'",
                                       before=o_type, after=n_type))
            if o_status != n_status and not _renewal_churn(o_status, n_status):
                changes.append(_change(n, "cert_status_change",
                                       f"Status: '{o_status}' -> '{n_status}'",
                                       before=o_status, after=n_status))
        pc_o, pc_n = o.get("program_count"), n.get("program_count")
        if pc_o is not None and pc_n is not None and pc_o != pc_n:
            changes.append(_change(n, "program_count_change",
                                   f"Program count: {pc_o} -> {pc_n}",
                                   before=pc_o, after=pc_n))
    for loc, o in old.items():
        if loc not in new:
            if o["institution_num"] in new_nums:
                if not (o.get("city") or "").strip():
                    continue  # blank-city row = incomplete registry data, not a confirmed campus
                city_key = (o["institution_num"], (o.get("city") or "").strip().lower())
                if city_key in new_cities:
                    continue  # still operates in this city — a consolidation, not an exit
                changes.append(_change(o, "closed_campus", f"Closed its {o['city']} campus"))
            else:
                changes.append(_change(o, "removed_institution",
                                       f"Left the registry: {o['name']} ({o['certificate_type']}) in {o['city']}"))
    return changes


def diff_programs(old: dict, new: dict, inst_by_num: dict) -> list[dict]:
    changes = []
    suppressed = 0
    for key, n in new.items():
        num, _pid = key
        if key not in old:
            # Credential is sometimes the literal string 'None'/'null' in the source —
            # don't render "(None)". Omit the parenthetical when there's no real credential.
            cred = (n.get("credential") or "").strip()
            cred = "" if cred.lower() in ("none", "null", "n/a") else cred
            label = f"New program: {n['program_name']}" + (f" ({cred})" if cred else "")
            changes.append(_prog_change(num, inst_by_num, "new_program", label, cip=n.get("cip")))
            continue
        o = old[key]
        # Merge domestic + international into ONE change per program, so a program
        # whose domestic AND international fees moved isn't reported as two lines.
        # Plausibility guard: a >30% swing over a week, or international below the
        # floor, is almost always a bad scrape (deposit-vs-full, units) — suppress it.
        def moved(field):
            nonlocal suppressed
            ov, nv = o.get(field), n.get(field)
            if ov is None or nv is None or abs(nv - ov) < TUITION_MIN_DELTA:
                return None
            if ov <= 0 or abs(nv - ov) / ov > TUITION_MAX_PCT:
                suppressed += 1
                return None
            return (ov, nv)
        dom, intl = moved("domestic_tuition"), moved("intl_tuition")
        prog = n["program_name"]
        if dom and intl and dom == intl:
            summary = f"Tuition for '{prog}': ${dom[0]:,.0f} -> ${dom[1]:,.0f}"
            before, after = dom
        elif dom and intl:
            summary = (f"Tuition for '{prog}': domestic ${dom[0]:,.0f} -> ${dom[1]:,.0f}, "
                       f"international ${intl[0]:,.0f} -> ${intl[1]:,.0f}")
            before, after = dom
        elif dom:
            summary, (before, after) = f"Domestic tuition for '{prog}': ${dom[0]:,.0f} -> ${dom[1]:,.0f}", dom
        elif intl:
            summary, (before, after) = f"International tuition for '{prog}': ${intl[0]:,.0f} -> ${intl[1]:,.0f}", intl
        else:
            continue
        changes.append(_prog_change(num, inst_by_num, "tuition_change", summary,
                                    before=before, after=after, cip=n.get("cip")))
    for key, o in old.items():
        num, _pid = key
        if key not in new:
            # A school that LEFT the registry (no longer active-certified) shows its
            # whole program list emptying — but that's a consequence of exiting, not a
            # competitive move. Reporting "dropped 11 programs" is misleading; the exit
            # itself (cert_status_change) is the real, single fact. Suppress the drops.
            if not inst_by_num.get(num, {}).get("is_active_certified", 0):
                continue
            changes.append(_prog_change(num, inst_by_num, "removed_program",
                                        f"Program removed: {o['program_name']}", cip=o.get("cip")))
    if suppressed:
        print(f"  (diff: suppressed {suppressed} implausible tuition change(s) >{int(TUITION_MAX_PCT*100)}%)",
              file=sys.stderr)
    return changes


def fetch_program_locations(db: Backend, date: str) -> list[dict]:
    """Per-campus program rows. Empty for snapshots taken before this dataset
    existed — the diff then simply yields no campus-program changes."""
    return db.rows("""
        SELECT institution_num, program_id, program_name, city
        FROM program_locations WHERE snapshot_date=?""", (date,))


# 'Distance' is a PTIRU delivery pseudo-location, not a physical campus.
_NON_CAMPUS_CITIES = {"Distance", "Online", ""}


def _norm_campus(city: str) -> str:
    """Normalize a campus label for comparison: lowercase, trimmed, trailing
    punctuation stripped. Fixes false 'moved campus' artifacts when the registry
    only changed punctuation ('Abbotsford' -> 'Abbotsford.')."""
    return re.sub(r"[^\w]+$", "", (city or "").strip()).strip().lower()


def diff_program_locations(old_rows: list[dict], new_rows: list[dict],
                           inst_by_num: dict) -> list[dict]:
    """Detect a program spreading to a new campus, or being withdrawn from one.

    Keyed by (institution_num, program_id, city). We only report when the program
    already existed at OTHER campuses — a brand-new program is covered by
    new_program, and a fully-removed program by removed_program, so this avoids
    double-counting and isolates the genuinely campus-level news.
    """
    def key(r):
        return (r["institution_num"], r["program_id"], _norm_campus(r["city"]))

    old_keys = {key(r) for r in old_rows}
    new_keys = {key(r) for r in new_rows}
    old_cities, new_cities = defaultdict(set), defaultdict(set)
    for r in old_rows:
        old_cities[(r["institution_num"], r["program_id"])].add(_norm_campus(r["city"]))
    for r in new_rows:
        new_cities[(r["institution_num"], r["program_id"])].add(_norm_campus(r["city"]))
    new_by_key = {key(r): r for r in new_rows}
    old_by_key = {key(r): r for r in old_rows}

    changes = []
    for k in new_keys - old_keys:
        num, pid, _nc = k
        r = new_by_key[k]
        city = (r.get("city") or "").strip()
        if city in _NON_CAMPUS_CITIES:
            continue
        if old_cities.get((num, pid)):  # program existed at other campuses already
            changes.append(_prog_change(num, inst_by_num, "program_to_new_campus",
                f"'{r['program_name']}' now offered at the {city} campus", campus=city))
    for k in old_keys - new_keys:
        num, pid, _nc = k
        r = old_by_key[k]
        city = (r.get("city") or "").strip()
        if city in _NON_CAMPUS_CITIES:
            continue
        if new_cities.get((num, pid)):  # still offered elsewhere -> a campus withdrawal
            changes.append(_prog_change(num, inst_by_num, "program_off_campus",
                f"'{r['program_name']}' no longer offered at the {city} campus", campus=city))
    return changes


_ENFORCE_CANON = [("administrative penalty", "Administrative Penalty"),
                  ("compliance order", "Compliance Order"),
                  ("suspension", "Suspension"), ("cancellation", "Cancellation"),
                  ("undertaking", "Undertaking")]


def _clean_enforcement_type(action_type: str, details: str) -> str:
    """The PTIRU enforcement scrape leaks link labels ('View the compliance order')
    into action_type. Strip that junk and map to a canonical action name so the
    director-facing line reads 'Compliance Order (date)', not scraped anchor text."""
    at = re.sub(r"(?i)view the [a-z ]+", " ", action_type or "")
    at = re.sub(r"\s+", " ", at).strip()
    blob = f"{at} {details or ''}".lower()
    for kw, label in _ENFORCE_CANON:
        if kw in blob:
            return label
    return at or "Enforcement action"


def diff_enforcement(old: dict, new: dict, inst_by_num: dict) -> list[dict]:
    changes: list[dict] = []
    seen: dict = {}   # (num, date, clean_type) -> index; the scrape duplicates rows
    for key, n in new.items():
        if key in old:
            continue
        num = n["institution_num"]
        ctype = _clean_enforcement_type(n.get("action_type"), n.get("details"))
        details = (n.get("details") or "").strip()
        dkey = (num, n.get("action_date"), ctype)
        if dkey in seen:  # same school + date + action = duplicate; keep the richest detail
            i = seen[dkey]
            if len(details) > len(changes[i].get("details") or ""):
                changes[i]["details"] = details
            continue
        seen[dkey] = len(changes)
        changes.append(_prog_change(num, inst_by_num, "enforcement_action",
                                    f"{ctype} ({n['action_date']})", details=details or None))
    return changes


def _change(inst: dict, ctype: str, summary: str, **extra) -> dict:
    out = {
        "institution_num": inst["institution_num"],
        "name": inst["name"],
        "city": inst.get("city"),
        "region": inst.get("region"),
        "is_active_certified": inst.get("is_active_certified", 0),
        "change_type": ctype,
        "summary": summary,
        "director_safe": True,
    }
    out.update(extra)
    return out


def _prog_change(num: str, inst_by_num: dict, ctype: str, summary: str, **extra) -> dict:
    inst = inst_by_num.get(num, {"institution_num": num, "name": f"(unknown {num})",
                                 "city": None, "region": None, "is_active_certified": 0})
    return _change(inst, ctype, summary, **extra)


def collapse_institution_changes(changes: list[dict]) -> list[dict]:
    """Fold identical institution-level changes that repeat across campus locations.

    cert_type_change / cert_status_change are institution-level facts stored once
    per campus row. When every campus of a multi-site institution changes the same
    way, that is ONE piece of news, not three. We collapse on
    (institution_num, change_type, before, after) and annotate the campus count.
    A change that hits only some campuses keeps a distinct before/after, so genuine
    single-campus events are preserved.
    """
    INSTITUTION_LEVEL = {"cert_type_change", "cert_status_change", "program_count_change"}
    collapsed: list[dict] = []
    seen: dict[tuple, dict] = {}
    for ch in changes:
        if ch["change_type"] not in INSTITUTION_LEVEL:
            collapsed.append(ch)
            continue
        key = (ch["institution_num"], ch["change_type"],
               str(ch.get("before")), str(ch.get("after")))
        if key in seen:
            seen[key]["_campus_count"] += 1
            continue
        ch = {**ch, "_campus_count": 1}
        seen[key] = ch
        collapsed.append(ch)
    for ch in collapsed:
        n = ch.pop("_campus_count", 1)
        if n > 1:
            ch["summary"] += f" (across {n} campuses)"
    return collapsed


def build_inst_by_num(institutions: dict) -> dict:
    """Pick one representative row per institution_num for labelling program/enf changes."""
    out = {}
    for inst in institutions.values():
        out.setdefault(inst["institution_num"], inst)
    return out


def run(db: Backend, date_from: str, date_to: str) -> dict:
    require_snapshot(db, date_from)
    require_snapshot(db, date_to)

    inst_old = fetch_institutions(db, date_from)
    inst_new = fetch_institutions(db, date_to)
    inst_by_num_new = build_inst_by_num(inst_new)

    changes = []
    changes += diff_institutions(inst_old, inst_new)
    changes += diff_programs(fetch_programs(db, date_from),
                             fetch_programs(db, date_to), inst_by_num_new)
    changes += diff_enforcement(fetch_enforcement(db, date_from),
                                fetch_enforcement(db, date_to), inst_by_num_new)
    changes += diff_program_locations(fetch_program_locations(db, date_from),
                                      fetch_program_locations(db, date_to), inst_by_num_new)

    # Reinstatement artifact: a school suspended / not-certified last snapshot and
    # certified again now shows its whole (previously hidden) program list reappear.
    # Those are RESTORATIONS, not launches — reporting "just launched 50 programs" is
    # false. Keep the cert_status_change (the reinstatement is the real news); drop the
    # program/campus adds. Detect via active-certified going 0 -> 1 for the institution.
    old_active = {}
    for o in inst_old.values():
        num = o["institution_num"]
        old_active[num] = old_active.get(num, False) or bool(o.get("is_active_certified"))
    reinstated = {num for num, cur in inst_by_num_new.items()
                  if cur.get("is_active_certified") and not old_active.get(num, False)}
    if reinstated:
        changes = [c for c in changes if not (
            c["institution_num"] in reinstated
            and c["change_type"] in ("new_program", "program_to_new_campus", "program_off_campus"))]

    # A school that is NOT active-certified in the new snapshot cannot "open a campus" —
    # that's a stale/registry artifact (e.g. a school that just left the registry).
    changes = [c for c in changes if not (
        c["change_type"] == "new_campus"
        and not inst_by_num_new.get(c["institution_num"], {}).get("is_active_certified", 0))]

    # When a whole campus opens/closes, that is the headline — don't also emit a
    # per-program line for every program at that campus (it's implied, and noisy).
    # Match on normalized city PREFIX: the closure city ('Vernon') is a prefix of the
    # per-program campus label ('Vernon 4700 23rd Street'), which the registry uses.
    campus_events = [(c["institution_num"], _norm_campus(c["city"]))
                     for c in changes if c["change_type"] in ("new_campus", "closed_campus")]

    def _at_campus_event(c: dict) -> bool:
        pc = _norm_campus(c.get("campus"))
        return any(c["institution_num"] == num and city and pc.startswith(city)
                   for num, city in campus_events)

    changes = [c for c in changes if not (
        c["change_type"] in ("program_to_new_campus", "program_off_campus")
        and _at_campus_event(c))]

    # A program_count change is just the tally of new/removed programs we already
    # list by name. Drop the count line for any school whose program adds/removes
    # we're already reporting — otherwise it reads as the same event written twice.
    prog_change_nums = {c["institution_num"] for c in changes
                        if c["change_type"] in ("new_program", "removed_program")}
    changes = [c for c in changes if not (
        c["change_type"] == "program_count_change" and c["institution_num"] in prog_change_nums)]

    changes = collapse_institution_changes(changes)

    by_type: dict[str, int] = {}
    for ch in changes:
        by_type[ch["change_type"]] = by_type.get(ch["change_type"], 0) + 1

    return {
        "from": date_from,
        "to": date_to,
        "total_changes": len(changes),
        "by_type": by_type,
        "changes": changes,
    }


def print_report(result: dict) -> None:
    print(f"\nPTI Tracker diff: {result['from']}  ->  {result['to']}")
    print("=" * 60)
    if not result["total_changes"]:
        print("No material changes detected.")
        return
    print(f"{result['total_changes']} material change(s):")
    for ctype, n in sorted(result["by_type"].items(), key=lambda x: -x[1]):
        print(f"  {n:>4}  {ctype}")

    # Group by institution for a readable, newsletter-shaped view.
    by_inst: dict[str, list] = {}
    for ch in result["changes"]:
        by_inst.setdefault(f"{ch['name']} ({ch['institution_num']})", []).append(ch)
    print("\n--- by institution ---")
    for inst, items in sorted(by_inst.items()):
        flag = "" if items[0]["is_active_certified"] else "  [not active-certified]"
        print(f"\n* {inst}{flag}")
        for ch in items:
            print(f"    - {ch['summary']}")


def main() -> None:
    p = argparse.ArgumentParser(description="Diff two PTI Tracker snapshots (Supabase by default).")
    p.add_argument("--from", dest="date_from", required=True, help="earlier snapshot_date")
    p.add_argument("--to", dest="date_to", required=True, help="later snapshot_date")
    p.add_argument("--sqlite", type=Path, default=None,
                   help="diff a local SQLite file instead of Supabase (offline mode)")
    p.add_argument("--json", type=Path, default=None, help="also write full changes to this JSON file")
    args = p.parse_args()

    db = open_backend(args.sqlite.resolve() if args.sqlite else None)
    try:
        result = run(db, args.date_from, args.date_to)
    finally:
        db.close()
    print_report(result)
    if args.json:
        args.json.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(f"\nWrote {result['total_changes']} changes to {args.json}")


if __name__ == "__main__":
    main()
