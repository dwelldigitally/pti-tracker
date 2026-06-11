# BC PTI Registry — The Authoritative Target Universe

**Date:** 2026-06-08
**Source:** PTIRU official directory (`privatetraininginstitutions.gov.bc.ca/students/pti-directory`)
**Method:** Pulled the directory's backend data endpoint directly (`/institution-lookup-institution-load`) — the full 1,859-record dataset behind the search UI, not a scrape.
**Files:**
- `bc-pti-registry-targets.xlsx` — cleaned, two sheets (290 unique active institutions + all 523 certified locations)
- `bc-pti-registry-raw.json` — raw 1,859-record payload (backup / re-processing)

---

## Yes — and this is the list you actually want

The PTIRU directory is the **legal registry of every private training institution in BC.** To enrol students, charge tuition, and issue credentials in BC, a private school *must* be certified here. That makes this the complete, authoritative universe of LearnLynk's buyers — far better than the D7 scrapes, which were guesses with 85% noise.

**The Cut is in it: `ID-04275`, The Cut Fashion Design Academy, Vancouver, "Designated", "Certified, renewing."** That validates both the dataset and the ICP — and tells you The Cut is a **Designated** institution, the higher regulatory tier (see below).

## The numbers

| Cut | Count |
|---|---|
| Total records in registry (incl. closed/historical) | 1,859 |
| **Active certified locations** (the directory's "Certified" view) | **523** |
| **Unique active certified institutions** (deduped by PTI ID) | **290** |
| — of those, **Designated** (The Cut's tier) | **249** |
| — Registered (lower tier) | 25 |
| — Interim Designated | 16 |
| **Designated institutions in Metro Vancouver / Fraser** | **183** |
| Already have contact info (matched from your D7 data) | 98 |
| Carry an enforcement flag (approach with care) | 32 |

**Your real addressable market in BC: ~290 institutions, 249 of them Designated.** Concentrated in Metro Vancouver/Fraser (183 Designated). That's the number to plan outreach and revenue around — not the 5,250 D7 rows.

## Designated vs. Registered — why it matters for the pitch

This is the single most useful field in the registry, and the D7 data didn't have it:

- **Designated** (249) — the higher tier. These institutions can access **StudentAid BC**, enrol **international students**, and must meet stricter standards. That means they run **real admissions pipelines, enrolment contracts, financial-aid workflows, and compliance reporting** — exactly the work LearnLynk automates. **The Cut is Designated.** These are your prime targets.
- **Registered** (25) — lower tier, smaller/short programs, lighter obligations. Weaker fit; deprioritize.

So lead generation should target the **249 Designated institutions**, and within those, the **183 in Metro Van/Fraser** are your reachable, reference-adjacent first wave.

## What the registry gives you — including full contact data

Each institution's detail page (the "Contact Details" tab you spotted) carries a complete, authoritative record. I pulled the detail page for **all 290** active institutions directly from the same backend. Per institution you now have:

- PTI ID, operating name, legal entity name, previous operating names
- Every campus location + full mailing address + city + region
- **Email, Phone, Fax, Website** — official, regulator-held contact details
- Certificate type (Designated/Registered/Interim) + status
- **Certificate expiry date** — a renewal-timing signal (more below)
- Enforcement-action flags
- Programs list (per institution, available via the same detail view)

**Coverage of the 290 active institutions:**

| Field | Filled | % |
|---|---|---|
| Phone | 290 | **100%** |
| Email | 287 | **98%** |
| Website | 280 | 97% |

This is dramatically cleaner than the D7 cross-match (which only hit 98/290 by fuzzy name). For The Cut, the registry returns the owner directly: **liza@the-cuttingroom.com / thecutfashionacademy.com / 604-396-9767** — no enrichment needed. The master sheet now ships with real contacts on virtually every row.

**Send-ready first wave:** **182 institutions** are Designated + in Metro Vancouver/Fraser + have an email on file. That's your ready-to-go outreach list the moment The Cut is a usable reference.

## Certificate expiry = free timing intelligence

The registry exposes each institution's certification expiry. A school in its **renewal window** is paying attention to compliance, re-evaluating systems, and has budget cycles open — the warmest possible moment to pitch admissions/records software.

- **96 institutions (incl. The Cut) expire July 31, 2026** — they're renewing *right now*. Prime timing.
- Another ~50 expire Sept–Dec 2026.

Sort the outreach calendar by expiry: hit each institution ~60–90 days before its renewal date, when records/compliance is top of mind.

## How this changes the plan

1. **Replace the D7-derived "107 BC colleges" with this.** The D7 list was a keyword scrape that mixed in K-12, daycares, and public universities. This 290 is the clean, legally-defined set — every one is a private institution that charges tuition and runs admissions.
2. **Tier by designation, not by guess.** Designated + Metro Van + The Cut as the reference = your first 183-target wave. The Cut email opens with: *"We just took The Cut Fashion Design Academy — a fellow PTIRU-Designated Vancouver institution — fully live on enrolment contracts, admissions, and payments."* Every recipient is regulated under the same body as The Cut. Maximum relevance.
3. **Use enforcement flags as a signal.** 32 active institutions carry enforcement actions (compliance orders, penalties). Two reads: either avoid (risk), or target (a school under a compliance order has acute pain around record-keeping and student protection — LearnLynk's audit trail + contract automation is a direct remedy). Your call on risk appetite; the flag is in the sheet either way.
4. **The registry refreshes.** PTIRU updates certifications continuously (note all the "Certified, renewing" statuses). This list is a snapshot dated today — re-pull quarterly to catch new entrants (a newly-Designated school is a school actively building admissions = warm timing).

## Caveats

- "523 locations vs. 290 institutions" — chains (Academy of Learning, Sprott Shaw, CDI) have many campuses under one PTI ID. I deduped to the institution for outreach; the location sheet is there if you want per-campus geography.
- Contact match rate (98/290) is name-fuzzy against D7; verify before sending. The ~190 unmatched aren't missing from the market — they just need a 30-second website lookup each.
- The registry covers **private** institutions only. Public colleges/universities (different motion, enterprise SIS) are correctly excluded — that's a feature, not a gap.

## Programs + Enforcement (now pulled for all 290)

I pulled the **Programs** list and **Enforcement Actions** for every active institution from the same directory backend. The master workbook (`bc-pti-registry-targets.xlsx`) now has four tabs:

1. **Targets (contacts+programs)** — 290 institutions: contacts, cert expiry, program count, top program categories, enforcement flag, Cut-twin flag.
2. **Enforcement Actions** — 58 actions across 32 institutions, one row each, with full detail text.
3. **Cut Twins (design-fashion)** — 57 institutions teaching design/fashion/arts programs.
4. **All Locations (523)** — every campus.

### Enforcement actions — the full picture
58 actions across 32 of the 290 active institutions:

| Action type | Count |
|---|---|
| Compliance Order | 29 |
| Administrative Penalty | 26 |
| Suspension | 2 |
| Refund Order | 1 |

Each row carries the regulator's verbatim detail (e.g. *"contravened section 41(2) of the Private Training Act by engaging in advertising that is false, misleading or deceptive"*). **Sales read:** a school under a compliance order has acute, documented pain around record-keeping, advertising claims, or student protection — LearnLynk's audit trail, contract automation, and compliant document generation are a direct remedy. These 32 are not "avoid" — handled with tact, they're *higher* intent. The email angle writes itself: "tighten your compliance posture before your next PTIRU review."

### The bullseye: 6 direct fashion-design peers to The Cut
Of the 57 design/arts twins, these teach **actual fashion design** — the closest possible lookalikes:

| Institution | City | Contact | Note |
|---|---|---|---|
| **LaSalle College Vancouver** | Vancouver | kkiely@lasallecollegevancouver.com | **Prabhjot's former employer — warm-intro path** |
| **Blanche Macdonald Centre** | Vancouver | info@blanchemacdonald.com | Famous BC fashion/makeup school |
| **JCI Institute** | Vancouver | info@jcinstitute.com | Core Fashion Design + Co-op |
| **VCAD** | Vancouver | (campus-support) | Fashion Design + Merchandising |
| **Pacific Design Academy** | Victoria | inform@pacificdesignacademy.com | Fashion Design |
| **Institute of Technology Development Canada** | Vernon | Soheil@itdcanada.ca | Fashion Design Diploma + Textiles |

**LaSalle is the standout:** Prabhjot (your champion at The Cut) came from LaSalle College Vancouver. Once The Cut is live, she's a potential warm intro into a much larger fashion school running the exact same workflows. That's your single highest-probability second deal.

## Next move (recommended)

Everything is pulled and send-ready. The only thing gating outreach is The Cut going live as a reference. When it is:
1. Start with the **6 fashion peers** (LaSalle first, via Prabhjot) — tightest possible "we are you" pitch.
2. Expand to the **57 design/arts twins**, then the **182 Designated Metro-Van** wave.
3. Sequence by **cert-expiry date** (hit each ~60–90 days pre-renewal) and use **enforcement flags** as an intent signal for a compliance-angle variant.
