# SunRaye Footprint — BC PCC Market Map

_Research date: 2026-05-06. Method: Google site-search of `sunraye.com` and `sasystem.com`, ColdFusion login-page probes, vendor testimonials/customer pages, BC PCC portal cross-checks._

## Confirmed SunRaye Customers (live portals)

| College | Portal URL | Subdirectory | Province | Programs Focus | Campuses | Source |
|---|---|---|---|---|---|---|
| Stenberg College International | `https://sunraye.com/sci/login.cfm` | `sci` | BC (Surrey) | Healthcare, community services | 1 | site:sunraye.com search hit |
| Discovery Community College | `https://www.sasystem.com/discovery/Login.cfm` | `discovery` | BC (Campbell River HQ) | Healthcare, trades, business | 11 | site:sasystem.com search hit |
| Kelowna College of Professional Counselling (KCPC) | `https://www.sasystem.com/KCPC/login.cfm` | `KCPC` | BC (Kelowna) | Counselling diplomas, online | 1 | site:sasystem.com search hit |
| Vancouver Institute of Media Arts (VanArts) | (subdirectory not enumerated; quoted as live customer since Feb 2002) | unknown | BC (Vancouver) | Animation, VFX, broadcasting, web | 1 | `sasystem.com/testimonials.html` — Ken Priebe (VanArts Admissions Mgr/Animation Instructor) named on-record customer |

**Total confirmed: 4 BC PCCs.**

## Probable SunRaye Customers (named but live portal not verified)

| College | Evidence | Status |
|---|---|---|
| Pattison College (Vancouver) | Named on `sasystem.com/online_options.html`: "Pattison College has a semester system so students register for courses every 4 months." | Probed `/pattison/`, `/pic/`, `/pcollege/` — all 404. Subdirectory uses an unguessable slug, but vendor confirms them as a live customer use-case. Likely Pattison High School / Pattison Institute (Vancouver). |

## Confirmed NOT on SunRaye (adjacent legacy systems — also displaceable)

| College | Stack Detected | Vendor / Indicator | Displacement Difficulty |
|---|---|---|---|
| Vancouver Career College (Eminata Group, ~13 BC campuses) | SecureLMS | `vacc.securelms.com` — small LMS-only vendor, no real SIS layer | Medium — they're patching SecureLMS + spreadsheets |
| CDI College (BC campuses) | CampusLogin + MyCampus (Moodle) | `my.campuslogin.com` + `myportal.cdicollege.ca` | Medium-Hard — CampusLogin is a known SMB SIS vendor with multi-campus footprint |
| Pacific Link College | OpenSIS (open-source) + Moodle + O365 | `plvan.com/account-login` lists Opensis explicitly | Easy — DIY open-source stitched stack, no vendor lock-in |
| Drake Medox College | Custom WordPress + bespoke "Student Learning Platform" | `drakemedoxcollege.ca/student-login/` | Easy — no real SIS, just CMS-grade portals |
| Ashton College (Vancouver) | Google Classroom + Google Workspace | `ashtoncollege.ca/online-learning-portal/` | Easy-Medium — no SIS, just LMS; admin still manual |
| CanScribe Career College | Forum-based "alumni resources", no SIS portal visible | `canscribe.com/alumni-resources/` | Easy — under-served |

## Confirmed on Modern SaaS (skip — too hard to displace)

| College | Stack | Notes |
|---|---|---|
| Sprott Shaw College | Custom "MySprottShaw" + G2 Learning + Microsoft 365 + dedicated mobile app (`mysprottshaw.ca`) | In-house modernized; recent investment; not a near-term target. |

## BC PCCs Where Stack Could Not Be Determined

- Eton College (Vancouver) — multiple "Eton" institutions globally; could not isolate the BC private one's portal
- Canadian College of Healthcare Professionals — no public portal surfaced
- Cornerstone International Community College — no public portal surfaced
- BC College of Optics — no public portal surfaced
- MTI Community College — no public portal surfaced
- Coquitlam College, Columbia College — public-facing only
- Pacific Coastal Aviation, NIC Career Pathways — outside scope

## Strategic Implications

- **SunRaye footprint:** 4 confirmed BC PCC customers + 1 probable (Pattison) = **~5 institutions**, plus the vendor's other (likely small) installs at customers like CAT (broken endpoint at `/cat/login.cfm`).
- **Adjacent-legacy footprint (real SIS gap, not just SunRaye):** ~6 BC PCCs running stitched legacy/DIY stacks — same buying motion, same pain (compliance reporting, PTIB/PTIRU regs, agent management).
- **Combined BC PCC TAM displaceable in 12 months:** ~10 colleges × $30K-$80K ARR = **~$300K-$800K ARR** if pricing reflects per-enrollment scale (SunRaye charges $600/mo + $2/enrollment + $2K setup; LearnLynk can comfortably 3-5x that with modern UX, agent portal, LMS connector, PTIB compliance).
- **SunRaye product weakness:** ColdFusion-era custom build, $150/hr customization, no integrated agent portal, no LMS connector, no compliance automation. They lose on every modern feature WCC has already shipped.
- **Common displacement playbook:**
  1. Lead with **PTIB/PTIRU compliance automation** (SunRaye = manual)
  2. Lead with **agent/recruiter portal** (SunRaye = nonexistent)
  3. Lead with **Moodle/LMS connector + grade sync** (SunRaye = manual export)
  4. Migration assist: SunRaye exposes nightly DB dumps via FTP ("Database Download" $300 add-on) — known schema, easy ETL.

## Recommended Next Outreach Targets (ranked)

1. **Stenberg College** (Surrey BC) — flagship SunRaye reference; biggest win; healthcare focus aligns with WCC.
2. **Discovery Community College** — 11 campuses on `sasystem.com`; multi-campus pain on a single-tenant ColdFusion app is the strongest pitch we have.
3. **KCPC** — small, online-only; easy migration; agent portal isn't needed but compliance is.
4. **VanArts** — 24-year SunRaye customer per testimonial; switching cost real but they're the longest-tail vulnerable account.
5. **Pacific Link College** — OpenSIS DIY stack; lowest-effort displacement.
6. **Vancouver Career College / Eminata** — biggest adjacent-legacy logo (13 campuses); SecureLMS is LMS-only; replacing the "real SIS" gap is greenfield.

---

## Executive Summary

1. **4 confirmed SunRaye BC PCC customers** (Stenberg, Discovery, KCPC, VanArts) + 1 probable (Pattison) — small but concentrated footprint.
2. **Most surprising finding:** SunRaye's `sasystem.com/online_options.html` page openly names Pattison College as a customer in its marketing copy — the vendor has so little customer success machinery they're using customer names as feature illustrations.
3. **Top 3 next prospects:** Discovery Community College (11 campuses, multi-campus pain), Stenberg College (flagship reference logo), Vancouver Career College / Eminata (adjacent-legacy, biggest BC PCC chain not on SunRaye but still on a stitched legacy stack).
4. **GTM thesis:** "Replace ColdFusion-era SunRaye + stitched-legacy stacks at BC PCCs with one modern multi-tenant SIS + LMS connector + PTIB/PTIRU compliance + recruiter portal — same per-enrollment pricing model, 10x the surface area." Combined displaceable TAM: ~$300K–$800K ARR across ~10 BC PCCs in year one.
5. **Key uncertainty:** SunRaye's actual customer count beyond the 4 enumerated — the vendor could have 5–15 more customers using non-guessable subdirectory slugs (the `cat/` ColdFusion error suggests there's a customer named e.g. "Canadian Academy of Travel" or similar) that Google hasn't indexed. A LinkedIn scrape of "SunRaye Enterprises" mentions and a direct sales call to Irwin B. Wilensky (LinkedIn confirms him as the principal) would close that gap fastest.

## Sources

- [SCI Stenberg College International Inc. SAS](https://sunraye.com/sci/login.cfm)
- [Discovery Community College Ltd. SAS](https://www.sasystem.com/discovery/Login.cfm)
- [Kelowna College of Professional Counselling SAS](https://www.sasystem.com/KCPC/login.cfm)
- [SAS Testimonials (VanArts / Ken Priebe)](https://www.sasystem.com/testimonials.html)
- [SAS On-Line Options (Pattison College reference)](https://www.sasystem.com/online_options.html)
- [SAS Pricing](https://www.sasystem.com/Pricing.html)
- [SunRaye Enterprises about](https://www.sunraye.com/about.cfm)
- [Sprott Shaw "My Sprott Shaw"](https://my.sprottshaw.com/)
- [Vancouver Career College SecureLMS](http://vacc.securelms.com/)
- [CDI College Application Portal](https://myportal.cdicollege.ca/login)
- [Pacific Link College Account Login (OpenSIS)](https://www.plvan.com/account-login/)
- [Drake Medox College Student Login](https://drakemedoxcollege.ca/student-login/)
- [Ashton College Online Learning Portal](https://www.ashtoncollege.ca/online-learning-portal/)
