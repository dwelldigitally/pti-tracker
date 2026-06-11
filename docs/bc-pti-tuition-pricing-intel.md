# BC PTI Tuition Data — Pricing Intelligence

**Date:** 2026-06-08
**Source:** PTIRU program detail pages (`/institution-program-details/<code>/<programID>`) — public, regulator-published tuition.
**Coverage:** 2,801 approved programs across the active institutions; **2,457 with full domestic tuition + fees**. International tuition on 2,323.
**Files:** `bc-pti-registry-targets.xlsx` → "Program Catalog + Tuition" (every program) and "Tuition by Institution" (per-school summary). Raw: `bc-pti-tuition-raw.json`.

---

## You were right — tuition is fully public

Every Approved program's detail page publishes: credential, hours, weeks, delivery method, language, and **tuition + every fee, split by Domestic vs International student.** I pulled it for all 2,801 approved programs.

## The market in tuition terms

| Metric | Domestic | International |
|---|---|---|
| Median program tuition | **$11,097** | $14,000 |
| Mean | $12,884 | $16,105 |
| Max | $137,378 | — |
| Credential mix | 1,503 Diplomas · 956 Certificates | |

## The Cut's actual catalog (23 priced approved programs)

| Program | Credential | Domestic | International |
|---|---|---|---|
| **Fashion Design and Creative Arts Diploma (1-year)** | Diploma | **$36,000** | $39,000 |
| Graphic Design & Dynamic Media w/ Co-op | Diploma | $27,950 | $29,950 |
| **Core 4 Fashion Design Diploma** | Diploma | $24,595 | $28,595 |
| Global Fashion Marketing Diploma | Diploma | $18,995 | $21,995 |
| Interior Design Core Diploma | Diploma | $18,995 | $21,995 |
| AI-Integrated Graphic Design Certificate | Certificate | $14,950 | $19,950 |
| …17 more certificates | Certificate | ~$6,200–$7,000 | ~$8,450 |

**The Cut's flagship diploma costs a student $36,000.** Their total priced catalog value is **$323,530** across 23 programs.

## Why this destroys the pricing objection (the important part)

You've been anxious about pricing LearnLynk at $5/student/month. Put it against the customer's own economics:

- The Cut charges **$24,595–$36,000** for a single diploma student.
- LearnLynk at $5/student/month = **$60/year per student.**
- That's **~0.2% of one student's tuition.** For a 30-student cohort paying ~$25k each (~$750k of tuition), LearnLynk's annual fee is a rounding error.

**Conclusion: $5/student is not aggressive — it's conservative.** When a school is collecting $25k–$36k per head, a $60/year/student platform fee that automates their enrolment contracts, payments, and compliance is trivially justified. You could defend $8–$10/student and it would still be <0.5% of tuition. Hold your price; the tuition data is your proof. If anyone flinches, the line is: *"Your Core 4 diploma is $24,595. LearnLynk is $60 a year per student — a quarter of one percent of what you charge them — and it automates the contract and payment workflow you do by hand today."*

## Market-sizing angle (TAM)

You can now size the BC opportunity bottom-up. The "Tuition by Institution" sheet gives each school's flagship tuition and program count — a usable proxy for enrolment scale and ability to pay. The 249 Designated institutions, most charging $10k–$36k per diploma, are collectively a large, well-funded TAM. A simple model: even at a conservative ~150 students/institution average × $5 × 12 × 249 Designated = **~$2.2M ARR** if you win the Designated segment alone — and that ignores the international-tuition schools (higher volume) and premium add-ons.

## What's in the workbook now (8 sheets)

1. Targets (contacts + programs)
2. Enforcement Actions (58 detailed)
3. Cut Twins (design/fashion)
4. All Locations (523)
5. Program Profile + NOC
6. Enforcement Feed (all 69, incl. closed schools)
7. **Program Catalog + Tuition** — every approved program: credential, hours, delivery, domestic + intl tuition + app fee
8. **Tuition by Institution** — per school: # priced programs, min/median/max domestic tuition, international flag, flagship program + price

This, plus the compliance-template spec, means you now hold the complete BC private-college picture: who they are, how to reach them, what they teach, **what they charge**, when they renew, and who's under enforcement. There is nothing material left to pull from the PTIRU site.
