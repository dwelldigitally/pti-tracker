# LearnLynk Outbound — Task List (to 5–7 pilots in 90 days)

**Last updated:** 2026-06-08
**Goal:** 5–7 signed BC private-college pilots in 3 months.
**Stack decided:** n8n + LLM (personalization, replaces Clay) → **lemlist** (email + LinkedIn sending + tracker) → Sales Navigator (find people) → secondary domains + warmup. CRM: lemlist's built-in tracker now → HubSpot free once pilots go live.

---

## CRITICAL PATH — the one thing that gates everything

**Email domain warmup takes 2–3 weeks.** If you do nothing else this week, do Task 1. Every send date downstream depends on it.

The Cut go-live gates only the *reference line* ("we just took The Cut live"), not the start. Wave 1 can launch on the insight angle and layer the reference in at Email 3.

---

## THIS WEEK (you — founder tasks)

1. **[ ] Buy 1 secondary sending domain** (e.g. `trylearnlynk.com`). Never send cold from `learnlynk.com` — protects your real domain. ~$12/yr insurance.
2. **[ ] Create 1–2 Google Workspace inboxes** on that domain (~$7 each). One covers your whole volume (~5–8 emails/day); a 2nd is optional backup. (NOT 6 — that's volume-spam-playbook overkill; you're precision, not volume.)
3. **[ ] Start inbox warmup TODAY** (lemlist's warmup, or Instantly/Smartlead). ← 3-week clock, the long pole.
4. **[ ] Set up SPF / DKIM / DMARC** on the domain (the tool walks you through it; non-negotiable for deliverability).
5. **[ ] Buy LinkedIn Sales Navigator** (~$99/mo).
6. **[ ] Buy lemlist** (~$99/mo).
7. **[ ] Rewrite your LinkedIn profile** for the college buyer — headline = outcome ("I help BC private colleges automate admissions, contracts & compliance"), new banner + About, a Featured slot ready for the Cut story.

## THIS WEEK (I can do now — just say go)

8. **[ ] Full-290 tech-stack detection** → append a "Tech Stack (certain)" column to the workbook (Classe365 / HubSpot / Canvas / Salesforce / unknown). Sharpens every later step.
9. **[ ] Wave-1 decision-maker list** — the 6 fashion twins (LaSalle, Blanche Macdonald, JCI, VCAD, Pacific Design, ITD Canada): owner + registrar + admissions, with role + (where public) email. You finish the LinkedIn URLs from Sales Nav.
10. **[ ] Copy pack** — 5 emails + 3 LinkedIn messages, segmented, with personalization variables wired to program/tuition/stack/cert-expiry.
11. **[ ] n8n personalization workflow** — reads the PTIRU sheet → LLM writes a custom opener + segment tag per school → exports a lemlist-ready CSV. (Replaces Clay.) Plus a plain-Python fallback.

---

## WEEK 1–2 — Build the engine

12. **[ ] Finalize the prime ~80 target list** — Designated + Metro Van + design/arts twins + Classe365 users, sequenced by cert-expiry date. (Filter the workbook; I can generate this view.)
13. **[ ] Run the n8n/LLM personalization** over the 80 → personalized openers in hand.
14. **[ ] Build the lemlist sequence** — the 5-touch cadence (LinkedIn view → connect → email → DM → email → break-up), stop-on-reply, personalization variables mapped.
15. **[ ] Set up Cal.com booking link** + connect to your calendar.
16. **[ ] Get the Cut reference asset ready** — 1-paragraph case snippet + 60-sec Loom (hold the live version until The Cut is actually live).

## WEEK 2–3 — Launch Wave 1

17. **[ ] Confirm warmup is done** (inboxes aged ~3 weeks) before any real send.
18. **[ ] Launch Wave 1** — the 6 fashion twins. **LaSalle first**, via Prabhjot's warm path once The Cut is live. Near-manual, founder-personal, max effort.
19. **[ ] Work LinkedIn manually for Wave 1** — ≤15 connects/day, personalize every note, profile-view first. (Never automate LinkedIn on your founder account.)

## WEEK 3–8 — Wave 2

20. **[ ] Launch Wave 2** — the 57 Designated Metro design/arts twins, automated-but-personalized via lemlist + your n8n openers.
21. **[ ] Manage replies in lemlist's tracker** — statuses: Interested / Meeting Booked / Not Now / No.
22. **[ ] Book + run discovery calls** → demos.

## WEEK 6–12 — Wave 3 + convert

23. **[ ] Launch Wave 3** — remaining Designated Metro institutions, sequenced ~60–90 days before each one's cert-expiry (compliance-angle template).
24. **[ ] Graduate live pilots to HubSpot free** — the moment you have ~3+ pilot conversations running. Only post-demo deals move there; cold leads stay in lemlist.
25. **[ ] Drive pilots to signature** using the existing pilot agreement + the tuition-ROI pricing argument.

---

## DEPENDENCIES (parallel track — The Cut)

- **[ ] Close + go-live The Cut** — gates the reference line and the LaSalle warm intro. (Separate from this campaign but feeds it.)
- Earlier open items still live: send Liza the updated pilot agreement, fill in signature/pilot dates, PDF the final docs.

---

## The 90-day funnel you're driving toward
~80 contacted → 20–30% reply → ~16–24 replies → ~10–14 calls → ~8–11 demos → **5–7 pilots.**

## Recurring discipline
- Every live deal has a **next action + a date.** No exceptions.
- Stop every sequence on reply, switch to personal.
- Re-pull the PTIRU directory monthly; newly-Designated schools = warm timing.
