#!/usr/bin/env python3
"""build_epbc_mapdata.py — shape the EPBC public-institution snapshot into the
competitor-map overlay file (public/website/tools/competitor-map/competitor-map-public.json).

Design: PUBLIC stays a SEPARATE overlay, never merged into the private
competitor-map-data.json. This makes blending public + private tuition into one
median structurally impossible (the #1 UX rule). The private pipeline is untouched.

Inputs (from scan_epbc.py):
  snapshots/epbc-<date>/programs.json   program rows w/ campus_guids + tuition strings
  snapshots/epbc-<date>/institutions.json  institutions w/ parsed campuses (lat/lng/city/street)

Classification: reuse segmentize.assign() so EPBC programs land in the SAME
segment keys the live private data uses (health_support, trades_construction, …).
Programs that don't map to a career segment (academic degrees, etc.) are dropped —
the same "only competing programs" filter the private tool already applies.

Output shape mirrors the private byCategory[seg].campuses[] entry, plus isPublic:true:
  { school, institutionNum, city, street, lat, lng, isPublic:true,
    programs:[{program, domestic, intl, status}], medianDomestic, medianIntl }

Usage:
  python scripts/build_epbc_mapdata.py                 # latest epbc-* snapshot
  python scripts/build_epbc_mapdata.py --snapshot snapshots/epbc-2026-06-24
"""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from segmentize import assign, SEGMENTS  # same classifier as the private build

# competitor-map tool lives in the learnlynk repo, a sibling of pti-tracker
LEARNLYNK = ROOT.parent / "learnlynk-dev" / "learnlynk"
OUT = LEARNLYNK / "public" / "website" / "tools" / "competitor-map" / "competitor-map-public.json"


# Private career colleges compete at the sub-baccalaureate career tier. Public
# 4-year degrees / grad programs / transfer credit are NOT like-for-like
# competitors (a public B.Ed is not a rival to a private ECE certificate), so we
# keep only the career-comparable credential tiers. A program qualifies if ANY of
# its credentials is career-comparable (e.g. a "Certificate; Bachelor's" program
# still competes via its certificate).
CAREER_CREDS = {
    "certificate", "diploma", "advanced certificate", "advanced diploma",
    "associate degree", "trades - apprenticeship", "trades - foundation", "citation",
}


def is_career_tier(cred_str):
    creds = [c.strip().lower() for c in (cred_str or "").split(";") if c.strip()]
    return any(c in CAREER_CREDS for c in creds)


def median(values):
    v = sorted(n for n in values if isinstance(n, (int, float)))
    if not v:
        return None
    m = len(v) >> 1
    return v[m] if len(v) % 2 else round((v[m - 1] + v[m]) / 2)


_MONEY = re.compile(r"\$\s*([\d,]+(?:\.\d+)?)")


def _to_num(s):
    try:
        return round(float(s.replace(",", "")))
    except (TypeError, ValueError):
        return None


def parse_tuition(raw):
    """Best-effort parse of EPBC's free-text tuition into (domestic, intl).
    EPBC tuition is inconsistently published, so this is conservative:
      "$8,800 total"                          -> (8800, None)
      "$5,200 - $6,100 total"                 -> (5650, None)   midpoint
      "$90 (domestic); $154 (international)"   -> (90, 154)
      "$220.61 per unit"                       -> (None, None)   can't total
      ""/null/"Varies"                         -> (None, None)
    A program total can't be derived from per-unit/per-credit pricing, so those
    are left null (presence still counts; they're just excluded from the median).
    """
    if not raw:
        return None, None
    low = raw.lower()
    if "per unit" in low or "per credit" in low or "per course" in low:
        return None, None
    # explicit domestic / international tagging
    dom = intl = None
    md = re.search(r"\$\s*([\d,]+(?:\.\d+)?)\s*\(?\s*domestic", low)
    mi = re.search(r"\$\s*([\d,]+(?:\.\d+)?)\s*\(?\s*international", low)
    if md:
        dom = _to_num(md.group(1))
    if mi:
        intl = _to_num(mi.group(1))
    if dom is not None or intl is not None:
        return dom, intl
    # otherwise: take the dollar amounts present; range -> midpoint, single -> value
    nums = [_to_num(x) for x in _MONEY.findall(raw)]
    nums = [n for n in nums if n is not None]
    if not nums:
        return None, None
    if len(nums) >= 2 and "-" in raw:
        return round(sum(nums[:2]) / 2), None
    return nums[0], None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--snapshot", help="path to an epbc-<date> snapshot dir")
    args = ap.parse_args()

    snap = Path(args.snapshot) if args.snapshot else None
    if not snap:
        snaps = sorted(p for p in (ROOT / "snapshots").glob("epbc-*") if p.is_dir())
        if not snaps:
            sys.exit("No epbc-* snapshot found. Run scan_epbc.py first.")
        snap = snaps[-1]
    print(f"[snapshot] {snap}")

    programs = json.loads((snap / "programs.json").read_text(encoding="utf-8"))
    institutions = json.loads((snap / "institutions.json").read_text(encoding="utf-8"))

    # campus_guid -> {lat,lng,city,street,school,inst_guid}
    campus_by_guid = {}
    inst_name = {}
    for inst in institutions:
        ig = inst.get("guid")
        inst_name[ig] = inst.get("name")
        for c in inst.get("campuses") or []:
            if c.get("guid") and c.get("lat") is not None and c.get("lng") is not None:
                campus_by_guid[c["guid"]] = {
                    "lat": c["lat"], "lng": c["lng"], "city": c.get("city"),
                    "street": c.get("street"), "school": inst.get("name"), "inst_guid": ig,
                }

    # accumulate markers: (inst_guid, campus_guid) -> marker w/ programs[]
    markers = {}            # key -> {seg-agnostic marker}; programs hold their own seg
    seg_label = {k: v[0] for k, v in SEGMENTS.items()}
    stats = {"total": len(programs), "mapped": 0, "unmapped": 0, "non_career": 0, "no_campus": 0, "with_tuition": 0}

    # offered[seg][(inst,campus)] = marker
    offered = {}
    for p in programs:
        # classify on the program TITLE only — program_types carries delivery tags
        # like "Continuing Education programs" that would falsely match the bare
        # "education" keyword and dump unrelated programs into the ECE segment.
        seg = assign(p.get("program") or "")
        if seg == "UNMAPPED":
            stats["unmapped"] += 1
            continue
        # only sub-baccalaureate career credentials compete with private colleges
        if not is_career_tier(p.get("credentials")):
            stats["non_career"] += 1
            continue
        stats["mapped"] += 1
        dom, intl = parse_tuition(p.get("tuition"))
        if dom is not None:
            stats["with_tuition"] += 1
        prog_entry = {
            "program": p.get("program"),
            "domestic": dom,
            "intl": intl,
            "status": "Public",
        }
        cguids = p.get("campus_guids") or []
        # fall back to all of the institution's campuses if the program lists none
        if not cguids:
            cguids = [c.get("guid") for c in next(
                (i.get("campuses") or [] for i in institutions if i.get("guid") == p.get("institution_guid")), [])
                if c.get("guid")]
        placed = False
        for cg in cguids:
            camp = campus_by_guid.get(cg)
            if not camp:
                continue
            placed = True
            seg_bucket = offered.setdefault(seg, {})
            key = (camp["inst_guid"], cg)
            mk = seg_bucket.get(key)
            if not mk:
                mk = seg_bucket[key] = {
                    "school": camp["school"],
                    "institutionNum": camp["inst_guid"],
                    "city": camp["city"], "street": camp["street"],
                    "lat": camp["lat"], "lng": camp["lng"],
                    "isPublic": True, "programs": [],
                }
            if not any(x["program"] == prog_entry["program"] for x in mk["programs"]):
                mk["programs"].append(prog_entry)
        if not placed:
            stats["no_campus"] += 1

    # finalize byCategory + categories
    by_category = {}
    categories = []
    schools = {}
    for seg, bucket in offered.items():
        camps = list(bucket.values())
        for mk in camps:
            mk["medianDomestic"] = median([x["domestic"] for x in mk["programs"]])
            mk["medianIntl"] = median([x["intl"] for x in mk["programs"]])
            schools[mk["institutionNum"]] = mk["school"]
        by_category[seg] = {"label": seg_label.get(seg, seg), "campuses": camps}
        prog_pairs = {(mk["institutionNum"], pr["program"]) for mk in camps for pr in mk["programs"]}
        categories.append({
            "id": seg, "label": seg_label.get(seg, seg),
            "schoolCount": len({mk["institutionNum"] for mk in camps}),
            "programCount": len(prog_pairs), "campusCount": len(camps),
        })
    categories.sort(key=lambda c: -c["programCount"])

    # ── FULL footprint (Institute-mode "look up a college") ──────────────────
    # Unlike byCategory, this keeps EVERY program/credential tier (incl. degrees)
    # so a public college's complete offering is visible when looked up directly.
    # It is footprint-only — it never feeds the competitor medians.
    foot = {}   # inst_guid -> {name, campuses: {campus_guid: {...}}}
    for p in programs:
        dom, intl = parse_tuition(p.get("tuition"))
        entry = {
            "program": p.get("program"),
            "domestic": dom, "intl": intl,
            "credential": p.get("credentials") or None,
        }
        cguids = p.get("campus_guids") or []
        if not cguids:
            cguids = [c.get("guid") for c in next(
                (i.get("campuses") or [] for i in institutions if i.get("guid") == p.get("institution_guid")), [])
                if c.get("guid")]
        for cg in cguids:
            camp = campus_by_guid.get(cg)
            if not camp:
                continue
            inst = foot.setdefault(camp["inst_guid"], {"name": camp["school"], "campuses": {}})
            cm = inst["campuses"].setdefault(cg, {
                "institutionNum": camp["inst_guid"], "school": camp["school"],
                "city": camp["city"], "street": camp["street"],
                "lat": camp["lat"], "lng": camp["lng"], "isPublic": True, "programs": [],
            })
            if not any(x["program"] == entry["program"] for x in cm["programs"]):
                cm["programs"].append(entry)

    by_institution = {}
    foot_schools = []
    for guid, inst in foot.items():
        camps = list(inst["campuses"].values())
        for cm in camps:
            cm["medianDomestic"] = median([x["domestic"] for x in cm["programs"]])
        by_institution[guid] = {"name": inst["name"], "isPublic": True, "campuses": camps}
        foot_schools.append({
            "id": guid, "name": inst["name"], "isPublic": True,
            "cities": sorted({cm["city"] for cm in camps if cm.get("city")}),
            "programCount": len({pr["program"] for cm in camps for pr in cm["programs"]}),
            "campusCount": len(camps),
        })
    foot_schools.sort(key=lambda s: s["name"])

    out = {
        "generatedAt": snap.name.replace("epbc-", ""),
        "source": "EducationPlannerBC (public post-secondary)",
        # picker list = ALL public institutions (full footprint), not just those
        # with a career-tier competing program
        "schools": foot_schools,
        "categories": categories,
        "byCategory": by_category,
        "byInstitution": by_institution,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    total_markers = sum(len(c["campuses"]) for c in by_category.values())
    print(f"[done] {len(schools)} public institutions, {len(categories)} segments, "
          f"{total_markers} campus markers -> {OUT.relative_to(LEARNLYNK)}")
    print(f"  classified {stats['mapped']}/{stats['total']} career-relevant "
          f"(dropped {stats['unmapped']} off-segment, {stats['non_career']} degree/grad tier, "
          f"{stats['no_campus']} no-campus), {stats['with_tuition']} with parseable tuition")
    for c in categories[:8]:
        print(f"  [{c['programCount']:>4}] {c['label']} — {c['schoolCount']} schools, {c['campusCount']} markers")


if __name__ == "__main__":
    main()
