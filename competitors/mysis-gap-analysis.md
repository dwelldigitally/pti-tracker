# MySIS vs LearnLynk — Competitor Gap Analysis

**Date:** 2026-02-26
**Source:** mysis.ca feature scan + Moodle integration research

---

## Feature Comparison Matrix

| Category | MySIS | LearnLynk | Status |
|----------|-------|-----------|--------|
| Admissions/CRM | Automated workflows, applicant tracking | Full CRM with leads, journeys, workflows | **LearnLynk ahead** — deeper CRM |
| Student Records | Full lifecycle tracking | M1 built, 96 registrations | **Parity** |
| Course/Program Mgmt | Program structures, reusable course shells | Programs, courses, sections exist | **Parity** |
| Scheduling | Rolling/term-based, daily view, break patterns | M2 schedule builder built | **Parity** (untested) |
| Attendance | Scanner tools, auto session logging, flagging | M3 UI built, zero data | **Gap: no scanner, untested** |
| Grades | Instructor portal, grading schemes, auto-calc | M4 UI built, scales seeded, zero records | **Gap: no instructor entry path** |
| LMS Integration | Moodle, D2L, Canvas — grade sync, SSO | Nothing built | **Major gap** |
| Student Portal | Mobile-friendly, enrollment, grades, schedule, payments, docs | M5 built — grades, schedule, attendance, docs, finance | **Parity** (untested) |
| Instructor Portal | Role-based, grading, attendance, rosters, comms | Mock dashboard only | **Critical gap** |
| Finance | Tuition billing, PayMyTuition, scholarships, refunds, tax forms | M6 tables exist, zero data | **Gap: untested, no payment processor** |
| Forms | Dynamic forms, conditional triggers | Form builder exists in CRM | **Parity** |
| Documents | Automated requests, requirement tracking | M10 — 77 templates, generation engine | **LearnLynk ahead** |
| Communications | Cohort/term/course email tools | Email service, campaign system in CRM | **Parity** |
| Reporting | Custom builder, PowerBI integration, templates | Report builder built, no BI integration | **Minor gap: no PowerBI** |
| RBAC | Role-based, department-level | Full RBAC with granular permissions | **Parity** |
| Multi-tenant | Multi-institution, multi-brand, multi-campus | Full multi-tenant architecture | **Parity** |
| Compliance | PTIB, IRCC, bilingual EN/FR | PTIB fields exist, IRCC status field, no FR | **Gap: no bilingual** |
| Security Certs | PCI-DSS, SOC2 Type II | RLS, tenant isolation, encryption | **Gap: no SOC2/PCI certs** |
| Payment Integration | PayMyTuition (international student focused) | Stripe exists (legacy), nothing SIS-specific | **Gap** |

---

## Critical Gaps (Must Close)

### 1. Instructor Portal
**MySIS:** Full role-based instructor portal with grading, attendance, roster access, communication tools.
**LearnLynk:** `InstructorDashboard.tsx` exists but is 100% hardcoded mock data. No real instructor auth flow, no DB queries, no data entry capability.
**Impact:** Without this, grades and attendance have no entry path. Everything downstream (transcripts, academic standing, SAP) is dead on arrival.
**Priority:** #2 (after E2E testing)

### 2. LMS Integration (Moodle / D2L / Canvas)
**MySIS:** Supports Moodle, D2L Brightspace, and Canvas. Grade sync, SSO, unified experience where LMS appears within MySIS. Users don't leave the platform.
**LearnLynk:** Nothing built.
**Impact:** Career colleges already use an LMS. Without integration, grades don't flow automatically and instructors double-enter data.
**Recommended approach:** API-driven sync + SSO (see Moodle research below). Design abstraction layer to support multiple LMS providers.
**Priority:** #3

### 3. Payment Integration (PayMyTuition)
**MySIS:** Integrated with PayMyTuition — a Canadian payment processor specifically designed for international student tuition payments. Handles multi-currency, real-time tracking, refunds.
**LearnLynk:** Legacy Stripe integration exists but nothing SIS-specific. Finance tables (fee_schedules, financial_holds) are empty.
**Impact:** International students are the bread and butter of Canadian career colleges. PayMyTuition is the industry standard.
**Priority:** #4

---

## Notable Gaps (Should Close)

### 4. Attendance Scanner Support
**MySIS:** Barcode/card scanner tools for physical classroom attendance tracking. Auto session logging with issue flagging.
**LearnLynk:** M3 attendance module has manual entry UI only.
**Impact:** Physical career colleges rely on scanner-based attendance for compliance reporting (PTIB requires attendance records).

### 5. Bilingual Support (EN/FR)
**MySIS:** Full bilingual English/French support.
**LearnLynk:** English only.
**Impact:** Not urgent for BC career colleges. Required for Ontario/Quebec expansion. Canadian federal funding often requires bilingual capability.

### 6. PowerBI / BI Integration
**MySIS:** Exports data to PowerBI for advanced analytics dashboards.
**LearnLynk:** Self-contained report builder. No BI tool integration.
**Impact:** Low-effort addition. CSV/API data export covers most needs. PowerBI connector is a nice-to-have.

### 7. SOC2 Type II / PCI-DSS Certification
**MySIS:** Holds both certifications.
**LearnLynk:** Has security architecture (RLS, encryption, tenant isolation) but no formal certifications.
**Impact:** Enterprise sales requirement. Budget $30-80K for SOC2 audit when ready.

---

## Where LearnLynk is AHEAD

1. **CRM/Recruitment** — Full lead management, AI scoring, journey automation, campaign tools. MySIS has basic admissions workflows. LearnLynk's CRM is significantly deeper.

2. **Document Generation** — 77 templates, template engine with version control, automated generation. MySIS has document request workflows but no evidence of a comparable generation engine.

3. **Marketing Attribution** — Multi-touch attribution, spend tracking, velocity analysis. MySIS has no visible marketing module.

4. **AI Capabilities** — AI lead scoring, AI decision support, AI agents. MySIS has no AI features mentioned.

5. **Workflow Automation** — Journey orchestrator, stage transitions, automated actions. More sophisticated than MySIS's condition-based triggers.

---

## Moodle Integration Research Summary

### What MySIS Actually Does (Not Iframe Embedding)
Most likely: **reverse proxy + custom Moodle theme + route whitelisting**. Moodle runs on MySIS infrastructure, proxied through their domain. Custom theme strips Moodle chrome. Only whitelisted routes are exposed — that's why not all Moodle functions are available to end users.

### Recommended Approach for LearnLynk: API Sync + SSO

| Component | Effort | Description |
|-----------|--------|-------------|
| LMS connection settings | Small | Tenant config: Moodle URL, API token, test connection |
| User sync service | Medium | On registration → `core_user_create_users` |
| Enrollment sync | Medium | On cohort assignment → `enrol_manual_enrol_users` |
| Course mapping UI | Small | Admin links LearnLynk courses to Moodle course IDs |
| Grade pull cron | Medium | Hourly edge function → `gradereport_user_get_grade_items` → writes to `grade_records` |
| SSO links | Small | `auth_userkey` plugin, deep link generation |

### Key Moodle API Functions
- `core_course_create_courses` / `core_course_get_courses`
- `enrol_manual_enrol_users` / `core_enrol_get_enrolled_users`
- `core_user_create_users` / `core_user_get_users_by_field`
- `mod_assign_get_assignments` / `mod_assign_get_grades`
- `gradereport_user_get_grade_items` / `core_grades_update_grades`

### Design for Multi-LMS
Abstract the integration layer so the same interface supports:
- Moodle (REST API + auth_userkey SSO)
- D2L Brightspace (Valence API + OAuth2)
- Canvas (Canvas REST API + OAuth2)

Each tenant configures which LMS they use. The abstraction layer normalizes course, enrollment, and grade data into LearnLynk's schema.

---

## Revised Priority Roadmap

| Priority | Item | Rationale |
|----------|------|-----------|
| 1 | **E2E Testing + Bug Fixing** | Verify 9 built modules actually work |
| 2 | **Instructor Portal (real)** | Critical gap — universal data entry path |
| 3 | **LMS Integration (Moodle first)** | Core competitor feature, grade data source |
| 4 | **Payment Integration (PayMyTuition)** | International student tuition handling |
| 5 | **Finance Module Activation** | Depends on payment integration |
| 6 | **Attendance Scanner Support** | Physical classroom differentiator |
| 7 | **Practicum / Career Services** | Per-program need |
| 8 | **Bilingual (EN/FR)** | Required for ON/QC expansion |
| 9 | **SOC2 / PCI-DSS Certification** | Enterprise sales requirement |

---

## MySIS Full Feature List (Raw)

### Core Modules
1. **Admissions & Recruitment** — Automated workflows, conditional document requests, notifications, applicant tracking
2. **Student Records & Enrollment** — Full lifecycle, profile management, journey tracking
3. **Course & Program Management** — Program structures, reusable course shells, delivery methods, course lead assignment
4. **Scheduling & Timetabling** — Rolling/term-based, daily view, break patterns, calendar integration
5. **Attendance** — Scanner tools, auto session logging, issue flagging, instructor reporting
6. **Grades & Academic Performance** — Instructor portal, grading schemes, auto-calc, LMS sync, transcripts
7. **LMS Integration** — Moodle, D2L, Canvas — SSO, grade sync, unified experience
8. **Student Portal** — Mobile-friendly, enrollment, grades, schedule, payments, docs, forms
9. **Instructor Portal** — Role-based, grading, attendance, rosters, communication
10. **Financial Management** — Tuition billing, PayMyTuition, scholarships, disbursements, tax forms (T4s), refunds
11. **Forms & Data Management** — Dynamic forms, conditional triggers, custom creation, submission tracking
12. **Document Management** — Request workflows, upload tracking, requirement management
13. **Communications** — Cohort/term/course email tools, automated notifications, history tracking
14. **Reporting & Analytics** — Custom builder, PowerBI integration, templates, CSV export
15. **RBAC** — Role-based, department-level, detailed access controls

### Enterprise Features
16. **Multi-tenant** — Multi-institution, multi-brand, multi-region, multi-campus
17. **Bilingual** — English/French
18. **Security** — PCI-DSS, SOC2 Type II, encryption, audit trails
19. **Canadian Hosting** — Built, hosted, supported in Canada. Data residency compliance.
