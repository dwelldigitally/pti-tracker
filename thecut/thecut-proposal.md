# LearnLynk Proposal — The Cut Fashion Design Academy

**Prepared for:** Liza Day (Owner), Cherry (COO), Prabhjot Kaur (Registrar)
**Prepared by:** Tushar Malhotra, LearnLynk
**Date:** 2026-05-30
**Valid through:** 2026-06-30

---

## 1. Executive Summary

The Cut Fashion Design Academy will replace manual admissions paperwork, copy-paste contract generation, and Excel-based reporting with **LearnLynk** — a Canadian-built platform purpose-fit for private career colleges. The transition runs in two phases:

- **Phase 1 (now → September):** 3-month free pilot of the CRM and admissions platform. The Cut keeps Classe365 running underneath for SIS continuity.
- **Phase 2 (September onwards):** LearnLynk SIS launches. The Cut migrates fully, retires Classe365, runs on a single platform.

| Component | Detail |
|-----------|--------|
| **Pilot period** | 3 months, free, full platform access |
| **Platform rate post-pilot** | $5/active student/month, $200/month minimum |
| **Projected cost (120 students, September)** | $600/month, or $540/month effective with 10% annual discount |
| **Migration support** | Included |
| **SIS commitment** | Production-ready by September 1, 2026 |
| **Risk protection** | 25% rate reduction if SIS slips past September |

---

## 2. What We Heard from Prabhjot

On our call May 28, Prabhjot described — in detail — the operational reality at The Cut today:

- Enrollment contracts, Letters of Acceptance, and Letters of Offer are built **manually by copy-pasting** student details into Word templates
- Class scheduling and grading inside Classe365 **"not working well"** — sections built one at a time by hand
- Transcripts are produced in **Canva**, by hand
- Documents from applicants come in by email and are uploaded manually, **not consistently**
- Reporting is done in **Excel sheets and Google Drive folders**, not pulled from the system
- The system shows ~400 "active" records (mostly graduated students) and 16 currently enrolled, with **~120 expected for September intake**

Prabhjot's direct quote: *"Copy paste, copy paste, and it's driving me crazy right now."*

She comes from Dynamics 365 + Skytech Clara at LaSalle College Vancouver. She knows what proper automation looks like — and she identified LearnLynk as the closest match she's found.

---

## 3. What LearnLynk Delivers

### Available today (live in pilot)

- **Lead & Application Pipeline** — every inquiry tracked from first touch through enrollment, with full activity timeline (calls, emails, tasks, status changes)
- **Auto-Generated Documents** — enrollment contracts, LOAs, LOOs, conditional offers built from templates with all student and program data pre-filled
- **eSign** — built-in signing flow with sequential signers (student → registrar), parental signatures for minors, approval gates for addenda
- **Digital Payments** — Stripe and Moneris integration for application fees, deposits, tuition
- **Workflow Automation** — trigger emails, document generation, tasks, and reminders when status changes, applications are submitted, or any condition is met
- **Communications** — Outlook AND Gmail/Google Workspace integration, in-app email, SMS via Twilio
- **Reporting** — pre-built advisor scorecards, flash reports, intake pipeline, financial summaries, budget vs actuals
- **Addenda System** — formal addenda workflow with draft → review → approval gates so fee waivers and scholarships require sign-off
- **Student Portal** — students self-upload documents, see their application status, complete forms
- **Audit Trail** — every action logged with who/what/when

### Coming September 2026 (rolls into pilot at no extra cost)

- **Student Information System (SIS)** — course catalog, program versioning, multi-campus support
- **Scheduling Wizard** — automated session planning per cohort, instructor assignment with qualification checks, room allocation, conflict detection
- **Grading + Attendance** — instructor portal, gradebook, attendance entry, real-time student progress
- **Degree Audit** — track required vs completed credits, course prerequisites, transcript generation
- **Instructor Portal** — self-service for grades, attendance, schedule, leave

### Not in scope (be transparent)

LearnLynk does not currently include an LMS. For course content delivery, The Cut would:
- **Option A:** Keep Classe365 LMS-only (~$75/mo standalone) post-migration
- **Option B:** Move to Moodle (free, open-source) — LearnLynk integrates bi-directionally
- **Option C:** Wait for LearnLynk LMS (no current timeline commitment)

---

## 4. Pricing Structure

### Tier 1: Platform Fee — $5 per active student per month
**$200/month minimum** | **10% off with annual billing**

Includes everything in Section 3 above. No module gating. No surprise add-ons. SIS rolls in at no extra cost when it ships in September.

| Active Students | Monthly | Annual (10% off) |
|----------------|---------|------------------|
| 16 (current) | $200 (minimum) | $2,160 |
| 50 | $250 | $2,700 |
| **120 (September projected)** | **$600** | **$6,480** |
| 200 | $1,000 | $10,800 |
| 300 | $1,500 | $16,200 |

"Active student" = currently enrolled in any program. Graduated/inactive students do not count toward your bill.

### Tier 2: Usage-Based Pass-Throughs — at cost

These are real third-party costs that scale with your usage. LearnLynk passes them through at cost. Or you can connect your own account and pay nothing to us.

| Service | Pricing | BYO Option |
|---------|---------|------------|
| SMS | $0.02/message | Connect your own Twilio → $0 to LearnLynk |
| Voice calls | $0.05/min | Connect your own Twilio → $0 to LearnLynk |
| AI actions (drafting, etc.) | First 500/month free, then $0.05/action | Connect your own OpenAI/Anthropic key → $0 to LearnLynk |

For a school your size, expect <$20/month in passthrough costs.

### Tier 3: Optional Premium Add-Ons (NOT needed for The Cut today)

These exist for larger institutions that need them. Listed here for full transparency — none are required, none are recommended for The Cut at current scale.

| Module | Monthly | Use Case |
|--------|---------|----------|
| AI Voice Agent | $200 + usage | Auto-calls and qualifies inbound leads |
| Marketing Hub | $150 | Email/SMS campaigns, lead nurture sequences |
| Broadcasts | $100 | Bulk messaging to enrolled student segments |
| Fully Custom Reporting | $300 | Custom dashboards + dedicated analyst |

---

## 5. Total Cost of Ownership — 12-Month Outlook

Projecting growth from 16 students today to ~120 students at September intake:

| Period | LearnLynk Platform | Twilio Passthrough | Total |
|--------|-------------------|-------------------|-------|
| Months 1-3 (Pilot) | $0 | ~$10 | ~$10/mo |
| Months 4-6 (Pre-September) | $200-300 | ~$15 | ~$215-315/mo |
| Months 7-12 (Post-SIS) | $600 | ~$20 | ~$620/mo |
| **12-month total** | **~$5,400** | **~$200** | **~$5,600** |
| **With annual billing (10% off)** | **~$4,860** | **~$200** | **~$5,060** |

### Comparison vs. Current Classe365 Stack

If The Cut were to turn on every Classe365 module that matches LearnLynk's functionality (CRM + SIS + Fee/Invoicing + Finance + LMS + Alumni + Degree Audit + Tasks at 101-500 student tier):

| Item | Monthly |
|------|---------|
| Classe365 core (101-500 students) | $250 |
| 7 modules × $75 | $525 |
| **Classe365 fully loaded** | **$775/month** |
| **LearnLynk at September scale** | **$600/month** |
| **Annual savings** | **~$2,100/year** |

**LearnLynk delivers more capability for ~$175 less per month** at September scale, before counting labor savings.

### ROI: Labor Time Saved

Conservative estimate based on Prabhjot's described workflow at 120 students per intake:

| Manual Task Today | Per Student | LearnLynk |
|-------------------|-------------|-----------|
| Enrollment contract by copy-paste | ~25 min | Auto-generated |
| LOA/LOO from template | ~15 min | Auto-generated |
| Document chasing via email | ~10 min | Student portal upload |
| Manual reporting | ~5 min equivalent | Pre-built reports |
| **Total per student** | **~55 min** | **~5 min** |
| **Per 120-student intake** | **~110 hours** | **~10 hours** |
| **Hours saved per intake** | | **~100 hours** |

- 3 intakes per year × 100 hours = **300 hours/year saved**
- At $25/hour blended admin cost = **$7,500/year in recovered time**
- LearnLynk annual cost (120 students, annual billing): **$6,480**
- **Net savings: ~$1,020/year** — LearnLynk pays for itself, then returns capital

---

## 6. Pilot Terms

| Term | Detail |
|------|--------|
| Duration | 3 months from contract signature |
| Cost | $0 — full platform access |
| What you do | Migrate active workflows into LearnLynk, run new intakes through it, use it daily |
| What we do | Template setup, data migration from Classe365, team training, ongoing support |
| Bridge approach | Classe365 remains running for SIS during pilot; LearnLynk handles CRM/admissions |
| Cancellation | No fee, no obligation. Full data export if you walk away. |

---

## 7. Post-Pilot Contract Terms

| Term | Detail |
|------|--------|
| Billing | Monthly default; annual option saves 10% |
| Commitment | No long-term lock-in. 30-day cancellation notice. |
| Rate lock | $5/student rate locked for 12 months from contract signature |
| Future rate changes | Capped at 10% annually or CPI, whichever is lower. 60-day written notice. |
| September SIS migration | Data migration from Classe365 included at no charge |
| Data ownership | Your data is yours. Full export anytime in standard formats. |
| Support | Email and scheduled call support included. Premium support tiers available. |

---

## 8. The September SIS Commitment

LearnLynk SIS will be production-ready by **September 1, 2026**. This commitment is contractual.

If SIS is not delivered by September 1:
- Your post-pilot platform rate is **reduced by 25%** until SIS ships
- Your pilot period is **extended at no cost**
- You retain the right to **cancel without penalty**

This protects you from delivery risk and aligns our incentives with yours.

---

## 9. Recommended Timeline

| Phase | Week | Activity |
|-------|------|----------|
| Kickoff | Week 1 | Pilot agreement signed. Migration call scheduled. |
| Configuration | Weeks 1-2 | Template setup (contracts, LOAs, LOOs), program catalog, lead form configuration |
| Data migration | Weeks 2-3 | Student records, application history exported from Classe365 and imported into LearnLynk |
| Training | Week 3 | Prabhjot, Justine, admissions advisors trained on the platform |
| Soft go-live | Week 4 | New inquiries flow into LearnLynk. Existing applications continue in parallel. |
| Full go-live | Week 5-6 | All admissions workflows on LearnLynk. Classe365 continues for SIS only. |
| September | September 1 | SIS launches. Data migrated. Classe365 retired or kept LMS-only. |
| End of pilot | Week 13 | Pilot review. Decision to continue (default) or walk away. |

---

## 10. About LearnLynk

LearnLynk is built specifically for **Canadian private career colleges** by a team with **7+ years inside higher education admissions, registrarial, and operations**. Founder previously worked at and around Western Community College (Surrey, BC), LaSalle College Vancouver, and other institutions across the BC private training landscape.

Current pilot customers include **Western Community College (Surrey, ~5,000 students)** alongside The Cut's planned engagement.

Built-in compliance for:
- PTIB (Private Training Institutions Branch, BC)
- IRCC / DLI tracking (when international students apply)
- T2202 generation
- CASL consent management
- BC statutory refund policies

---

## 11. Next Steps

To move forward:

1. **Sign the pilot agreement** (separate 1-page document — included with this proposal)
2. **Schedule kickoff call** within 7 days of signature
3. **Template walkthrough** in week 1 — we collect your enrollment contract, LOA, LOO templates and configure them in LearnLynk
4. **Data migration discussion** — identify what gets migrated and what stays in Classe365 during the pilot

If you have questions before signing, we can address them on Saturday's call or by email at any time.

---

## Appendix A: Contact

**Tushar Malhotra**
Founder, LearnLynk
[Phone]
[Email]
[Calendar link]

---

## Internal Notes (Strip Before Sending)

### Pre-meeting checklist
- [ ] Replace "[Phone]", "[Email]", "[Calendar link]" with real values
- [ ] Update date stamps if meeting slips
- [ ] Print 3 copies for the meeting (Liza, Cherry, Prabhjot)
- [ ] Convert to PDF for sending

### What to do if Cherry pushes back on price
- DO NOT discount further than the 10% annual discount during the meeting. If pressed: "The pricing is structured to be defensible across all our customers — I can't change the per-student rate, but I can offer terms flexibility (longer notice on price changes, extended pilot, custom training)."
- If price is a hard blocker: offer to extend the pilot 1-2 months (low cost to you, high value to them)

### What to do if Cherry asks about competitors
- Don't mention Classe365 unless they do. If they do: "Classe365 is a strong product for institutions that don't need automation. Our pitch isn't that they're bad — it's that you've outgrown them."
- If they mention enterprise tools (Salesforce, Ellucian): "Those are built for institutions 10x your size. You'd be paying enterprise pricing for features you'd never use."

### What to do if they want to negotiate the SIS commitment
- The 25% reduction is fair. Don't extend further.
- If they want a HARDER commitment (penalty clauses): offer to put it in writing as a contractual term with specific delivery milestones

### What to NOT promise on Saturday
- Specific feature roadmap dates beyond September SIS
- LMS timeline (no commitment — be honest)
- Integration with specific tools they haven't asked about
- Pricing changes you can't actually honor
