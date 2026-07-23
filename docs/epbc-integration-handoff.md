# EPBC (public institutions) → free tools — integration handoff

State capture before compaction, 2026-06-24. Goal: add BC **public** post-secondary
institutions (universities, public colleges, institutes) to the LearnLynk free
tools (competitor map + expansion planner). Decision made: tools first; the
"BC Private College Intelligence" brief stays **private-college recipients only**
(public institutions are tracked as competitors in the data, never added as subscribers).

## Scraper — DONE & VALIDATED
`pti-tracker/scripts/scan_epbc.py` — pulls public institutions + programs + tuition + campuses
from EducationPlannerBC (clean JSON APIs, no HTML scraping). Resumable (caches every
program/campus under the snapshot's `cache/`), rate-limited (0.35s).

Run:
- `python scripts/scan_epbc.py`                       # all PUBLIC institutions + tuition
- `python scripts/scan_epbc.py --include-private`     # + private
- `python scripts/scan_epbc.py --max-pages 2`         # quick smoke test
Output: `snapshots/epbc-<date>/{institutions.json, programs.json, programs.csv}`
**Status at compaction:** full run executing in background (tracked task `bbzgrrvue`,
~720/4000 programs cached). CSV/JSON written only at the END of the run. Re-check the
snapshot dir for final totals; if interrupted, just re-run (resumes from cache).

## EPBC API map (reverse-engineered — the valuable recon)
- **buildId**: regex `"buildId":"([^"]+)"` from any page (changes per deploy; fetch fresh).
- **Enumerate all programs** (paginated, 20/page, ~4146 total / 208 pages):
  `GET /_next/data/{build}/search/search-results.json?page=N`
  → `searchResults.results[]`; each item: `guid, title, slug, types, credentials[],
     institution{epbcID, title, slug, isPublic}, campuses[{guid}], learningMethodOptions`.
  `isPublic` flag separates public vs private. No keyword = ALL programs.
- **Program detail + TUITION**:
  `GET /_next/data/{build}/institutions/{instSlug}/{instGUID}/programs/{progSlug}.json?slug=&id=&programSlug=`
  → `pageProps.dehydratedState.queries[]` keyed by name. `program-costs` =
     array of {costGroupCode, costTypes:[{CostTypeCode:"Tuition Fees", value:"$2,400 total",
     valueRange:["$2,000 - $3,000"]}, {CostTypeCode:"Application Fee", ...}]}.
     `program-info` = name/code/types. `program-credentials` = clean credential text.
- **Campuses**: `GET /api/epbc/campuses-api/institutions/{instGUID}/campuses`
  → [{campusName, district, campusDescription}].
- **Taxonomies**: `GET /api/epbc/proginfo-api/{credential-types, length-types, area-of-study-types, proginfo-types}`.
- ~25 public institutions (UBC, SFU, UVic, BCIT, Camosun, Douglas, Langara, KPU, VCC,
  TRU, UFV, Okanagan, Selkirk, etc.). Tuition coverage in 2-page test was 31/40 (77%).

## UX plan for adding public to the free tools (agreed direction)
Four principles: (1) distinguish public vs private at a glance; (2) user can filter;
(3) only surface *competing* programs (existing program-match logic handles this —
a public PhD never shows for an HCA provider); (4) **NEVER blend tuition into one median**.

Competitor map:
- Markers + result rows: private = brand-green (current); public = distinct color (slate/navy)
  **+ a "Public" text badge** (color alone is not accessible). Legend.
- Filter: segmented `All · Private only · Public only` (default **All** = honest full field).
- Tuition: show **two separate medians** ("Private median" / "Public median"), never one
  combined number (public is subsidized → blended median would falsely tell a private
  college they're overpriced). Tag public figures "public · subsidized".
- Source note: "Public via EducationPlannerBC; private via the PTIRU registry."

Expansion planner:
- Public campuses/programs count as **supply** (saturation is honest), shown in the
  distinct public color; same include/exclude toggle; keep public/private split in popups.

Implementation order: competitor map first — start with public/private distinction +
the separate-medians fix (highest value/risk), then the toggle. Use ui-ux-pro-max pass.
Data wiring: merge EPBC output into the competitor-map/expansion datasets with an
`isPublic` flag (see `build-competitor-map-data.js` / `build-expansion-data.js` in
pti-tracker/scripts; the learnlynk tool data lives under public/website/tools/*).

## Newsletter launch — DONE & LIVE (context, not active work)
- learnlynk.ca/intelligence: green re-skin live, native to site; navy brief mock is the only
  intentional off-palette island (it depicts the email). In the menu (Free tools dropdown,
  mobile, footer).
- Signup form: searchable college dropdown (colleges.json, 290 PTIRU colleges) → institution_num,
  work-email gate, honeypot. Backend `newsletter-signup` edge fn deployed on project
  `gufmxxwoybmuoksgmpnx` (verified live). Sends welcome email + owner notify via Resend
  (only if RESEND_API_KEY secret set — confirm).
- LinkedIn launch kit: `learnlynk/outputs/linkedin/tushar-intelligence-launch-READY-2026-06-24.md`
  (launch-energy caption + first comment) + graphic at `outputs/creatives/intelligence-linkedin-1200x1500.png`
  (also in Downloads). Tushar personal channel.
- Open: `SUPABASE_DB_URL` GitHub secret was DELETED to keep migrations from auto-applying on
  marketing deploys — re-add only when deliberately applying the pending auth-backbone migrations.
- Standing security TODO: rotate exposed creds (Supabase DB pw AT2NbCDESyS19vJP, DataForSEO
  summitview/wcc logins). DataForSEO base64 was handed to user for another session.
