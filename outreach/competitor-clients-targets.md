# Competitor Clients in BC — The Displacement Wave

**Date:** 2026-06-08
**What this is:** The 36 BC private colleges we can prove are running a **named LearnLynk competitor**. These are your highest-intent targets — they've already decided they need this software category, they're already paying, and you have documented gaps for every one of their vendors (`sales/competitors/`).
**Source:** Deep portal-aware detection (homepage + 18 portal subdomains + login-redirect fingerprinting) cross-referenced with the PTIRU dataset. Workbook: `bc-pti-registry-targets.xlsx` → "Competitor Clients (36)" sheet.

---

## Why this beats every other wave

A "likely manual" school has to be *convinced the category matters*. A competitor's client already believes it — your job is just to be the better choice. Shorter sales cycle, warmer conversation, and you walk in knowing exactly what their tool can't do.

**Honest floor, not ceiling:** 36 is the *detectable* count. Schools running an internal competitor login with no public portal link won't all show up, and ~10 schools had no reachable site. So the true number is higher — but these 36 are confirmed with evidence.

---

## The competitor breakdown

| Competitor | # BC schools | What it is | Your displacement angle (from your gap analyses) |
|---|---|---|---|
| **HubSpot** | 16 | Generic CRM, no SIS, no education logic | "A generic CRM bolted onto a college. It can't generate a PTIRU enrolment contract, run the refund schedule, or track a student record. You've duct-taped a sales tool to an admissions problem." |
| **Classe365** | 5 | Form-centric SIS/CRM, global, weak Canadian fit | "No PTIRU enrolment-contract generation, no Canadian compliance, no AI. The exact gap The Cut left it for." *(proven displacement)* |
| **CampusLogin** | 5 | CRM+SIS for career colleges (Campus Connect Group) | "Solid lifecycle coverage, but zero AI copilot, no PTIRU compliance automation, no smart routing or SLA enforcement. You're running a 2015 CRM in 2026." |
| **Zoho** | 5 | Generic SMB CRM | "Cheap and generic — no SIS, no enrolment contracts, no Canadian compliance. You're paying for a CRM and still doing admissions by hand." |
| **MySIS** | 4 | Basic SIS | "A bare SIS with no intelligent CRM, no AI, no compliance engine, no enrolment-contract automation in front of it." |
| **ClassTrack** | 3 | Lightweight LMS/tracking | "Tracks courses, but there's no admissions CRM, no contract generation, no PTIRU compliance — the whole front of the funnel is missing." |
| **Salesforce** | 3 | Enterprise CRM | "Powerful but generic and heavy — no native PTIRU compliance or enrolment contracts, and overkill cost for a school your size." |
| **HEM / Mautic** | 1 | Montreal CRM + separate student portal | "Two fragmented products on open-source Mautic, no AI, no PTIRU automation. One system beats a stitched-together pair." |
| **Orbund** | 1 | Basic SIS | "A no-frills SIS — no intelligent CRM, no AI copilot, no compliance scanning." |
| **MS Dynamics** | 1 | Enterprise CRM | "Generic enterprise CRM, no education or PTIRU fit, heavy to run." |

*(Several schools run more than one — see the multi-vendor targets below.)*

---

## Priority targets (the standouts)

### 🥇 Tier 1 — the cleanest displacement stories
- **JCI Institute** — runs **Classe365** (`online.jcinstitute.com`) **+ HubSpot**. A fashion twin AND a competitor client: they've stitched an SIS to a generic CRM. *"You're paying for two systems that still don't generate your PTIRU contracts — and you're a fashion school, exactly who we built The Cut's setup for."* Already in your Wave-1 list — this makes it even stronger.
- **DEA Canadian College** — runs **CampusLogin + Classe365 + HubSpot** simultaneously. Three competitors, maximum fragmentation. The "consolidate everything into one" pitch writes itself.
- **The Cut** — Classe365 (your reference; don't outreach — validates detection).

### 🥈 Tier 2 — the CampusLogin chain (multi-campus upside)
- **Academy of Learning College** — **CampusLogin** across **Richmond, Vancouver-Broadway, Victoria, + Surrey (MySIS)**. A franchise on a direct competitor. Land one campus, template the rest. CampusLogin has no AI and no PTIRU compliance — your clearest feature-gap win.
- **Drake Medox College** — CampusLogin (`my.drakemedoxcollege.ca`).

### 🥉 Tier 3 — Classe365 + multi-vendor language schools
- **SELC College / SELC Language College** — Classe365 + HubSpot + Zoho (three tools).
- **Western Community College** — HubSpot + MySIS. ⚠️ **Note:** your earlier research file flagged WCC as a possible existing pilot/client — reconcile before outreach (don't pitch your own customer).
- **ILAC, IH Career College, Cambridge College, Crescent Bay (Cambie), Career City, Strava, Greystone, ILSC, Bayswater, Edison** — all detectable competitor clients with contacts + tuition in the sheet.

---

## How to use this

1. **Make these Wave 1.5** — slot the 36 right behind the 6 fashion twins, ahead of the cold "likely manual" schools. They're warmer.
2. **Personalize by competitor, not just by school.** The copy pack's `{{tech_line}}` already supports this — use the per-competitor angle above as the opening line. "I noticed {{school}} runs CampusLogin…" lands because it's specific and true.
3. **Lead with the gap they feel.** For every competitor you have a full gap analysis in `sales/competitors/`. Pull the one or two gaps that hurt most (no PTIRU compliance, no AI, no enrolment contracts) — don't list all of them.
4. **The CampusLogin chain (Academy of Learning, 4 campuses) is a mini-platform deal** — worth a tailored approach to whoever owns software for the franchise.
5. **Exclude The Cut and (pending reconciliation) WCC** — your own customers.

---

## Web-search straggler pass — 7 MORE competitor clients found (automated detection missed all of them)

Ran the `"school name" + student login` web-search pass on the top 18 high-value Designated "manual" schools. It found **7 named/SIS competitor clients** that automated detection scored as nothing — because they hide at non-standard URLs the crawler can't guess. (See "Web-Search Verified (18)" sheet.) This confirms 36 was a floor: the real competitor-client count is meaningfully higher.

| School | Vendor found | Evidence | Note |
|---|---|---|---|
| **Western Maritime Institute** | **CampusLogin** | `student1.campuslogin.com` | Direct competitor |
| **Stenberg College** | **SunRaye SAS** + Moodle | `sunraye.com/sci` | Direct competitor (you have `sunraye.md`) |
| **Discovery Community College** | **SunRaye SAS** | `sasystem.com/discovery` | Direct competitor |
| **CICCC** | **Classe365** | `ciccc.classe365.com` | Direct competitor |
| **LaSalle College Vancouver** | **Omnivox (Skytech)** | omnivox subdomain | ⭐ See note below |
| **Multihexa College BC** | **Omnivox** + Moodle | `collegemultihexa.omnivox.ca` | SIS competitor |
| **VanArts** | **Fedena (Foradian)** | `my.vanarts.com` ("Powered by Fedena") | Low-cost SIS |

### Three things worth acting on

1. **⭐ LaSalle runs Omnivox/Skytech — which is exactly the "Skytech Clara" SIS Prabhjot told you about.** This connects the dots: your champion already knows this stack from the inside. When you pursue LaSalle via her warm intro, you're displacing a system she personally used — she can tell you precisely where it falls short. That's an unfair advantage.

2. **Two newly-discovered competitors to add to your tracking** (`sales/competitors/`): **Omnivox** (Skytech Communications — Quebec-based SIS/portal used by LCI and Multihexa) and **Fedena** (Foradian — low-cost open-source-ish SIS). SunRaye you already track. Worth a short gap-analysis on Omnivox since it's the LCI-network standard.

3. **Eminata = one displacement, three schools.** CDI College + Vancouver Career College + VCAD all run the same in-house legacy **SecureLMS (ASP.NET)** — no modern SIS/CRM. It's a custom 2010-era stack with no AI, no PTIRU automation. Big, slow (group buyer at Campus Support), but a 3-campus prize. Keep as a later enterprise play, not a 90-day pilot.

### The custom/home-grown crowd (also displaceable, softer than they look)
ITD Canada (Laravel), VFS (Laravel + Moodle), Sprott Shaw (custom "Fast" + Moodle), Brighton (Canvas + in-house myBC) all run **home-grown portals** — no vendor support, thin features, maintenance burden on them. Angle: *"You're maintaining your own admissions software — that's engineering time you could spend teaching. LearnLynk gives you a supported, PTIRU-compliant platform so you stop being a software company."*

### True greenfield (no real SIS/CRM — easiest "you have nothing" pitch)
Eton (Moodle + manual), Taylor Pro (WP plugin), ISS LCC (WordPress/WooCommerce), New Image (manual), Ashton (Google Classroom only). These genuinely run admissions by hand — the original greenfield thesis holds for them.

## Batch 2 web-search (ranks 19–54) — 7 MORE named-competitor clients

Web-searched the next 36 stragglers. Found **7 more named/SIS competitor clients** — including two on **AmpEducator** (a key competitor that automated detection never caught because it's white-labeled on the school's own domain):

| School | Vendor | Evidence | Note |
|---|---|---|---|
| **Capital College** | **AmpEducator** | `portal.capitalcollege.ca` | Direct competitor (white-labeled) |
| **Insignia College** | **AmpEducator** | `insignia.ampeducator.com` | Direct competitor |
| **Universal Learning Institute** | **MySIS** | `myuli.ca` ("Powered by MySIS") | Direct competitor |
| **Heritage Community College** | **MySIS** | `myhccbc.com` ("Powered by MySIS") | Direct competitor |
| **Cambria College** | **ClassTrack** | `mycambria.ca` | Direct competitor |
| **Automotive Training Centre** | **HEM Online Application** | `hem-online-application` S3 | Direct competitor |
| **ILAC International College** | **EDMISS (Equator IT)** + Moodle | `ilac.equatorit.net` | Niche SIS |

Plus the rest of batch 2 sorted into: **10 LMS-only** (Moodle/Canvas/Brightspace/Thinkific — greenfield CRM), **4 custom/in-house** (Pacific Rim "RecordKeeper", Excel "loginecc", VANAS+, Canadian Aviation "EMS" — displaceable, no vendor support), and **14 true greenfield** (manual/paper/Google Docs/MS Teams — incl. Pacific Design Academy, Canadian College, Royal Metro, Arbutus). All in the "Web-Search Verified (54)" sheet.

## Consolidated competitor map (automated + 54 web-searched)

| Competitor | BC clients found | Type |
|---|---|---|
| **HubSpot** | 16 | Generic CRM |
| **Classe365** | 6 | Direct (SIS/CRM) |
| **CampusLogin** | 6 | Direct (SIS/CRM) |
| **MySIS** | 6 | Direct (SIS) |
| **Zoho** | 5 | Generic CRM |
| **ClassTrack** | 4 | Direct (SIS) |
| **Salesforce** | 3 | Generic CRM |
| **AmpEducator** | 2 | Direct (SIS/CRM) ⭐ new |
| **SunRaye** | 2 | Direct (SIS) ⭐ new |
| **Omnivox/Skytech** | 2 | SIS ⭐ new |
| **HEM/Mautic** | 2 | Direct (CRM) |
| **Fedena, EDMISS, Orbund, MS Dynamics** | 1 each | SIS/CRM |

### Updated tally
- **36** via automated detection
- **+14** named/SIS competitor clients via web-search (54 stragglers searched: batches 1 + 2)
- **= ~50 confirmed competitor/SIS clients** — plus ~14 custom/in-house stacks (also displaceable) and a large LMS-only + true-greenfield population.
- **Coverage so far:** 90 of 290 schools have a confirmed system or confirmed-manual status. ~155 Designated stragglers remain un-web-searched.

### What this changes strategically
1. **The category is more penetrated than the homepage scan implied** — but heavily on *weak, niche, or generic* tools (MySIS, ClassTrack, AmpEducator, SunRaye, Omnivox, plus HubSpot/Zoho as generic CRMs). None are AI-native or PTIRU-purpose-built. Every one has a documented gap.
2. **AmpEducator, MySIS, ClassTrack, SunRaye, Omnivox are the SIS competitors you'll actually run into** — more than the US-centric ones (STARS, Diamond, poliSCHOOL) which didn't appear in BC at all. Prioritize gap analyses on these five.
3. **The custom/in-house crowd is a clean pitch** — "you're maintaining your own admissions software; stop being a software company."

## FINAL: Full BC sweep complete (all 290 schools covered)

Ran a workflow over the remaining 183 schools (31 agents, web-search each). Result: **every active BC private college is now classified.** This batch alone found **20 more DIRECT competitor clients** — and revealed the real shape of the market.

### The complete competitor map (deduped, all of BC)
**71 schools run a named competitor/SIS** — your total displacement universe:

| Vendor | BC clients | Type | Your gap-analysis status |
|---|---|---|---|
| **HubSpot** | 17 | Generic CRM | `hubspot-salesforce.md` ✅ |
| **AmpEducator** ⭐ | 9 | Direct SIS/CRM | **deep analysis already done** (`ampeducator-*.md` ×4) ✅ |
| **MySIS** | 8 | Direct SIS | `mysis-*.md` ✅ |
| **CampusLogin** | 8 | Direct SIS/CRM | in `_master.md` ✅ |
| **Classe365** | 6 | Direct SIS/CRM | known (The Cut) ✅ |
| **ClassTrack** | 5 | Direct SIS | `classtrack.md` ✅ |
| **Zoho** | 5 | Generic CRM | — |
| **Orbund** | 3 | Direct SIS | `orbund.md` ✅ |
| **SunRaye** | 3 | Direct SIS | `sunraye.md` ✅ |
| **Salesforce** | 3 | Generic CRM | `hubspot-salesforce.md` ✅ |
| **Omnivox/Skytech** | 3 | SIS (LCI/Quebec) | ⚠️ no analysis yet |
| **HEM/Mautic, EDMISS, Edvisor** | 2 each | Direct/niche SIS | partial |
| **Jenzabar, Fedena, MS Dynamics, Mindbody** | 1 each | SIS/CRM | — |

### The headline: AmpEducator is the #1 dedicated SIS in BC career colleges (9 schools)
More common than Classe365. And it's the competitor you've already researched most deeply (four analysis docs). **That alignment is your single biggest lever** — you have a documented teardown of the most prevalent competitor. Lead AmpEducator displacement with it: Insignia, Capital, Whistler Adventure School, Vancouver Premier Colleges (×2), Rhodes Wellness, West Coast Massage Therapy, Centre for Indigenous Health Leadership, Winston.

### Whole-market shape (290 schools)
| Segment | Count | Motion |
|---|---|---|
| **Named competitor/SIS** | ~71 | Displacement (you have gap analyses) |
| **LMS-only** (Moodle/Canvas/etc.) | ~57 | Greenfield admissions CRM |
| **Custom/in-house portal** | ~40 | "Stop being a software company" |
| **True greenfield** (manual/paper) | ~90 | "You have nothing — we give you everything" |
| **Unknown / no site** | ~32 | Discovery-led |

New competitors to add to tracking: **Omnivox/Skytech** (3 schools, no analysis yet), **Edvisor** (SSLC), **EDMISS/Equator IT**, **Jenzabar SONIS**, **Fedena**. All in the "Tech Sweep (183 remaining)" workbook sheet with evidence URLs.

## Verification note
Every school has **evidence** (a portal/login URL) in the workbook sheets. A 10-second manual check confirms each before outreach. The remaining ~191 un-web-searched Designated stragglers are the next enrichment batch if you want the complete competitor map — say the word and I'll run the next 18–36.
