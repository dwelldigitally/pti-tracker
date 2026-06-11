# ClassTrack (Edu Web Consulting) — BC PCC Market Map
**Date:** 2026-05-06
**Vendor:** Edu Web Consulting Ltd (Surrey BC; 9887 Whalley Blvd V3T 0G6; "500+ happy clients" claim is unverifiable — verified ClassTrack SIS deployment count is at least 4 BC PCC institutions plus 1 Ontario institution)
**Product:** ClassTrack SIS (+ Gradly gradebook + Proctly proctoring)
**Tenancy pattern:** `<slug>.classtrack.com` per institution (real tenants render an institution `<title>` and ~72-84KB landing; non-existent slugs all fall back to a wildcard "ChatOnTime" placeholder at exactly ~48,700 bytes)
**Already analyzed (excluded):** Stenberg/DCC/Canadian (SunRaye), Alexander/Brighton (DotNetNuke), Sprott Shaw (custom ASP.NET), Coquitlam (CampusNet-family), Insignia (Flight Schedule Pro), Focus (Optyyl), WCC LearnLynk (MySIS — note `wcc.classtrack.com` exists as a wildcard placeholder, NOT a real tenant)

---

## Confirmed ClassTrack Customers (live tenant verified by HTTP signature + branded `<title>`)

| College | Portal URL | Province | Programs Focus | Campuses | Source |
|---|---|---|---|---|---|
| **Cambria College** | `cambria.classtrack.com` | **BC** | Career training (business, healthcare, hospitality) | Vancouver, Victoria, Surrey, Richmond | Student Handbook v5.0 Jan 2025 cites ClassTrack for assignments; live tenant returns `<title>Cambria College</title>` (83,957 B) |
| **Excel Career College** | `ecc.classtrack.com` (also branded `loginecc.com`) | **BC** | Healthcare, business, IT | Surrey, Victoria, Kelowna, Courtenay, Powell River (5 campuses) | Live tenant `<title>Excel Career College</title>` (83,998 B) |
| **Strava College** | `strava.classtrack.com` | **BC** | Business, Logistics, Education Assistant | Delta + Surrey | `stravacollege.ca`; live tenant `<title>Strava College</title>` (83,644 B) |
| **Career City College** | `ccc.classtrack.com` | **BC** | Online: AI/Data Science, Cybersecurity, Accounting, Digital Marketing, HR, Hospitality, MOA, Supply Chain | Kelowna BC (online-only); PTIRU-designated; NACC member | `careercitycollege.ca`; leadership overlap with Edu Web is unverified and sources conflict, so do not use conflict-of-interest language externally; live tenant `<title>Career City College</title>` (72,959 B) |
| **Canadian Technical & Management College (CTMC)** | `ctmc.classtrack.com` | Ontario (Milton) | Business admin, IT, engineering tech | Milton ON | `ctmcollege.ca`; live tenant `<title>Canadian Technical &amp; Management College</title>` (72,417 B) — **only non-BC confirmed tenant** |

**Total confirmed: 5 institutions (4 in BC + 1 in Ontario).**

## Probable Customers (search hits but no live tenant verified)
None found beyond the five above. Brute-force probe across 80+ candidate slugs (Sprott Shaw, Vancouver Career, CDI, Eton, Ashton, Greystone, Cornerstone, KGIBS, Drake Medox, MTI, Pacific Link, CIRA, Academy of Learning, Khalsa, Westminster, Ace, Insignia, Coquitlam, Granville, etc.) returned only the wildcard placeholder. No marketing customer list, case studies, or "trusted by" logos exist on `eduwebconsulting.com` or `classtrack.com` — vendor publishes zero customer references.

## Strategic Implications

**Total ClassTrack BC PCC footprint:** **4 confirmed BC institutions** (Cambria, Excel Career, Strava, Career City) + 1 Ontario (CTMC). Combined estimated annual student volume across the BC four: **~3,500-5,500 active students** (Cambria 4 campuses + Excel 5 campuses are the bulk; Strava + Career City much smaller). At a SIS replacement ARR of $25-60K per institution depending on size, **displaceable BC TAM via ClassTrack ≈ $120K-260K ARR** — meaningfully smaller than the SunRaye footprint.

**Recommended next outreach targets (ranked):**
1. **Excel Career College** — 5-campus multi-site operator. Largest blast radius. The `loginecc.com` vanity domain suggests mature investment in their branded portal but ClassTrack tenant signature confirms they're locked into Edu Web Consulting backend. Sales pitch: multi-campus reporting, IRCC/PTIRU compliance, modern UX vs. dated ClassTrack 2010s-era UI.
2. **Cambria College** — 4-campus Lower Mainland + Vancouver Island. Student Handbook PDF publicly references ClassTrack for assignments — they're committed and visible. Pitch: LMS integration depth (Moodle), modern student experience.
3. **Career City College** — Smallest of the four. Sources conflict on whether there is leadership overlap with Edu Web, so treat this as a verification question, not a pitch angle. Recommend deprioritize unless a clear dissatisfaction or leadership-change trigger appears.

**Vendor-vulnerability angles vs. ClassTrack:**
- **Zero public customer references** = no community, no peer pressure to stay.
- **Leadership and staffing are not publicly detailed.** Bus-factor risk is a valid discovery question, but actual employee count and ownership concentration are unverified and should not be asserted externally.
- **No PTIRU/PTIB compliance positioning** anywhere on classtrack.com or eduwebconsulting.com — ClassTrack is a generic LMS+SIS, not a Canadian-regulator-aware product. WCC LearnLynk's PTIRU amendment workflow + IRCC/OSAP awareness is a category gap.
- **UI is visibly dated** (2010s ASP-era styling on tenant landing pages). Product surface is thin: SIS + grades + proctoring vs. LearnLynk's CRM + admissions + finance + agent portal + LMS connector.
- **No Sentry / observability / API / webhooks** evident. Integration-hostile.
- Vendor sells **custom services** (web dev, brand identity, marketing) — meaning institutions that bought ClassTrack often also bought a website from Edu Web. Switching SIS may be perceived as breaking their whole vendor relationship. **This is the main switching-cost moat.**

**Comparison to SunRaye and DotNetNuke patterns:**
- **SunRaye (Stenberg/DCC/Canadian):** larger campuses, deeper SIS integration, harder to dislodge, but bigger ACV per win (~$60-120K).
- **DotNetNuke (Alexander/Brighton):** abandoned-platform pattern; institutions know they're on borrowed time; easiest sales motion.
- **ClassTrack (these 4 BC PCCs):** smaller institutions, lower ACV, no compliance moat, no observable customer community, and a dated UI. **Difficulty: medium-easy. Size: small-medium. Best characterized as "tuck-in pickups while we focus on bigger fights."** Career City is only worth a discovery conversation if a verified trigger appears.

## Sources
- ClassTrack vendor: https://classtrack.com/ , https://classtrack.com/login , https://classtrack.com/about-us
- Edu Web Consulting: https://eduwebconsulting.com/ (vendor site; leadership and staffing count not verified for external claims)
- Cambria College: https://cambria.classtrack.com/ , https://cambriacollege.ca/ , https://cambriacollege.b-cdn.net/wp-content/uploads/2025/01/STUDENT-HANDBOOK-Rev-Jan-2025-Ver-5.0.pdf
- Excel Career College: https://ecc.classtrack.com/ , https://excelcareercollege.com/ , https://excelcareercollege.com/locations/
- Strava College: https://strava.classtrack.com/ , https://stravacollege.ca/ , https://studyinbc.com/browse-bc-schools/institution/strava-college/
- Career City College: https://ccc.classtrack.com/ , https://careercitycollege.ca/ (leadership-overlap claims need manual verification before use)
- CTMC (Ontario): https://ctmc.classtrack.com/ , https://ctmcollege.ca/
- Negative results / wildcard verification: HTTP probes against 80+ candidate `<slug>.classtrack.com` endpoints — only the five above returned non-placeholder responses (>60KB and institution `<title>`).
- eLearning Industry directory listing (no customers named): https://elearningindustry.com/directory/elearning-software/classtrack-com
- Leadership cross-references are intentionally excluded from the external-facing argument until verified by first-party sources.
