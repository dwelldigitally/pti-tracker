# Orbund SIS — Competitive Intelligence (2026-04-07)

## Company
- Founded 2003 by Arif Joarder. HQ: Surrey, BC. 400+ schools.
- Two products: **Einstein** (Title IV degree-granting) and **Edison** (non-Title IV / career / continuing ed)
- Includes integrated CRM and LMS

## Tech Stack
- **Backend**: Java EE, Spring MVC, Spring Hibernate, JSP
- **Database**: MySQL
- **Reporting**: JasperReports
- **Frontend**: jQuery, Bootstrap, HTML5
- **Server**: Apache Tomcat
- **Multi-tenant architecture** (confirmed via GitHub forks)
- App URLs: `https://server{N}.orbund.com/einstein-freshair/` or `https://{school}.orbundsis.com/einstein-freshair/`

## SQL Reporting Feature
- Exposes **4,800+ fields** to report builder
- Two tiers:
  1. **GUI Report Builder** — drag-and-drop, no SQL needed
  2. **Custom SQL Queries** — raw SQL against MySQL views/tables
- Training at Orbund Vision conference: Reports 101 ($600), Advanced Reporting ($2,500), SQL Session 2 ($800)
- Table/field list is **gated** — not publicly available

## Inferred Core Tables/Entities

| Entity | Evidence |
|--------|----------|
| Students | `public_student_registration.jsp`, `studentid=` params |
| Leads | Lead management, online lead forms |
| Instructors | Instructor portal, LMS integration |
| Programs | "Program success" reporting |
| Semesters | `semesterid=59` URL params |
| Classes | `classid=12500`, `available_class_list_by_course.jsp` |
| Subjects | `subjectid=11125` URL params |
| Courses | Course-level class listing pages |
| Attendance | 3 attendance reports, biometric tracking |
| Grades/Gradebook | Grade categories, assignment scores, report cards |
| Transcripts | Report builder entity |
| Payments/Invoices | Multiple payment gateway integrations |
| Documents | `getfile.jsp?fileid=` |
| Applications | `online_application_form.jsp?id=68&aid=120` |
| Financial Aid | Title IV, Global FAS integration |
| Users/Roles | Role values: 1=student, 3=instructor, 4=admin, 6=staff |
| Rooms | Room scheduling management |
| Schedules | Class & room scheduling |
| Contacts/Vendors | Contact & vendor management |
| Alumni | Alumni management module |
| Career Placement | Career services tracking |
| Communications | Email/SMS traces |

## 58+ Features

**Academic**: Student management, Student Portal, Course mgmt, Class registration/scheduling, Admissions, Virtual classroom, Gradebook, LMS, Assessment, Curriculum, Progress tracking, Records, Attendance (biometric), Classroom mgmt, Independent study

**Admin**: Dashboard, Alerts, Performance metrics, RBAC, Configurable workflows, Scheduling, Search/filter, Calendar, Multi-language (EN/ES)

**Financial**: Fee collection, Online payments, Tuition tracking, Financial aid (Title IV), Financial operations

**Communication**: Contact mgmt, Communication mgmt, Collaboration, Announcements

**Documents**: Document mgmt, Forms mgmt, E-Signature, Custom branding

**Reporting**: Custom reports, Real-time reporting, Ad hoc reporting, Grade reports, Compliance (ABHES, ACCET, ACCSC, IPEDS, 90/10), Custom SQL queries

## Compliance Reports
ABHES, ACCET, ACCSC, IPEDS, 90/10 federal revenue ratio, SAP (Satisfactory Academic Progress)

## Integration Partners
Acuity, Authorize.net, Azure, Bambora, Blackboard, CallFire, Canvas, DialogEdu, DJA, D2L, ECM FinAid, FatStaf, First Atlantic Commerce, Global FAS, Global Payments, Google SSO, Instapago, LeadSquared, Moodle, Neo LMS, PayPal, Thought Industries, Trajecsys, Twilio, ValorPay, YNOT, DocuSign, QuickBooks, SendGrid, CampusIvy, CourseKey

## How to Get the Table List
1. **Knowledge Base access form**: https://docs.google.com/forms/d/e/1FAIpQLSdfIR32OzjUYHUzdKmCTn6oEmJcYdlKm3aZ3dlMupYpUAmGuQ/viewform
2. Inside the app — likely a "Data Dictionary" in Report Builder
3. Contact: arif@orbund.com / (913) 636-4497
4. Orbund Vision conference training materials
