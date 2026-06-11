# Element451 — Consolidated Product Video Notes

**Captured:** 2026-05-05
**Sources:** 30 product-demo videos from [@element451](https://www.youtube.com/channel/UCCESph7tlXkQyagArlEV1nw) (~3,200 transcript lines + 23 UI frames sampled across 8 priority videos at 1024px)
**Pipeline:** captioned transcripts via yt-dlp; frame extraction via skill `watch-video` for the 8 priority demos.

---

## 1. What Element451 actually is

**Positioning headline:** "AI-powered student engagement platform for higher ed."

Element451 is **NOT** a Student Information System and **NOT** a Learning Management System. It explicitly integrates with whatever SIS/LMS/CRM the institution already has (quoting AI Engagement video: *"We are connected to whatever systems you want to connect to — your SIS, your LMS, your CRM. The agent can pull realtime data, GPA, hold information, registration status, you name it."*). Their lane is the **CRM + admissions + marketing + AI-engagement layer that sits in front of the SIS** — the front-of-funnel and the front-door support layer.

That's a fundamentally different product surface than ampEducator, which is a back-office SIS-LMS-finance all-in-one. Treat them as adjacent, not direct competitors — and treat LearnLynk as the only one of the three trying to be both.

**Positioning sound bites used in their videos:**
- "AI-First Student Success" / "AI Workforce Platform"
- "From inquiry to credential" lifecycle
- "Hire an entire digital workforce" — admissions team, student support team, marketing team, advancement team — staffed by AI agents
- "$175M raised" headlining one of their videos (Element451 lands $175M — their AI bet is well-funded)

---

## 2. UI design language — radically different from ampEducator

The single biggest visual delta between Element451 and ampEducator: **Element451's UI looks like a 2024 SaaS product. ampEducator's looks like a 2018 Bootstrap admin.**

Concrete observations from frames:

| Aspect | ampEducator | Element451 |
|---|---|---|
| Aesthetic era | Bootstrap admin ~2018 | Modern SaaS ~2024 |
| Brand color | Deep blue navbar | Orange/red navbar (#E84610-ish) |
| Layout | Laptop-frame mockups over stock photos | Full-bleed browser captures |
| Density | Dense tables, ~15 sub-tabs per student | Whitespace-heavy, card-based |
| Mobile | None shown | Native mobile app shown extensively (StudentHub) |
| Typography | Default sans | Modern serif/sans pairing (orange display + clean body) |
| Iconography | Bootstrap glyphs | Custom outlined icons |

**Top-level admin nav (consistent across screens):** `Contacts | Engagement | Applications | Data + Automations` plus right-rail search + notification bell + help (?) + avatar. The Engagement menu shows submenus for Appointments / Bolt Discovery / Bolt Assistants / Campaigns / Conversations / Events / Forms / Microsites / Pages / Surveys.

**Right-side floating widget:** AI Copilot slide-out panel (red header, "Copilot" branding, "Prompt Examples" cards like "Create a drip campaign for fall prospects", "Create an email campaign promoting a welcome…", "Create a nurture campaign for new leads…", input box at bottom). Looks lifted directly from Notion AI / Linear / similar 2024 patterns.

**Mobile app (StudentHub):** Native iOS chrome, orange brand-themed header, "Good Morning Patrick!" greeting with avatar, "Ask Anything…" search input with suggestion chips (FAFSA / Academics / Student Success / Get Involved / Popular Programs), Previous Threads link, sectioned cards (Upcoming Appointments / Upcoming Events / Upcoming Tasks). Bottom tab bar: `Explore | Resources | Chat | Notifications | Profile`. Notifications has a red badge dot. This is a real mobile-first surface, not a responsive web shim.

---

## 3. Functional module breakdown

### 3.1 Bolt Agents (the headline product)

The flagship surface — Element451's whole pitch in 2025-26. Agents are configurable AI personas that take real action: send emails, send texts, place phone calls, schedule appointments, register students for events, follow up on incomplete applications, monitor grades.

**UI: a "Bolt Agents" page that's literally a staff directory.** Frame shows agents listed by name, type (Admission Advisor, Career Advisor, Athletics Counselor, Financial Aid Advisor, Alumni Relations Officer, Academic Advisor, Campus Life Advisor, Peer Advisor, Common App Advisor, etc.), enabled toggle, headshot avatar (real-looking AI-generated faces). Rows: "Carolyn — Admission Advisor", "Joshua — Career Advisor", "Steven — Athletics Counselor", "Luke — Financial Aid Advisor", "Gwendolyn — Alumni Relations Officer", "Thomas — Academic Advisor", "Maria — Campus Life Advisor", "Ilsa — Peer Advisor", "Sarah — Common App Advisor", "Smokey — Admission Advisor", "Taylor — Admission Advisor".

**Agent type picker (when creating one):** a card-based gallery with 9 pre-built agent personas (Academic Advisor / Career Advisor / Financial Aid Advisor / Common App Advisor / Athletics Counselor / Admission Advisor / Campus Life Advisor / Peer Advisor / Alumni Relations Officer / Custom Agent), each with a description and headshot. Tabs across the top: `Type | Information | Permissions | Knowledge`. There's a "Create with Bolt Agent Creator" button — meta-agent that builds agents from natural-language prompts.

**Job system:** Each agent gets assigned **jobs** (recurring goals like "convert nursing inquiries to apply" or "promote orientation registration"). Jobs have:
- Triggers (manual enrollment, or rules like "student gets an F" / "grade drops suddenly" / "student starts but abandons application")
- Actions (configurable, unlimited — agent picks from a toolkit to reach the goal: send email, send SMS, place call, schedule appointment, register for event, send forms, etc.)
- Approvals (per-action — agent proposes → staff approves OR agent acts autonomously based on rules)

**Approvals workflow:** This is the human-in-the-loop pattern. A pending action shows a preview (channel, copy, reasoning) and the user can approve, send feedback ("make it more fun, add emojis"), or reject. Status states: `Approval Needed → Feedback Sent → Action Approved`. Approvals roll up into a sidebar "My Approvals" inbox so staff can clear the queue Slack-style.

**Voice agents (a real differentiator):** Agents can place outbound phone calls and conduct live voice conversations. Watched a demo where Carolyn called Brendan, asked about his nursing program interest, answered a GPA-eligibility question (cited 3.0 minimum, confirmed his 3.1 met it), offered to text him the application link, and ended the call gracefully. **Multilingual on the fly** — same agent switched between English, Spanish, French, German, Italian without prompt-switching. Recording and transcript appear on the student record afterwards.

**Two distinct agent classes:**
- **Student-facing agents** ("AI assistants", "Bolt Agents") — talk to students via chat / SMS / email / phone / WhatsApp
- **Staff agents** ("staff agents") — embedded in the right sidebar of Element451, help users prep for appointments (pull student summary + best-practice playbooks from institutional knowledge base), assist with campaign building, build other agents, etc.

**The agent-creator agent:** Meta-agent that builds Bolt agents from natural-language description. User says "I want an agent to recruit more students for our undergrad engineering program" → agent creates the new Bolt agent, names it (Taylor in the demo), sets up its skills, then asks "would you like to create a job to assign Taylor to?" — chains through the whole setup.

### 3.2 Bolt Assistants (chat-based AI predecessor)

Older naming for what's now mostly called "Bolt Agents" — the website chat widget specifically. Quote from oItTSa7smt0: 5+ assistant personas (admissions, financial aid, alumni, etc.). Embedded chat widget with thumbs-up/down per message, source citations linked, sentiment analysis can trigger automatic handoff to a human.

### 3.3 Bolt Discovery (AI-powered site search)

Replacement for traditional website search. Generative search tool that takes a natural-language query, gives a direct answer pulled from the institution's knowledge base (NOT the open internet), and suggests follow-up questions to keep students exploring.

Key UX patterns:
- **Threaded** — every Q&A stays in one continuous conversation; context persists across questions
- **Shareable threads** — copy URL of a thread, send to a student. When that student clicks a follow-up question, it forks into a private duplicate thread (preserves the original)
- **Source linking** — when web pages get cited, they're linked inline for deeper reading
- **Lead capture** — Discovery can detect a prospective student and trigger an RFI form to capture contact info
- **Handoff** — Discovery can hand off to Bolt AI Assistant for unbroken support
- **Embeddable** — full embed on website, on Element451 Pages, or via direct URL with prepopulated query parameters (e.g. nursing-program landing email button → opens Discovery with "tell me about your nursing program" pre-asked)
- **Custom Q&A creation** — staff can build a Discovery thread answering FAQs, save it, share the URL as a self-serve knowledge resource

### 3.4 Bolt Co-pilot (AI campaign assistant)

Sidebar AI that helps staff inside Element451. Marketed as "the AI campaign wizard". User describes what they need ("a 4-email campaign for high school seniors about the nursing program, make it fun") and Co-pilot:
1. Parses the brief
2. Returns a structured outline (Communication 1: Subject "X" / Intro / Body / CTA, Communication 2…)
3. Accepts feedback iterations ("add more emojis")
4. Then BUILDS — writes copy for each email, builds HTML templates, pulls branding/logos, searches the institution's media library and selects contextually relevant images per email
5. Drops finished drafts into the Campaign Builder for staff review/edit

### 3.5 Pages (AI landing page builder)

Drag-drop WYSIWYG builder with **AI build mode**. Frame shows the page editor: left rail with component blocks (Billboard with CTA / Billboard with Form / CTA / Divider / Discovery / Feature Teaser / Footer / Image / Intro / Maps / Pre-Populated Data / Quote / Smart Teaser / Teaser), live preview center, "EDIT WITH BoltAI" prominent button, save/preview toggle.

**AI page generation:** prompt → generates a full landing page from scratch in seconds. Or pick a template, duplicate, and tweak.

**Pages list view:** Standard card/table view with thumbnails, name, created/updated dates, "+ New Page". No limit on pages built.

**Real customer attribution shown:** Southern Virginia / Element University / Widener / CISOA / UTSA / Iowa Valley / CSUN / Berry College — all listed as actual customer landing pages built in the platform.

### 3.6 Campaigns (multi-channel marketing)

The Campaign Builder is the marketing automation core. Frame walkthrough confirmed:
- **Communication type:** One-time blast vs Ongoing (drip/nurture)
- **Channels:** Email | SMS | Push (multi-select)
- **Communication priority:** Marketing vs Transactional (compliance lever)
- **Personalization tab:** "Version Conditions" — same campaign, different versions per audience persona (Prospect / Started Application / Applied / Health Tech audience / Nursing audience / female / male / etc.)
- **UTM settings:** built in
- **Email composer:** Drag-drop blocks separated by purple guide lines. Each block can carry an audience condition badge ("Audience: Health Tech audience") that swaps content per persona. So one email has many automatic variants.
- **AI Content Blocks:** True 1:1 personalization per student — each recipient's email is individually tailored.
- **"Magic Lane" CTA:** Special CTA type that bypasses the application-registration friction step. Click it → drops student straight into their application portal pre-authenticated.
- **Performance counters per campaign:** SENT / OPENS / OPEN% / CLICKS / CLICK% / BOUNCE% / UNSUBSCRIBE% for Email; SENT / CLICKS / CLICK% / DELIVERED for SMS. Time-period filter (All Time, etc.).
- **Pack Library:** Free storefront of pre-built campaigns and templates that can be downloaded with one click. Time-to-value sell.

### 3.7 Application Portal

A separate end-to-end application product, not just a form builder.

**Student-side:**
- Sign in with email/password OR social login
- "Start your application" modal lists multiple application types (e.g. TVCC has General + Dual Credit) — institutions can create as many sites/applications/site-application combos as they want
- Greeting screen with last-login info, % completion, "continue application" CTA
- Side menu down the left guides student through sections; checkmarks on completed sections
- Greeting screen is dynamic — cards below show checklist items, due dates, or deadlines based on student progress
- Pre-fills from existing student record (no re-entering info that's already there)
- Conditional logic (military service question expands different fields)
- AI assistant always available for help, in any language, 24/7

**Admin-side (no-code app builder):**
- Mirror of the student-side layout — same left menu, same section structure
- Per-question granular config: label / help text / required toggle / hidden toggle / size / display options (toggle vs check) / data sources / conditional logic (multi-condition with AND/OR operators)
- Drag-drop reordering
- Field library: System Fields (built-in groupings) + Custom Fields (institution-specific, unlimited)
- Field-level changes deploy on the fly — no IT bottleneck

**Stat callout from the Application Portal video:** TSTC's application abandonment dropped from ~70% (30% completion) to 10-15% (85-90% completion) within 3 months of switching to Element451. That's the headline ROI claim.

### 3.8 Events (registration + check-in + payments)

Public-facing event listing, segmented by category (Student Life / etc.), with featured events, hero images, in-person/virtual indicator with map pin, description, registration form. Anonymous registration creates a new contact record; existing-record registration just appends activity. Auto-enrolls registrants into linked communication workflows.

**Admin event setup:** Top-to-bottom guided form. Tabs: `Event Overview | Attendees | Signups`. Sub-nav: Description / Event Date(s) / Location / Presenter(s) / Questions & Answers / Contact / Notes. Toggles: private/public, signups on/off, featured (star toggle pins to top of public listing), Status (Draft / In Review / Published).

**Signups tab:** Form builder for the registration form (with templating from saved forms), payment configuration (discount codes, conditional payments — "free for current students, $50 for guests"), automated messaging (registration confirmation, reminder, thank-you-for-coming), Self Check-In configuration.

**Self Check-In (notable feature):** Toggle on, choose Send Before/After event start time, choose Display Message vs URL Redirect confirmation. Email with check-in link goes out at the configured time → student clicks → marked attended. Removes need for staff manning a check-in table.

### 3.9 Activity / contact record

Frame showed a contact's Activity timeline. Clean log of events: "Updated user Jamie Kadiu Smith — Brendan Henkel 5:51 PM", "Updated user Jamie Kadiu Smith — Heather Russell 2:57 PM", "Logged in on desktop device 2:34 PM"… each row has avatar of the staff member who did the action OR a system icon, timestamp, and a small "eye" icon (probably read-tracking). Scale: "+408,910 More" — they're not afraid of high-volume activity logs.

### 3.10 Insights Q (NLP queries on data)

Mentioned in 8min overview: ask plain-English questions of the data ("which event had the most registrations last month?", "what are the most popular majors among female students?", "how effective are your email campaigns?") and get answers + dashboards. NLP-as-BI on top of CRM data. Did not see UI frames of it.

### 3.11 Transcript Evaluator (Bolt AI agent for admissions)

Specific Bolt agent for transcript reading. Drop a transcript file onto a student record → agent within minutes returns:
- Academic trends (improvement over time? unexplained dips?)
- Strengths and weaknesses by area of study
- Program rigor assessment
- GPA + class rank (deciles, percentiles)
- Letter grades / 100-point / 4.0 all normalized to 4.0 scale

Compresses the 5-15 min/transcript manual recalculation pre-Element451 staff used to do.

### 3.12 Fraud Detection (Bolt agent)

Built-in fraud detector for application submissions. Watches signals like completion timing, behavioral patterns. Customer reference: Kellogg Community College saw **94% accuracy**, caught **186 fraudulent applications in one week**, with only one false positive (a legitimate app marked high-risk). Surfaces as a top-of-application review pass before human readers.

### 3.13 AI Application Reading (Bolt agent)

Application reader agent scores incoming applications against institution-defined criteria using the institution's own words. By the time a counselor reads, "they're already looking at a second review." Quote: "Making every read a second read."

---

## 4. Customer footprint glimpsed in demos

Element451 demos name actual customers — useful sales-context signal:
- **Trinity Valley Community College (TVCC)** — Application Portal
- **Texas State Technical College (TSTC)** — Application Portal (the 30% → 85-90% completion headline)
- **Southern Virginia University** — landing pages
- **Widener University** — landing pages
- **Iowa Valley CC** — landing pages
- **CSUN** (Cal State Northridge) — landing pages
- **Berry College** — landing pages
- **South Piedmont Community College** — events
- **Kellogg Community College** — fraud detection
- **Johnston Community College** — testimonial ("40% enrollment increase over last 2 years")
- **Chowan University** — enrollment + retention case study
- **DermTech** (presumably DTCC / Davidson-Davie?) — events / agents / Discovery
- **Southeastern University** — AI agent rollout webinar
- **Vanderbilt University** — AI playbook
- **Forsyth Tech** — AI-ready campus
- **Del Mar College** — Excel-to-AI transition

Skewed toward **community colleges + smaller private universities** in the US. Public regionals show up too. Notably absent: K-12 customers, no Canadian institutions referenced (vs ampEducator's K-12 location appearing in their data).

---

## 5. What Element451 has that ampEducator doesn't (and vice versa)

| Capability | Element451 | ampEducator | LearnLynk current |
|---|---|---|---|
| Modern UI / mobile app | Yes — flagship | No mobile shown | Modern UI; mobile? |
| AI agents (autonomous, multi-channel) | Yes — flagship | No | Pydantic AI exists, scope smaller |
| AI voice agents (real phone calls) | Yes | No | No |
| AI page builder | Yes | No | No |
| AI campaign builder | Yes | No | No |
| AI fraud detection | Yes | No | No |
| Multi-language at conversation runtime | Yes (mid-call switch) | No | No |
| Application portal (no-code, conditional, AI-help) | Yes | Yes | Yes |
| Multi-channel campaigns (email/SMS/push) | Yes | Email + audit | Yes |
| Event management with self-checkin | Yes | No | Partial |
| Knowledge-base-grounded AI | Yes (Discovery, Assistants) | No | No |
| Student mobile app | Yes — full native | No | No |
| Staff productivity AI sidebar | Yes (Co-pilot) | No | No |
| **SIS / Student records / Academic** | **No — integrates** | **Yes** | **Yes (LearnLynk has it)** |
| **LMS / Course content / Quizzes / Discussions** | **No — integrates** | **Yes** | **Partial via Moodle integration** |
| **Gradebook / Attendance / Hour-lock** | **No** | **Yes** | **Partial** |
| **Per-student finance (charges/payments/funding)** | **No — partial** | **Yes — 16 sub-views** | **Building (accounting spine)** |
| **Regulatory compliance reporting (PCC Ontario / PTIRU / PTIB)** | **No** | **Yes — productized** | **Building (PTIRU sprint shipped)** |
| **Programs as components with credit requirements** | **No** | **Yes** | **Partial (worth checking)** |
| **Credential generation + verification portal** | **No** | **Yes** | **Building** |
| **Recruiter / agent portal** | **No** | **No** | **Yes (LearnLynk-unique)** |

**Key insight:** ampEducator and Element451 are at opposite ends of the higher-ed software stack. ampEducator is the back-office records system. Element451 is the front-of-funnel engagement layer. **LearnLynk currently spans both ends** — which is a strategic differentiator, but also means twice the surface area to defend on.

---

## 6. Strategic implications for LearnLynk

**1. The AI-agent surface is now table stakes for the front-of-funnel category, not optional.**
Element451 has built an entire identity around Bolt Agents (autonomous AI staff with jobs, actions, approvals, voice). Their product is essentially a CRM with AI agents as the primary UI. Customers are referenceable. Pricing supports a $175M raise. Relevant for LearnLynk: the existing Pydantic AI architecture (per `project_pydantic_ai_architecture.md`) needs to deliver agent-equivalent experiences (autonomous outreach, voice, multi-channel orchestration, approval queues) — not just chat-based AI. **The competitive frontier has moved from "AI features" to "AI workforce".**

**2. Mobile is no longer optional for the student-portal surface.**
Element451's StudentHub is a native mobile app, not a responsive web wrapper. Push notifications, native bottom-tab navigation, offline-capable feel. ampEducator has zero mobile presence. LearnLynk's student portal is currently web-only. The PTIRU work + student journey work on the audit branch is the right surface to evaluate adding a native mobile shell for. **This is one of the few places ampEducator AND LearnLynk are both behind.**

**3. LearnLynk's wedge against Element451 is the SIS+LMS depth.**
Element451 explicitly does NOT replace the SIS — they integrate with whatever the school has. For LearnLynk's WCC + private-career-college market in BC/Canada, **that integration story doesn't exist** because most of these schools don't have a Banner/PeopleSoft to integrate with. They need the SIS PLUS the front-of-funnel. LearnLynk's all-in-one positioning is real moat against Element451 in that segment. Don't dilute it.

**4. LearnLynk's wedge against ampEducator is the modern UI + AI surface + recruiter portal.**
Element451 has set the bar for what "modern" looks like in this category — orange-brand, full-bleed, mobile-first, AI-everywhere. ampEducator hasn't kept up visually. LearnLynk should be benchmarking design quality against Element451, not ampEducator. The recruiter/agent portal is unique to LearnLynk — neither competitor has it.

**5. Approvals queue is a borrowable pattern.**
The Bolt Agents "approvals inbox" UX (Slack-style queue of pending agent actions, click to preview channel + copy + reasoning, approve / send-feedback / reject) is a genuinely good UI for keeping a human in the loop on AI actions. If LearnLynk's AI agents do anything outbound, this exact pattern is worth lifting.

**6. Multi-language voice mid-call is a Wow demo moment we don't have.**
Whether this is real customer demand or just a demo flex is a separate question, but it lands hard in sales. The same Carolyn agent switching from English to Spanish to French to German on demand without restart is a memorable showcase. Worth knowing whether existing Pydantic AI infra can do this.

**7. The "magic lane" CTA pattern is an admissions-conversion lever.**
Element451's Magic Lane bypasses the "fill out registration form before you can start the application" friction by dropping students straight into a pre-authenticated application portal. **This is exactly the kind of small-but-conversion-impactful pattern that compounds.** Worth checking if LearnLynk's email-to-application flow has similar friction.

**8. "Agents creating agents" is the meta-feature worth tracking.**
The Bolt Agent Creator (an agent that builds agents from natural-language description) is the kind of recursive feature that a competitor with strong AI infrastructure can ship and a competitor without can't catch up to. LearnLynk should know whether this is on the roadmap.

---

## 7. What I didn't watch (and why it's probably fine)

I sampled 23 frames across 8 priority videos and read 22 transcripts in full. I did not deep-watch:
- **Element451 Full Student Journey Demo** (75 min, oCvkO-JLk2Y) — sampled 5 frames; transcript is 165KB (largest in batch). The 8-min Platform Overview + the per-module demos cover the same ground compressed; the long version is mostly redundant.
- **Element451 Fraud Detection Demonstration** (67 min, 0ZYvoUJHLB0) — transcript is 141KB. The short fraud-detection-highlights video (m8S5nz9vE-w) covers the headline in 2 min.
- **Engage 2024 — Sneak Peek Student Portals** (29 min, v-E8ibsjvb4) — transcript is 53KB. StudentHub Demo Walkthrough + the AI Engagement video cover the student-portal surface.

If you want me to deep-read any of those three for specific sections (e.g. only the finance section of the 75-min demo), say which and I'll come back.

I also skipped ~250 of the channel's 385 videos because they're podcasts/webinars/keynotes (Higher Intelligence Podcast, Engage Summit talks), not product demos. Useful for messaging research, not for UI/functionality.

---

## 8. Cleanup status

Frames working copy + helper scripts + WSL work dirs cleaned at the end of this session.

## Sources

- [Element451 channel](https://www.youtube.com/channel/UCCESph7tlXkQyagArlEV1nw)
- 8 Min Platform Overview — y0qkVccDhxA
- Full Student Journey Demo — oCvkO-JLk2Y
- Application Portal — snHYRPHlwxk
- Pages — SwN7Ue7lAW8
- Campaigns — IdPCtgTdcb4
- Events — o-F-Lqgy9q4
- StudentHub Demo Walkthrough — ky3UiVPcox4
- Bolt Agents — Building a New Agent — aoi9evCTaLQ
- Bolt Agents — Inbound Admissions Inquiry Demo — ZO2afT2N_x8
- Bolt Agents — Admission Application Follow-Up — Wyq6TpuK654
- Bolt Agents — Proactive Outreach At-Risk Student — QnIp475rr_Y
- Bolt Agents — Campus Event Promotion — tyI5o57PbnQ
- Bolt Agents — 24/7 Student Success Team — bdQcMxdxnC4
- Reimagine Event Promotion with Digital Workforce — iCeHU0C2E1A
- AI Engagement with Bolt Agents — NV_F6I4lDv0
- AI Admissions with Bolt Agents — 4N00Bt1Nuw4
- AI Marketing with Bolt Agents — D74L_QHJwu0
- AI Admissions Highlights / Fraud Triage — m8S5nz9vE-w
- Introducing Transcript Evaluator — kh8O2jm3624
- Bolt Landing Page Builder Agent — IShIls_N3Wk
- Bolt Discovery — Future of Student Engagement — FIezNuNPpeo
- Introducing Bolt Discovery — 6b5bgw-0N9Q
- Live Voice Interaction Demo — oItTSa7smt0
- Live Demo at The AI Show ASU+GSV 2025 — mieOPsNdws0
- How Element451 Empowers Teams — dixf4KFiyHE
- Unify Your Campus with Element451 — Xo8a5z6HzNY
- How Element451 Bridges Gaps — VNt7YTSH-tw
- How You Can Better Serve All Students — -4-IpRS0B8E
