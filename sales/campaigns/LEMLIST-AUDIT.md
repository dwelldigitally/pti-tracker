# Lemlist Audit — Learnlynk outreach (2026-06-19)

> Note: the sample rewrite below predates two corrections now applied to the live campaigns — the founder was a **strategy director** (not admissions), and the voice agent is **English-only** (no "in their language").

**Account:** Tushar Malhotra's Team · domain `learnlynk.ca` · `tushar@learnlynk.ca`
**Campaigns:** 6 (all draft)

---

## Campaign inventory

| Campaign | Type | Status | Verdict |
|---|---|---|---|
| BC Colleges — Free Tools (Competitor Map) | 3 emails (mass nurture) | draft, **NO SENDER** | Blocked + CASL gap + overclaim |
| BC Colleges — Decision-Makers (direct) | 5 emails | draft, **ready** | Good copy; missing voice hook |
| BC Colleges — Competitor Displacement (66) | 5 emails | draft | Strong per-lead openers; overlaps w/ Decision-Makers |
| BC Colleges — LinkedIn (decision-makers) | LinkedIn touch sequence | draft | Fine |
| Tushar's campaign (2) | LinkedIn sequence | draft | Fine; rename |
| Tushar's campaign (1) | **empty (0 steps)** | draft | Delete or build |

---

## 🔴 Blocker
1. **No sending mailbox exists** (`list_mailboxes` = empty). Free Tools campaign fails readiness: *"No senders configured."* Nothing sends until a sender is connected.
2. **Decision-Makers is "ready" → it would send from your primary `learnlynk.ca` inbox.** One spam-flag wave on cold volume can hurt the inbox you run the business from.
   - **Decision:** for cold volume, set up a **dedicated sending domain/mailbox** (e.g. `getlearnlynk.ca` / `learnlynk.io`) and warm it. Keep the primary inbox for warm/1:1 replies. Low-volume warm sends from primary are fine.

## 🔴 Integrity — overclaims in live copy (cut before sending)
- Free Tools email step 3: *"Five AI agents work every lead, application, and follow-up around the clock, with PTIB/PTIRU compliance enforced before staff can break it."* → You confirmed the 5-agent end-to-end flow and the compliance engine are **not demoable.** Selling them cold sets up a credibility collapse on the first real demo. Replace with what's live: voice agent + CRM + enrolment contract/e-sign + payments.
- Anything implying the **SIS is available now** → reframe as "launching September, founding cohort gets first access."

## 🟠 High
- **CASL gap (mass campaign).** Free Tools emails have **no unsubscribe and no physical address.** Your direct campaigns do (`7079 195A St, Surrey` + opt-out) — copy that footer into every Free Tools step before it goes to anyone.
- **Sequence overlap / double-emailing.** "Decision-Makers (direct)" and "Competitor Displacement (66)" are both 5-email sequences likely targeting the same ~66 people. A lead must be in **one** of them, not both. De-dup before launch.

## 🟢 Keep — genuinely strong
- **Per-lead competitor-aware openers** (stored in lead `emailOpener`), e.g. *"AmpEducator is a solid SIS, but it gives you no PTIRU automation…"* / *"MySIS keeps your records, but no compliance engine…"*. Top-decile cold personalization. Keep — but make sure the alternative it offers is something you can actually demo.
- **4 free tools** (competitor map, expansion planner, tuition benchmark, refund calculator) — buyer-relevant, no-login. Excellent bait.
- **Rich lead enrichment** — cert expiry, flagship program/tuition, current system all populated.
- **CASL footer correct** on the direct campaigns.

## Pricing surfaced by the audit
Copy quotes **~$60/yr per active student** (~$6–9k per 100–150-student college). Fills the `[ANNUAL PRICE]` gap in the pilot one-pager.
**Tension to discuss:** at ~$6–9k ACV, a 3-month *free, founder-delivered* pilot is expensive per dollar. Consider a **paid founding-cohort at locked early pricing** instead of fully free — filters for serious buyers and brings cash in. (You chose "generous with a spine"; this is the one place I'd revisit it.)

---

## What I can / can't fix via the lemlist API
- ✅ I can **assign senders** (`set_campaign_senders`) — *once a mailbox/sender exists on the account.*
- ✅ I can read/de-dup leads, check readiness, pull stats.
- ❌ I **cannot edit email body/subject** via API (content is editor-only). The corrected copy below is paste-ready for the lemlist editor.
- ❌ I cannot connect a mailbox/domain for you — that's an account action you take.

---

## Paste-ready rewrite — Decision-Makers, email 1 (honest + voice hook)

**Subject:** the inquiries {{companyName}} isn't calling back fast enough

> Hi {% if firstName %}{{firstName}}{% else %}there{% endif %},
>
> Former BC college admissions director here, so I'll be specific. Since the study-permit cap you're paying the same for far fewer leads — so every inquiry that goes cold overnight is real tuition lost.
>
> LearnLynk is built for designated BC colleges: an **AI agent calls every new inquiry within 60 seconds**, qualifies them, and hands your team a student ready to enrol — then turns that into a **PTIRU enrolment contract, e-signed, with the first payment**, in one system. **Two BC colleges run their admissions and contracts on it today.**
>
> Want to *see* it instead of read about it? Reply with a phone number and a 15-minute window and **I'll have the agent call you so you hear it live** — 2 minutes and you'll get why it matters.
>
> Tushar — Founder, LearnLynk
> —
> LearnLynk · 7079 195A St, Surrey, BC V4N 5Z6 · reply "unsubscribe" to opt out.

*Only live capabilities named (voice, qualify, contract+e-sign, payment, 2 pilots). Adds the demo hook + CTA. Keeps the compliant footer.*

---

## Launch order (do in this sequence)
1. Connect a dedicated sending domain/mailbox (or accept primary for low volume) — **unblocks everything.**
2. Strip the overclaims (5-agents / compliance-engine / present-tense SIS) from all copy.
3. Add the CASL footer to the Free Tools campaign.
4. De-dup Decision-Makers vs Competitor Displacement so no lead is in both.
5. Inject the voice-demo hook + CTA (above) into the direct campaigns.
6. In parallel: get one quotable metric out of the 2 admissions+contracts pilots — it powers every email.
