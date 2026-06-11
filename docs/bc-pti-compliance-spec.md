# BC PTIRU Compliance Spec — What LearnLynk Must Generate

**Date:** 2026-06-08
**Source:** PTIRU Forms, Templates & Resources library (`privatetraininginstitutions.gov.bc.ca/form-library`)
**Templates downloaded:** `sales/prospects/pti-regulated-templates/` (14 official .docx/.xlsx)

This is the most strategically important find from the PTIRU site — and it's about the **product**, not the lead list. The regulator publishes the exact document templates every BC private institution is legally required to use. These define what LearnLynk's document-generation, refund, and compliance features must produce to be a turnkey fit for all 290 institutions (The Cut included). Match these and LearnLynk is not just "a CRM" — it's a BC-PTIRU-compliance engine, which is the real moat against Classe365 (a generic Singapore tool that knows nothing about BC regulation).

## 1. Student Enrolment Contract (the core LOA/contract)

`student-enrolment-contract-approved-program-sample.docx` — the contract every Approved-program student must sign. LearnLynk's contract generator must populate, at minimum:

**Institution block:** legal name, operating name, location mailing address/phone/email, and the designation status line *"[Institution] is [registered/interim designated/designated] by the PTIRU."*

**Student block:** Last/First/Middle/Usual name, **Personal Education Number (PEN)**, mailing address (+ Canadian address if different), phone, email, **International Student flag**, **study-permit status** (and alternate authorization if no permit).

**Program block:** admission requirements, program outline, start/end dates, credential, delivery method, total hours.

**Financial block:** tuition, all related fees (application, administrative, assessment, textbooks/materials), and an optional **payment plan schedule**.

> Two variants exist: **Approved Program** and **Program That Does Not Require Approval**. LearnLynk should template both and pick based on the program's PTIRU approval status (a field we already pulled — see "Program Profile + NOC" sheet).

## 2. Tuition Refund Policy / Schedule (the refund engine spec)

`tuition-refund-policy-approved-program-sample.docx` — the **legally mandated refund schedule**. LearnLynk's refund module must implement these exact tiers:

| Trigger | Refund due |
|---|---|
| Withdrawal/dismissal ≤7 days after signing **and** before start | **100%** of tuition + all fees (except application fee) |
| >7 days after signing, before start | Institution keeps **≤10% of tuition, max $1,000** |
| After start, ≤10% of program delivered | Institution keeps ≤30% of tuition |
| After start, 10–30% delivered | Institution keeps ≤50% of tuition |
| Student never attends ("no-show") / dismissed | Separate sub-rules |
| Institution misled student, or ceases to be certified | Dedicated claim forms (3 downloaded) |

This is a deterministic, regulation-defined state machine — exactly the kind of thing LearnLynk's `refund_lifecycle` aggregate should encode, and exactly what a generic CRM like Classe365 cannot do for BC.

## 3. Required Policy Suite (every PTI must have these)

Downloaded samples LearnLynk can offer as built-in, pre-filled templates during onboarding — a tangible "we set up your whole compliance binder" selling point:

- Attendance Policy, Dismissal Policy, Dispute Resolution Policy, Grade Appeal Policy
- Sexual Misconduct Policy, Respectful & Fair Treatment of Students Policy
- **Student Statement of Rights** — required disclosure, published in 11 languages (English, Punjabi, Hindi, Chinese, Korean, Japanese, Spanish, Portuguese, French, Bengali, Urdu) — directly relevant to international-student-heavy schools.

## 4. Annual Fees Calculator

`annual-fees-calculator.xlsx` — the PTIRU's own formula for the annual regulatory fee each institution owes (based on revenue/enrolment). Useful for two reasons: (a) it encodes the fee tiers, and (b) the revenue bands inside it are a proxy for institution size — helpful for your $5/student pricing conversations.

## Why this matters for the sale

- **Displacement wedge vs. Classe365:** "Your current CRM generates none of your PTIRU-required documents. LearnLynk produces the enrolment contract, refund schedule, and Statement of Rights to BC spec, automatically." That is a concrete, regulator-backed gap no generic tool closes.
- **Onboarding accelerator:** Ship these as pre-loaded templates so a new institution is compliance-ready on day one of the pilot.
- **Product roadmap input:** The enrolment-contract field list and refund tiers should be encoded directly into LearnLynk's contract/refund modules. Cross-check against the current implementation before the September SIS launch.

## Files

- `pti-regulated-templates/` — 14 official templates (enrolment contracts ×2, refund policy + 3 claim forms, 6 policies, Statement of Rights, fees calculator)
- Program approval status + career-outcome (NOC) data per institution → "Program Profile + NOC" sheet in `bc-pti-registry-targets.xlsx`
- Full 69-record enforcement feed (incl. cancelled/closed schools like Sterling College, Canadian Tourism College) → "Enforcement Feed (all 69)" sheet
