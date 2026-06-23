# PTI Tracker — build status & next steps (as of 2026-06-23)

Snapshot of where the weekly newsletter engine stands, so work can resume after context compaction. The full pipeline is built, tested on real data, and validated by a recipient-persona test.

## Infrastructure (all live)
- **Supabase** project `gufmxxwoybmuoksgmpnx` (its own project, NOT the LearnLynk product DB). Tables: snapshots, institutions, programs, program_locations, campuses, enforcement, tech_signals, segments, cip_segment_map, institution_segments, news_items, rule_sources, rule_snapshots, subscribers, + tuition-benchmark/lead tables from another session.
- **DB connection:** `.env` `DATABASE_URL` = IPv4 **pooler** (`aws-1-ca-central-1.pooler.supabase.com`), password rotated to `AT2NbCDESyS19vJP`. Same value in GitHub repo secret. (Direct `db.*.supabase.co` host is IPv6-only — won't work from GitHub Actions.)
- **Resend** for sending. Domain **`learnlynk.ca` is VERIFIED**. From = `news@learnlynk.ca`, Reply-To = `tushar@learnlynk.ca`. `RESEND_API_KEY` in `.env` + GitHub secret. Resend account owner email = `malhotratushar37@gmail.com`.
- **Repo:** github.com/dwelldigitally/pti-tracker (private). GitHub Actions: weekly-tracker.yml (Sat cron) + send-newsletter.yml (manual "type SEND" gate). Secrets: DATABASE_URL, RESEND_API_KEY, MAILERLITE_API_KEY.
- **Unsubscribe:** Supabase Edge Function `unsubscribe` (token-verified) updates DB then **302-redirects to `learnlynk.ca/unsubscribed`** (Supabase forces text/plain so can't render HTML itself). Token = sha256(email + UNSUBSCRIBE_SECRET)[:24], default secret `dev-secret` both sides.

## Pipeline scripts (scripts/)
scan.py (PTIRU pull, plain HTTP, per-campus) → load_supabase.py → load_segments.py → diff.py → scan_news.py / scan_rules.py / scan_sites.py → draft.py (per-recipient payloads) → render_email.py (HTML) → send.py (Resend). run_weekly.py orchestrates. pti_data.py = shared (parsing + Backend adapter for Supabase/SQLite). voice.py = marketing copy. import_subscribers.py = load contacts.

## Data state
- Snapshots loaded: `2026-06` (baseline), `2026-06-13`, `2026-06-23` (latest real pull).
- Latest real diff (2026-06-13 → 2026-06-23): ~51 material changes after cleanup.
- **Subscribers: 296** across 117 schools (verified decision-makers, status `implied`). Source: learnlynk-dev/learnlynk/sales/prospects/decision-makers-with-email.csv (verified) minus enrich-mismatches-review.csv (quarantined). raj@/karanvir@wcc.ca added manually.
- This week: **189 sendable / 107 skipped** at the ≥3-change threshold.

## Quality fixes done (validated by persona re-test — 3/3 flipped unsubscribe→keep)
- Tuition validation: suppress >30% swings (bad scrapes like $10k→$1,200).
- Dedup + segment routing: each program change appears ONCE in its true segment (via cip_segment_map). WCC 286→11. Institution-level events (enforcement/closure/campus) go to the global regulatory band once.
- Renewal churn filtered ('Certified'↔'Certified, renewing').
- Merged domestic+intl tuition into one change per program.
- Send threshold: only send when genuine changes ≥3 (MIN_GENUINE_CHANGES in draft.py). send.py skips thin briefs (--send-all overrides).
- Name cleanup ('Gbc Chris'→'Chris', strip titles). No-name hook reads clean.
- Mega-school cap (top 5 changes/market, top 6 markets, "+N more"/overflow line).
- CTA: tools-first ("See the free tools" → learnlynk.ca/tools), demo secondary (learnlynk.ca/demo). Config: data/newsletter-config.json.
- Footer "about this brief" (what/weekly/why + light LearnLynk line). Intro no longer promises "the regulator" (can be empty).
- Campus wording fixed (no blank city / duplicated name).
- Design: navy masthead, prominent "What your competitors did" section band, per-segment cards, tuition table, per-recipient logo (Google favicon), Inter font.

## Cadence model (decided)
Scan weekly; **send a director their brief only when ≥3 genuine changes** that week. Active multi-segment schools ≈ weekly; niche/quiet schools rarely (self-selects out — handles the "music schools aren't a fit" concern without a manual exclude list).

## REMAINING before first send
1. **Run full news scan** (all 24 segments) — currently only some segments have news_items, so sendable briefs may have blank news. `python scripts/scan_news.py`.
2. **Founder: host `web/unsubscribed.html` at learnlynk.ca/unsubscribed** (+ optional /unsubscribe-error). Until then unsubscribe still works (DB updates) but the confirmation page 404s.
3. **Staged first send** to warm the new domain: ~25 today → ~75 → ~150 → full. `send.py --send` (sends only sendable). Do NOT blast all at once from a cold domain.

## Phase 2 (post-launch)
- Evergreen modules: tuition benchmark ("where you rank") + renewal watch — so quiet-but-good-fit schools still get value. (Pure queries; data exists: tuition + cert_expiry.)
- Niche-segment intel ESL/hospitality want (IRCC/study-permit/PAL caps, Languages Canada) — bigger build.
- Monthly "roundup" for schools that didn't hit the weekly bar.
- Coverage: ~173 active schools have no verified contact (enrichment).
- Batch the N+1 queries in draft.py (per-recipient assembly is slow ~minutes for 296).
- Set a real UNSUBSCRIBE_SECRET (GitHub secret + Supabase function env), rotate keys pasted in chat.
