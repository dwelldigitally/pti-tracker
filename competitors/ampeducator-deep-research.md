# ampEducator — Exhaustive Competitive Intelligence Report (2026-04-07)

## 1. Company Information

| Field | Detail |
|-------|--------|
| **Legal Name** | ampEducator Inc. (formerly Amperea Software Inc.) |
| **Founded** | 2005-2006 |
| **Founder** | Jamie McLeod (Co-Founder / President) |
| **HQ** | Originally Toronto, ON; LinkedIn now lists Surrey, BC |
| **Team Size** | 2-10 employees (micro-SaaS) |
| **Funding** | Bootstrapped, no known external funding |
| **Clients** | Small/mid-sized private career colleges, primarily Ontario & BC |
| **Contact** | sales@ampeducator.com / 1-888-414-6747 (CAN/US) / 0-800-014-8999 (UK) |
| **Support Hours** | Monday-Friday, 8am-8pm EST |
| **Key Partnership** | Career Colleges Ontario STEPS (Student Transcript Electronic Protection System) |

### Known Clients (subdomain discovery)
- Westcliff (`westcliff.ampeducator.com`)
- LASC (`lasc.ampeducator.com`)
- WRM (`wrm.ampeducator.com`)
- Woodmont College (`woodmontcollege.edu/ampeducator`)
- Various Ontario private career colleges (via CCO partnership)

---

## 2. Target Market

**Primary:** Small to mid-sized private career colleges (Ontario, BC — Canada)
**Secondary:** Small universities, continuing ed programs, some UK presence
**Institutional Types:** Private career colleges, vocational/trade schools, small universities, clock-hour and credit-based institutions

---

## 3. Pricing (CAD)

### Monthly Plans

| Plan | Students | Monthly | Annual (15% off) |
|------|----------|---------|-------------------|
| Small (Most Popular) | 500 | $549 CAD | $465 CAD/mo |
| Medium | 1,000 | $749 CAD | $635 CAD/mo |
| Large | 2,000 | $949 CAD | $805 CAD/mo |

**Key rule:** Only pay for actively enrolled students. Prospects/leads/withdrawn/completed are free.

**Storage:** 2,000 GB document storage included.

### Onboarding

| Package | Cost | Includes |
|---------|------|----------|
| Self Guided | Included | Onboarding plan, configuration, 2 progress meetings |
| Essential | $2,000 CAD | Configuration, 8 weekly meetings, 1 training session |
| Complete | $5,000 CAD | Configuration, 12 weekly meetings, 4 training sessions, data migration |

### Add-Ons
- Custom reports: $199
- Training sessions: $299-$499
- Data Warehouse: paid add-on (flat monthly, amount undisclosed)
- Free trial available, no credit card required

---

## 4. Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | PHP |
| **Hosting** | AWS (ca-central for Canadian clients, US for American) |
| **Data Warehouse** | Amazon Athena (Presto/Trino) over Parquet files in S3 |
| **Analytics** | Google Universal Analytics |
| **CAPTCHA** | reCAPTCHA + custom image-matching |
| **Auth** | OAuth 2.0, OpenID Connect (OIDC) |
| **Security** | WAF, 2FA (Google Authenticator), account lockout after 3 failures |
| **Frontend** | Google Fonts (Poppins), Font Awesome |
| **Multi-tenant** | Subdomain-based (`{purl}.ampeducator.com`) |
| **Knowledge Base** | Archbee-hosted (docs.ampeducator.com) |
| **Community** | Vanilla Forums (community.ampeducator.com) |
| **Backups** | Daily encrypted DB, weekly document, AWS Glacier archival |
| **DR** | N+1 configuration with load balancing across AZs |
| **Uptime** | 99.9% average since 2010 |

---

## 5. Complete Feature List

### 5.1 CRM / Admissions

**Lead Management:**
- Prospect list with inline row expansion (click [+] for 3-tab quick view: Activity, Path, Admission)
- 5 fixed stages: Lead, Admission, Enrolled, Lost, Rejected (plus custom intermediate)
- Visual decision tree with branching (up to 2 children per stage, loops allowed)
- Stage Items per stage: Checkbox, Contract, Document, Email, Form, Letter, Meeting, SMS
- Auto-advance on checklist completion
- Stage change history with date/reason
- Prospect profile: 6 tabs (Profile, Activity, Lead Stages, Admission, Account, Communications)

**Lead Capture Methods:**
- Manual entry
- Embeddable web forms (iframe, customizable)
- Form Post (custom HTML to unique Lead Provider URL)
- HTTP Post (unique endpoint, JSON response, IP restriction)
- JSON Post (structured payloads, IP restriction)
- Facebook Instant Forms (native Meta integration via "ampEducator Lead Connect")
- CSV import
- Agent/Recruiter submissions

**Lead Provider Configuration:**
- Per-provider field mapping
- Post-submission actions: auto-send email/SMS, auto-create form, auto-assign admission template
- Conditional filtering (country, program, start date)
- 10-second duplicate throttle

**Advisor Assignment:**
- Manual with default advisor
- Round robin with weighted distribution
- Pool-based filtering (age, gender, country, program, lead source)

**Bulk Operations:**
- Assign advisor, change status, add/update tags, add to groups
- Bulk enrollment, bulk invoicing, merge duplicates, opt in/out mailing

**Lead Source Tracking:**
- Two-level hierarchy: Category → Specific Source
- Cost tracking per source (per lead, day, week, month)

**Groups:**
- Named static groups, group-based bulk email/SMS, group events

**CRM Reports:**
- Prospect performance by period with status distribution
- Advisor activity (notes, meetings, calls, to-dos, emails, SMS)
- Lost prospects with reason codes (DEAD, FEE, NR, QUA)
- Rejected prospects with reason codes

### 5.2 Student Information System

**Student Profile (13+ sections):**
- Details: name, email, phone, address, DOB, custom fields
- Admin: location, advisors, fee class, organization, international status, hour clock config
- Other: lead source, provider, tags, expected program, revenue projections
- Compliance: Ontario-specific (visa status, funding, accommodations, transfer info)
- Custom: user-defined fields
- User: login credentials, portal access, 2FA, IP-based login logs
- Education: high school + 2 post-secondary records
- Emergency: 2 contacts
- Employer: position, salary, employment status (employer-sponsored tuition billing)
- Status: Active/Graduated/Inactive + custom statuses with notes
- Holds: Academic/Attendance/Financial holds with email notifications
- Notes: staff-only internal notes with revision tracking
- Contracts, Documents, Forms, Groups, Reports

**Academic Sessions:**
- Year-long or term-based, built-in "Continuous Enrollment" session
- Registration windows, academic thresholds, marginal standing
- Attendance performance metrics, holiday scheduling
- Program Intakes (cohort management), iCalendar URL generation, fee associations

**Program Management:**
- Code, name, hours, weeks, format, credits, credential
- Components (Mandatory/Elective), required vs total credits
- Grading scales (standard + custom), fee classes (Domestic/International/CE)
- Completion requirements and audit, sub-statuses, custom fields (up to 20)
- Program compliance (Ontario/BC), program-level announcements, grade analytics

**Course Management:**
- Templates, start/end dates, capacity, credits
- Enrollment tracking, completion/withdrawal/re-enrollment
- Course equivalents, external providers (Brightspace, Canvas, Moodle)
- Self-enrollment option

**Academic Tracking:**
- GPA calculation (configurable: first attempt, most recent, highest)
- Cumulative calculation options, credit tracking, transfer credits
- Credentials management, clock hours, program audit

**Gradebook:**
- Grade categories: Discussions, Tests, Evaluations, Assignments
- Weighted grading, manual + linked assessments + rubric-based
- Auto-calculation, grade override (requires reason), exempt option
- Grade history, student comments/feedback, visual indicators
- Analytics: average, median, std dev, distribution graphs

**Attendance:**
- Manual marking (present, absent, late, authorized absence)
- Quick bulk actions, event-based weekly calendar, make-up attendance
- Penalty system (configurable), late threshold, authorized absence exclusion
- Absence tracking: total missed hours, lates, consecutive
- Projected absence %, reports (PDF, CSV, XML), bulk update

**Hour Clock:**
- Auto sign-in/sign-out, manual hour entry
- Break minutes, penalty minutes, edit/delete individual entries
- View sign-in/sign-out images, "Ignore Hour Clock" override
- Practicum hours, work placements, time-based reporting

**Credential Management:**
- Custom types with codes (CERT, DIP, etc.), expiry settings
- Certificate design builder (page size, margins, colors, fonts, borders, logos, signatures)
- PDF template integration, auto-generation on program completion
- Built-in Authentication Portal for verification (unique URL per credential)
- Accredible integration for digital credentials

**Transcript Management:**
- PDF generation (API: Base64-encoded), template customization
- STEPS integration (Career Colleges Ontario)

**Student ID System:**
- Auto-generated (sequential or random), prefixes/suffixes/separators
- Dynamic date/birth date codes, digital ID cards in student portal

### 5.3 LMS

- Assignments (file uploads, inline text, video, due dates, feedback)
- Zoom virtual meetings with auto attendance tracking
- Content: Units → Sections → Resources, access controls (date/approval/progressive/threshold)
- Discussion boards with topics and tags
- Tests: multiple choice, fill-in-blanks, matching, time limits, proctoring
- Evaluations with attendance linkage
- Documents with granular permissions
- External LMS: Brightspace (D2L), Canvas, Moodle, LTI Tools
- Plagiarism tool integration

### 5.4 Course Marketplace

- Auto-generated customizable catalog, public or institutional
- Automated enrollment, continuous enrollment support
- Custom branding, promotional codes, category organization
- Enrollment request processing with payment verification
- Shareable via email, SMS, website embed

### 5.5 Financial Management

**Invoicing:**
- Statuses: Draft, Pending, Paid, Estimated, Cancelled
- Auto-post scheduling, custom line items, predefined fee items
- Revenue account per item, tax handling (auto + manual override)
- Bill-to: student, employer, or third party
- Reverse, Cancel, Cancel & Reissue/Revise
- Deposit application, discounts (% or fixed), version tracking with audit trail

**Payments:**
- Multiple methods, online processing, manual entry
- Refund processing, excess payment auto-credit
- Receipt generation, payment history

**Payment Gateways (7):**
Stripe, PayPal, Square, Authorize.net, Paysafe, NMI Payments, iATS

**Payment Plans:** Installment config, recurring charges, tracking

**Funding:** Source management, allocation to students

**Commissions:** Per-invoice, agent/recruiter commission management

**Account Features:**
- Summary, activity log, credit card management
- Tax deductions earned, financial holds
- AR aging (current, 30, 60, 90 days)

**Tax Reporting:**
- T2202 (Canada) generation + CRA XML submission
- 1098-T (US) referenced but details unclear
- SIN/SSN protection (masked for non-admin)

### 5.6 Communications

- **Email:** Mailing lists, templates, merge tags, campaigns, scheduled/periodic, delivery tracking, inbox on dashboard
- **SMS:** Twilio integration, templates with merge tags
- **Calendar:** Events (Meeting, Phone Call, To Do, Other), Google Calendar/iCal, Zoom
- **Announcements:** Scheduling, pinning, attachments, notification emails, general/course/program-level

### 5.7 Contracts & E-Signatures

- Block-based builder: Student Info, General sections, Fees, Payment Plan, Signatures, PDF attachments
- 1/2/3 column layouts, merge fields, student-completing fields (text, checkbox, date, dropdown, initials)
- Auto Map fields back to profile
- Providers: ampSign (built-in) + DocuSign

### 5.8 Forms

- Field types: Student Field (auto-maps), Text, Text Area, Select, Checkbox, Radio, Date, Time, Attachment
- Section-based, 1-2 column layouts, validation (email, numeric, %, URL)
- Public URL, embedded mode, auto-redirect, progress saving
- PDF generation, email copies, staff notifications
- Approval workflow with e-signatures, fee collection
- Bulk field transfer to student profiles, form-to-prospect conversion

### 5.9 Reporting

**8 Report Categories:**
1. Institution Custom
2. Academics
3. Admissions/Recruitment
4. Alumni/Outcomes
5. Attendance/Engagement
6. Compliance
7. Enrollment/Registrar
8. Finance/Bursar

**Report Builder:**
- Primary Table selection (Students, Courses, Programs, Staff + Data Warehouse tables)
- Parameters: Boolean, Date, Time, Integer, Number, String, List
- Joins: Inner, Left, Right, Cross
- Conditions: AND/OR groups with operators
- Group By with aggregation, Order By
- Column selection with drag-and-drop, custom headers, column functions
- Preview and save

**Actions:** View, export, email, schedule for recurring runs
**Formats:** PDF, CSV, XML, TXT

### 5.10 Data Warehouse (Add-on)

- 16+ flattened tables (see Section 6 below)
- Amazon Athena SQL access
- BI tool connections: Power BI, Tableau, Looker, Qlik, Metabase
- Daily refresh
- Direct S3/Parquet access for advanced use

### 5.11 Staff/Instructor Management

- Profiles, tags, RBAC, custom fields
- Time clock for staff hours
- Course and student assignment
- Instructor-specific views

### 5.12 Agency Management

- Agency profiles, commission structures
- Agent portal, recruiter submission workflow

### 5.13 Configuration System

Academic Sessions, Account defaults, Course config, Credentials, General (API, collaboration, email, Google API, ID cards, login, SSO, SMS, signatures, webhooks), Hour clocks, Locations (multi-campus), PDF templates, Programs, Prospect config (defaults, admissions, advisors, round robin, stages, sources, tags), Resources, Roles (RBAC), Staff fields, Student config (defaults, academic, attendance, custom fields, fee classes, holds, IDs, payment plans, portal, reasons, status, tags), Transcript templates

---

## 6. Database Schema — Data Warehouse Tables

| Table | Key Fields |
|-------|-----------|
| `dw_students` | student_key, student_type (prospect/enrolled), name, email, phone, location_name, current_program_name, current_program_status |
| `dw_prospects` | student_key, lead_stage, source, admission_advisor, expected_program_name, is_converted_to_student |
| `dw_prospect_stage_history` | student_key, stage, entered_at, exited_at, time_in_stage_days |
| `dw_courses` | course_key, course_name, course_start, course_end, num_enrolled, num_completed, course_percentage_average, course_gpa_average |
| `dw_course_instructors` | course_key, instructor_name, is_primary |
| `dw_instructors` | instructor_key, full_name, email, location_name, status |
| `dw_sessions` | session_key, session_name, session_start, session_end |
| `dw_student_programs` | student_key, program_name, program_start_date, program_expected_end_date, grade_point_average, percentage_grade_average, total_hours_completed, total_hours_missed |
| `dw_student_sessions` | student_key, session_key, credits_attempted, credits_earned, completion_rate |
| `dw_student_enrollments` | student_key, course_key, start_date, end_date, is_active, is_completed, is_withdrawn, grade_point_average |
| `dw_student_grades` | student_key, course_key, grade_name, percentage, final_weighted_grade, is_passed |
| `dw_student_attendance` | student_key, course_key, attendance_date, attendance_status (present/absent/late), attendance_hours |
| `dw_student_attendance_summary` | student_key, total_attended, total_absences, total_hours_attended, total_hours_missed |
| `dw_student_account_activity` | student_key, activity_date, activity_type, amount |
| `dw_student_financial_summary` | student_key, balance, balance_due, balance_due_30_days, balance_due_60_days, balance_due_90_days, balance_due_current |
| `dw_student_academic_summary` | student_key, grade_point_average, percentage_grade_average, academic_status |
| `dw_student_overview` | student_key, student_name, student_status, current_program_name, balance, balance_due, attendance_status, grade_point_average, total_absences |

**Join Keys:** student_key, course_key, session_key, prospect_key
**Engine:** Amazon Athena (Presto/Trino compatible SQL) over Parquet in S3, daily refresh

---

## 7. API Documentation

### Auth
- Bearer token: `Authorization: Bearer {apiKey}`
- Or query param: `?apiKey={apiKey}`

### Base URL
```
https://{purl}.ampeducator.com/api/{resource}/{action}
```

### Response Envelope
```json
{
  "messages": { "general": [], "warning": [], "errors": [], "withErrors": false, "totalMessages": 0 },
  "action": "", "query": "", "body": "",
  "page": 1, "totalPages": 1, "totalRecords": 0,
  "data": []
}
```

### Pagination
Max 100 per request. `page=#`, `orderBy=`, `orderDir=ASC|DESC`

### API Resources (Complete)

| Resource | Operations |
|----------|-----------|
| `/academicSession` | get, getIntakes |
| `/account` | getInvoices, addInvoice, postInvoice, deleteInvoice, cancelInvoice, reissueInvoice, getInvoiceItems, addInvoiceItem, updateInvoiceItem, deleteInvoiceItem, getInvoiceItemTaxes, getCharges, addCharge, updateCharge, cancelCharge, getPayments, addPayment, updatePayment, refundPayment, cancelPayment, getAdjustment, addAdjustment, cancelAdjustment, getFunding, addFunding, updateFunding, deleteFunding, getPaymentPlanItems, addPaymentPlanItem, updatePaymentPlanItem, deletePaymentPlanItem, getPaymentAccounts, getRevenueAccounts, getSalesDiscountAccounts, getTaxAccounts, getFundingSources |
| `/announcement` | get |
| `/course` | get, makeActive, complete, getAssignments, getAssignmentAttachments, getAttendanceEvents, addAttendanceEvent, updateAttendanceEvent, deleteAttendanceEvent, getDiscussionTopics, getDiscussionMessages, getGrades, getGradeGroups, getStudents, getTests, getTestSections, getTestQuestions |
| `/document` | get, getData (Base64), add, getTags |
| `/event` | get (Meeting, Phone Call, To Do, Other) |
| `/group` | get, getMembers |
| `/hourClocks` | getHoursDaily, getHoursDailyTotals |
| `/location` | get |
| `/program` | get, getComponents, getCourses |
| `/prospect` | get, getNotes, addComplete, enroll |
| `/report` | get, getParameters, generate, download (PDF, CSV, XML, TXT) |
| `/resource` | get, add, update, delete |
| `/staff` | get |
| `/student` | addComplete, add, get, updateAdmin, updateDetails, updateEducation, updateEmergencyContacts, updateOther, addStatus, getSessions, addSession, getAssignments, getAssignmentAttachments, submitAssignment, getAttendance, addAttendance, updateAttendance, deleteAttendance, generateAttendanceReport, enrollCourse, getCourses, getCourse, completeCourse, withdrawCourse, reenrollCourse, getCustom, updateCustom, getEmployers, addEmployer, updateEmployer, deleteEmployer, getGrades, getGradeItems, getPrograms, getProgram, enrollProgram, updateProgram, completeProgram, withdrawProgram, reenrollProgram, makeProgramPrimary, getTests, getTestSections, getTestQuestions, generateTranscript, getTransferCredits, addTransferCredit, updateTransferCredit, deleteTransferCredit |

**Student data object:** 125+ fields

### Webhooks
- HMAC256 signature verification, HTTPS-only
- Challenge validation before activation
- Events: Prospect, Student, Student Course, Student Program, Student Status
- Payload: `{ webhookKey, notificationKey, date, type, dataSignature, data }`

### Report API
- `/report/get` — list available reports
- `/report/generate` — run with parameters
- `/report/download` — retrieve in PDF, CSV, XML, TXT

---

## 8. Integration Partners

| Category | Partners |
|----------|---------|
| **Payment Gateways (7)** | Stripe, PayPal, Square, Authorize.net, Paysafe, NMI Payments, iATS |
| **LMS (3)** | Canvas, Moodle, Brightspace (D2L) — via LTI + direct sync |
| **Collaboration (3)** | Google Workspace, Microsoft Teams, Microsoft Exchange |
| **E-Signature** | DocuSign + built-in ampSign |
| **Accounting** | QuickBooks Online |
| **Communication** | Twilio (SMS) |
| **Virtual Meetings** | Zoom (Google Meet + MS Teams coming soon) |
| **Digital Credentials** | Accredible |
| **SSO/Auth** | Google OAuth, Microsoft OAuth, OIDC |
| **Transcripts** | STEPS (Career Colleges Ontario) |
| **BI Tools (DW add-on)** | Power BI, Tableau, Looker, Qlik, Metabase |

---

## 9. Compliance

### Canadian (Primary)
- Ontario PCC Act (Private Career Colleges Act)
- British Columbia PTA (Private Training Act)
- T2202 Tuition and Enrolment Certificate generation + CRA XML submission
- SIN protection (first 4 digits for non-admin)
- STEPS integration (Career Colleges Ontario)

### US (Limited)
- 1098-T referenced but unclear
- **No:** ABHES, ACCET, ACCSC, IPEDS, Title IV, SAP, or 90/10

### General Security
- RBAC with sensitive field protection
- Account lockout after 3 failed attempts
- IP-restricted server access, encrypted backups
- WAF, 2FA, audit trails

---

## 10. User Reviews

### Ratings
| Platform | Score |
|----------|-------|
| GetApp | 4.2/5 (19 reviews) |
| Capterra | 4.2/5 (19 reviews) |
| FinancesOnline | 7.1/10 |
| Ease of Use | 4.2/5 |
| Features | 3.9/5 |
| Value for Money | 4.3/5 |
| Customer Support | 4.2/5 |
| Recommend | 8.27/10 |

### Common Praise
- Affordable, good value for money
- Easy to use, web-based
- Responsive support from leadership (Jamie, the president, steps in directly)
- Reliable platform for academic operations

### Common Complaints
- Limiting for bigger, complex schools
- No bulk enrollment option
- Interface perceived as cluttered
- Reporting occasionally malfunctions without notice
- Address updates sometimes revert
- Custom reporting requires paid development
- Initial setup time-consuming
- Limited for complex multi-campus institutions

---

## 11. UI Navigation Structure

**Main Nav:**
- Home (Dashboard, Accounts, Contracts, Course Marketplace, Course Templates, Documents, Evaluations, Forms, Groups, Imports, Organizations, Reports, Rubrics, Templates, Tests)
- Communications (Announcements, Calendar, Emails, SMS)
- Prospects
- Students
- Courses
- Programs
- Configuration (Institution Account, Institution Config, Staff/Instructors, Agencies, User Account)

**Student Profile Tabs:** Profile, Admission, Academics, Attendance, Accounts, Communications

---

## 12. Knowledge Base & Community

- **Docs:** https://docs.ampeducator.com (Archbee-hosted, mostly public)
- **Community:** https://community.ampeducator.com (Vanilla Forums — 102 discussions, 51 release notes, very low engagement)
- **Roadmap 2026:** exists but gated

---

## 13. Recent Development (2025-2026)

- Jan 2026: Invoice lifecycle (draft/posted/cancelled/reissued), charge management, commission handling
- Feb 2026: Tuition statement reporting, tax deduction tracking, rolling financial lock period
- Mar 2026: Role-Based Sensitivity Controls, face validation, VPN blocking, Proctor permission
- Late 2025: Auto Withdraw, Cancel Invoice audit trail, gradebook perf, grade limit removal, job queueing, student forms view
- **Trend:** Refining financial controls + security. Not adding major new modules.

---

## 14. Where ampEducator Beats LearnLynk

1. Built-in LMS (assignments, tests, discussions, Zoom, LTI)
2. Course Marketplace (self-enrollment, promo codes)
3. Data Warehouse (Athena SQL, BI tool connectivity)
4. Credential Verification Portal (unique URLs)
5. Clock Hour Tracking (auto sign-in/out, practicum)
6. T2202/CRA Compliance (Canadian tax forms)
7. STEPS Integration (Ontario transcripts)
8. Facebook Instant Form ingestion (native Meta)
9. Inline row expansion on prospect list
10. Comprehensive REST API (100+ endpoints, report generation)
11. QuickBooks Online integration
12. 7 payment gateways
13. Form builder with approval workflow + fee collection
14. Employer billing (third-party invoicing)
