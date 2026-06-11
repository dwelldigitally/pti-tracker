# ampEducator vs LearnLynk CRM — Gap Analysis

**Date:** 2026-03-12
**Purpose:** Section-by-section comparison of ampEducator CRM features against LearnLynk's current implementation, identifying gaps to close.

---

## Section 1: Lead Stages / Pipeline

| Feature | ampEducator | LearnLynk | Gap? |
|---|---|---|---|
| Fixed stages | 5 fixed (Lead → Admission → Enrolled → Lost → Rejected) | No fixed stages — fully configurable per program | **LearnLynk ahead** |
| Custom stages | Add custom intermediate stages between fixed ones | Journey stages with `order_index`, per-program | **Parity** |
| Branching / decision tree | Visual decision tree, up to 2 children per stage, loops allowed | Linear rail UI, but `target_stage_id` on transitions allows non-linear jumps (not visually exposed) | **Gap**: ampEducator has a visual branching tree. LearnLynk has the transition logic but no tree visualization. |
| Required checklist items per stage | Lead Stage Items: Checkbox, Contract, Document, Email, Form, Letter, Meeting, SMS per stage | Journey requirements + blocking gates (`entry`/`exit`) with condition types: `all_documents_approved`, `payment_received`, `form_submitted`, `manual_approval`, `time_elapsed`, etc. Gates can be mandatory or waivable. | **LearnLynk ahead** — more sophisticated gate conditions vs. simple checklist |
| Auto-advance on completion | Status auto-updates when items complete, manual "Next Stage" click | Automatic advancement via `stage_transition_triggers` when conditions fire | **LearnLynk ahead** — automated triggers |
| Stage change history | Full log with date, stage name, reason/note | Tracked via timeline events | **Parity** |
| Visual progress | Completed stages highlighted, future greyed in tree | Horizontal tab strip with stage tracker | **Minor gap** — no tree visualization |

**Verdict:** LearnLynk has more powerful stage mechanics (auto-triggers, conditional gates, per-program journeys) but lacks the **visual decision tree UI** that ampEducator has. The branching tree is a UX feature, not a logic gap — LearnLynk already supports non-linear transitions under the hood.

---

## Section 2: Lead/Prospect Profile

| Feature | ampEducator | LearnLynk | Gap? |
|---|---|---|---|
| Profile tabs | 6 tabs: Profile, Activity, Lead Stages, Admission, Account, Communications | 8 tabs: Summary, Communications, Applications, Relationships, Tasks, Produced Docs, Notes, AI Agent | **LearnLynk ahead** — more tabs |
| Contact fields | Name, email, phone, address, DOB, title | Name, email, phone, city/state/country/postal_code | **Parity** (ampEducator has DOB, title as default; LearnLynk can add via custom properties) |
| Admin fields | Student ID, location, advisor, agent, organization, international flag, fee class, email opt-in | Assigned advisor, campus, lead score, lifecycle stage, student type, priority, recruiter attribution | **LearnLynk ahead** — lead score, priority, lifecycle stage |
| Expected revenue | Expected program, session, intake, enroll date, start/end date, **revenue, revenue %, revenue date** — usable as merge fields | Program interest, preferred intake/campus/term — **no expected revenue fields** | **Gap**: No expected revenue/deal value tracking at lead level |
| Education history | High school grad + 2 post-secondary records (institution, dates, credential) | Not a default section — would need custom properties | **Gap**: No structured education history section |
| Emergency contacts | 2 emergency contacts with full details | Not at lead level (exists at student level) | **Minor gap** — appropriate that this is student-level |
| Employer info | Employer records with position, salary, status | Not at lead level | **Minor gap** |
| Compliance section | Ontario-specific: visa status, language, OSAP, PAL | International compliance exists at student level; `international_student` flag on lead | **Minor gap** |
| Custom fields | Custom section for unassigned fields | `custom_data` JSONB + full property config system (custom properties with types, options, groups, featured/pinned) | **LearnLynk ahead** — far more sophisticated |
| Sidebar always-visible fields | Fixed summary at top of profile | Configurable "featured properties" sidebar — user-pinnable | **LearnLynk ahead** |
| Website visitor tracking | Not mentioned | Page views, referrer URL, landing page, UTM params, latest traffic source | **LearnLynk ahead** |
| Engagement metrics | Not mentioned | Call count, email count, meeting count, response time, engagement dates | **LearnLynk ahead** |

**Verdict:** LearnLynk's profile is more feature-rich overall. The gaps are **expected revenue fields** and **structured education history** at the lead level.

---

## Section 3: Lead Capture Methods

| Method | ampEducator | LearnLynk | Gap? |
|---|---|---|---|
| Manual entry | Yes | Yes (`LeadFormModal`) | **Parity** |
| Embeddable web forms | iframe with customizable colors/fonts/CAPTCHA | iframe + script embed, `DynamicFormEmbedGenerator`, conditional logic, analytics | **LearnLynk ahead** |
| Form Post (custom HTML) | Post to unique Lead Provider URL, success/fail redirects, reCAPTCHA | `submit-lead-form` edge function accepts POST | **Parity** |
| HTTP Post (API) | Unique endpoint, JSON response with success/messages/log/prospect, IP restriction | API endpoint exists but no IP restriction feature documented | **Minor gap** — no IP restriction on API ingestion |
| JSON Post | Structured JSON payloads, IP restriction | Same endpoint as above | **Parity** |
| **Facebook Instant Forms** | **Native Meta integration** — FB/IG form submissions auto-create prospects via "ampEducator Lead Connect" CRM app | Meta Ads OAuth exists for audience sync/conversions, but **no native FB Lead Gen Form webhook receiver** | **Gap**: No Facebook Instant Form auto-ingestion |
| CSV import | Yes | Yes (`ImportWizard`, `import-leads` edge function) | **Parity** |
| Agent submissions | Agent Portal with review → convert workflow | Full recruiter portal (`/agent/*`) with dashboard, application submission, commission tracking | **LearnLynk ahead** |
| Chatbot | Not mentioned | Embeddable chatbot (`ModernChatbot.tsx`) that captures leads | **LearnLynk ahead** |
| HubSpot import | Not mentioned | Full HubSpot sync (import, webhook, properties mapping) | **LearnLynk ahead** |
| Field mapping per provider | Configurable mapping of external fields to internal fields per lead provider | Not explicitly per-provider — form fields map directly | **Minor gap** — no per-provider field mapping configuration UI |
| Post-submission actions | Auto-send email/SMS, auto-create form, auto-assign admission template — with **conditional filtering** (country, program, start date) | Workflow triggers fire on lead creation, but no per-lead-provider conditional action configuration | **Gap**: No per-lead-provider conditional post-submission action configuration |
| Duplicate throttle | 10-second duplicate submission throttle | Duplicate check on creation, but no time-based throttle | **Minor gap** |

**Verdict:** LearnLynk has more capture channels (chatbot, HubSpot, voice/Aircall). Key gaps: **Facebook Instant Form** native integration and **per-provider conditional post-submission actions**.

---

## Section 4: Advisor Assignment & Round Robin

| Feature | ampEducator | LearnLynk | Gap? |
|---|---|---|---|
| Manual assignment | Default advisor or individual assignment | Yes | **Parity** |
| Round robin | Pool-based with weighted distribution (weight 1 = 1 lead before rotation) | Yes, via `round_robin` method — picks advisor with fewest assignments | **LearnLynk different** — count-based rather than weight-based |
| Weighted distribution | Numerical weight per advisor (2 = gets 2 before next) | **Performance-based tiers**: Top/Advanced/Standard with target percentage weights (50%/30%/20%) | **LearnLynk ahead** — more sophisticated |
| Pool filters | Age, gender, country, program of interest, lead source | Condition groups with AND/OR logic across **any lead field** | **LearnLynk ahead** |
| AI-based routing | Not mentioned | ML-predicted advisor ranking via `AIBackendService.predictRouting()` with capacity re-validation | **LearnLynk ahead** |
| Team-based | Not mentioned | Yes — pulls from `user_teams` membership | **LearnLynk ahead** |
| Capacity management | Not mentioned | Weekly capacity limits, working schedule (days + time range) | **LearnLynk ahead** |
| Fallback rules | Not mentioned | Configurable: `round_robin`, `team_queue`, `manager`, `leave_unassigned` | **LearnLynk ahead** |
| Sticky assignment | Not mentioned | Yes — preserves prior advisor if still active | **LearnLynk ahead** |

**Verdict:** LearnLynk is significantly ahead. Multi-method routing engine vs. simple round robin with weights.

---

## Section 5: Activity Feed / Inline Expansion

| Feature | ampEducator | LearnLynk | Gap? |
|---|---|---|---|
| **Inline row expansion** | Click [+] on any prospect → 3-tab quick view (Activity, Path, Admission) without leaving list | **Not available** — clicking opens full detail modal/page | **Gap** |
| Quick actions from list | Add Note, Create Event, Send Email, Send SMS, change stage — all from expanded row | Must open lead detail first | **Gap** |
| Stage navigation from list | Next/Prev/Jump to fixed stage from expanded row | Must open lead detail | **Gap** |
| Admission checklist from list | View and complete admission items inline | Must open lead detail | **Gap** |

**Verdict:** This is a **UX gap**. ampEducator's inline expansion lets advisors work through a prospect list much faster without constant page navigation.

---

## Section 6: Bulk Operations

| Action | ampEducator | LearnLynk | Gap? |
|---|---|---|---|
| Assign advisor | Via "Transfer Selected" with explanation | Yes (`assign`) | **Parity** |
| Change status | Via "Enroll Selected" and "Reject Selected" | Yes (`change_status`) | **Parity** |
| Send email | Via Groups (group-based bulk send) | Yes (`send_email`) directly from selection | **LearnLynk ahead** |
| Add tags | Via "Add / Update Tags" | Yes (`add_tag`) | **Parity** |
| Export | Not listed as bulk action | Yes (`export_selected`) | **LearnLynk ahead** |
| Archive | Not mentioned | Yes (`archive`) | **LearnLynk ahead** |
| Add to group | Yes — create/add to named groups | No groups concept — uses segments/tags instead | **Different approach** |
| **Enroll (bulk convert)** | Bulk convert to students with status, tags, advisor, auto-send login | Not as a bulk action from leads | **Gap** — no bulk lead-to-student conversion |
| **Invoice selected** | Bulk invoice generation at prospect level | Not available | **Gap** |
| Merge selected | Merge duplicates with primary designation | Merge is per-pair or bulk via `BulkMergeDialog` | **Parity** |
| Opt in/out mailing | Bulk consent management | Not as a bulk action | **Minor gap** |

**Verdict:** Mostly parity. Gaps: **bulk enrollment conversion** and **bulk invoicing** at the lead level.

---

## Section 7: Communications from Lead Context

| Feature | ampEducator | LearnLynk | Gap? |
|---|---|---|---|
| Email from profile | Yes, with templates and merge tags | Yes — Outlook-integrated thread view, templates, merge tags, AI email assistant | **LearnLynk ahead** |
| SMS from profile | Yes, with templates and merge tags | Yes — Twilio SMS panel | **Parity** |
| WhatsApp | Not mentioned | Yes — WhatsApp panel | **LearnLynk ahead** |
| Voice/calls | Events for "phone calls" but no calling integration | Aircall integration with call history | **LearnLynk ahead** |
| Portal chat | Not mentioned | Two-way lead portal chat | **LearnLynk ahead** |
| All activity log | Activity tab with all interactions | "All Communications" log tab | **Parity** |
| Templates | Email, SMS, letter templates | Email + SMS templates with `templateResolver` | **Parity** |
| Merge tags | Yes, "Merge Text" button | Yes, variable registry with aliases | **Parity** |
| Letters | Can send letters (physical mail templates) | Not mentioned | **Minor gap** |
| AI assistant | Not mentioned | AI email assistant for composing/rewriting | **LearnLynk ahead** |
| Delivery tracking | Sent counts, views, clicks, unsubscribes | Email open/click tracking | **Parity** |
| Group-based bulk comms | Create group → send bulk email/SMS with per-recipient analytics | Segment-based broadcasts with analytics | **Parity** (different mechanism) |

**Verdict:** LearnLynk is ahead — more channels (WhatsApp, Voice, Portal Chat, AI assistant) and deeper integrations.

---

## Section 8: Contracts & E-Signatures

| Feature | ampEducator | LearnLynk | Gap? |
|---|---|---|---|
| Contract builder | Block-based: Student Info, General sections, Fees, Payment Plan, Signatures, PDF attachments | Document engine with block editor (Text, Table, Signature, Conditional), variable resolver, but **no fees/payment plan sections in contracts** | **Gap**: No integrated fee schedule + payment plan within contract builder |
| Section layouts | 1/2/3 column layouts, page breaks, separators | Block-based layout | **Parity** |
| Merge fields | Display Student Info, Rich Text with merge fields | Variable picker with full student/lead data resolution | **Parity** |
| Student-completing fields | Text, checkboxes, date, dropdown, initials — with **Auto Map** back to profile | Not mentioned in contract context | **Gap**: No student self-fill fields within contracts that auto-sync back |
| 3 core documents | Application, Letter of Offer, Contract always present per admission | Documents are template-driven but no enforced "3 core" pattern | **Different approach** |
| Signing providers | ampSign (built-in) + DocuSign | Native signing + PandaDoc | **Parity** |
| Lead-level contracts | Full financial tracking at prospect level | PandaDoc documents + contract tracking at lead level | **Parity** |
| Fixed signature | Auto-sign with staff signature image for designated staff | Not mentioned | **Minor gap** |

**Verdict:** ampEducator's contract builder is more purpose-built for enrollment (fees + payment plan + student self-fill baked in). LearnLynk's document engine is more flexible but less enrollment-specific.

---

## Section 9: Admission Templates / Enrollment Checklists

| Feature | ampEducator | LearnLynk | Gap? |
|---|---|---|---|
| Admission templates | Template-driven: select template → populates core docs + custom items | Journey stages with requirements and blocking gates per program | **LearnLynk ahead** |
| Core documents | Application, LOO, Contract always present | Fully configurable | **Different approach** |
| Document status tracking | Pending → Completed, auto-update | Full approval workflow (draft → pending → approved/rejected) | **LearnLynk ahead** |
| Custom admission items | Document upload, form completion, meeting, email, SMS per item | Journey requirements with automated condition types | **LearnLynk ahead** |
| Gate enforcement | Items required flag; manual "Next Stage" click | Blocking gates: mandatory + waivable, entry/exit conditions | **LearnLynk ahead** |
| Multi-template per prospect | Multiple admission records, one active at a time | Multiple journeys per program (by student type + application type) | **LearnLynk ahead** |

**Verdict:** LearnLynk is ahead — automated gate evaluation, conditional triggers, per-program journeys with variant support.

---

## Section 10: Lead-Level Financial Tracking

| Feature | ampEducator | LearnLynk | Gap? |
|---|---|---|---|
| Charges at prospect level | Yes — mirrors student accounts | Yes — via `PaymentsContracts` component | **Parity** |
| Payments at prospect level | Yes | Yes — deposit, tuition, application_fee, other | **Parity** |
| Invoices at prospect level | Yes — bulk invoice generation | Finance case + checklist, but no standalone invoice at lead level | **Minor gap** |
| Full ledger | Yes — mirrors student accounts | `StudentLedgerView` rendered on lead finance tab | **Parity** |
| Payment plans | Yes | Yes — installment schedules | **Parity** |
| Financial holds | Not mentioned | Yes — financial holds panel | **LearnLynk ahead** |
| Loan tracking | Not mentioned | Loan application tracker | **LearnLynk ahead** |

**Verdict:** Roughly parity. LearnLynk has additional features (holds, loans). Minor gap on standalone invoice generation at lead level.

---

## Section 11: Agent/Recruiter Portal

| Feature | ampEducator | LearnLynk | Gap? |
|---|---|---|---|
| Agent portal | Dedicated portal for agents | Full portal with dashboard, submissions, detail, profile | **LearnLynk ahead** |
| Submission review | Staff review → convert | Staff review via management page | **Parity** |
| Commission tracking | Basic reference | Full system: rules, records, splits, evaluation | **LearnLynk ahead** |
| Performance metrics | Not mentioned | Dashboard with stats | **LearnLynk ahead** |
| Document management | Agent uploads | Configurable feature | **LearnLynk ahead** |
| Communication center | Not mentioned | Configurable feature | **LearnLynk ahead** |
| Real-time updates | Not mentioned | Live updates via realtime subscription | **LearnLynk ahead** |

**Verdict:** LearnLynk is significantly ahead.

---

## Section 12: Lead Source Tracking

| Feature | ampEducator | LearnLynk | Gap? |
|---|---|---|---|
| Source categories | Two-level: Category → Specific Source | Flat `LeadSource` enum | **ampEducator ahead** — hierarchical sources |
| Source cost tracking | Cost per source: per lead, day, week, month | Cost from ad platform APIs only, no manual entry | **Gap**: No manual source cost configuration |
| UTM tracking | Not mentioned | Full UTM params + gclid, fbclid, referrer URL, landing page | **LearnLynk ahead** |
| Website visitor tracking | Not mentioned | Page views per visitor, latest traffic source date | **LearnLynk ahead** |

**Verdict:** LearnLynk has better digital attribution. Gap: **hierarchical source categories** and **manual cost-per-source** for offline channels.

---

## Section 13: Groups / Segmentation

| Feature | ampEducator | LearnLynk | Gap? |
|---|---|---|---|
| Named groups | Static named groups | No named groups — dynamic segments | **Different approach** |
| Group-based bulk comms | Select group → send | Select segment → broadcast | **Parity** |
| Event invites via groups | Yes | Not segment-based | **Minor gap** |
| Dynamic re-evaluation | No | Yes — active segments re-evaluate | **LearnLynk ahead** |
| Filter complexity | Not mentioned | AND/OR condition groups across any field | **LearnLynk ahead** |

**Verdict:** Different philosophies. Not a critical gap.

---

## Section 14: CRM Reports

| Feature | ampEducator | LearnLynk | Gap? |
|---|---|---|---|
| Performance report | Prospects by period with status distribution | Flash Report, Company Metrics | **Parity** |
| Advisor activity | Notes, meetings, calls, to-dos, emails, SMS | Activity Report + Advisor Scorecard (goals vs actuals) | **LearnLynk ahead** |
| Lost prospects | Dedicated report with reason codes (DEAD, FEE, NR, QUA) | Abandoned Leads (by inactivity threshold) — **no reason-code breakdown** | **Gap**: No lost lead reason-code report |
| Rejected prospects | Dedicated report with reason codes | Not a dedicated report | **Gap**: No rejection reason report |
| Conversion funnel | Stage distribution | Journey Analytics (funnel, bottleneck, stage conversion rates) | **LearnLynk ahead** |
| Pipeline forecasting | Not mentioned | Futures Report (intakes, fill rates vs capacity) | **LearnLynk ahead** |
| Budget vs actuals | Not mentioned | Yes | **LearnLynk ahead** |
| Enrollment starts | Not mentioned | Starts Report, Starts by Program | **LearnLynk ahead** |
| Appointment analytics | Not mentioned | Show rate, no-show, cancellations | **LearnLynk ahead** |
| Export formats | PDF, CSV, XML with column selection | Export via edge function | **ampEducator ahead** — XML + column selection |
| Scheduled reports | Not mentioned for CRM reports | Yes — scheduled delivery via email | **LearnLynk ahead** |
| Custom report builder | Yes (requires DB knowledge) | Yes — self-service builder | **LearnLynk ahead** |

**Verdict:** LearnLynk is ahead in breadth. Gaps: **lost/rejected by reason code** reports and **XML export with column selection**.

---

## Section 15: Duplicate Detection

| Feature | ampEducator | LearnLynk | Gap? |
|---|---|---|---|
| Real-time as-you-type | Yes | Yes | **Parity** |
| On import | Not mentioned | Yes — per-record | **LearnLynk ahead** |
| Merge | Primary selection, transfer history, delete dupes | Primary (auto-suggest by score), data diff, conflict resolution, atomic FK reassignment across 80+ tables | **LearnLynk ahead** |
| Bulk merge | Not mentioned | Yes — `BulkMergeDialog` | **LearnLynk ahead** |
| Batch detection | Not mentioned | Up to 5,000 leads: email (100%), phone/E.164 (95%), Levenshtein name (80%), name+program (75%) | **LearnLynk ahead** |
| Configurable field | Not mentioned | Tenant-configurable: email, phone, or both | **LearnLynk ahead** |

**Verdict:** LearnLynk is significantly ahead.

---

## Gaps to Close (Prioritized)

### High Impact

| # | Gap | Description | Severity | Effort |
|---|---|---|---|---|
| 1 | **Facebook Instant Form integration** | Native Meta webhook receiver to auto-ingest FB/IG lead form submissions | High | Medium |
| 2 | **Inline row expansion on lead list** | Click [+] to expand prospect row with Activity/Path/Admission tabs, quick actions (note, email, SMS, stage change) without opening full profile | High | Medium |
| 3 | **Expected revenue fields at lead level** | Revenue, revenue %, revenue date fields on lead — usable as merge fields and for pipeline forecasting | Medium | Low |
| 4 | **Per-lead-provider conditional post-submission actions** | Configure auto-email/SMS/form/admission-template per lead provider, with conditional rules based on field values (country, program, start date) | Medium | Medium |
| 5 | **Visual branching decision tree for stages** | Tree visualization of stage flow with branching, color-coded, showing completion status — the underlying transition logic already exists | Medium | Medium |

### Medium Impact

| # | Gap | Description | Severity | Effort |
|---|---|---|---|---|
| 6 | **Bulk enrollment conversion** | Bulk convert selected leads to students with status, tags, advisor, auto-send login credentials | Low-Medium | Low |
| 7 | **Contract builder with fees + payment plan + student self-fill** | Enrollment-specific contract sections: fee schedule, payment plan schedule, student-completing fields with auto-map back to profile | Medium | High |
| 8 | **Education history section at lead level** | Structured fields: HS grad year/school, post-secondary institution/dates/credential (up to 2) | Low | Low |
| 9 | **Lost/rejected leads by reason code reports** | Dedicated reports showing lost and rejected leads broken down by configurable reason codes | Low | Low |
| 10 | **Hierarchical lead source categories with manual cost** | Two-level source taxonomy (Category → Source) with manual cost entry (per lead/day/week/month) | Low | Low |

### Low Impact

| # | Gap | Description | Severity | Effort |
|---|---|---|---|---|
| 11 | **IP restriction on API lead ingestion** | Whitelist IPs on lead capture endpoints | Low | Low |
| 12 | **Bulk invoicing at lead level** | Generate invoices for multiple selected leads at once | Low | Low |
| 13 | **Bulk opt-in/out mailing** | Bulk consent management action | Low | Low |
| 14 | **XML export with column selection** | Report export in XML format with user-selected columns | Low | Low |

---

## Areas Where LearnLynk Is Already Ahead

These should be maintained and highlighted in competitive positioning:

- **Multi-method routing engine** — AI, performance-based, team-based, sticky, specialized team, with capacity management and fallback rules
- **5+ communication channels** — Outlook email threads, SMS, WhatsApp, Voice/Aircall WebRTC, Portal Chat, AI email assistant
- **Dynamic segments** — filter-based audiences with AND/OR logic vs. static groups
- **Full recruiter portal** — dashboard, commissions (rules/records/splits), performance metrics, training materials, document management, real-time updates
- **Digital attribution** — UTM params, gclid, fbclid, page views, visitor tracking, referrer URL, landing page
- **Sophisticated duplicate detection** — batch scanning (5,000 leads), multi-signal matching (email/phone/name/combo), configurable prevention field, bulk merge with conflict resolution
- **Broader report suite** — 12+ report types, scheduled delivery, self-service builder, journey analytics, futures forecasting
- **Custom property system** — JSONB `custom_data` + property config with types, options, groups, featured/pinned
- **Automated stage gates** — conditional triggers (`all_documents_approved`, `payment_received`, `form_submitted`, `time_elapsed`), mandatory/waivable, entry/exit enforcement
- **Document engine** — block editor with conditional blocks, variable resolver, approval workflow, OCR, versioning
- **PandaDoc integration** — at lead level, full lifecycle tracking
- **HubSpot sync** — import, webhook, properties mapping
- **Google Ads + Meta Ads** — OAuth, audience sync, conversion upload

---

## ampEducator CRM Documentation Reference

Source: https://docs.ampeducator.com/

### Key Documentation Pages Reviewed
- Navigating Prospects, Adding New Prospects
- Lead Stages, Custom Stages, Lead Stage Items
- Assigning Admissions Advisors, Round Robin
- Prospect Profile (Profile, Activity, Lead Stages, Admission, Account, Communications tabs)
- Activity Feed (inline expansion)
- More Actions (bulk operations)
- Lead Providers (Embedded Form, Form Post, HTTP Post, JSON Post, Facebook Instant Form)
- Agent Submissions
- Actions, Field Mapping & Submissions
- Prospect Reports
- Groups, Group Communication
- Contracts (Creating, Designing, Electronic/Digital Signatures)
- Forms
- Reports Overview
- Configuration (Defaults, Stages, Sources, Round Robin, Advisors)
