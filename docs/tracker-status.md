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

## REMAINING before first send  — DONE 2026-06-24 (see update below)

---

## UPDATE 2026-06-24 — launched, with a Microsoft deliverability finding

### Big change: plain personal format (deliverability)
The designed HTML newsletter junks on Microsoft 365 (≈43% of domains, but ≈75% of
sendable *recipients* — the big multi-contact schools are on Microsoft). Root cause
is NOT format/auth (SPF+DKIM+DMARC all pass on both paths) — it's that lemwarm warmed
the **Google** path while we send via **Resend/Amazon SES**, and Microsoft distrusts
cold SES. New **plain personal format** (`scripts/render_plain.py`): reads like a note
from Tushar — no banner/logo/buttons, system font, 2 links (tools + unsubscribe), real
text/plain part, from `Tushar Malhotra <tushar@learnlynk.ca>`. Confirmed: **Gmail →
Primary**. This is now the send format (`send.py --plain`, `send_gmail.py`).

### New sending controls (scripts/send.py)
- `--plain` plain format · `--provider` / `--exclude-provider` (google/microsoft/other,
  via `data/domain-providers.json`) · `--one-per-school` (dedupes ACROSS batches via the
  sent-log) · `--limit` staged · `--resend` ignore sent-log.
- **Sent-log** `data/sent/<date>.json` — never double-send in a day; resets daily.
- **`send_gmail.py`** — sends via the warmed Google Workspace mailbox (App Password in
  `.env`: GMAIL_USER/GMAIL_APP_PASSWORD) for Microsoft schools. `--exclude-domain` skips
  burned domains (wcc.ca).

### Tracking (live)
- Supabase `email_events` table + **`resend-webhook`** Edge Function (secret set, Svix
  verified) log delivered/bounced/complained for Resend sends.
- `scripts/email_stats.py` summarizes. `scripts/sync_bounces.py` marks hard bounces
  `status='bounced'` (draft.py now excludes 'unsubscribed' AND 'bounced').
- NOTE: Gmail-path bounces come back to `tushar@learnlynk.ca` inbox, NOT the webhook.

### QA gate (`scripts/qa_briefs.py`) — run before every send
Blocks self-as-competitor, phantom segments, absurd tuition, junk names, render
artifacts. Last run: 188 briefs, 0 errors. Also: `display_first_name()` recovers a name
from the email local part (vandana@→Vandana, skips info@/admin@); Canada news filter
drops foreign headlines (Miami/India/US) keeping ambiguous-Canadian (London Ont.).
Content rebalanced: ALL competitor moves shown, news cut to 2 (was flooding 58 vs 11).

### Sends so far (2026-06-24)
- **34 non-Microsoft schools** sent (one contact each, plain via Resend) — confirmed
  inboxing on Google. Webhook: 15+ delivered, 1 hard bounce (jomir.u@etoncollege.ca,
  marked bounced), 1 soft (jason.botelho@canadianctb.ca).
- **5 fresh Microsoft schools** sent via Google Workspace as a live deliverability test
  (Brighton, College for Arts & Tech, CDI, Cambria, CCAB). wcc.ca excluded (burned by
  ~6 test sends — Microsoft junks it tenant-wide now; not a valid test domain).
- ~5 schools got 2 emails today before the cross-batch one-per-school fix (Arbutus,
  Blanche Macdonald, Excel, Eton, Ashton) — harmless, fixed now.

### REMAINING
1. **Read the Microsoft test signal** (next ~24h): replies/unsubscribes = inboxed;
   bounce-backs in tushar@learnlynk.ca = dead. Can't see junk folders directly.
2. If the 5 land well → send the **remaining ~19 Microsoft schools** via
   `send_gmail.py --send --provider microsoft --one-per-school --exclude-domain wcc.ca`.
   If they junk → rethink Microsoft (warm SES, or build engagement first).
3. Optional: Google Postmaster Tools (postmaster.google.com, sign in as
   tushar@learnlynk.ca, add learnlynk.ca) for Gmail reputation/spam-rate.
4. Weekly cadence still the model: scan → diff → draft → QA → send only ≥3-change briefs.

---

## UPDATE 2026-07-08 — weekly issue sent

### Run result
- Ran `scripts/run_weekly.py --date 2026-07-08` with UTF-8 console output enabled on Windows.
- New PTIRU snapshot loaded: `2026-07-08`, diffed against `2026-06-23`.
- Diff found **83 material changes**; `diff.py` also suppressed 12 implausible tuition changes above the 30% guardrail.
- Draft assembled **294 payloads**: **191 sendable**, **103 too thin** under the >=3-change threshold.
- QA gate: `scripts/qa_briefs.py` checked **191 sendable briefs across 53 schools**, with **0 errors** and **0 warnings**.

### Send split
- Initial conservative pass sent one contact per school, then the run was expanded to all sendable contacts because the operating rule is the >=3 genuine-change threshold, not one-contact-per-school.
- Sent all remaining non-Microsoft contacts via Resend with `send.py --plain --send --exclude-provider microsoft`.
- Sent all remaining Microsoft contacts via Google Workspace with `send_gmail.py --send --provider microsoft`.
- Final sent-log count for `data/sent/2026-07-08.json`: **191 contacts**, matching all sendable payloads.
- WCC was included in the expanded Microsoft/Gmail pass: **14 `@wcc.ca` contacts** logged.

### Post-send cleanup
- Ran `scripts/email_stats.py`: early Resend webhook showed delivered events and bounce events.
- Ran `scripts/sync_bounces.py`: marked hard-bounced subscriber rows so future drafts exclude them.

## Phase 2 (post-launch)
- Evergreen modules: tuition benchmark ("where you rank") + renewal watch — so quiet-but-good-fit schools still get value. (Pure queries; data exists: tuition + cert_expiry.)
- Niche-segment intel ESL/hospitality want (IRCC/study-permit/PAL caps, Languages Canada) — bigger build.
- Monthly "roundup" for schools that didn't hit the weekly bar.
- Coverage: ~173 active schools have no verified contact (enrichment).
- Batch the N+1 queries in draft.py (per-recipient assembly is slow ~minutes for 296).
- Set a real UNSUBSCRIBE_SECRET (GitHub secret + Supabase function env), rotate keys pasted in chat.
