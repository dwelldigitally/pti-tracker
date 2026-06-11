# MYSIS (MySIS) — Exhaustive Competitive Intelligence Report (2026-04-07)

## 1. Company Information

| Field | Detail |
|-------|--------|
| **Legal Name** | MySIS Solutions Ltd. |
| **Incorporated** | February 1, 2018 (CBCA — Federal) |
| **Corporate #** | 10556106 |
| **Business #** | 772143517 |
| **Registered Office** | 606 Courtney Street, Victoria, BC V8W 1B6 |
| **Mailing** | 4905B Cordova Bay Road, Victoria, BC V8Y 2K1 |
| **Director** | Sean Hamill (Victoria, BC) — also Principal Software Engineer |
| **Team Size** | ~3 confirmed engineers (Sean Hamill, Drew Robertson, Riley Peterson) |
| **Funding** | Bootstrapped, no external funding found |
| **Status** | Active (annual returns filed through 2025) |

### Confirmed Clients (all BC, Canada)

| Institution | Subdomain | Version | Type |
|-------------|-----------|---------|------|
| Columbia College (Vancouver) | cc.mysis-staging.ca, my.columbiacollege.ca | 2.5.0 | Public college |
| University Canada West | myucwest.ca | 2.4.0 | Private university |
| Western Community College | wcc.mysis.ca, mywcc.ca | 2.5.0 | Community college |
| Create Career College | ccc.mysis.ca | 2.1.0 | Career college |
| International House Vancouver | ihv.mysis.ca, myihv.com | 2.4.0 | Language school |

---

## 2. Target Market

**Primary:** Canadian post-secondary institutions — private career colleges, language schools, community colleges, small private universities
**Geographic:** Canada-only. Built, hosted, and supported entirely in Canada. No US or international clients found.
**Size:** Small-to-medium institutions (5 confirmed clients, all in BC)

---

## 3. Pricing

**Not publicly listed.** "Book a Demo" only. No evidence of per-student, per-user, or tiered pricing. Typical enterprise custom quoting.

---

## 4. Tech Stack

| Layer | Technology |
|-------|-----------|
| **Marketing Site** | WordPress + Divi Theme (v4.22.1) by Elegant Themes |
| **Application** | Cloud-based SaaS, custom-built |
| **Multi-tenant** | Subdomain-per-institution pattern (`{code}.mysis.ca`) |
| **Custom Branding** | Per-institution login portals (`/template/brands/{code}/`) |
| **Analytics** | Google Analytics (GA4) |
| **Bilingual** | English/French language toggle |
| **Staging** | `mysis-staging.ca` separate domain |
| **Versioning** | 2.1.0 (Oct 2024) → 2.4.0 (Jun 2025) → 2.5.0 (Apr 2026) |
| **Hosting** | Canada-hosted (provider unknown — no AWS/Azure/GCP confirmed) |
| **No public:** | GitHub repos, API docs, or framework confirmation (React/Angular/Vue) |

---

## 5. Complete Feature List

### Admissions & Applications
- Automated admissions workflows with triggers for notifications, document requests, tasks
- Conditional workflows based on student data and institution rules
- Online application portal (subdomain per institution)
- Document tracking, digital signed agreements, requirement checklists
- Entry test assignment per-student or per-cohort

### Enrollment & Registration
- Student self-service enrollment
- Course registration from student portal
- Customizable program plans per student or cohort

### Scheduling
- Rolling, continuous intake, or term-to-term schedules
- Daily schedule breakdown matching institution calendar
- Integrated calendar tools
- Program structures, outlines, curricular dependencies

### Curriculum / Course Management
- **"Repository System"** (signature feature) — automate curriculum content setup, reuse and deploy course shells across terms without manual upload
- Course design and management interface

### Grading
- Configurable grading schemes
- Automated grade calculations based on course structure
- Instructor access to grading via role-based portal

### Attendance
- Scanner-based attendance tracking
- Automatic session logging
- Issue flagging for follow-up

### Financial Management
- Receivables, transactions, invoices
- Disbursements and scholarship management
- Payment plan management
- Tax form generation: T2202, T4A, RL8
- Online payment processing (PayMyTuition integration)
- Revenue, disbursement, and agent commission monitoring

### Student Portal (Mobile-Friendly)
- Schedules, enrollment, course materials, grades
- Financial statements, tuition payment
- Transcript access/download
- Document requirement uploads, entry tests, form submission

### Instructor Portal
- Role-based secure access
- Course schedules, grading, communications, student records

### Agent/Recruiter Portal
- Conversion-optimized agent portal
- Recruitment pipeline management
- Commission tracking and monitoring

### Administration / Permissions
- Role-based permissions by role, user type, or department
- Detailed access-level controls
- Third-party connection control

### Document Management
- Correspondence tracking, document generation
- Digital signed agreement review
- Requirement tracking

### Communications
- Custom notification triggers
- Form deployment based on conditions
- In-platform communication management

### Reporting & Analytics
- Real-time insights across departments, campuses, cohorts
- Financial overviews to granular enrollment trends
- Academic performance metrics
- Enrollment analytics by program, term, or cohort
- Built-in templates for provincial and national compliance reporting
- Government and business reporting standards (audit-ready)

### Multi-Entity Management
- Multi-brand, multi-region, multi-campus support
- Multilingual (English/French)
- Multi-currency control
- Centralized management

### LMS Integration
- Moodle (confirmed at Columbia College)
- D2L/Brightspace
- Canvas
- Repository system for course shell reuse across LMS

---

## 6. Database Schema / Data Model

**No public schema, data dictionary, or entity documentation found.** System is entirely proprietary and closed.

**Inferred entities from features:**
- Students/Persons (lifecycle tracking)
- Applications/Admissions
- Programs/Courses/Sections
- Schedules/Calendar
- Enrollment/Registration
- Grades/Academic records
- Financial records (invoices, payments, disbursements, scholarships)
- Tax forms (T2202, T4A, RL8)
- Documents/Agreements
- Agents/Recruiters (commission tracking)
- Users/Roles/Permissions
- Institutions/Brands/Campuses
- Communications/Notifications
- Attendance records

---

## 7. Reporting

- Real-time dashboards (cross-department, cross-campus, cross-cohort)
- Enrollment trend analytics (by program, term, cohort)
- Financial overviews (revenue, disbursements, agent commissions)
- Academic performance metrics
- Provincial/national compliance report templates (audit-ready)
- **No evidence of:** SQL-level reporting, custom report builder, BI tool integration (Power BI, Tableau, etc.)

---

## 8. API & Integrations

**No public API documentation found.** No developer portal, no webhooks, no REST/GraphQL references.

PayMyTuition partnership describes MySIS as allowing "multiple bespoke integrations and embedding of third-party services" — suggesting integration capability exists but is not documented publicly.

### Confirmed Integrations

| Partner | Type | Details |
|---------|------|---------|
| PayMyTuition | Payment Processing | Domestic + international, 180+ countries, 135+ currencies, 90+ payment methods |
| Moodle | LMS | Direct integration, course shell repository reuse |
| D2L/Brightspace | LMS | Claimed |
| Canvas | LMS | Claimed |

---

## 9. Compliance

### Confirmed
- Bilingual (English/French) support
- Provincial education policy compliance (general claim)
- T2202 Tuition and Enrolment Certificate generation
- T4A Statement generation (scholarships/bursaries)
- RL8 (Quebec tax form) generation
- Built-in compliance reporting templates

### Not Confirmed / No Evidence
- Ontario PCC Act specific compliance
- BC PTA / PTIB specific features
- STEPS reporting
- Title IV (US — not applicable)
- IPEDS (US — not applicable)
- SAP, accreditor-specific reports
- IRCC DLI portal integration
- EQA compliance tracking

---

## 10. User Reviews

**ZERO reviews found on any platform:**
- Not on G2, Capterra, GetApp, Software Advice, TrustRadius, or FinancesOnline
- No third-party social proof whatsoever

---

## 11. Knowledge Base

**No public knowledge base found.** Support is institution-specific (e.g., Columbia College directs to helpdesk@columbiacollege.ca). Direct support model, not self-service.

---

## 12. Screenshots / UI

**No public screenshots, demo videos, or YouTube content found.** Everything behind "Book a Demo" wall. Login portals show:
- Clean, branded pages per institution
- Custom logos per brand
- EN/FR language toggle
- Version footer

Columbia College students have 10+ instructional guides but these are behind the portal.

---

## 13. Unique Differentiators

1. **Canada-first** — built, hosted, supported entirely in Canada (data residency)
2. **Bilingual** — English/French, Official Languages Act compliance
3. **Multi-currency, multi-brand, multi-campus** in one system
4. **Curriculum Repository System** — reuse course shells across terms/LMS without manual re-upload
5. **Agent/recruiter portal** with commission tracking
6. **Canadian tax forms** (T2202, T4A, RL8) built in
7. **In-house implementation and support** — no third-party resellers

---

## 14. Competitive Assessment vs LearnLynk

### Where MYSIS is Stronger
1. **Canada data residency** — explicit Canada-hosted positioning
2. **Bilingual (EN/FR)** — LearnLynk doesn't have French
3. **Multi-currency** — built-in multi-currency control
4. **RL8 Quebec tax form** — niche but important for Quebec institutions
5. **Curriculum Repository** — LMS course shell reuse automation
6. **PayMyTuition** — 180+ countries, 135+ currencies for international student payments

### Where MYSIS is Weaker (significant gaps)
1. **Tiny team** (3 engineers) — massive bus factor risk, slow development
2. **Zero review presence** — no social proof on any platform
3. **No public API** — black box for integrations
4. **No public pricing** — friction for prospects
5. **No screenshots/demos/videos** — entirely gated sales process
6. **No CRM capabilities** — no lead tracking, campaigns, pipeline management
7. **No advanced reporting** — no SQL, no BI tools, no custom report builder
8. **No workflow builder** — only admissions triggers
9. **5 confirmed clients** (all BC) — tiny footprint
10. **Version 2.x** — young product (v2.1.0 Oct 2024, v2.5.0 Apr 2026)
11. **No mobile app**
12. **No social media presence**
13. **Only 1 payment integration** (PayMyTuition) vs LearnLynk's Stripe
14. **No e-signature** integration (DocuSign, etc.)
15. **No communication automation** — email/SMS campaigns not evident

### Bottom Line

MYSIS is credible where LearnLynk is weakest today: Canadian data residency, bilingual support, Quebec tax forms, and payment breadth through PayMyTuition. It is not a soft target on Canadian compliance optics.

The displacement argument should avoid generic "modern SIS" claims and focus on LearnLynk's stronger wedge: admissions CRM, agent/recruiter operations, PTIRU-native workflows, communication automation, and implementation speed for BC PCCs that need operational throughput more than a tax-form suite.

### Recommended Positioning

1. Lead with BC PTIRU execution: material amendments, refund workflows, enrolment contracts, recruiter ops, and campus rollups.
2. Treat MYSIS as a records-and-finance incumbent, not a full admissions operating system.
3. Do not attack Canadian hosting or bilingual capability unless LearnLynk has a concrete roadmap answer.
4. For current MYSIS customers, pitch a phased admissions/recruiter layer first, then compete for SIS-of-record only after workflow value is proven.
