# scripts/ — the scan + diff engine

The Tracker stores a **dated snapshot of the BC PTIRU world every week** and the
newsletter is the **diff between two snapshots**. The pieces:

| Stage | Script | Status | What it does |
|-------|--------|--------|--------------|
| 1. Scan PTIRU | `scan.py` | **DONE** | Pull PTIRU (institution-load → details → program-search → tuition). Write JSON to `snapshots/<today>/`. |
| 2. Load | `load_supabase.py` | **DONE** | Load a folder of JSON pulls into the **Supabase** DB as one dated snapshot. |
| 2b. Segments | `load_segments.py` | **DONE** | Load the segment taxonomy + derive institution→segment links. |
| 3. Diff | `diff.py` | **DONE** | Compare two snapshots → material, director-safe change list. |
| 3b. News scan | `scan_news.py` | **DONE** | Free Google-News RSS per segment → `news_items`. |
| 3c. Site scan | `scan_sites.py` | **DONE** | Plain-HTTP homepage hash per active school → `site_snapshots` + change flags. |
| 3d. Rule scan | `scan_rules.py` | **DONE** | Hash a fixed list of govt/PTIRU rule pages → `rule_snapshots` + change flags (global section). |
| 4. Draft | `draft.py` | TO BUILD | Assemble per-segment newsletter (PTIRU diff + segment news + competitor changes) via Claude. |
| 5. Orchestrate | n8n | TO BUILD | Saturday scan+diff+draft → Sunday approval gate → Monday lemlist send. |

Shared parsing lives in **`pti_data.py`** (HTML cleaning, the merge/join logic,
row building) so every loader produces identical data.

## The database

The live database is **Supabase (Postgres)**, project `gufmxxwoybmuoksgmpnx` — its
own project, kept separate from the LearnLynk product DB. Schema is applied as a
migration (also mirrored in `schema.sql` for the offline SQLite copy).

- **Connection:** `load_supabase.py` and `diff.py` read `DATABASE_URL` from a
  gitignored `.env` at the repo root. See `.env.example`. The weekly n8n job uses
  the same string from n8n's encrypted credential store.
- **Offline copy:** `build_db.py` builds a local SQLite file
  (`data/pti-tracker.db`, gitignored) for testing without touching the cloud.
  `diff.py --sqlite data/pti-tracker.db` diffs that copy. Both paths share
  `pti_data.py`, so the data is the same.
- Either way it's a **build artifact** — regenerable any time from the committed
  JSON in `data/baseline-2026-06/` (the source of truth).

**Tables** (all keyed back to a `snapshots` row via `snapshot_date`):

- `institutions` — the **full BC registry**, one row per **campus location**
  (~1,859). `location_id` is the unique key; `institution_num` ("ID-XXXXX") is the
  join key (repeats across an institution's campuses). Enrichment columns
  (email, phone, website, cert_expiry, program_count) are filled only for the
  ~290 active-certified institutions (`is_active_certified = 1`).
- `programs` — one row per program offered (~2,801), with domestic/intl tuition.
- `enforcement` — one row per public enforcement action.
- `tech_signals` — **INTERNAL TARGETING ONLY.** CRM/SIS/competitor detection.
  Never put this in a director-facing email (homepage pixels cause false
  positives — confirmed HubSpot pixels on Moodle-running schools).

### Segment layer (market competitor mapping)

Competition is **program-to-program**, not institute-to-institute. A school with
70 programs competes in many markets at once. We group the ~300 messy PTIRU
program-field labels into ~24 curated **segments** (Fashion, Beauty, Aviation,
Trades, …). A school belongs to **every** segment its programs touch.

- `segments` — the curated markets (+ a Google-News query per segment).
- `cip_segment_map` — program-field label → segment. Drafted by `segmentize.py`
  (keyword rules, unsure ones flagged), reviewed by hand in the CSV.
- `institution_segments` — derived per snapshot: which segments each school
  teaches + program count in each.

**A director's competitors = other schools sharing a segment with them.** No
separate "competitor" table — it's a query. (Don't confuse this market-competitor
concept with `tech_signals.competitors`, which is the *software vendor* a school
runs — internal sales intel only.)

The editable taxonomy lives in `data/segments/segments.csv` and
`data/segments/cip_segment_map.csv` (git-tracked — correct them anytime, then
re-run `load_segments.py`).

## Usage

```bash
# --- Supabase (live) ---
# Load / refresh the baseline snapshot (2026-06):
python scripts/load_supabase.py

# Load a weekly scan that scan.py wrote to snapshots/2026-06-14/:
python scripts/load_supabase.py --source snapshots/2026-06-14 --date 2026-06-14

# See what changed between two snapshots (the newsletter raw material):
python scripts/diff.py --from 2026-06 --to 2026-06-14 --json changes.json

# --- Offline SQLite (testing) ---
python scripts/build_db.py                                  # baseline -> data/pti-tracker.db
python scripts/diff.py --from 2026-06 --to 2026-06-14 --sqlite data/pti-tracker.db
```

Both loaders are idempotent — re-running for the same `--date` replaces that
snapshot's rows (the snapshot DELETE cascades to child tables). They find dataset
files by suffix (`*registry-raw.json`, `*tuition-raw.json`, …), so weekly scans
only need to reuse the same suffixes.

## Weekly PTIRU scan (`scan.py`)

All five PTIRU endpoints are **plain HTTP JSON** — no Playwright/browser needed
(the handover overestimated this). `scan.py` pulls them and writes a dated
snapshot of `bc-pti-*-raw.json` files matching the baseline shapes, so the
loaders pick them up automatically.

```bash
python scripts/scan.py                       # full weekly scan -> snapshots/<today>/
python scripts/scan.py --limit 3             # enrich only 3 institutions (testing)
python scripts/scan.py --skip-tuition        # skip the slow per-program tuition pull
# then load + diff against the previous snapshot:
python scripts/load_supabase.py --source snapshots/2026-06-18 --date 2026-06-18
python scripts/diff.py --from 2026-06 --to 2026-06-18
```

The slow part is tuition (one request per program). The scan is polite (small
thread pool, delay, retry/backoff on 429/5xx). Contacts, enforcement (`#history`),
and tuition are parsed from the detail endpoints' HTML.

## Scanners

```bash
python scripts/scan_news.py                      # industry news, all segments (Supabase)
python scripts/scan_news.py --segment fashion --days 30
python scripts/scan_sites.py --segment fashion   # homepage hashes for a segment's schools
python scripts/scan_sites.py                      # all active schools
python scripts/scan_sites.py --diff 2026-06-04 2026-06-11   # whose homepage changed
```

- **News** (`news_items`): free Google-News RSS using each segment's `news_query`,
  filtered to a recency window (`when:Nd`). De-duped per segment. Clean and
  newsletter-ready.
- **Sites** (`site_snapshots`): plain HTTP, hashes visible text, threaded.
  A changed hash between two scans is a **low-confidence internal signal** ("go
  look") — never auto-newsletter copy. Authoritative facts come from the PTIRU
  diff. Sites that block bots (e.g. HTTP 429) are recorded as error rows, not
  crashes. **No Firecrawl.**
- **Rule pages** (`scan_rules.py` → `rule_snapshots`): hashes a fixed, editable
  watch list (`data/rule-sources.csv`) of govt/PTIRU policy/legislation/forms
  pages. A changed hash = a possible **regulatory update affecting every
  subscriber** (the newsletter's global section). High-signal but verify the
  wording before publishing. Catches new amendments/forms/notices posted to a
  page; does **not** see edits inside linked PDFs (a future enhancement).

```bash
python scripts/scan_rules.py                         # load watch list + scan
python scripts/scan_rules.py --diff 2026-06-11 2026-06-18   # which rule pages changed
```

## Diff change types

**Director-safe** (verifiable PTIRU facts — newsletter-eligible): `new_institution`,
`removed_institution`, `cert_type_change`, `cert_status_change`,
`enforcement_action`, `new_program`, `removed_program`, `tuition_change`,
`program_count_change`. Institution-level changes that hit every campus of a
multi-site school are collapsed into one line ("across N campuses").

**Internal-only** (never director-facing): tech-stack/CRM changes.

ACCURACY RULE: only verifiable PTIRU facts + clear website changes in
director-facing output. NEVER a tech-stack/CRM claim. See CLAUDE.md §1.
