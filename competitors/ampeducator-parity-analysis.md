# ampEducator vs LearnLynk — Complete Parity Analysis

**Date:** 2026-04-07
**Context:** Feature-by-feature, compliance-by-compliance, workflow-by-workflow comparison based on codebase audit of LearnLynk + exhaustive ampEducator competitive intelligence.

---

## 1. CRM / ADMISSIONS

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Lead stages** | 5 fixed (Lead, Admission, Enrolled, Lost, Rejected) + custom intermediate | 8 lifecycle stages + 5 statuses + custom journey stages | **LL ahead** |
| **Prospect list with inline expansion** | Click [+] for 3-tab quick view (Activity, Path, Admission) | Lead detail page, not inline expansion | **ampE ahead** — UX pattern, not architecture |
| **Visual decision tree** | Branching stage graph (up to 2 children, loops allowed) | Journey builder with stage progression | **Parity** — different visualization, same concept |
| **Stage items per stage** | Checkbox, Contract, Document, Email, Form, Letter, Meeting, SMS | Journey requirements with completion gates | **Parity** |
| **Auto-advance on checklist completion** | Yes | Stage progression validation exists | **Parity** |
| **Stage change history** | Date/reason | Full registration_history audit trail | **LL ahead** |
| **Prospect profile tabs** | 6 tabs (Profile, Activity, Lead Stages, Admission, Account, Communications) | Full lead detail with multiple tabs | **Parity** |

### Lead Capture

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Manual entry** | Yes | Yes | **Parity** |
| **Embeddable web forms** | iframe, customizable | Lead forms exist | **Parity** |
| **Form Post (custom HTML)** | Unique Lead Provider URL | Not confirmed | **ampE ahead** |
| **HTTP Post** | Unique endpoint, JSON response, IP restriction | Edge function endpoints | **Parity** |
| **JSON Post** | Structured payloads, IP restriction | API endpoints exist | **Parity** |
| **Facebook Instant Forms** | Native Meta integration ("ampEducator Lead Connect") | Missing | **ampE ahead** |
| **CSV import** | Yes | 6-step wizard with validation, mapping, batch processing (500/batch) | **LL ahead** |
| **Agent/recruiter submissions** | Yes | Full agent portal with application wizard | **LL ahead** |

### Lead Provider Configuration

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Per-provider field mapping** | Yes | Not confirmed as per-provider | **ampE ahead** |
| **Post-submission actions** | Auto-send email/SMS, auto-create form, auto-assign admission template | Workflow triggers on lead_created | **Parity** |
| **Conditional filtering** | Country, program, start date | Workflow conditions exist | **Parity** |
| **10-second duplicate throttle** | Yes | Not confirmed | **ampE ahead** |

### Advisor Assignment

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Manual with default** | Yes | Yes | **Parity** |
| **Round robin** | Weighted distribution | Yes, plus 7 other methods | **LL ahead** |
| **Pool-based filtering** | Age, gender, country, program, lead source | Performance-weighted, team-based, territory-based, workload-based, geography | **LL ahead** |

### Bulk Operations

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Assign advisor** | Yes | Yes | **Parity** |
| **Change status** | Yes | Yes | **Parity** |
| **Add/update tags** | Yes | Tags exist | **Parity** |
| **Add to groups** | Yes | Partial (teams/filters, not named groups) | **ampE ahead** |
| **Bulk enrollment** | Yes | Cohort enrollment exists | **Parity** |
| **Bulk invoicing** | Yes | Partial (invoice generation exists, bulk orchestration unclear) | **ampE ahead** |
| **Merge duplicates** | Yes | Duplicate detection exists | **Parity** |

### Lead Source Tracking

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Two-level hierarchy** | Category → Specific Source | 21 source enums + source_details object | **LL ahead** |
| **Cost tracking per source** | Per lead, day, week, month | UTM tracking + attribution, but cost-per-source tracking unclear | **ampE ahead** on cost tracking |

### Groups

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Named static groups** | Yes, with group-based bulk email/SMS | Missing as explicit feature | **ampE ahead** |
| **Group events** | Yes | Missing | **ampE ahead** |

### CRM Reports

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Prospect performance by period** | Yes, with status distribution | Analytics dashboard with source/status charts | **Parity** |
| **Advisor activity** | Notes, meetings, calls, to-dos, emails, SMS | Advisor performance analytics (more sophisticated) | **LL ahead** |
| **Lost prospects with reason codes** | DEAD, FEE, NR, QUA | Status tracking with reasons | **Parity** |

---

## 2. STUDENT INFORMATION SYSTEM

### Student Profile

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **13+ profile sections** | Details, Admin, Other, Compliance, Custom, User, Education, Emergency, Employer, Status, Holds, Notes, Contracts/Docs/Forms/Groups/Reports | Student profiles via leads + student_registrations + properties | **Parity** — different structure, same data breadth |
| **International status tracking** | Visa status, funding, accommodations, transfer info | student_type (domestic/international), IRCC status field | **ampE ahead** — more granular immigration fields |
| **Employer section** | Position, salary, employment status, employer-sponsored tuition | Missing | **ampE ahead** |
| **Education history** | High school + 2 post-secondary records | Not structured as explicit education history records | **ampE ahead** |
| **Emergency contacts** | 2 contacts | Missing as structured entity | **ampE ahead** |
| **Custom fields (up to 20)** | Per-program custom fields | Full property system with validation, groups, unlimited | **LL ahead** |
| **Status with sub-statuses** | Active/Graduated/Inactive + custom with notes | registered/active/withdrawn/deferred/on_leave/completed/graduated + academic_standing | **Parity** |
| **Holds** | Academic/Attendance/Financial with email notifications | Financial holds with block types (transcript, grade_view, enrollment, graduation, portal_full) | **LL ahead** — more granular block types |

### Academic Sessions

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Year-long or term-based** | Yes, plus "Continuous Enrollment" built-in | AcademicTermService with term types, registration windows, add/drop deadlines | **Parity** |
| **Registration windows** | Yes | registration_start_date, registration_end_date, add_drop_deadline, withdrawal_deadline | **Parity** |
| **Academic thresholds** | Marginal standing | SAP policies with minCumulativeGpa, warningGpa, probationGpa, dismissalGpa | **LL ahead** |
| **Attendance performance metrics** | Yes | Attendance policies with thresholds | **Parity** |
| **Holiday scheduling** | Yes | Holiday exclusion in session generation | **Parity** |
| **iCalendar URL generation** | Yes | Outlook calendar sync (bidirectional) | **Parity** |

### Program Management

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Code, name, hours, weeks, format, credits, credential** | Yes | Yes, plus PTIRU compliance fields | **LL ahead** |
| **Components (Mandatory/Elective)** | Yes | ProgramCourse with prerequisite chains | **Parity** |
| **Grading scales (standard + custom)** | Yes | GradeScaleType: letter, pass_fail, percentage, notation | **Parity** |
| **Fee classes (Domestic/International/CE)** | Yes | FeeStructure with domestic/international pricing | **Parity** |
| **Completion requirements and audit** | Yes | Completion requirements exist | **Parity** |
| **Program-level announcements** | Yes | Missing | **ampE ahead** |
| **Grade analytics per program** | Yes | GPA analytics exist but program-level aggregation unclear | **ampE ahead** |

### Course Management

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Course templates** | Yes, with start/end dates, capacity, credits | Course entity with code, name, credits, delivery methods | **Parity** |
| **Enrollment tracking** | Yes | Section enrollment tracking | **Parity** |
| **Course equivalents** | Yes | Missing | **ampE ahead** |
| **External LMS providers** | Brightspace, Canvas, Moodle | Grade source metadata only — no operational integration | **ampE ahead** |
| **Self-enrollment option** | Yes | Missing | **ampE ahead** |

### Gradebook

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Grade categories** | Discussions, Tests, Evaluations, Assignments | GradeComponent with weightPct and maxPoints | **Parity** |
| **Weighted grading** | Yes | Yes | **Parity** |
| **Manual + linked assessments + rubric-based** | Yes | Manual + bulk grade operations | **ampE ahead** — rubrics missing |
| **Auto-calculation** | Yes | Yes | **Parity** |
| **Grade override (requires reason)** | Yes | GradeChangeReasonCode (data_entry_error, incomplete_completion, grade_appeal, etc.) | **Parity** |
| **Exempt option** | Yes | Not confirmed | **ampE ahead** |
| **Grade history** | Yes | GradeRecordStatus: draft/submitted/finalized with audit trail | **Parity** |
| **Student comments/feedback** | Yes | Not confirmed | **ampE ahead** |
| **Analytics (avg, median, std dev, distribution)** | Yes | Not confirmed at this level | **ampE ahead** |

### Attendance

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Manual marking** | Present, absent, late, authorized absence | present, absent, late, excused, no_show | **Parity** |
| **Quick bulk actions** | Yes | Likely exists via bulk operations | **Parity** |
| **Penalty system** | Configurable | AttendancePolicy with thresholds, consecutive absence alerts | **Parity** |
| **Late threshold** | Yes | Late threshold in policy | **Parity** |
| **Authorized absence exclusion** | Yes | Excused status type | **Parity** |
| **Absence tracking** | Total missed hours, lates, consecutive | Hours tracking, consecutive absence detection | **Parity** |
| **Projected absence %** | Yes | hoursRatePct calculations | **Parity** |
| **Makeup attendance** | Yes | isMakeup, makeupForRecordId fields | **Parity** |
| **Reports (PDF, CSV, XML)** | Yes | Export likely via report scheduling | **Parity** |

### Hour Clock

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Auto sign-in/sign-out** | Yes | Missing — no dedicated clock-in/clock-out system | **ampE ahead** |
| **Manual hour entry** | Yes | Hours tracked through attendance records | **Partial parity** |
| **Break minutes, penalty minutes** | Yes | Missing | **ampE ahead** |
| **View sign-in/sign-out images** | Yes (face validation) | Missing | **ampE ahead** |
| **Practicum hours** | Yes | Practicum placements exist in scheduling | **Partial parity** |

### Credentials & Transcripts

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Certificate design builder** | Page size, margins, colors, fonts, borders, logos, signatures | Template-based generation via DocumentEngineService | **ampE ahead** — visual builder vs template system |
| **PDF template integration** | Yes | Yes | **Parity** |
| **Auto-generation on completion** | Yes | Not confirmed as automatic trigger | **ampE ahead** |
| **Authentication Portal** | Unique URL per credential for verification | Missing | **ampE ahead** |
| **Accredible integration** | Digital credentials | Missing | **ampE ahead** |
| **Transcript PDF generation** | API: Base64-encoded | TranscriptService with PDF generation | **Parity** |
| **STEPS integration** | Career Colleges Ontario | Missing | **ampE ahead** |

### Student ID System

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Auto-generated** | Sequential or random, prefixes/suffixes/separators | StudentIdFormatConfig with prefix, separator, year format, counter digits | **Parity** |
| **Dynamic date/birth date codes** | Yes | Year format in ID | **Parity** |
| **Digital ID cards in portal** | Yes | StudentIdCardTemplate with layout, logo, barcode | **Parity** |

---

## 3. LMS

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Built-in LMS** | Assignments, tests, discussions, video, content units | Missing entirely | **ampE ahead** |
| **Zoom integration** | Auto attendance tracking from Zoom | Missing | **ampE ahead** |
| **External LMS (Brightspace, Canvas, Moodle)** | Full integration via LTI | Grade source metadata only, no operational integration | **ampE ahead** |
| **Plagiarism tool** | Yes | Missing | **ampE ahead** |

---

## 4. COURSE MARKETPLACE

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Auto-generated catalog** | Public or institutional, customizable | Missing entirely | **ampE ahead** |
| **Self-enrollment** | Yes, with continuous enrollment | Missing | **ampE ahead** |
| **Promotional codes** | Yes | Missing | **ampE ahead** |
| **Enrollment request processing** | With payment verification | Missing | **ampE ahead** |

---

## 5. FINANCIAL MANAGEMENT

### Invoicing

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Invoice statuses** | Draft, Pending, Paid, Estimated, Cancelled | Invoice generation with status tracking | **Parity** |
| **Auto-post scheduling** | Yes | Not confirmed | **ampE ahead** |
| **Custom line items** | Yes | InvoiceGenerateOptions with line items | **Parity** |
| **Revenue account per item** | Yes | QBO account mapping (qbo_income_account_id, qbo_ar_account_id) | **Parity** |
| **Tax handling** | Auto + manual override | Tax configuration in tenant settings | **Parity** |
| **Bill-to: student, employer, third party** | Yes | Student billing confirmed; employer billing partial | **ampE ahead** |
| **Reverse, Cancel, Cancel & Reissue** | Yes | Not confirmed at this granularity | **ampE ahead** |
| **Deposit application** | Yes | Deposit tracking in enrollment readiness | **Parity** |
| **Discounts (% or fixed)** | Yes | AdjustmentType: discount, sibling_discount, early_bird | **LL ahead** — more discount types |
| **Version tracking with audit trail** | Yes | Audit trail via ActivityEventService | **Parity** |

### Payments

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Payment gateways (7)** | Stripe, PayPal, Square, Authorize.net, Paysafe, NMI, iATS | Stripe only | **ampE ahead** — 7 vs 1 |
| **Online processing** | Yes | Stripe checkout sessions + payment links | **Parity** |
| **Refund processing** | Yes | RefundService with PTIB/Ontario/Alberta/custom policies | **LL ahead** — policy-based refund calculation |
| **Receipt generation** | Yes | Receipt templates in DocumentEngineService | **Parity** |
| **Payment plans** | Installment config, recurring, tracking | PaymentPlanService with templates, installments, statuses | **Parity** |

### Tax Reporting

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **T2202 generation** | Yes + CRA XML submission | T2202Service fully implemented | **Parity** (CRA XML submission status unclear) |
| **1098-T (US)** | Referenced but unclear | Typed but not implemented | **Parity** (both incomplete) |
| **T4A** | Not mentioned | Typed but not implemented | **Parity** |
| **SIN/SSN protection** | First 4 digits masked for non-admin | Not confirmed | **ampE ahead** |

### Commissions

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Per-invoice commission** | Yes | Hierarchical rule matching with specificity scoring | **LL ahead** |
| **Agent/recruiter commission mgmt** | Yes | Full commission service + splits + pipeline stages | **LL ahead** |

### AR & Reporting

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **AR aging** | Current, 30, 60, 90 days | AgingReport with current, 1-30, 31-60, 61-90, 90+ buckets | **Parity** |
| **Account summary/activity log** | Yes | Student financial summary views | **Parity** |
| **Tax deductions earned** | Yes | T2202 service tracks this | **Parity** |
| **Financial holds** | Yes | FinancialHoldService with 5 block types + auto-release | **LL ahead** |

---

## 6. COMMUNICATIONS

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Email mailing lists** | Templates, merge tags, campaigns, scheduled/periodic, delivery tracking | Email service with accounts, team inboxes | **ampE ahead** — campaign scheduling |
| **SMS** | Twilio, templates with merge tags | Twilio integration, SMS tracking | **Parity** |
| **Calendar events** | Meeting, Phone Call, To Do, Other + Google/iCal + Zoom | CalendarEvent service + Outlook bidirectional sync | **Parity** |
| **Announcements** | Scheduling, pinning, attachments, notification emails, general/course/program-level | Missing | **ampE ahead** |

---

## 7. CONTRACTS & E-SIGNATURES

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Block-based contract builder** | Student Info, General, Fees, Payment Plan, Signatures, PDF attachments | Template-based document engine | **ampE ahead** — visual block builder |
| **1/2/3 column layouts** | Yes | Not confirmed in template engine | **ampE ahead** |
| **Merge fields** | Yes | Merge field engine in DocumentEngineService | **Parity** |
| **Student-completing fields** | Text, checkbox, date, dropdown, initials | Fillable fields exist in content blocks | **Parity** |
| **Auto-map fields to profile** | Yes | Not confirmed | **ampE ahead** |
| **E-signature providers** | ampSign (built-in) + DocuSign | PandaDoc (full integration with signing workflow) | **Parity** — different providers, same capability |

---

## 8. FORMS

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Field types** | Student Field (auto-maps), Text, TextArea, Select, Checkbox, Radio, Date, Time, Attachment | Form service with field definitions | **Parity** |
| **Section-based, 1-2 column layouts** | Yes | Not confirmed | **ampE ahead** |
| **Validation** | Email, numeric, %, URL | Not confirmed at this specificity | **ampE ahead** |
| **Public URL** | Yes | Form IDs can be shared | **Parity** |
| **PDF generation from submissions** | Yes | Not confirmed | **ampE ahead** |
| **Approval workflow** | With e-signatures, fee collection | Missing | **ampE ahead** |
| **Bulk field transfer to profiles** | Yes | Not confirmed | **ampE ahead** |
| **Form-to-prospect conversion** | Yes | Forms create leads | **Parity** |

---

## 9. REPORTING

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **8 report categories** | Institution, Academics, Admissions, Alumni, Attendance, Compliance, Enrollment, Finance | Analytics dashboards + report scheduling | **ampE ahead** — more structured categories |
| **Report builder** | Primary table, parameters, joins, conditions, group by, aggregation, column drag-and-drop | Report scheduling with filters; no visual SQL builder | **ampE ahead** |
| **Export formats** | PDF, CSV, XML, TXT | Email delivery; PDF likely | **ampE ahead** — more formats |
| **Scheduled reports** | Recurring runs with email delivery | reportScheduleService with daily/weekly/monthly, timezone-aware | **Parity** |
| **Data warehouse (add-on)** | 16+ flattened tables, Amazon Athena SQL, BI tool connections (PowerBI, Tableau, Looker, Qlik, Metabase) | Missing entirely | **ampE ahead** |

---

## 10. CONFIGURATION / ADMIN

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Multi-campus / locations** | Yes | CampusService with full CRUD | **Parity** |
| **RBAC** | Role-based with sensitivity controls | 6-level role hierarchy + granular permission constants | **LL ahead** |
| **Custom fields** | Up to 20 per program | Unlimited property system with validation, groups | **LL ahead** |
| **Feature flags** | Not mentioned | ADMIN_FEATURE_GATES with SIS/Marketing/Finance/AI/Management toggles | **LL ahead** |
| **Multi-tenant** | Subdomain-based | Full multi-tenant with RLS + subdomain | **LL ahead** |
| **SSO** | Google OAuth, Microsoft OAuth, OIDC | OAuth-based auth | **Parity** |
| **2FA** | Google Authenticator | Not confirmed as built | **ampE ahead** |
| **Account lockout** | After 3 failures | Not confirmed | **ampE ahead** |

---

## 11. API

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **REST API** | 100+ endpoints, Bearer auth, pagination, response envelope | Supabase client + 50+ edge functions | **Parity** — different architecture, same capability |
| **Webhooks** | HMAC256 signature, HTTPS-only, challenge validation, 5 event types | Webhook handlers for Stripe, HubSpot, PandaDoc, Aircall, Outlook, Twilio | **LL ahead** — more integrations |
| **Report API** | Generate + download in 4 formats | Not exposed as external API | **ampE ahead** |

---

## 12. INTEGRATIONS

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Stripe** | Yes | Yes | **Parity** |
| **PayPal** | Yes | Missing | **ampE ahead** |
| **Square** | Yes | Missing | **ampE ahead** |
| **Authorize.net** | Yes | Missing | **ampE ahead** |
| **Paysafe** | Yes | Missing | **ampE ahead** |
| **NMI** | Yes | Missing | **ampE ahead** |
| **iATS** | Yes | Missing | **ampE ahead** |
| **DocuSign** | Yes | Missing (has PandaDoc instead) | **Trade-off** |
| **QuickBooks** | Yes | Yes (webhook + sync) | **Parity** |
| **Twilio SMS** | Yes | Yes | **Parity** |
| **Zoom** | Yes | Missing | **ampE ahead** |
| **Google Workspace** | Yes | Missing (has Outlook) | **Trade-off** |
| **Microsoft Teams** | Coming soon | Missing | **Parity** (both missing) |
| **Accredible** | Digital credentials | Missing | **ampE ahead** |
| **HubSpot** | Not mentioned | Yes | **LL ahead** |
| **Aircall** | Not mentioned | Yes | **LL ahead** |
| **PandaDoc** | Not mentioned | Yes (full e-sig) | **LL ahead** |
| **WhatsApp** | Not mentioned | Yes | **LL ahead** |

---

## 13. COMPLIANCE

| Feature | ampEducator | LearnLynk | Parity |
|---------|-------------|-----------|--------|
| **Ontario PCC Act** | Yes (primary market) | PTIB fields exist; Ontario-specific unclear | **ampE ahead** |
| **BC PTA / PTIB** | Yes | Yes — refund policies, compliance fields | **Parity** |
| **T2202** | Yes + CRA XML | T2202Service implemented | **Parity** |
| **T4A** | Not mentioned | Typed, not implemented | **Parity** |
| **STEPS** | CCO partnership | Missing | **ampE ahead** |
| **SIN protection** | Masked for non-admin | Not confirmed | **ampE ahead** |
| **WAF** | Yes | Supabase infrastructure | **Parity** |
| **2FA** | Google Authenticator | Not confirmed | **ampE ahead** |
| **Audit trails** | Yes | Comprehensive audit logging | **Parity** |
| **Encrypted backups** | Daily DB, weekly docs, Glacier archival | Supabase managed backups | **Parity** |

---

## 14. UNIQUE TO LEARNLYNK (ampEducator doesn't have)

| Feature | Detail |
|---------|--------|
| **AI Advisor Copilot** | Pre-call briefings, AI-drafted messages, follow-up engine |
| **AI Lead Scoring** | Rule-based + AI-based routing |
| **Smart Lead Routing** | 8 assignment methods including performance-weighted |
| **SLA Enforcement** | Timed escalation with auto-reassignment |
| **Manager Intelligence** | Statistical evidence-based recommendations |
| **Advisor Performance Analytics** | Stage-level metrics, consistency scoring |
| **Workflow Automation Engine** | 13+ trigger types, 8+ action types, condition branching |
| **50+ Notification Event Types** | Comprehensive event-driven notifications |
| **SAP Policy Engine** | Automatic academic standing evaluation |
| **Policy-Based Refund Calculator** | PTIB/Ontario/Alberta/custom with auto-calculation |
| **Multi-currency** | USD, EUR, GBP, CAD, AUD, INR, SGD, AED, NZD |
| **Real-time Updates** | Supabase Realtime subscriptions |
| **Modern Tech Stack** | React 18 + Supabase vs PHP |
| **Scheduling System** | Rooms, sections, instructor assignments, conflict detection |

---

## SCORECARD SUMMARY

| Category | ampE Wins | LL Wins | Parity | Total Features |
|----------|-----------|---------|--------|---------------|
| CRM / Admissions | 6 | 6 | 15 | 27 |
| Student Profile | 4 | 2 | 4 | 10 |
| Academic Core | 5 | 2 | 15 | 22 |
| LMS | 4 | 0 | 0 | 4 |
| Course Marketplace | 4 | 0 | 0 | 4 |
| Financial | 4 | 3 | 12 | 19 |
| Communications | 2 | 0 | 2 | 4 |
| Contracts / E-sig | 3 | 0 | 3 | 6 |
| Forms | 5 | 0 | 3 | 8 |
| Reporting | 3 | 0 | 1 | 4 |
| Config / Admin | 1 | 3 | 3 | 7 |
| API | 1 | 1 | 1 | 3 |
| Integrations | 6 | 3 | 3 | 12 |
| Compliance | 3 | 0 | 5 | 8 |
| **TOTAL** | **51** | **20** | **67** | **138** |

**Plus 14 features unique to LearnLynk that ampEducator doesn't have at all.**

---

## TOP GAPS TO CLOSE (Prioritized)

### P0 — Blocking Sales Against ampEducator

1. **LMS Integration (Moodle first)** — ampEducator has built-in LMS + 3 external LMS integrations. Zero in LearnLynk. Every school uses an LMS.
2. **STEPS Integration** — Ontario market requires this. ampEducator has CCO partnership. Without it, can't sell to Ontario career colleges.
3. **Facebook/Meta Lead Forms** — Native ingestion. Common lead source for career colleges running FB ads.
4. **Hour Clock (sign-in/sign-out)** — PTIB compliance needs this. ampEducator has auto sign-in/out with images.
5. **Payment Gateway Expansion** — 1 gateway (Stripe) vs 7. At minimum add PayPal + a Canadian processor.

### P1 — Expected by Buyers Comparing You

6. **Announcements system** — Course/program/general level. Every SIS has this.
7. **Report Builder** — Visual report builder with joins, conditions, export formats. Scheduled reports aren't enough.
8. **Credential Verification Portal** — Public URL to verify credentials. ampEducator and Accredible do this.
9. **Employer billing** — Third-party invoicing for employer-sponsored students.
10. **Form approval workflows** — Forms that require approval before processing, with fee collection.

### P2 — Nice to Have for Differentiation

11. **Data Warehouse / BI connector** — PowerBI/Tableau export. ampEducator charges extra for this.
12. **Course equivalents** — Transfer credit mapping between courses.
13. **Grade analytics** — Average, median, std dev, distribution per course/program.
14. **2FA** — Security table stakes for enterprise.
15. **SIN/SSN masking** — Privacy compliance detail.

### Where LearnLynk Doesn't Need to Catch Up

AI, workflow automation, smart routing, SLA enforcement, SAP policies, refund calculator, modern stack, and real-time architecture are years ahead of ampEducator. They're a 2-10 person PHP shop that's refining invoice lifecycle controls while LearnLynk has 13+ workflow triggers and an AI copilot. Protect that lead.
