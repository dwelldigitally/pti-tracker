# LearnLynk Outbound — Copy Pack (5 Emails + 3 LinkedIn Messages)

**Date:** 2026-06-08
**Use:** Paste into lemlist. Personalization variables `{{like_this}}` are filled automatically by the n8n/LLM step from your PTIRU dataset. Segment-specific lines below pick the right opener per school's detected tech stack.
**Voice:** Founder-to-owner. Plain, specific, zero fluff, zero hype. You already understand their business — prove it in the first line.

---

## Merge variables (auto-filled from your data)

| Variable | Source | Example |
|---|---|---|
| `{{first_name}}` | decision-maker | Soheil |
| `{{school}}` | PTIRU | ITD Canada |
| `{{flagship_program}}` | program catalog (highest-tuition) | Fashion Design and Creative Arts Diploma |
| `{{flagship_tuition}}` | tuition data | $36,000 |
| `{{program_count}}` | program data | 23 approved programs |
| `{{cert_expiry}}` | PTIRU | July 31, 2026 |
| `{{city}}` | PTIRU | Vernon |
| `{{tech_line}}` | tech-stack segment (see below) | segment-specific sentence |
| `{{cut_ref}}` | toggled when The Cut is live | reference sentence |

### `{{tech_line}}` — the segment-aware opener (pick ONE per school)

| Detected segment | `{{tech_line}}` |
|---|---|
| **Classe365** | "I noticed {{school}} runs on Classe365 — it's fine as a form tool, but it can't generate your PTIRU enrolment contracts, run the tuition-refund schedule, or give you a real admissions pipeline." |
| **Generic CRM (HubSpot/Salesforce)** | "I noticed {{school}} runs admissions through {{crm_name}} — a solid generic CRM, but it knows nothing about PTIRU enrolment contracts, the tuition-refund schedule, or designated-college compliance." |
| **LMS-only (Canvas/Moodle)** | "You've got {{lms_name}} handling courses, but from the outside it looks like there's no dedicated admissions system in front of it — the lead-to-enrolment side." |
| **No CRM/LMS detected** | "Most BC private colleges your size still run admissions on spreadsheets, email, and Word contracts — and it quietly eats hundreds of staff hours per intake." |

> For the last segment, the line *generalizes* (doesn't assert) — because "no CRM detected" isn't proof they have none. Never state as fact something you only inferred.

### `{{cut_ref}}` — reference line (toggle when The Cut is live)
- **Before live:** *(omit — lead on insight only)*
- **After live:** "We just took **The Cut Fashion Design Academy** — a Vancouver design college under the same PTIRU designation as you — fully live: enrolment contracts, payments, and admissions in one place, off Classe365."

---

## Subject-line bank (rotate; keep ≤ 5 words, lowercase, no hype)

1. `{{school}} + enrolment contracts`
2. `quick question, {{first_name}}`
3. `{{flagship_program}} admissions`
4. `your PTIRU renewal`
5. `Classe365 → something built for you` *(Classe365 segment only)*
6. `a {{city}} college like yours` *(post-Cut-live)*

Avoid: "Boost", "Revolutionize", "Game-changer", anything with an exclamation mark or a dollar-figure in the subject (spam triggers).

---

# THE EMAIL SEQUENCE (5 touches)

> Send from your warmed secondary inbox. Plain text, no images, no tracking pixel on email 1 (pixels hurt deliverability). One link max. CASL footer on every email (below).

### Email 1 — Day 2 (the insight)
**Subject:** `{{school}} + enrolment contracts`

> Hi {{first_name}},
>
> {{tech_line}}
>
> I'm building LearnLynk — admissions, enrolment contracts, payments, and PTIRU compliance in one place, purpose-built for BC designated private colleges (not a generic CRM with education bolted on).
>
> For a school running {{program_count}} like {{school}}, the part that usually lands is auto-generating the PTIRU enrolment contract and the refund schedule instead of doing them by hand.
>
> Worth a quick look? I can show you the exact flow in 15 minutes.
>
> Tushar
> Founder, LearnLynk

### Email 2 — Day 5 (compliance / renewal timing)
**Subject:** `your PTIRU renewal`

> Hi {{first_name}},
>
> Quick follow-up — {{school}}'s PTIRU certification renews {{cert_expiry}}. Most schools tighten up record-keeping and student-file compliance right before a review.
>
> That's exactly where LearnLynk helps: every enrolment contract, refund calc, and student record is generated to PTIRU spec and time-stamped in an audit trail. No more rebuilding files for a compliance check.
>
> If the timing's right, I'll walk you through it — 15 minutes, no slides.
>
> Tushar

### Email 3 — Day 9 (the ROI / tuition math)
**Subject:** `{{flagship_program}} admissions`

> Hi {{first_name}},
>
> One more angle, then I'll leave it.
>
> Your {{flagship_program}} is {{flagship_tuition}} per student. LearnLynk runs about $60/year per active student — roughly a quarter of one percent of one student's tuition — and it automates the enrolment-contract, payment, and compliance work your team does by hand today.
>
> {{cut_ref}}
>
> Even one fewer dropped applicant per intake pays for it many times over. Worth 15 minutes?
>
> Tushar

### Email 4 — Day 14 (social proof / specific use case)
**Subject:** `quick question, {{first_name}}`

> Hi {{first_name}},
>
> Are you the right person at {{school}} to talk to about how applications and enrolment contracts are handled — or should I be speaking with your registrar/admissions lead?
>
> Either way I'll keep it short. The schools I talk to all describe the same Sept-intake crunch: applications in a spreadsheet, contracts in Word, payments chased by email. LearnLynk collapses that into one flow.
>
> Happy to show you or whoever owns it.
>
> Tushar

### Email 5 — Day 18 (break-up)
**Subject:** `closing the loop`

> Hi {{first_name}},
>
> I'll stop here so I'm not crowding your inbox.
>
> If automating admissions, enrolment contracts, and PTIRU compliance ever moves up the list at {{school}}, just reply and I'll pick it back up. I built this specifically for designated BC colleges like yours, so I'm easy to reach.
>
> All the best with the {{cert_expiry}} renewal and the fall intake.
>
> Tushar

---

# THE LINKEDIN MESSAGES (3 touches)

> Your founder profile, manual or lemlist's safe rate (≤15/day). Always **view the profile 1–2 days before** the connection request. Personalize every one — generic notes get ignored and flagged.

### LinkedIn 1 — Day 1 (connection request note, ≤300 chars)

> Hi {{first_name}} — I work with BC private colleges on admissions & PTIRU compliance, and {{school}}'s {{flagship_program}} caught my eye. Building something I think is genuinely useful for designated colleges like yours. Would love to connect.

*Variant for the owner-operated, technical buyers (e.g. ITD's Soheil):*
> Hi {{first_name}} — fellow builder. I'm developing LearnLynk (admissions + enrolment contracts + compliance for BC designated colleges) and {{school}}'s multi-campus setup is exactly the use case. Would be great to connect.

### LinkedIn 2 — Day 3 (DM, only if connection accepted)

> Thanks for connecting, {{first_name}}. Quick context: {{tech_line}}
>
> LearnLynk puts admissions, enrolment contracts, payments and PTIRU compliance in one place — purpose-built for designated colleges, not a generic CRM.
>
> Open to a 15-min look at the flow? Happy to work around your schedule.

### LinkedIn 3 — Day 8 (DM, value nudge + soft close)

> No worries if now's not the time, {{first_name}}. One number in case it's useful: your {{flagship_program}} is {{flagship_tuition}}/student, and LearnLynk runs ~$60/yr per student — it pays for itself if it saves one dropped applicant a year.
>
> {{cut_ref}}
>
> If you'd rather I talk to your registrar/admissions lead, point me their way and I'll take it from there.

---

# CASL-compliant email footer (required on every email — Canada)

> LearnLynk · [your mailing address] · Vancouver, BC
> You're receiving this because you're listed as a contact for a BC-certified private training institution and I thought LearnLynk was relevant to {{school}}. If not, reply "unsubscribe" and I won't email again.

*(Include your real mailing address and honor unsubscribes immediately — both are legal requirements under CASL.)*

---

# Segment → which copy to lead with

| School's detected segment | Lead email opener | LinkedIn note | Strongest angle |
|---|---|---|---|
| **Classe365** (The Cut, DEA, + any portal-detected) | Classe365 `{{tech_line}}` | standard | Direct displacement — name it |
| **Generic CRM** (23, mostly HubSpot) | Generic-CRM `{{tech_line}}` | standard | "Generic tool, not built for a designated college" |
| **LMS-only** (20, Canvas/Moodle) | LMS-only `{{tech_line}}` | standard | "You have courses handled; admissions isn't" |
| **No CRM/LMS detected** (~245) | Spreadsheet generalization | standard | "Still on spreadsheets/email — the Sept-intake crunch" |
| **Fashion/design twins** (the 6) | use real name + program | the fashion-specific note | The Cut reference hits hardest here |

---

# Personalization rules (what's auto vs manual)

**Auto (Clay-replacement n8n/LLM fills from data):** `{{first_name}}`, `{{school}}`, `{{flagship_program}}`, `{{flagship_tuition}}`, `{{program_count}}`, `{{cert_expiry}}`, `{{city}}`, `{{tech_line}}`, `{{crm_name}}`/`{{lms_name}}`.

**Manual (you, for the top ~20 only):** one genuinely specific line per school — a recent win, a new campus, a program launch (the hooks in `wave1-decision-makers.md`). Drop it as the email's second sentence. This is what separates "good automated" from "did a human research me." Worth doing by hand for Wave 1.

**Never:** assert a fact you only inferred ("you're on spreadsheets"), use a guessed email without verifying, or send the same generic line to two schools.

---

# Cadence summary (per prospect, stop-on-reply across all channels)

```
Day 0  LinkedIn  profile view (+ like/comment a recent post)
Day 1  LinkedIn  connection request + note
Day 2  Email 1   insight (segment opener)
Day 3  LinkedIn  DM 1 (if connected)
Day 5  Email 2   PTIRU renewal / compliance
Day 8  LinkedIn  DM 2 (if connected)
Day 9  Email 3   tuition ROI + Cut reference
Day 14 Email 4   "right person?" / route to registrar
Day 18 Email 5   break-up
```

Reply on ANY channel → stop everything, switch to a personal human reply. That's the whole point.
