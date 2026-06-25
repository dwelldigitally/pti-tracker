#!/usr/bin/env python3
"""EducationPlannerBC scraper — PUBLIC post-secondary institutions, their
programs, tuition, credentials, and campuses.

Mirrors the PTIRU scan pattern (scan.py) but targets the public-sector source:
EducationPlannerBC (Next.js app backed by clean JSON APIs — no HTML scraping).

Data source map (reverse-engineered 2026-06-24):
  buildId        : "buildId":"..." in any page's __NEXT_DATA__ (changes per deploy)
  enumerate progs: GET /_next/data/{build}/search/search-results.json?page=N
                   -> searchResults.results[] (20/page); each carries
                      institution{epbcID,title,slug,isPublic}, slug, credentials, campuses
  program+tuition: GET /_next/data/{build}/institutions/{slug}/{guid}/programs/{progSlug}.json
                   -> dehydratedState query 'program-costs' (Tuition Fees value+range),
                      'program-info', 'program-credentials'
  campuses       : GET /api/epbc/campuses-api/institutions/{guid}/campuses

Resumable: every program-detail + campus response is cached under cache/ so a
re-run skips fetched programs. Polite rate limit between requests.

Usage:
  python scripts/scan_epbc.py                 # all PUBLIC institutions + programs + tuition
  python scripts/scan_epbc.py --include-private
  python scripts/scan_epbc.py --institution 539E2475-0215-44C3-A4D0-EA806CF9AB9F   # one inst (test)
  python scripts/scan_epbc.py --max-pages 3 --no-tuition   # quick enumerate-only smoke test

Output: snapshots/epbc-<YYYY-MM-DD>/{institutions.json, programs.json, programs.csv}
"""
import argparse, csv, json, re, sys, time, urllib.request, urllib.error, urllib.parse
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://www.educationplannerbc.ca"
UA = "Mozilla/5.0 (compatible; LearnLynk-EPBC-scan/1.0; +https://learnlynk.ca)"
SLEEP = 0.35  # polite delay between requests (seconds)


def get(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                return None
            if i == tries - 1:
                print(f"  ! HTTP {e.code} {url}", file=sys.stderr); return None
        except Exception as e:
            if i == tries - 1:
                print(f"  ! {e} {url}", file=sys.stderr); return None
        time.sleep(1.5 * (i + 1))
    return None


def get_json(url, tries=3):
    txt = get(url, tries)
    if txt is None:
        return None
    try:
        return json.loads(txt)
    except Exception:
        return None


def fetch_build_id():
    html = get(f"{BASE}/search")
    m = re.search(r'"buildId":"([^"]+)"', html or "")
    if not m:
        sys.exit("Could not find buildId — site structure changed. Re-run recon.")
    return m.group(1)


# ---- enumerate all programs via the search-results pages -------------------
def iter_programs(build, max_pages=None):
    url1 = f"{BASE}/_next/data/{build}/search/search-results.json?page=1"
    first = get_json(url1)
    if not first:
        sys.exit("search-results page 1 failed.")
    sr = first["pageProps"]["searchResults"]
    page_count = sr["pageCount"]
    total = sr["resultCount"]
    if max_pages:
        page_count = min(page_count, max_pages)
    print(f"[enumerate] {total} programs across {sr['pageCount']} pages "
          f"(fetching {page_count})")
    for r in sr["results"]:
        yield r
    for p in range(2, page_count + 1):
        time.sleep(SLEEP)
        d = get_json(f"{BASE}/_next/data/{build}/search/search-results.json?page={p}")
        if not d:
            continue
        for r in d["pageProps"]["searchResults"]["results"]:
            yield r
        if p % 20 == 0:
            print(f"  …page {p}/{page_count}")


# ---- program detail -> tuition ---------------------------------------------
def tuition_from_costs(costs):
    """Pull the Tuition Fees value (+range) out of the program-costs structure."""
    out = {"tuition": None, "tuition_range": None, "application_fee": None}
    for grp in costs or []:
        for ct in grp.get("costTypes", []):
            code = (ct.get("CostTypeCode") or "").lower()
            val = (ct.get("value") or "").strip()
            rng = ct.get("valueRange") or []
            if "tuition" in code:
                out["tuition"] = val or None
                out["tuition_range"] = (rng[0] if rng else None)
            elif "application" in code:
                out["application_fee"] = val or None
    return out


def program_detail(build, inst_slug, inst_guid, prog_slug, cache):
    # Some EPBC slugs carry a leading/trailing space (data-entry error) which
    # urllib rejects as a control char in the URL. Strip + percent-encode so the
    # request is well-formed; the path segment must keep '/' literal.
    prog_slug = (prog_slug or "").strip()
    if not prog_slug:
        return {}
    cf = cache / f"prog_{prog_slug}.json"
    enc = urllib.parse.quote(prog_slug, safe="")
    if cf.exists():
        d = json.loads(cf.read_text(encoding="utf-8"))
    else:
        url = (f"{BASE}/_next/data/{build}/institutions/{inst_slug}/{inst_guid}"
               f"/programs/{enc}.json?slug={inst_slug}&id={inst_guid}&programSlug={enc}")
        d = get_json(url)
        time.sleep(SLEEP)
        if d:
            cf.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    if not d:
        return {}
    queries = {tuple(q["queryKey"]) if isinstance(q["queryKey"], list) else (q["queryKey"],):
               q["state"]["data"] for q in d.get("pageProps", {}).get("dehydratedState", {}).get("queries", [])}

    def q(name):
        for k, v in queries.items():
            if k and k[0] == name:
                return v
        return None

    info = q("program-info") or {}
    costs = q("program-costs")
    creds = q("program-credentials") or []
    out = {
        "name": (info.get("progInfoName") or {}).get("name"),
        "types": [t.get("description") or t.get("code") for t in info.get("types", [])],
        "credentials": [c.get("credentialTypeDescription") for c in creds],
        "bc_ministry_approved": any(c.get("isBCMinistryApproved") for c in creds),
    }
    out.update(tuition_from_costs(costs))
    return out


def _campus_address(c):
    """Pull the physical address (with lat/lng) out of a raw campus record.
    EPBC ships full coordinates, so the map needs no separate geocoding."""
    addrs = c.get("addresses") or []
    phys = next((a for a in addrs if (a.get("addressTypeCode") or a.get("type")) == "PHYSICAL"), None)
    a = phys or (addrs[0] if addrs else {})
    def num(v):
        try:
            return round(float(v), 6)
        except (TypeError, ValueError):
            return None
    line = ", ".join(p for p in [a.get("line1"), a.get("line2")] if p)
    return {
        "guid": c.get("campusGUID"),
        "name": c.get("campusName"),
        "district": c.get("district"),
        "city": a.get("city"),
        "street": line or None,
        "postal": a.get("postalCode"),
        "lat": num(a.get("latitude")),
        "lng": num(a.get("longitude")),
    }


def fetch_campuses(inst_guid, cache):
    cf = cache / f"campus_{inst_guid}.json"
    if cf.exists():
        d = json.loads(cf.read_text(encoding="utf-8"))
    else:
        d = get_json(f"{BASE}/api/epbc/campuses-api/institutions/{inst_guid}/campuses")
        time.sleep(SLEEP)
        d = d or []
        cf.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    return [_campus_address(c) for c in d]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--include-private", action="store_true", help="also scrape private institutions")
    ap.add_argument("--institution", help="limit to one institution GUID (testing)")
    ap.add_argument("--max-pages", type=int, help="cap enumeration pages (testing)")
    ap.add_argument("--no-tuition", action="store_true", help="skip per-program tuition fetch (enumerate only)")
    args = ap.parse_args()

    out_dir = ROOT / "snapshots" / f"epbc-{date.today().isoformat()}"
    cache = out_dir / "cache"
    cache.mkdir(parents=True, exist_ok=True)

    build = fetch_build_id()
    print(f"[build] {build}")

    institutions = {}   # guid -> {name, slug, isPublic}
    programs = []        # flat rows
    for r in iter_programs(build, args.max_pages):
        inst = r.get("institution") or {}
        guid = inst.get("epbcID")
        if not guid:
            continue
        if not args.include_private and not inst.get("isPublic"):
            continue
        if args.institution and guid != args.institution:
            continue
        institutions.setdefault(guid, {
            "guid": guid, "name": inst.get("title"), "slug": inst.get("slug"),
            "isPublic": inst.get("isPublic"),
        })
        programs.append({
            "institution_guid": guid,
            "institution": inst.get("title"),
            "program_guid": r.get("guid"),
            "program": (r.get("title") or "").strip(),
            "slug": (r.get("slug") or "").strip(),
            "credentials": "; ".join(c.get("description", "") for c in r.get("credentials", [])),
            "learning_methods": "; ".join(m.get("type", "") for m in r.get("learningMethodOptions", [])),
            # which campus(es) offer this program — needed to plot tuition at the
            # right point on the map (a program is institution-scoped in EPBC but
            # delivered at specific campuses).
            "campus_guids": [c.get("guid") for c in (r.get("campuses") or []) if c.get("guid")],
            "url": f"{BASE}/institutions/{inst.get('slug')}/{guid}/programs/{(r.get('slug') or '').strip()}",
        })

    print(f"[enumerate] kept {len(programs)} programs across {len(institutions)} institutions")

    # campuses per institution
    for guid, inst in institutions.items():
        inst["campuses"] = fetch_campuses(guid, cache)
    print(f"[campuses] fetched for {len(institutions)} institutions")

    # tuition per program
    if not args.no_tuition:
        slug_by_guid = {g: i["slug"] for g, i in institutions.items()}
        for i, p in enumerate(programs, 1):
            det = program_detail(build, slug_by_guid[p["institution_guid"]],
                                 p["institution_guid"], p["slug"], cache)
            p["tuition"] = det.get("tuition")
            p["tuition_range"] = det.get("tuition_range")
            p["application_fee"] = det.get("application_fee")
            p["program_types"] = "; ".join(det.get("types") or [])
            p["bc_ministry_approved"] = det.get("bc_ministry_approved")
            # prefer the clean credential text from program detail over the
            # search-list field (which carries mojibake apostrophes)
            clean = [c for c in (det.get("credentials") or []) if c]
            if clean:
                p["credentials"] = "; ".join(clean)
            if i % 50 == 0:
                print(f"  …tuition {i}/{len(programs)}")

    # write outputs
    (out_dir / "institutions.json").write_text(
        json.dumps(list(institutions.values()), ensure_ascii=False, indent=1), encoding="utf-8")
    (out_dir / "programs.json").write_text(
        json.dumps(programs, ensure_ascii=False, indent=1), encoding="utf-8")
    cols = ["institution", "program", "credentials", "tuition", "tuition_range",
            "application_fee", "program_types", "learning_methods", "bc_ministry_approved",
            "institution_guid", "program_guid", "slug", "url"]
    with (out_dir / "programs.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(programs)

    with_tuition = sum(1 for p in programs if p.get("tuition"))
    print(f"\n[done] {len(institutions)} institutions, {len(programs)} programs "
          f"({with_tuition} with tuition) -> {out_dir.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
