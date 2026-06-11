# LearnLynk BC Outbound Playbook — 5–7 Pilots in 90 Days

**Date:** 2026-06-08
**Goal:** Land 5–7 signed pilots from BC private career colleges in the next 3 months.
**Assets in hand:** 290 PTIRU institutions with address, official email/phone/website, legal owner-entity name, full program + tuition list, certificate expiry, enforcement actions (`bc-pti-registry-targets.xlsx`). Reference customer in progress: The Cut.

---

## 0. The single most important reframe: this is *precision* outbound, not volume

Most outbound advice (and most tools) are built for blasting 10,000+ cold leads. **You have 290 targets, ~80 of them genuinely prime.** Each pilot is worth thousands in ARR and is a reference that unlocks the next. That changes every decision:

- You do **not** need risky multi-account LinkedIn automation (the tools getting banned in 2026 — see §5). At ~25 touches/week you're trivially inside LinkedIn's safe limits on **one** well-aged account.
- **Personalization quality** beats volume. You have data 99% of outbound never has — each prospect's exact programs, tuition, tech stack, renewal date, and compliance status. Use it.
- You can afford **near-1:1 outreach** on the top 80. This is founder-led precision selling, not spray-and-pray.

Internalize this: your edge is not sending more — it's that every message proves you already understand their business better than any competitor ever bothered to.

---

## 1. Pre-Outreach Requirements Checklist (do ALL of this before sending anything)

### A. Email sending infrastructure (protect your primary domain)
- [ ] **Buy 2–3 secondary domains** for outreach (e.g. `getlearnlynk.com`, `learnlynk.io`, `trylearnlynk.com`). **Never send cold email from your primary `learnlynk.com`** — if a cold domain gets flagged, your real domain and your customer email stay safe.
- [ ] **2–3 inboxes per secondary domain** (Google Workspace, ~$7/inbox/mo). 6–9 inboxes total is plenty for this volume.
- [ ] **Set up SPF, DKIM, DMARC** on every sending domain (deliverability tools do this for you; non-negotiable or you land in spam).
- [ ] **Warm up every inbox for 2–3 weeks** before real sends (automated warmup tool ramps fake friendly emails to build sender reputation). Start this **today** — it's the long pole.
- [ ] **Cap ~20–30 cold emails per inbox per day.** With 8 inboxes that's 160–240/day capacity — far more than you need for 80 targets.

### B. LinkedIn
- [ ] **Use your real founder profile** (Tushar). Founder-of-LearnLynk outreach converts far better than a burner. Make the profile sell: headline = the outcome you deliver to colleges, banner + About rewritten for "I help BC private colleges automate admissions, contracts & compliance," a featured post about The Cut.
- [ ] **Buy LinkedIn Sales Navigator** (~$99/mo) — required to find decision-makers and to feed enrichment tools.
- [ ] **Account age/health:** your profile is established — good. Don't suddenly 10x activity; ramp gradually.

### C. Data & assets
- [ ] **Decision-maker list per institute** (see §3) — owner/principal/registrar/admissions director with LinkedIn URL + verified email.
- [ ] **Tech-stack tag per institute where certain** (see §2).
- [ ] **The Cut reference asset:** a 1-paragraph case snippet + a 60-sec Loom of the platform doing what Classe365 can't (contract auto-gen, payments, compliance docs). You can't send the "we just took The Cut live" line until The Cut is actually live — so **sequence timing depends on The Cut go-live.** Until then, lead with the problem/insight angle (§6).
- [ ] **A booking link** (Cal.com / Calendly) and a **CRM** to track replies (HubSpot free tier is fine, or Pipedrive).
- [ ] **2 calls-to-action ready:** soft ("worth a 15-min look?") and value ("I'll send you a 4-min teardown of your admissions flow").

### D. Compliance (Canada — you're emailing Canadian businesses)
- [ ] **CASL applies.** B2B cold email to a published business address for a relevant offer is generally permitted under implied consent, **but** every email must include your real identity, mailing address, and a working unsubscribe. Build that into the footer. (This is a real legal requirement in Canada — don't skip it.)

---

## 2. Tech-Stack Detection — "only where we're sure"

I built and ran a detector that reads each school's website for **explicit platform markers** (not guesses). Proven on your priority targets:

| Institution | Detected stack (certain) | Sales read |
|---|---|---|
| **The Cut** | **Classe365** + Squarespace | Direct displacement — our core story |
| JCI Institute | HubSpot + Squarespace | Generic CRM, no edu-SIS → "you duct-taped HubSpot" |
| Pacific Design Academy | Canvas LMS + WordPress | LMS only, no admissions CRM → greenfield |
| VanArts | WordPress + `my.vanarts.com` portal | Has a student portal/SIS → dig into what |
| Blanche Macdonald | Canvas LMS + HubSpot | LMS + generic CRM → no unified admissions |
| VCAD | Salesforce + HubSpot | Enterprise stack → longer sale, deprioritize |

**Method (certain signals only):** fetch homepage HTML, match concrete fingerprints — `classe365`, `populi`, `moodle`, `instructure/canvas`, `brightspace`, `salesforce/pardot`, `hubspot/hs-scripts`, plus `my./portal/login` subdomains. If a marker isn't present, we tag **"unknown"** rather than guess — that's the "only if sure" rule.

**Segment the 290 by what we find:**
- **Classe365 users** → strongest pitch (direct, proven displacement via The Cut). Hunt these first.
- **HubSpot/Salesforce-only** → "you have a generic CRM that knows nothing about PTIRU contracts, tuition refunds, or admissions — LearnLynk is purpose-built."
- **Canvas/Moodle-only (LMS, no CRM)** → greenfield admissions CRM; non-competitive, additive.
- **Unknown** → discovery-led; ask on the call.

**Next step I can run:** the same detector across all 290 (and append a "Tech Stack (certain)" column to the workbook). Roughly half will return a clear marker; half "unknown." Say the word.

---

## 3. Decision-Maker / Employee List per Institute

We have the **legal owner-entity name** for all 290 (often the owner's name, e.g. "Liza D Pattern…") and a direct personal email for ~36%. We need the **named human + LinkedIn URL** for the rest. The roles that matter at a private college:

1. **Owner / President / Director** (final decision, especially at small schools — often the same person)
2. **Registrar** (champion — feels the admin pain daily; Prabhjot's role at The Cut)
3. **Admissions Director / Manager** (feels the lead + enrolment-contract pain)
4. **Finance/Bursar** (feels the payments/refund pain)

**How to build it (automated):**
- **Sales Navigator** → filter by company = each institution → pull people in those 4 roles.
- **Clay** (see §4) → take the company name/website, auto-find the people, enrich each with verified email (Clay runs multiple email-finders in a "waterfall" so you get ~2–3x the hit rate of any single tool), LinkedIn URL, and title. Clay can also pull the school's About/Team page to catch owners who aren't on LinkedIn.
- For the ~36% where we already have a personal email (Liza, etc.), you're done — just add the LinkedIn URL.

**Target: 2–3 named contacts per prime institute** (owner + registrar + admissions). For 80 prime institutes that's ~200 contacts — small, high-value, very manageable.

---

## 4. Recommended Tool Stack (budget is not the constraint — *quality + safety* is)

You mentioned lemlist and n8n. Here's the honest 2026 answer for *your* situation (small, high-value list, founder-led, LinkedIn + email until reply):

### The core stack (recommended)

| Layer | Tool | Why |
|---|---|---|
| **Data + AI personalization** | **Clay** (~$150–350/mo) | The engine. Enriches decision-makers, runs email-finder waterfalls, and — critically — uses AI to write a *custom first line per prospect from our PTIRU data* (their program, tuition, tech stack, renewal date). This is what makes 200 emails feel 1:1. Nothing else does this as well in 2026. |
| **Sequencer (LinkedIn + email in one flow)** | **lemlist** (~$99/mo) | You already know it, and it's the one major tool that **natively orchestrates LinkedIn + email + tasks in a single sequence** — exactly the flow you described. Good fit at this volume. |
| **Prospecting** | **LinkedIn Sales Navigator** (~$99/mo) | Find the humans; feed Clay. |
| **Email infra** | **Google Workspace inboxes + a warmup tool** (Instantly or Smartlead, ~$30–97/mo) | Secondary domains, warmup, deliverability. Even at low volume, protect the primary domain. |
| **Glue / custom logic** | **n8n** (self-host free, or cloud ~$20/mo) | See §7 — the orchestrator that ties data → sequence → CRM and triggers off cert-expiry dates. Optional but powerful. |
| **CRM + booking** | HubSpot free + Cal.com | Track replies, book demos. |

**Total: ~$500–700/mo.** Trivial against one pilot's ARR.

### Why NOT the "scale" LinkedIn tools (HeyReach, Expandi, Dripify, Waalaxy)
Those exist to run *dozens* of LinkedIn accounts at volume — and in 2026 LinkedIn is actively banning them. Q1-2026 analysis found **~40% of accounts using HeyReach/Expandi/Dripify/Waalaxy got restricted**, and LinkedIn permanently banned HeyReach's own company page and founder in March 2026. **You have one irreplaceable founder LinkedIn account and only ~80 targets — there is zero reason to take that risk.** lemlist's lighter LinkedIn actions (or even semi-manual LinkedIn for the top 80) at <15 requests/day is the safe, higher-converting path.

### lemlist vs n8n — they're not either/or
- **lemlist** = the *sequencer* (sends the steps, handles stop-on-reply, runs the cadence). Buy this.
- **n8n** = the *glue/automation* (custom logic the SaaS tools can't do — e.g. "when an institution's PTIRU cert is ≤90 days from expiry, auto-add them to the campaign," or "when The Cut go-live flag flips, swap the email template to the reference version," or sync replies into HubSpot). Optional layer on top.
- **Clay** = the *brain* (data + AI personalization feeding lemlist).

If you want maximum simplicity: **Clay + lemlist + Sales Nav + warmup** gets you 90% of the way. Add n8n only when you want the cert-expiry-triggered automation.

---

## 5. LinkedIn Safety Rules (protect the founder account)

- **≤15 connection requests/day, ≤100/week.** You'll never need more.
- **Personalize every connection note** — generic notes get flagged and ignored.
- **Warm up before asking:** view the profile (and ideally like/comment on a recent post) 1–2 days *before* the connection request. (Your described flow already starts with a profile view — correct instinct.)
- **One account, gradual ramp.** Don't go 0→50/day.
- Spread activity across business hours; avoid 3am robotic bursts.

At your volume these limits are non-binding — which is exactly why precision beats scale here.

---

## 6. The Multichannel Sequence (your flow, made safe + hyper-personalized)

Per prospect, **stop the entire sequence the moment they reply on any channel.** (lemlist + a CRM rule handles this; n8n can enforce cross-channel stop.)

| Day | Channel | Action | Personalization anchor |
|---|---|---|---|
| 0 | LinkedIn | View profile (+ like/comment a recent post if any) | — (warm signal) |
| 1 | LinkedIn | Connection request w/ note | Their school + a specific program: *"Saw [School] runs the [Program] — building something BC private colleges have wanted for years, would love to connect."* |
| 2 | Email | **Email 1** (if not connected/replied) | Their tech stack + program: *"You're running [Classe365/HubSpot] for [School] — it can't generate your PTIRU enrolment contracts or run the refund schedule. That's exactly the gap LearnLynk closes."* |
| 3 | LinkedIn | **DM 1** (if connection accepted) | Same insight, conversational |
| 5 | Email | **Email 2** | Compliance/cert-expiry: *"Your PTIRU certification renews [Jul 31] — most schools tighten record-keeping right before review. LearnLynk's audit trail + auto-generated contracts make that painless."* |
| 8 | LinkedIn | **DM 2** (if connected) or skip | Tuition/ROI: *"Your [Core 4 Diploma] is $24,595/student — LearnLynk is ~$60/yr per student. Worth 15 min?"* |
| 12 | Email | **Email 3** | The Cut reference (once live): *"We just took The Cut — a Vancouver design academy your size — fully live off Classe365. Same playbook for [School]."* |
| 16 | Email | **Break-up** | *"I'll stop here — if automating admissions/contracts ever moves up the list, I'm one reply away."* (Break-up emails get surprisingly high reply rates.) |

**Why this works:** every step references *their* specific reality (program name, tuition number, tech stack, renewal date) — pulled automatically from our dataset by Clay. That's the difference between "another SaaS cold email" and "this person clearly already gets my business."

**Sequence the targets by warmth:**
1. **Wave 1 (weeks 1–4):** The 6 fashion twins — **LaSalle first** (warm intro via Prabhjot once The Cut is live) — then Classe365 users. Near-manual, founder-personal, max effort.
2. **Wave 2 (weeks 3–8):** Designated + Metro Vancouver design/arts twins (the 57), automated-but-personalized.
3. **Wave 3 (weeks 6–12):** Remaining Designated Metro institutions, sequenced by cert-expiry date (hit each ~60–90 days before renewal).

---

## 7. Where n8n Fits (the automation glue)

n8n is your "do things the SaaS tools can't" layer. High-value workflows for this campaign:

1. **Cert-expiry trigger:** read the PTIRU expiry dates → when an institution hits 90 days pre-renewal, auto-enroll it into the lemlist campaign with the compliance-angle template. (Turns your dataset into a *self-feeding* pipeline.)
2. **The Cut go-live switch:** when you flip a "Cut is live" flag, n8n swaps every sequence's Email 3 to the reference version automatically.
3. **Reply → CRM → stop-all:** a reply on email or LinkedIn writes to HubSpot, pauses every other channel for that contact, and pings you to take over personally.
4. **Enrichment refresh:** monthly, re-pull the PTIRU directory (new institutions, status changes) and diff against your list — newly-Designated schools are warm timing.

Don't build n8n first. Get Clay + lemlist running, then add n8n where you feel manual pain.

---

## 8. The Math to 5–7 Pilots (why 90 days is realistic)

Funnel, conservative, with a live reference + this data quality:

- **Prime targets contacted:** ~80 (focus, don't dilute)
- **Multichannel + hyper-personalized reply rate:** 20–30% (vs ~5% for generic cold email — LinkedIn alone is 3–5x email, and your personalization is far above average) → **~16–24 replies**
- **Positive/curious replies → discovery calls:** ~50% → **~10–14 calls**
- **Calls → demos:** ~70% → **~8–11 demos**
- **Demos → pilots:** ~60% (free pilot, low friction, proven product, reference) → **5–7 pilots** ✅

The model closes *if* the inputs hold: tight targeting, real personalization, The Cut as live proof, and a low-friction free pilot offer. All four are within your control.

---

## 9. What To Do This Week (ordered)

1. **Buy 2 secondary domains + 6 Google Workspace inboxes; start warmup today** (3-week clock — start now).
2. **Buy Sales Navigator + Clay.** Connect Clay to the PTIRU workbook.
3. **Rewrite your LinkedIn profile** for the college buyer; post the Cut story when it goes live.
4. **Run the full-290 tech-stack detection** (I can do this now) and append it to the workbook.
5. **Build the Wave-1 contact list** (6 fashion twins → owner + registrar + admissions, with LinkedIn + email).
6. **Draft the 5-touch sequence** with Clay AI-personalization variables wired to program/tuition/stack/expiry.
7. **Hold sends until The Cut is live** (for the reference line) OR start Wave 1 now on the *insight* angle and layer the reference in at Email 3.

---

## Open items I can execute next
- [ ] Full-290 **tech-stack detection** → new column in the workbook (certain-only).
- [ ] **Wave-1 decision-maker list** (6 fashion twins): owner/registrar/admissions names + LinkedIn + verified email.
- [ ] **Copy pack:** the 5 email templates + 3 LinkedIn messages, written with the Clay personalization variables, in The Cut's voice/segment.
- [ ] **Clay table schema** (exact columns + enrichment + AI-prompt) so you can paste the 290 in and it builds the personalized first lines.
