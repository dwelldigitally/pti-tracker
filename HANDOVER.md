# HANDOVER — PTI Tracker & LearnLynk Go-To-Market

**Last updated:** 2026-06-10
**Owner:** Tushar Malhotra, Founder — LearnLynk / Summitview Tech Inc. (summitviewtech.ca)
**Purpose of this doc:** everything a fresh Claude (or a person) needs to pick up this project cold — the goals, the context, the data we hold, what's built, what's next, and the honest open risks.

---

## 1. The mission

**Near-term:** land LearnLynk's **first 5–7 paying pilots** from BC private career colleges in ~90 days.
**The engine to get there:** two linked efforts —
- **Outbound** — cold email + LinkedIn to a tightly-targeted, well-researched list.
- **PTI Tracker** — an automated weekly competitive-intelligence newsletter that warms the same list by being genuinely useful (value-first), so directors know LearnLynk before we pitch.

**Why this can work:** LearnLynk is a *Canadian, AI-native, PTIRU-compliance-built* CRM+SIS in a market full of weak, generic, or US-centric incumbents — and we have mapped that entire market better than anyone selling into it.

---

## 2. What LearnLynk is (the product)

CRM + SIS purpose-built for BC private career colleges and their PTIRU (Private Training Institutions Regulatory Unit) compliance obligations.

- **Does:** admissions/lead management, enrolment contracts (LOA/LOO) + e-sign, payments + student ledger, student records, attendance, grades, class sessions, transcripts, certificates, student + instructor portals, communications, audit trail. The SIS half (transcripts, certificates, gradebook, scheduling, portals) is committed for ~**Sept 1, 2026** — which lands inside The Cut's pilot window.
- **Is NOT an LMS.** Course content / assignments / submissions live in a learning platform. LearnLynk **integrates with Moodle/Canvas/Brightspace via LTI 1.3** — already built (SSO, user/course provisioning, grade pass-back; ~40 `lms-*` edge functions in the LearnLynk repo). We recommend **Moodle** (free, widely used in Canada, dominant among smaller colleges). The institution owns/hosts Moodle; LearnLynk maintains the integration. Instructors mostly work in LearnLynk (sessions, attendance, grades); only assignments + submissions live in Moodle.
- **Pricing:** $5/active student/month, $200/month minimum, all-in. Pilots are free for 3 months. Context: BC private-college flagship diplomas run $11k–$36k+/student, so $5/student (~$60/yr) is ~0.2% of one student's tuition — pricing is conservative, not aggressive.

---

## 3. The dataset we hold (in `data/baseline-2026-06/`)

We pulled and built the **complete authoritative map of the BC private-college market** — the 2026-06 baseline. This is the asset the whole project rests on.

**Source:** the official PTIRU directory (`privatetraininginstitutions.gov.bc.ca/students/pti-directory`), pulled via its backend endpoints with a real browser:
- `institution-lookup-institution-load` → all 1,859 records (active + historical).
- `institution-details/<rowId>` → per-institution contact (email/phone/website), legal name, cert type, **certificate expiry**, enforcement actions (the `#history` block).
- `program-search` → every program with CIP/NOC, status (Approved vs Does-Not-Require-Approval).
- `institution-program-details/<ID-code>/<programID>` → **per-program tuition** (domestic + international), credential, hours, delivery.
- `institution-lookup-enforcement-homepage-load` → full enforcement feed (incl. cancelled schools).
- Forms library → 14 official regulated templates (enrolment contract, refund policy, etc.) → `docs/regulated-templates/`.

**The files:**
| File | What it is |
|---|---|
| `bc-pti-registry-raw.json` | All 1,859 PTIRU records (the master raw pull) |
| `bc-pti-contacts-raw.json` | 290 active institutions w/ email/phone/website/cert-expiry (98% email) |
| `bc-pti-programs-enforcement-raw.json` | Per-institution program lists + 58 enforcement actions |
| `bc-pti-tuition-raw.json` | 2,457 approved programs with domestic + international tuition |
| `bc-pti-competitors-raw.json` | Homepage/portal tech detection (automated) |
| `bc-pti-portal-full.json` | Deep portal-subdomain SIS/LMS detection |
| `bc-pti-sweep-raw.json` | Web-search vendor findings for 183 remaining schools |
| `bc-pti-extras-raw.json` | Programs (NOC) + full enforcement feed |
| `bc-pti-registry-targets.xlsx` | **The master workbook — 11 sheets**, human-readable: Targets+contacts, Enforcement Actions, Cut Twins, All Locations (523), Program Profile+NOC, Enforcement Feed (69), Program Catalog+Tuition, Tuition by Institution, Competitor Clients, Web-Search Verified, Tech Sweep |

**Headline numbers:**
- **290** active certified private institutions (the complete universe; PTIRU is the legal registry — nothing real is outside it). The D7 scrape lists (in the old `Leads/` folder) add ~0 net-new qualified targets — they're public institutions, K-12, regulators, or campus-name duplicates. Ignore them.
- **249 Designated** (higher tier; prime ICP). 25 Registered, 16 Interim.
- **~71** run a named LearnLynk competitor (displacement targets).
- Median flagship tuition ~$11k domestic / $14k international.
- 58 enforcement actions across 32 schools; 32 schools carry a flag.

---

## 4. The competitive landscape (for targeting + Tracker positioning)

**Vendors actually used in BC** (deduped, verified where possible) — see `competitors/` for full gap analyses:

| Vendor | BC schools | Gap doc | LearnLynk wedge |
|---|---|---|---|
| **AmpEducator** ⭐#1 | 9 | `ampeducator-*.md` (4 docs) | SIS but no AI copilot, no PTIRU compliance automation, no smart routing/SLA |
| MySIS | 8 | `mysis-*.md` | bare SIS, no intelligent CRM/AI/compliance |
| CampusLogin | 8 | in `_master.md` | dated, no AI, no PTIRU automation |
| Classe365 | 6 | (The Cut runs it) | form-centric, can't generate PTIRU enrolment contracts/refund schedule, no Canadian compliance |
| ClassTrack | 5 | `classtrack.md` | lightweight tracker, no admissions CRM/contracts/compliance |
| Zoho / Salesforce / MS Dynamics | 5 / 3 / 1 | `hubspot-salesforce.md` | generic CRMs, nothing education/PTIRU-specific |
| Orbund / SunRaye / Omnivox | 3 each | `sunraye.md`, `orbund.md` | basic/legacy SIS, no AI/compliance |
| HEM·Mautic, EDMISS, Edvisor, Fedena, Jenzabar | 1–2 each | partial | niche/fragmented |

**Critical caveat:** the **generic-CRM tags (HubSpot/Zoho/Salesforce) are unreliable** — often just a marketing pixel on the site, not the admissions system (we caught HubSpot pixels on schools actually running Moodle/Canvas/AmpEducator). The dedicated-SIS detections (login-portal evidence) are solid. **Never claim a school "runs X" in a director-facing email without form-level proof.**

US-centric competitors in the `competitors/` folder (STARS, Diamond, poliSCHOOL, Element451, Ellucian) did **not** appear in BC — deprioritize them.

---

## 5. The outbound plan (in `outreach/`)

**Goal:** 5–7 pilots / 90 days. **Stack:** lemlist (email+LinkedIn) · self-hosted n8n or `personalize.py` for AI personalization (no Clay) · Sales Navigator · 1 secondary domain + 2 inboxes + warmup · CRM = lemlist tracker → HubSpot free when pilots go live.

**Waves (priority):**
1. **6 fashion twins** — LaSalle (warm intro via Prabhjot, who came from LaSalle; LaSalle runs Omnivox/Skytech, the system Prabhjot knows), Blanche Macdonald, JCI, VCAD, Pacific Design Academy, ITD Canada. Decision-makers researched → `wave1-decision-makers.md`.
2. **71 competitor-clients** — warmest; already paying for the category. **66 openers written + CRM-verified, send-ready → `outreach-ready.csv`** (48 confirmed-real-CRM, 18 honestly rewritten to neutral after we found pixel false-positives).
3. **57 design/arts twins + Designated Metro** — openers not yet generated.
4. **Remaining Designated**, sequenced by cert-expiry (~60–90 days pre-renewal).

**Mechanics:** profile-view → LinkedIn connect → Email 1 (their tool + the gap) → DM → Email 2 (cert-renewal) → Email 3 (Cut reference + tuition ROI) → break-up. Stop-on-reply. LinkedIn manual on founder profile, ≤15/day. Copy in `copy-pack.md`. Personalization variables filled per-school from the dataset.

**Funnel math:** ~80 prime contacted → 20–30% reply → ~10–14 calls → ~8–11 demos → **5–7 pilots.**

**Two blockers (honest):**
1. **The Cut isn't live yet** (the reference line is the strongest weapon; deal mid-negotiation). Can start on the insight angle and add the reference at Email 3.
2. **Email warmup not started** (3-week clock) — nothing sends until done. This is the bottleneck.

---

## 6. The PTI Tracker (the build — design is set, code is not)

**Concept:** every BC college director wants to know what competitors are doing. We have the only complete BC market dataset + the scanning infra. So: scan weekly → diff vs last week → email each director their segment's changes. Value-first, builds an opt-in list, positions LearnLynk as the market authority, warms the outbound list.

**Architecture (the snapshot + diff model):**
1. **Scan** (free/cheap): pull PTIRU (the baseline method above) + fetch each school's key pages by plain HTTP. Save to `snapshots/<date>/`.
2. **Diff:** compare this week's snapshot to last week's → structured "changes" list (new programs, tuition deltas, new campuses, cert/status changes, enforcement, closures, visible website changes).
3. **Draft:** LLM turns the diff into per-segment newsletter briefs (fashion schools get fashion intel, etc.). Accuracy rules apply (see CLAUDE.md §1).
4. **Review gate:** Saturday auto-draft → **Sunday Tushar approves/edits** → Monday auto-send via lemlist.
5. **Runtime:** self-hosted n8n (scheduled trigger + approval gate + send). This is the real justification for running n8n.

**Cost:** PTIRU pull = free; website diff = plain HTTP (cents); news = skip or free Google News RSS; LLM drafting = a few $/week. **~$5–20/month. Firecrawl NOT needed.**

**Cold-start advantage:** the `data/baseline-2026-06/` snapshot is the first baseline — the moment we re-scan, we have a real first diff. Issue #1 can be a "State of BC [segment] Education — 2026 baseline" so there's value before the first diff.

**Status: designed, not built.** Next concrete step is the **scan + diff engine** in `scripts/` (reuse the PTIRU pull). Then the draft generator, then the n8n wrapper with the Sat→Sun→Mon cadence.

---

## 7. The Cut — reference customer (in `thecut/`)

The first deal, in final negotiation, targeting **August go-live**. Vancouver fashion-design academy, Designated, runs Classe365. People: **Liza Day** (owner/dean, decision-maker, "let's proceed"), **Cherry Zhang** (COO/accountant, technical gatekeeper, raised the LMS question), **Prabhjot** (registrar, champion, ex-LaSalle). Pilot is free; structured as July setup + Aug–Oct free pilot. Open thread: Cherry's LMS clarification (answered — LearnLynk+Moodle via LTI 1.3, institution owns Moodle), awaiting her reply; a follow-up is drafted. `thecut/` holds the proposal, pilot agreement (md + docx), pitch deck, pricing, objection playbook, and email drafts. **Finished PDFs/DOCX of the proposal + pilot agreement are also in the founder's Downloads.**

Once The Cut is live, it unlocks the reference line for every outbound wave — highest-leverage single event in the whole plan.

---

## 8. What's done vs. what's next

**Done:**
- Complete BC market dataset (290 schools, all dimensions) — `data/baseline-2026-06/`.
- Competitor map + gap analyses — `competitors/`.
- 66 competitor-client openers, CRM-verified — `outreach/outreach-ready.csv`.
- Wave-1 decision-makers, copy pack, playbook, personalization tooling — `outreach/`.
- Tracker fully designed (this doc + CLAUDE.md).
- The Cut materials — `thecut/`.

**Next (in rough priority):**
1. **Build the scan + diff engine** (`scripts/`) — the Tracker's foundation; reuse the PTIRU pull; output a structured weekly "changes" list. Free + reliable.
2. **Generate the remaining ~219 openers** (LMS/custom/greenfield) so the full 290 list is send-ready.
3. **Founder tasks:** start email warmup (the bottleneck), buy domain/inboxes/Sales Nav/lemlist, rewrite LinkedIn profile, **close The Cut**.
4. **Tracker v1 manual proof:** generate one segment brief from the baseline, send to 5–10 directors, measure engagement before automating.
5. **Then** wire the n8n Sat→Sun→Mon automation.

---

## 9. Open issues & honest risks

- **The Cut not yet signed/live** — gates the reference and the whole "proof" narrative. De-risk by being honest with Liza/Cherry (the LMS boundary, the Moodle ownership, the August cost timing).
- **Warmup not started** — the send bottleneck; until inboxes are warmed, nothing goes out.
- **Tech-tag false positives** — the generic-CRM detections are unreliable; this nearly put wrong claims in emails. Verify form-level before any director-facing tech claim. Same risk applies double to the Tracker.
- **CASL** — keep every send compliant; prefer opt-in.
- **Tracker accuracy** — a single wrong fact to a director erodes trust; lead with verifiable PTIRU changes only.
- **Don't let the Tracker derail the pilots** — pilots are the near-term goal; the Tracker is a parallel engine, build it lightweight first.
- **Data safety** — this dataset was once swept by a `git stash -u` in the main repo (it was untracked). In this project: git-init, commit, and keep an external backup. Don't leave it untracked.

---

## 10. Quick reference — how to re-pull PTIRU (for the scan engine)
Use a real browser (Playwright) against the live site (JS-rendered):
1. `GET /institution-lookup-institution-load` → `{data:[...1859 records...]}`. Each has `institutionNum` (ID-xxxxx), `DT_RowId` (numeric), `certificateType`, `certificateStatus`, `city`, `region`, `locationId`, `enforcement`, `legalNames`.
2. For each active (`certificateType` in Designated/Registered/Interim): `GET /institution-details/<DT_RowId>` → JSON-wrapped HTML; parse the `#info` table (Email, Phone, Website, Cert Expiry, Legal Name) and the `#history` block (enforcement actions).
3. `GET /program-search` → all programs (institutionCode, program, programID, cip, noc, status).
4. For tuition: `GET /institution-program-details/<ID-code>/<programID>` → parse credential, hours, delivery, domestic + international tuition.
Save each weekly pull to `snapshots/<YYYY-MM-DD>/` and diff against the prior week. "Active certified" = `certificateType` ∈ {Designated, Registered, Interim Designated} (matches the directory's 523-location / 290-institution "Certified" view).
