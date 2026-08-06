# Meeting Prep — Excel Career College

_Date: 2026-07-21 · Source: pti-tracker DB + excelcareercollege.com + loginecc.com (live scan) · For: LearnLynk demo_

## ⚠️ Read this first: Excel is NOT a greenfield sale
Unlike Focus / LCC / Eton, Excel **already runs real software**. This is a **competitive-displacement / consolidation** conversation, the hardest of the batch. Do **not** walk in with a "get off spreadsheets" pitch — they're not on spreadsheets (the name is a coincidence). Walk in to **discover why they took the meeting despite already having tools.**

## Snapshot
- **Established 1989** (~35 years). Serious, stable institution.
- **Multi-campus:** Surrey, Victoria, Kelowna (site) + Courtenay/Comox Valley (original HQ, in registry). ~3–4 campuses.
- **29 programs**, healthcare- and practicum-heavy: Dental Assistant, Pharmacy Assistant/Technician, Healthcare Office Assistant, Veterinary Assistant; plus Business/Logistics, Hospitality (co-op), Agriculture/Aquaculture, Education & Social Services, Finance, IT (Cyber Security), Legal (Paralegal, Immigration Assistant), ESL.
- **Domestic + international.** Flagship: Hospitality Mgmt Co-op ~$24,500 intl.
- **Certification:** Designated, Certified, **expires Oct 31, 2026** — and the registry carries an **enforcement flag.** Compliance pressure is live (same shape as Eton).

## ✅ Verified tech stack (live scan 2026-07-21)
| Layer | What they use | Implication |
|---|---|---|
| **Student portal / SIS** | **classTrack** (`loginecc.com`, `@classTrack`, server-rendered w/ CSRF) | They already have a working SIS. **LearnLynk's SIS is not production-ready — do NOT pitch a day-one SIS rip-out.** |
| **CRM / lead + tour booking** | **HubSpot** (`meetings.hubspot.com/excelcollege`, hs-scripts) | Generic sales/marketing CRM — not built for PTIB enrolment/compliance. This is the wedge. |
| Payments | **Square** | Hosted checkout; likely disconnected from the student record |
| Marketing | **Meta Pixel + PixelYourSite + GA/GTM** | Most marketing-mature prospect in the pipeline — they invest in growth |
| Website | WordPress (custom "theme" child) + Contact Form 7 | Standard |
| LMS | Not detected | Ask on the demo |

## 🎯 The wedge: HubSpot + classTrack ≠ a purpose-built PTIB operating system
They have marketing (HubSpot) and a student portal (classTrack), but **stitched together**, and neither is built to run **BC private-career-college enrolment + compliance**. Where LearnLynk wins:
1. **Compliance, purpose-built — the sharpest point given the enforcement flag + Oct 31 2026 recert.** HubSpot can't produce PTIB enrolment contracts, refund schedules to the provincial minimum, disclosures, or an audit-ready record. Ask how they're preparing for recert today.
2. **One unified student record** from first inquiry → enrolment contract → payment → practicum → completion. Today that spans HubSpot + classTrack + Square + spreadsheets in between.
3. **Modern admissions + AI.** AI voice agent (English) answering/booking inquiries, and a purpose-built admissions pipeline vs. a generic HubSpot deal board.
4. **Consolidation story (long-term).** One platform instead of paying for and reconciling HubSpot + classTrack + Square.

## The single most important thing to do on this call
**Discover why they booked.** They already have tools — so something isn't working. Open with it:
> "You've clearly invested in your systems — HubSpot, a student portal, Square. I don't want to sell you something you already have. So help me understand: what made you take this meeting? What's not working the way you need it to?"

Everything after that mirrors LearnLynk to the specific gap they name. **Do not feature-dump.**

## Discovery questions (ask early)
1. "What does **classTrack** do for you today, and where does it fall short?"
2. "Where do **HubSpot and the student portal hand off** — and what falls in the gap between them?"
3. "How are you preparing for the **October recertification** — and how does the enforcement history factor in?" *(tread gently; don't say "you got flagged")*
4. "Where do your **enrolment contracts, refund calculations, and T2202s** get produced today?"
5. "How do you track **healthcare practicum placements and hours** across programs?"
6. "How consistent is all this **across Surrey, Victoria, Kelowna and Courtenay**?"
7. "What are you paying, in total, across HubSpot + classTrack + Square?"

## Demo game plan
1. **Discovery first** (questions above). Let them define the pain.
2. **Go straight to compliance** — it's your strongest differentiator vs. HubSpot/classTrack and it's timely (recert + flag). Show PTIB contracts auto-generated, refund schedule built in, e-sign, audit-ready record. *(Anonymized proof: a BC college cut post-enrolment compliance issues ~20% → under 5%.)*
3. **Then the unified record + AI** — inquiry → enrolment → practicum → completion in one place; AI voice agent (English).
4. **Frame consolidation as the direction, not a day-one rip-out.** You can co-exist with/replace HubSpot's admissions role now; classTrack's SIS core is a later conversation (be honest — your SIS is still maturing).
5. Close to a **pilot on one campus or one workflow** (e.g., contracts + compliance) to prove value without a big migration.

## Objection prep
- **"We already have HubSpot."** HubSpot is a great marketing CRM — but it can't run PTIB enrolment, contracts, refunds, disclosures or a compliance audit. LearnLynk fills exactly what HubSpot structurally can't, for a career college.
- **"We already have a student portal (classTrack)."** Good — so you know the value of purpose-built. The gap is the enrolment-to-compliance spine and one record across marketing + portal + payments. We can co-exist while we prove it; we don't ask you to rip out a working portal on day one.
- **"Switching is disruptive."** Start with one campus or one workflow (contracts/compliance). Free onboarding, we migrate; 3-month free pilot.
- **"Budget."** Consolidating HubSpot + classTrack + Square over time is a cost story, not just a spend. Pilot is free; pricing ~50% below typical, custom available.

## Decision-maker gap
No named contact on file — generic `admin@excelcareercollege.com`, (250) 334-2452. **Find out who booked the demo and their role.** A 35-year, 4-campus college has an owner/president and likely a registrar/compliance lead — identify the economic buyer vs. the champion in the room.

## Honesty guardrails (Excel-specific)
- **Do NOT pitch a day-one SIS replacement** — they have a working SIS (classTrack) and LearnLynk's SIS isn't production-ready. Lead with admissions CRM + compliance + contracts + AI + unified record.
- Voice agent = **English only.** Proof metric anonymized. Don't claim built HubSpot/classTrack/Square integrations — scope on the demo.
- Don't trash classTrack blindly — you don't yet know their pain with it. Discover first.

## Score: C+ / B− — Qualified but competitive
Established, multi-campus, real budget, live compliance trigger (good). But **incumbent SIS + CRM = real switching cost** and a harder sell than the greenfield targets. Worth pursuing *because they booked* — that signals dissatisfaction. Win it on **compliance + consolidation + AI**, lose it if you feature-dump against tools they already like.
