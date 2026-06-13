#!/usr/bin/env python3
"""
scan.py — weekly PTIRU pull. Writes a dated snapshot of JSON files that
load_supabase.py / build_db.py then load. This is the keystone: it produces the
second (and every subsequent) snapshot the diff compares against.

All five PTIRU endpoints are plain HTTP JSON (no browser needed):
    /institution-lookup-institution-load            -> full registry (~1,859)
    /program-search                                 -> all programs (cip/noc)
    /institution-lookup-enforcement-homepage-load   -> enforcement feed
    /institution-details/<DT_RowId>                 -> contacts + #history (HTML)
    /institution-program-details/<ID-code>/<progID> -> tuition (HTML)

Writes to snapshots/<YYYY-MM-DD>/ as bc-pti-*-raw.json (same shapes as the
baseline), so the existing loaders pick them up by filename suffix.

    python scripts/scan.py                       # full weekly scan
    python scripts/scan.py --limit 3             # only 3 active institutions (testing)
    python scripts/scan.py --skip-tuition        # skip the heavy per-program tuition pull
    python scripts/scan.py --date 2026-06-18 --out snapshots/2026-06-18

Politeness: small thread pool + delay, retries with backoff on transient errors.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import re
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

BASE = "https://www.privatetraininginstitutions.gov.bc.ca"
UA = "Mozilla/5.0 (compatible; PTI-Tracker/1.0; market-intelligence)"
HEADERS = {"User-Agent": UA, "X-Requested-With": "XMLHttpRequest",
           "Accept": "application/json, text/javascript, */*"}
ACTIVE_TYPES = {"Designated", "Registered", "Interim Designated"}
WORKERS = 5
DELAY_S = 0.15
RETRIES = 3

ROOT = Path(__file__).resolve().parent.parent

# --- HTTP -------------------------------------------------------------------

def fetch(path: str) -> bytes:
    last = None
    for attempt in range(RETRIES):
        try:
            req = urllib.request.Request(BASE + path, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(1.5 * (attempt + 1))
                continue
            raise
        except Exception as e:  # transient network
            last = e
            time.sleep(1.0 * (attempt + 1))
    raise RuntimeError(f"fetch failed {path}: {last}")


def fetch_json(path: str):
    return json.loads(fetch(path))


def fetch_html(path: str) -> str:
    """The detail endpoints return an HTML string wrapped as JSON ("...")."""
    raw = fetch(path).decode("utf-8", "replace")
    return json.loads(raw) if raw[:1] == '"' else raw


# --- HTML parsing -----------------------------------------------------------

def flatten(html: str) -> list[str]:
    """Tags -> '|' separators; return the cell tokens (keeping empties)."""
    text = re.sub(r"<[^>]+>", "|", html)
    text = re.sub(r"&amp;", "&", text)
    return [re.sub(r"\s+", " ", t).strip() for t in text.split("|")]


INFO_LABELS = {
    "Legal Name", "Institution Operating Name", "Previous Operating Name(s)",
    "Mailing Address", "Phone", "Fax", "Email", "Website",
    "PTA Certificate Type", "Certificate Expiry Date",
}


def parse_info(html: str) -> dict:
    """Pull the #info contact table into a dict keyed by label."""
    block = re.search(r'id=["\']info["\'](.*?)(?:id=["\'](?:locations|programs|history)["\']|$)',
                      html, re.S)
    tokens = flatten(block.group(1) if block else html)
    out, i = {}, 0
    while i < len(tokens):
        tok = tokens[i]
        if tok in INFO_LABELS:
            vals = []
            j = i + 1
            while j < len(tokens) and tokens[j] not in INFO_LABELS:
                # skip stray tag fragments left when the block boundary cuts a tag
                if tokens[j] and "<" not in tokens[j]:
                    vals.append(tokens[j])
                j += 1
            out[tok] = ", ".join(vals).strip().strip(",").strip()
            i = j
        else:
            i += 1
    return out


def parse_history(html: str) -> list[dict]:
    """Pull enforcement actions out of the #history block."""
    block = re.search(r'id=["\']history["\'](.*)', html, re.S)
    if not block:
        return []
    flat = " ".join(flatten(block.group(1)))
    actions = []
    for m in re.finditer(
        r"([A-Za-z][A-Za-z /]+?)\s+Date Issued:\s*(.+?)\s+Details:\s*(.+?)"
        r"(?=\s+[A-Za-z][A-Za-z /]+?\s+Date Issued:|$)", flat):
        actions.append({"type": m.group(1).strip(),
                        "date": m.group(2).strip(),
                        "details": m.group(3).strip()})
    return actions


def strip_tags(s: str) -> str:
    """Collapse tags + whitespace to a clean string."""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)).strip()


def build_campuses(registry: list[dict]) -> list[dict]:
    """Group active registry rows by ID-code into one record per institution
    with its full campus list. PTIRU lists each campus as its own registry row
    sharing the institution's ID-code (institutionNum), differing by locationId."""
    by_code: dict[str, dict] = {}
    for r in registry:
        if r.get("certificateType") not in ACTIVE_TYPES:
            continue
        code = r.get("institutionNum")
        nas = r.get("institutionNameAndStreet") or ""
        m = re.search(r"<small[^>]*>(.*?)</small>", nas, re.S)
        street = strip_tags(m.group(1)) if m else None
        rec = by_code.setdefault(code, {"id": code, "name": r.get("institutionName"),
                                        "campuses": []})
        rec["campuses"].append({
            "city": r.get("city"), "street": street,
            "locationId": r.get("locationId"),
            "certStatus": r.get("certificateStatus"),
            "region": r.get("region"),
        })
    return list(by_code.values())


def parse_program_locations(html: str, single_city: str | None = None) -> list[dict]:
    """Parse /institution-program-details/<code>. PTIRU returns two layouts:

    - Multi-campus: an #all-programs block where each program names the
      campus-cities that offer it ("Offered at the following locations - ...").
    - Single-campus: a #program-location-detail accordion of program panels with
      no city list (there is only one campus). We fill offeredAt with single_city.
    """
    if 'id="all-programs"' in html:
        block = re.search(r'id="all-programs"(.*)', html, re.S).group(1)
        out = []
        for pm in re.finditer(
            r'panel-heading"\s+href="#([0-9A-Fa-f-]+)".*?'
            r'program-name">\s*<strong>(.*?)</strong>.*?'
            r'program-status">\s*<span>\s*Status:\s*(.*?)\s*</span>.*?'
            r'program-locations">\s*<span>(.*?)</span>',
            block, re.S,
        ):
            prog_id, name, status, loc_raw = pm.groups()
            parts = re.split(r"</?br\s*/?>", loc_raw)
            after = parts[1] if len(parts) > 1 else loc_raw
            cities = [c.strip() for c in strip_tags(after).split(",") if c.strip()]
            out.append({"programID": prog_id, "program": strip_tags(name),
                        "status": strip_tags(status), "offeredAt": cities})
        return out

    # single-campus layout: program panels keyed by "<GUID>_all"
    out = []
    for pm in re.finditer(
        r'panel-heading"\s+href="#([0-9A-Fa-f-]+)_all".*?'
        r'accordian-heading">(.*?)<br>\s*<span[^>]*>\s*Status:\s*(.*?)\s*</span>',
        html, re.S,
    ):
        prog_id, name, status = pm.groups()
        out.append({"programID": prog_id, "program": strip_tags(name),
                    "status": strip_tags(status),
                    "offeredAt": [single_city] if single_city else []})
    return out


def _num(s):
    if not s:
        return None
    s = s.replace(",", "").strip()
    try:
        return float(s)
    except ValueError:
        return None


def parse_tuition(html: str) -> dict:
    flat = " ".join(flatten(html))
    def grab(pat):
        m = re.search(pat, flat)
        return m.group(1).strip() if m else None
    return {
        "credential": grab(r"Credential\s+([^|]+?)\s+(?:NOC Code|CIP Code|Duration)"),
        "hours": _num(grab(r"Hours:\s*([\d,]+)")),
        "weeksFT": _num(grab(r"Weeks:\s*([\d,]+)")),
        "delivery": grab(r"Delivery Method\s+(.+?)\s+(?:Language|Tuition)"),
        "domesticTuition": _num(grab(r"Domestic Students\s+Tuition:\s*\$?([\d,]+)")),
        "intlTuition": _num(grab(r"International Students\s+Tuition:\s*\$?([\d,]+)")),
        "domesticAppFee": _num(grab(r"Domestic Students.*?Application Fee:\s*\$?([\d,]+)")),
    }


# --- scan -------------------------------------------------------------------

def run(out_dir: Path, limit: int | None, skip_tuition: bool) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"Scanning PTIRU -> {out_dir}")

    registry = fetch_json("/institution-lookup-institution-load")["data"]
    write(out_dir, "registry", registry)
    print(f"  registry: {len(registry)} records")

    programs = fetch_json("/program-search")["data"]
    print(f"  program-search: {len(programs)} programs")

    enf_feed = fetch_json("/institution-lookup-enforcement-homepage-load")["data"]
    write(out_dir, "extras", {"enforcementFeed": enf_feed, "enforcementCount": len(enf_feed)})
    print(f"  enforcement feed: {len(enf_feed)} actions")

    # active institutions, one per institutionNum (DT_RowId drives the detail call)
    active, seen = [], set()
    for r in registry:
        if r.get("certificateType") in ACTIVE_TYPES and r.get("institutionNum") not in seen:
            seen.add(r["institutionNum"])
            active.append(r)
    if limit:
        active = active[:limit]
    print(f"  active institutions to enrich: {len(active)}")

    # programs grouped by institutionCode (ID-xxxxx)
    progs_by_code: dict[str, list] = {}
    for p in programs:
        progs_by_code.setdefault(p.get("institutionCode"), []).append(p)

    contacts, prog_enf = [], []
    detail_errors = 0
    def do_detail(r):
        nonlocal detail_errors
        time.sleep(DELAY_S)
        try:
            html = fetch_html(f"/institution-details/{r['DT_RowId']}")
        except Exception as e:
            detail_errors += 1
            return None, {"id": r["institutionNum"], "error": str(e)}
        info = parse_info(html)
        contact = {
            "id": r["institutionNum"], "rowId": r["DT_RowId"],
            "name": r.get("institutionName"),
            "email": info.get("Email") or None, "phone": info.get("Phone") or None,
            "fax": info.get("Fax") or None, "website": info.get("Website") or None,
            "legal": info.get("Legal Name") or None,
            "address": info.get("Mailing Address") or None,
            "certType": info.get("PTA Certificate Type") or r.get("certificateType"),
            "expiry": info.get("Certificate Expiry Date") or None,
        }
        code = r["institutionNum"]
        plist = progs_by_code.get(code, [])
        # per-campus program approvals + the campus-cities each program is offered at
        try:
            prog_html = fetch_html(f"/institution-program-details/{code}")
            program_locations = parse_program_locations(prog_html, single_city=r.get("city"))
        except Exception:
            program_locations = []  # not fatal; brand-level programs still captured
        pe = {"id": code, "name": r.get("institutionName"),
              "enforcement": parse_history(html),
              "programCount": len(plist),
              "programs": [p.get("program") for p in plist],
              "cips": sorted({p.get("cip") for p in plist if p.get("cip")}),
              "programLocations": program_locations}
        return contact, pe

    with cf.ThreadPoolExecutor(max_workers=WORKERS) as ex:
        for contact, pe in ex.map(do_detail, active):
            if contact:
                contacts.append(contact)
            if pe and "error" not in pe:
                prog_enf.append(pe)
    write(out_dir, "contacts", contacts)
    write(out_dir, "programs-enforcement", prog_enf)
    print(f"  contacts+enforcement: {len(contacts)} ({detail_errors} detail errors)")

    # per-program campus mapping + approval status, as a standalone dataset
    program_locations = [
        {"id": pe["id"], "name": pe["name"], "programs": pe.get("programLocations", [])}
        for pe in prog_enf
    ]
    write(out_dir, "program-locations", program_locations)
    total_pl = sum(len(p["programs"]) for p in program_locations)
    print(f"  program-locations: {total_pl} program rows with campus mapping")

    # campus list per institution (multi-campus chains are collapsed elsewhere)
    campuses = build_campuses(registry)
    if limit:
        keep = {r["institutionNum"] for r in active}
        campuses = [c for c in campuses if c["id"] in keep]
    write(out_dir, "campuses", campuses)
    multi = sum(1 for c in campuses if len(c["campuses"]) > 1)
    total_campuses = sum(len(c["campuses"]) for c in campuses)
    print(f"  campuses: {total_campuses} across {len(campuses)} institutions ({multi} multi-campus)")

    if skip_tuition:
        print("  tuition: SKIPPED (--skip-tuition)")
        write(out_dir, "tuition", [])
    else:
        active_codes = {r["institutionNum"] for r in active}
        to_price = [p for p in programs if p.get("institutionCode") in active_codes]
        print(f"  tuition: pricing {len(to_price)} programs (this is the slow part)...")
        tuition = price_programs(to_price)
        write(out_dir, "tuition", tuition)
        print(f"  tuition: {len(tuition)} program rows")

    print(f"\nDone. Snapshot written to {out_dir}")
    print(f"Next: python scripts/load_supabase.py --source {out_dir} --date {out_dir.name}")


def price_programs(progs: list[dict]) -> list[dict]:
    def one(p):
        time.sleep(DELAY_S)
        code, pid = p.get("institutionCode"), p.get("programID")
        row = {"code": code, "pid": pid, "program": p.get("program"),
               "cip": p.get("cip"), "noc": p.get("noc"), "city": p.get("city"),
               "certType": p.get("certificateType"),
               "credential": None, "hours": None, "weeksFT": None, "delivery": None,
               "domesticTuition": None, "intlTuition": None, "domesticAppFee": None}
        try:
            row.update(parse_tuition(fetch_html(f"/institution-program-details/{code}/{pid}")))
        except Exception:
            pass  # leave tuition fields null; a missing price is not fatal
        return row
    out = []
    with cf.ThreadPoolExecutor(max_workers=WORKERS) as ex:
        for r in ex.map(one, progs):
            out.append(r)
    return out


def write(out_dir: Path, name: str, data) -> None:
    (out_dir / f"bc-pti-{name}-raw.json").write_text(
        json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description="Weekly PTIRU scan -> snapshot JSON.")
    p.add_argument("--date", default=None, help="snapshot label (default: today)")
    p.add_argument("--out", type=Path, default=None, help="output dir (default: snapshots/<date>)")
    p.add_argument("--limit", type=int, default=None, help="only enrich N active institutions (testing)")
    p.add_argument("--skip-tuition", action="store_true", help="skip the heavy per-program tuition pull")
    args = p.parse_args()
    snap = args.date or date.today().isoformat()
    out_dir = args.out or (ROOT / "snapshots" / snap)
    run(out_dir.resolve(), args.limit, args.skip_tuition)


if __name__ == "__main__":
    main()
