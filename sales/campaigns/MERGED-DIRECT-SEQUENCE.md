# Merged Direct Sequence — paste-ready (do NOT edit existing campaigns)

> ⚠️ **SUPERSEDED.** This is now LIVE in lemlist as "Direct v2 (merged)" with corrected, **platform-first** copy (founder = *strategy director*; agent is *English-only*). The text below is the earlier voice-first draft with outdated claims — use the live campaign as the source of truth.

**Purpose:** one clean 5-email direct sequence to **named decision-makers**, combining the Competitor-Displacement copy quality + the voice-demo hook. Honest claims only (no "5 agents end-to-end," no "compliance enforced"; SIS = September roadmap). CASL footer on every step.

## How to use
1. Create a **NEW** campaign (e.g. *"BC Colleges — Direct v2 (merged)"*). Leave your 6 existing campaigns untouched.
2. Paste the 5 steps below. Delays: **0, 3, 4, 4, 4** business days.
3. Load your **named** leads with these variables where available: `firstName`, `companyName`, `certExpiry`, `flagshipProgram`, `flagshipTuition`, and `emailOpener` / `emailSubject` for the competitor-personalized ones. Every variable has an `{% if %}` fallback, so leads missing a field still read clean.
4. Sender: `tushar@learnlynk.ca`. **Ramp ~25–30/day, A-tier first** (warming inbox).
5. Don't enrol anyone already live in another campaign (ask me for the dedup list next).

---

## Step 1 — delay 0

**Subject:** `{% if emailSubject %}{{emailSubject}}{% else %}the inquiries {{companyName | default: "your college"}} aren't getting called back fast enough{% endif %}`

```
Hi {% if firstName %}{{firstName}}{% else %}there{% endif %},

Former BC college admissions director here, so I'll be specific.

{% if emailOpener %}{{emailOpener}}{% else %}Since the study-permit cap you're paying the same for far fewer international leads — so every inquiry that goes cold overnight is real tuition lost. Most BC colleges still run admissions across spreadsheets, email, and Word enrolment contracts, and the slow ones lose applicants to whoever calls back first.{% endif %}

LearnLynk is built for designated BC colleges: an AI agent calls every new inquiry within 60 seconds, qualifies them, and books the next step — then turns that into a PTIRU enrolment contract, e-signed, with the first payment, in one system. Two BC colleges run their admissions and contracts on it today.

Want to see it instead of read about it? Reply with a phone number and a 15-minute window and I'll have the agent call you live — 2 minutes and you'll get why it matters.

Tushar
Founder, LearnLynk
—
LearnLynk · 7079 195A St, Surrey, BC V4N 5Z6
You're receiving this because {{companyName | default: "your college"}} is a BC-certified private training institution and I thought LearnLynk was relevant. Reply "unsubscribe" and I won't email you again.
```

---

## Step 2 — delay 3

**Subject:** *(leave blank — continues the thread)*

```
Hi {% if firstName %}{{firstName}}{% else %}there{% endif %},

Quick follow-up{% if certExpiry %} — {{companyName}}'s PTIRU certification renews {{certExpiry}}{% endif %}. Most schools tighten up student-file record-keeping right before a review.

That's where LearnLynk helps today: every enrolment contract is e-signed to PTIRU spec, the refund schedule is calculated automatically, and each student record is time-stamped — so you're not rebuilding files by hand for a compliance check.

Still happy to show you live — 15 minutes, or I'll have the agent call you so you hear it first.

Tushar
—
LearnLynk · 7079 195A St, Surrey, BC V4N 5Z6 · reply "unsubscribe" to opt out.
```

---

## Step 3 — delay 4

**Subject:** *(blank)*

```
Hi {% if firstName %}{{firstName}}{% else %}there{% endif %},

One more angle, then I'll leave it.

{% if flagshipTuition %}Your {{flagshipProgram}} runs {{flagshipTuition}} per student. LearnLynk is about $60/year per active student — a fraction of a single student's tuition{% else %}LearnLynk is about $60/year per active student{% endif %} — and it automates the inquiry follow-up, enrolment-contract, and payment work your team does by hand today.

Even one fewer dropped applicant per intake pays for it many times over. Worth 15 minutes?

Tushar
—
LearnLynk · 7079 195A St, Surrey, BC V4N 5Z6 · reply "unsubscribe" to opt out.
```

---

## Step 4 — delay 4

**Subject:** *(blank)*

```
Hi {% if firstName %}{{firstName}}{% else %}there{% endif %},

Are you the right person at {{companyName}} to talk to about how inquiries and enrolment contracts are handled — or should I be speaking with your registrar or admissions lead?

Either way I'll keep it short. The schools I talk to describe the same intake crunch: inquiries that don't get called back fast enough, contracts rebuilt in Word, payments chased by email. LearnLynk collapses that into one flow, with an AI agent working every inquiry around the clock.

Happy to show whoever owns it — or point me their way.

Tushar
—
LearnLynk · 7079 195A St, Surrey, BC V4N 5Z6 · reply "unsubscribe" to opt out.
```

---

## Step 5 — delay 4 (breakup + founding cohort)

**Subject:** *(blank)*

```
Hi {% if firstName %}{{firstName}}{% else %}there{% endif %},

I'll stop here so I'm not crowding your inbox.

We're taking a small founding cohort of BC colleges before our full student system launches in September — founding schools get free onboarding, data migration, and locked-in early pricing. The admissions agent, CRM, enrolment contracts, and payments are live today; the full SIS is the September piece.

If converting more of this fall's inquiries is on your list, reply and I'll set up a 15-minute look — or just say "call me" and the agent will.

All the best with the {% if certExpiry %}{{certExpiry}} renewal and the {% endif %}fall intake.

Tushar
—
LearnLynk · 7079 195A St, Surrey, BC V4N 5Z6 · reply "unsubscribe" to opt out.
```

---

## What changed vs your existing copy (and why)
- **Voice-demo hook added** (Step 1 + Step 5): "I'll have the agent call you live." Your strongest, demoable asset — was missing from the direct campaign.
- **Overclaims removed:** no "5 AI agents end-to-end," no "compliance enforced before staff can break it." Only what you can demo: voice agent, CRM, e-signed PTIRU enrolment contracts, automatic refund schedule, payments. Protects you in a real eval.
- **SIS framed as September roadmap**, not present-tense — kills the "call me in September" deflection while staying honest.
- **Proof line added:** "Two BC colleges run their admissions and contracts on it today."
- **Kept your best move:** the per-lead `{{emailOpener}}` competitor opener flows straight into Step 1 when present.
- **CASL footer on every step** (your direct campaigns had it; this keeps it).
```
```
