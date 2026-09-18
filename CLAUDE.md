# CLAUDE.md — PTI Tracker

A go-to-market project for **LearnLynk** (a multi-tenant CRM+SIS for BC private career colleges). Two linked workstreams live here:

1. **PTI Tracker** (the build) — an automated weekly competitive-intelligence newsletter for BC private colleges. It scans the PTIRU directory + school websites, diffs against last week, and emails each college's director what's changing in their segment. It's a value-first lead-generation engine for LearnLynk.
2. **Outbound** (in motion) — the cold email + LinkedIn campaign to land LearnLynk's first 5–7 pilots. The Tracker feeds this by warming a list.

This folder was split out of the `learnlynk` code repo so the sales/marketing data has its own home and its own git history (and can't be wiped by the main repo's git operations — see "Data safety" below).

## Communication style
- **Anti-sycophantic.** Challenge weak reasoning; don't fold under pushback; no flattery.
- **The founder (Tushar) is non-technical.** Explain in plain, everyday language. No jargon/acronyms unless asked; when a technical term is unavoidable, explain it in one plain sentence.
- Report outcomes faithfully — if something failed or is uncertain, say so.

## The product being sold (LearnLynk) — what it is, in one place
- **CRM + SIS for BC private career colleges**, purpose-built for PTIRU compliance. NOT a generic CRM with education bolted on.
- **Does:** admissions/lead management, enrolment contracts (LOA/LOO) + e-sign, payments/student ledger, student records, **attendance, grades, class sessions**, transcripts, certificates, student + instructor portals, communications, audit trail. SIS features committed for ~Sept 1, 2026 (inside the pilot window).
- **Is NOT an LMS.** Course content, assignments, and student submissions live in a learning platform. **LearnLynk integrates with Moodle/Canvas/Brightspace over LTI 1.3** (already built: SSO, provisioning, grade pass-back). Recommendation to schools: **Moodle** (free, widely used in Canada, especially smaller colleges). The institution hosts/owns Moodle; LearnLynk maintains the integration.
- **Pricing:** $5/active student/month, $200/month minimum, all-in. The pilot is free (3 months).

## CRITICAL GUARDRAILS

### 1. Accuracy discipline (this makes or breaks the Tracker)
The Tracker emails directors weekly. One wrong fact = lost credibility, permanently.
- **Only report verifiable PTIRU facts and clear website changes** — new programs, tuition changes, new campuses, cert/status changes, enforcement actions, closures.
- **NEVER report tech-stack/CRM claims in the newsletter.** Homepage tech detection has real false positives (a marketing pixel ≠ their admissions system — we confirmed HubSpot pixels on Moodle-running schools). Tech-stack data is for *internal targeting only*, never for a director-facing claim.
- The LLM draft step must: surface only material changes, cite the PTIRU field/source, never invent. Filter diff noise (a reworded homepage is not news).

### 1b. Positive-only newsletter (editorial policy, set 2026-09-17)
The newsletter publishes **positive/neutral market intelligence only** — new programs,
tuition changes, new campuses, program expansions, certification *upgrades*. It must
**NEVER publish negatives about a school**: suspensions, enforcement actions/penalties,
compliance orders, cancellations, closures, or "left the registry" exits. The industry
dislikes a gossip sheet about who got punished, and several negatives concern our own
live prospects. Enforced in `draft.py:is_negative_change()` (filters both the per-recipient
and the market-wide bands). The raw diff (`diff.py`) still records everything for internal
use — we just don't send it.

### 2. Data sources & cost rules
- **PTIRU directory = the backbone, ~free.** One JSON pull (`institution-lookup-institution-load` + per-institution `institution-details/<rowId>` + `program-search`). 80% of the value.
- **School websites = cheap.** Plain HTTP fetch + text/hash diff to detect "the programs/news page changed." **Do NOT use Firecrawl** for change-detection — it's unnecessary and expensive.
- **Google news = expensive + flaky = skip or use free Google News RSS.** Lowest value; don't build a paid news pipeline.
- Target run cost: ~$5–20/month (mostly LLM drafting). If a design pushes cost much past that, reconsider.

### 3. The snapshot + diff model (the core architecture)
PTIRU/websites only show *current state*. The Tracker stores a **dated snapshot every week** and **diffs vs the previous week** — the difference is the newsletter. Start simple: JSON snapshots in `snapshots/<date>/` + a diff script. Graduate to SQLite/Supabase only if history/trends demand it. Keep it **separate from the LearnLynk product database**.

### 4. Weekly cadence (founder-in-the-loop, otherwise automatic)
- **Saturday (auto):** scan → save snapshot → diff → draft per-segment briefs → drop for review.
- **Sunday (Tushar):** review/edit/approve.
- **Monday (auto):** send approved content via lemlist, segmented.
- This is n8n's sweet spot (scheduled trigger + approval gate + send). Self-hosted n8n is the intended runtime.

### 5. CASL (Canada anti-spam) — non-negotiable on every send
Business-to-business market intelligence to a school about its own market is generally OK under implied consent, but every email MUST include real identity, mailing address, and a working unsubscribe. Prefer driving **opt-in subscriptions** over pure cold blasting — opt-in lists convert better and are safer.

### 6. Data safety (we learned this the hard way)
The entire sales dataset was once swept into a `git stash --include-untracked` in the main repo because it was untracked. In THIS project: **commit work to git** and keep an external backup. Don't leave valuable data untracked.

## Key facts (the dataset)
- **290 active certified private institutions** in BC = the complete, authoritative universe (PTIRU is the legal registry; if a private career college exists in BC, it's here). The D7 scrape lists add ~0 net-new qualified targets — ignore them.
- **249 Designated** (the higher tier — StudentAid BC, international students, real admissions ops — the prime ICP). The Cut is Designated.
- **~71 schools run a named LearnLynk competitor** (displacement targets). Top vendors in BC: AmpEducator (9, #1), MySIS (8), CampusLogin (8), Classe365 (6), ClassTrack (5), Zoho (5), Salesforce (3), Orbund/SunRaye/Omnivox (3 each). Generic-CRM tags (HubSpot/Zoho/Salesforce) are unreliable (pixels) — verify the apply form before claiming.
- **Reference customer:** The Cut Fashion Design Academy (Vancouver, Designated, fashion) — pilot in final negotiation, targeting August go-live. Champion: Prabhjot (registrar). Owner: Liza Day. COO: Cherry Zhang. Once live, "we took a Vancouver design academy live off Classe365" is the strongest opener.

## Folder map
```
data/baseline-2026-06/   The 2026-06 baseline snapshot (PTIRU registry, contacts, programs, tuition,
                         enforcement, tech/portal/competitor scans, master workbook). DIFF AGAINST THIS.
snapshots/               Future weekly scans go here (snapshots/<YYYY-MM-DD>/). Empty for now.
scripts/                 The scan + diff engine (to build). Reuse the pull method documented in HANDOVER.
outreach/                GTM assets: 66 verified competitor-client openers (outreach-ready.csv), copy pack,
                         playbook, wave-1 decision-makers, personalize.py, n8n personalization workflows.
docs/                    Intelligence/strategy briefs + regulated-templates/ (14 official BC PTI templates).
competitors/            Gap analyses for every competitor (AmpEducator ×4, MySIS, Classe365, etc.). Source of
                         truth for "why LearnLynk beats vendor X" — used in openers and tracker positioning.
thecut/                  The Cut reference-customer materials (proposal, pilot agreement, pitch deck, emails).
HANDOVER.md              Full context, history, goals, open issues. Read this first.
```

## Workflow notes
- **Read `HANDOVER.md` first** for full context and current state.
- Generating content (openers, briefs, newsletter drafts) is done **on the founder's Claude plan** (no separate paid API needed) — Claude is the LLM.
- Reuse the existing PTIRU pull approach (Playwright against the live directory endpoints) and the existing detection scripts; don't rebuild from scratch.
- Keep the accuracy discipline above in every director-facing artifact.

---

# 🎯 SALES HQ — the single home for all sales activity (added 2026-08-06)

**This directory is now the ONE place to run sales from.** Everything that used to be split between the `learnlynk` product repo and here now lives here. Do NOT do sales work in the `learnlynk` code repo — that's the product; this is the go-to-market.

## The master database — there is only one
**`data/pti-tracker.db`** is the master. Tables: `institutions`, `people`, `programs`, `leads`, `tech_signals`, `enforcement`, `segments`, `snapshots`, and now **`outreach_activity`** (the cross-channel ledger). If anyone asks "where's the sales database", it's this file. Nothing competes with it.

## The activity ledger — log EVERY touch (the anti-memory-loss rule)
The whole reason this HQ exists: know exactly what's been sent to each institution, across every channel. That lives in the `outreach_activity` table and renders to **`sales/ACTIVITY-LEDGER.md`**.

- **Read `sales/ACTIVITY-LEDGER.md` at the start of any sales session** — it's the state of play (25 active institutions, stages, last touch, channels).
- **After ANY outreach action** (send an email, book a demo, get a reply, send a deck, LinkedIn message), log it immediately:
  ```
  python sales/ledger.py add "College Name" "Contact" <channel> <action> "what happened" YYYY-MM-DD <stage>
  ```
  channels: `newsletter lemlist gmail linkedin deck meeting phone note` ·
  actions: `sent replied opened booked demo proposal interested not_interested unsubscribed in_progress won lost` ·
  stages: `prospect engaged demo proposal pilot won dead`
- **Regenerate the report** after logging: `python sales/ledger.py report`
- **Pull one college's history:** `python sales/ledger.py show "Focus"`
- **Newsletter sends auto-ingest** from `data/sent/*.json`: `python sales/ledger.py ingest-newsletter`

If you finish a sales session without logging what you did to the ledger, the memory is lost — that's the exact failure this HQ was built to end.

## Channel inventory — where each sales channel connects
| Channel | How it connects | Where it's tracked |
|---|---|---|
| **Industry newsletter** | this repo's tracker engine (`scripts/`, `data/sent/*.json`) | ledger `channel=newsletter` (auto-ingest) |
| **lemlist** (cold email + LinkedIn campaigns) | lemlist MCP connector (session-level) | ledger `channel=lemlist` / `linkedin` — log manually |
| **Gmail** (tushar@learnlynk.ca personal replies) | Gmail MCP connector (session-level) — DRAFT-ONLY, no send | ledger `channel=gmail` — log manually |
| **LinkedIn** (personal DMs) | manual / lemlist | ledger `channel=linkedin` |
| **Decks/proposals** | `sales/decks/` | ledger `channel=deck` |
| **Supabase** (product demo tenant) | supabase MCP in `.mcp.json` | product, not sales |

> lemlist & Gmail are **user-level MCP connectors** — they work in a session here without repo config. Only supabase is pinned in `.mcp.json`.

## sales/ folder map
```
sales/
├── ACTIVITY-LEDGER.md     ← generated per-institution tracker (read first, regenerate after edits)
├── ledger.py              ← log activity + render the ledger (init / add / ingest-newsletter / report / show)
├── seed_active.py         ← re-seeds the active deals (idempotent; run once after DB moves)
├── prospects/             ← per-institution briefs: PROSPECT-ETON, PROSPECT-FOCUS, MEETING-PREP-EXCEL, PROSPECT-ANALYSIS
├── decks/                 ← client decks (HTML+PDF): Eton, Focus, LCC, Product-Overview
│   ├── assets/            ← logo + 34 real product screenshots (deck-assets)
│   └── archive/           ← superseded decks (Compliance-Overview)
├── campaigns/             ← lemlist: LEMLIST-AUDIT, OUTREACH-SEQUENCE, MERGED-DIRECT-SEQUENCE, DIRECT-V2-SCRUB
├── strategy/              ← SALES-STRATEGY, PILOT-OFFER-ONEPAGER, DEMO-AND-CLOSE-SCRIPT, LEARNLYNK-TODO
└── emails/                ← drafted emails (email-sukhmani)
```
Lead lists live in `data/leads/` (master-leads.csv, lemlist-import.csv, freetools-clean.csv, LEARNLYNK-TARGET-LIST.csv).

## ⚠️ Pricing — ONE source of truth needed
This file's header says **$5/active student/month**; the Direct-v2 campaign and the LCC/Excel verbal quotes use **$4/active student/month (~50% below competitors), $200/mo min, 3-month free pilot**. These disagree. **Pick one and make every artifact match** (deck slide 13, one-pagers, campaign email 3, this CLAUDE.md). Until reconciled, treat **$4/student/mo** as current (it's what live prospects were quoted).

## Deal state at handoff (2026-08-06)
Hot: **Excel** (mgmt deck sent, incumbents classTrack+HubSpot), **Focus** (deck+follow-up sent), **LCC/ISS** (demo in motion), **Eton** (demo/compliance). Warm booking-nudges out: **CCPA/Erin, Cambria/Varun, Vancouver Acting/Scott** (Gmail drafts ready to send), **Cheikh, James, Supneet, Lee-Ann** (LinkedIn). Open levers: launch scrubbed **Direct-v2** (32 leads, see campaigns/DIRECT-V2-SCRUB.md), fix lemlist 0-clicks, unblock LinkedIn throttle. Full detail: `sales/ACTIVITY-LEDGER.md`.
