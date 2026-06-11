# BC Private College Outreach — The Cut Lookalike Play

**Date:** 2026-06-08
**Source:** D7 Lead Finder exports in Downloads (4 files, 5,250 raw business records)
**Companion file:** `bc-college-outreach-targets.xlsx` (107 ranked BC targets with email + phone + website)

---

## Direct answer: Is The Cut in the data?

**No — confirmed across every sheet of all 37 xlsx files in Downloads (global search: 0 hits).** Not in the four D7 exports, and not in the hand-built research file either. You sourced The Cut purely through Prabhjot's LinkedIn DM. The "cut" name-matches in the raw D7 data are metal-cutting shops, hotels, and a key-cutting kiosk — not the academy.

That doesn't matter. The strategic point you made is the right one: **The Cut is a template, and the data is full of the same template.**

### Two source files matter (not one)
1. **D7 Lead Finder exports (4 files, single-sheet each — fully scanned).** Raw local-business scrapes → 107 BC private colleges with contact data. Cold, broad, scrape-grade emails.
2. **`comprehensive_canadian_colleges_research.xlsx` (82 colleges, hand-researched).** Richer columns — **Current SIS, Pain Points, Budget Estimate, Priority, Call Status.** This is a real pipeline file. Note: its budget estimates ($20K–$150K+) reflect an older enterprise/public-college motion, *not* the $5/student SMB model we built for The Cut. **Flag:** it lists **Western Community College (Surrey) as "Active client / PILOT."** If that's a real pilot, it reframes The Cut's "first paid customer" status — worth reconciling.

**Net-new BC private targets from the research file (not in D7):** Ashton College (Vancouver/Abbotsford), Vancouver Career College, Western Community College (already marked a client). These are now in the **"Research File (SIS+Budget)"** tab of `bc-college-outreach-targets.xlsx`.

## What's actually in the D7 files

| File | Rows | What it is |
|---|---|---|
| `D7_Bulk_CSV_Burnaby_Comp` | 127 | Burnaby colleges + universities (the tightest education scrape) |
| `D7_Bulk_CSV_Community_College` | 604 | National "community college" scrape (BC + Toronto + Quebec) |
| `D7_Bulk_CSV_Wwstc` | 4,256 | Broad Metro Vancouver business scrape (contractors, childcare, grocery — mostly noise) |
| `D7_Bulk_CSV_Delta_Wwstc` | 267 | Delta-area businesses (grocery/food — noise) |

Each row carries: name, phone, email, website, category, full address, city/region, Google star rating + review count, social handles (FB/IG/LinkedIn), Instagram follower counts, and ad-platform / pixel signals. That's enough to personalize cold outreach without any extra enrichment.

After stripping noise (contractors, clinics, retirement homes, K-12 Montessori) and public institutions that run enterprise SIS (UBC, SFU, BCIT, Douglas, VCC, KPU — not a fast SMB sale), the education-relevant universe is:

- **771** raw education-category rows →
- **107** BC private colleges with usable contact data →
- **~69** prime targets that look exactly like The Cut.

## The thesis holds: The Cut is one of ~69 near-identical BC targets

The Cut is a small, PTIB-registered private career college, mostly domestic students, running a weak generic CRM (Classe365), no document generation, no Canadian-compliant LOA/LOO automation. **That profile repeats across Metro Vancouver dozens of times.** Same pain (manual admissions, contracts in Word, no SIS, paying $100+/module for a form tool), same buying committee (owner + registrar/admissions lead), same deal size.

### Tier 1 — Closest twins to The Cut (27)
Small private **career / arts / design / culinary / language / vocational** colleges. These have the strongest "you are us" resonance — lead with The Cut as the reference customer once it's signed.

Standouts to hit first:
- **Visual College of Art and Design (VCAD)** — Vancouver, design school, *direct category match to The Cut*
- **Vancouver Institute of Media Arts (VanArts)** — Vancouver, art/media
- **Pacific Institute of Culinary Arts** — Vancouver, vocational arts
- **Arbutus College of Communication Arts** — Vancouver
- **Create Career College (CCC)** — Burnaby, vocational + language
- **West Coast College of Health Care** — Surrey
- **Vancouver Premier College of Hotel Management** — Vancouver
- **BCTI Brar Career Training Institute** — Surrey, vocational/technical
- **Pacific Vocational College** — Burnaby
- Plus 9 language schools (VGC, CCEL, VLC, L'Harmonie, etc.) and several arts academies

### Tier 2 — Established BC private colleges, full contact (42)
Larger/multi-campus private colleges. Bigger deals, slightly longer sales cycle, but the same core gap:
- **Stenberg College**, **Brighton College**, **Alexander College**, **Eton College**, **Cambria College**, **Westminster College**, **Guildford College**, **Excel Career College**, **Drake Medox College**, **Royal Metro College** (cosmetology), **Sprott Shaw** + **CDI** (chains — multi-location upside), and ~30 more.

Full ranked list with every contact is in `bc-college-outreach-targets.xlsx` (sorted by data completeness).

## Why this is the right wedge

1. **Reference selling.** Once The Cut is live, every Tier-1 email opens with: *"We just put [The Cut], a Vancouver design academy your size, fully live on contracts + admissions + payments. Same problem you have with Classe365 — here's the 6-week before/after."* That's a warm-cold email with a local, same-category proof point.
2. **No new research needed per lead.** D7 already gives you the registrar-grade contact, the website (to spot Classe365/WordPress), and the review count (to gauge size). You can personalize 20 emails in an afternoon.
3. **Concentrated geography.** 39 in Burnaby, 26 in Surrey, 20 in Vancouver. You can do in-person drop-ins or a single Lower Mainland roadshow.

## Recommended next moves

1. **Don't outreach until The Cut signs and is mid-pilot.** The reference is the whole unlock. Sending now wastes the best targets on a cold pitch.
2. **Pre-qualify the Tier-1 27 by tech stack.** Quick pass on each website footer/login to flag who's on Classe365, Salesforce, or nothing — that's your displacement vs. greenfield split. (I can script this against the `website` column.)
3. **Build one reusable sequence** off The Cut case study: email 1 (same-category proof), email 2 (the Classe365 cost math you already built), email 3 (LOA/LOO compliance angle), LinkedIn touch to the registrar.
4. **Hold the public institutions out.** Douglas/VCC/BCIT/Yorkville etc. are in the data but need procurement + enterprise SIS — wrong motion for a founder-led close. Revisit post-traction.

## Caveats

- D7 emails are scraped — expect 10–20% bounce; some are generic `info@` rather than the decision-maker. Treat them as a first touch, then find the registrar/owner by name (Prabhjot-style) on LinkedIn.
- The national `Community_College` file inflates raw counts with Ontario/Quebec rows; I excluded non-BC from the 107. If you ever want to go national, the same filter rebuilds an ON/QC list instantly.
- "Private college" in BC spans PTIB-registered career colleges and a few unregistered tutoring shops — verify PTIB registration before a serious push (it signals they run real admissions/contracts, which is where LearnLynk wins).
