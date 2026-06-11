# Personalization Engine — Setup (the "Clay replacement")

**What it does:** turns your 287-school `outreach-input.csv` into `outreach-ready.csv` with a custom **email subject + email opener + LinkedIn note per school**, written from each school's real program, tuition, renewal date, and detected tech stack. This is the piece that makes 287 cold emails read like you researched each one.

You have two ways to run it. **Use the Python script now** (your n8n cloud instance is currently returning 404 / API disabled, and n8n cloud can't read a local CSV anyway). Keep the n8n workflow for the *ongoing, triggered* automation once your instance is back.

---

## Option A — Python script (recommended, works today)

**Files:** `personalize.py` + `outreach-input.csv` (already generated, 287 schools).

1. Install the library:
   ```
   pip install anthropic
   ```
2. Set your Anthropic API key (get one at console.anthropic.com):
   ```
   setx ANTHROPIC_API_KEY "sk-ant-..."
   ```
   Then **close and reopen** the terminal so it takes effect.
3. Test on 5 schools first:
   ```
   cd C:\Users\malho\learnlynk-dev\learnlynk\sales\prospects
   python personalize.py --limit 5
   ```
   Check `outreach-ready.csv` — are the openers good?
4. Run the segment you want, or all:
   ```
   python personalize.py --segment competitor    # the 68 competitor-clients first
   python personalize.py                          # everyone
   ```

- **Cost:** ~287 calls on Haiku 4.5 ≈ a few dollars total. (Edit `MODEL` to `claude-sonnet-4-6` for higher-quality openers at ~3x cost — worth it for your top 80.)
- **Resume-safe:** re-running skips schools already done. Kill it and restart anytime.
- **Output:** `outreach-ready.csv` — every input column plus `email_subject`, `email_opener`, `linkedin_note`. Import straight into lemlist as a campaign's contact list; map the columns to lemlist variables.

### What each opener uses
- **Competitor clients (68):** names their tool and cites a concrete gap ("AmpEducator has no AI copilot or PTIRU compliance").
- **LMS-only / custom / greenfield:** the right angle per segment (greenfield *generalizes* — never asserts "you're on spreadsheets" as fact).

---

## Option B — Self-hosted n8n (does the whole batch locally, reads/writes your CSV)

**This is the answer to "can we self-host n8n?" — yes, and it's better than cloud here.** Self-hosted n8n runs on your machine and **can read and write local files**, so it does the entire batch end-to-end: read `outreach-input.csv` → personalize each row with Claude → write `outreach-ready.csv`. No Google Sheets, no cloud API to enable, free.

**File:** `n8n-personalize-selfhosted.json` (7 nodes: Read CSV → Parse CSV → Personalize (Claude) → Build row → Build CSV → Write CSV).

### Step 1 — run n8n locally (pick one)

**Quickest (no install), good for a one-off run:**
```
set ANTHROPIC_API_KEY=sk-ant-...
npx n8n
```
Then open http://localhost:5678 . (Needs Node.js installed — nodejs.org.) n8n only runs while this terminal is open.

**Always-on (recommended if you also want the cert-expiry triggers later) — Docker:**
```
docker volume create n8n_data
docker run -d --name n8n -p 5678:5678 ^
  -e ANTHROPIC_API_KEY=sk-ant-... ^
  -e N8N_SECURE_COOKIE=false ^
  -v n8n_data:/home/node/.n8n ^
  -v C:/Users/malho/learnlynk-dev/learnlynk/sales/prospects:/data ^
  docker.n8n.io/n8nio/n8n
```
(Needs Docker Desktop.) The `-v ...:/data` line mounts your prospects folder into the container. If you use Docker, change the two file paths in the workflow from `C:/Users/.../prospects/` to `/data/`.

### Step 2 — import and run
1. Open http://localhost:5678 , create the local owner account.
2. Workflows → Import from File → `n8n-personalize-selfhosted.json`.
3. Confirm `ANTHROPIC_API_KEY` is set (you passed it above). The HTTP node reads it via `{{ $env.ANTHROPIC_API_KEY }}`.
4. Click **Execute Workflow**. It reads the CSV, calls Claude per school, and writes `outreach-ready.csv` next to the input.

> Note: the "Parse CSV rows" node is n8n's standard **"Extract from File"** node — it's present in every current self-hosted n8n. (Our offline validator's node catalog is slightly out of date and flagged it as unknown; it resolves fine on import.)

**Why self-host vs. the Python script:** identical result for this batch. Self-host if you want the *visual tool* and you'll reuse n8n for the ongoing automation (cert-expiry auto-enroll, reference-line flip, reply→CRM sync, lemlist push) — those are where n8n earns its keep, and they need it running 24/7 (Docker on an always-on machine or a $5 VPS). For a pure one-time batch, the Python script is one command. Both call the same prompt.

> The earlier cloud file (`n8n-personalize-workflow.json`, Google-Sheets-based) is still here if you ever go back to n8n cloud — but self-hosting makes it unnecessary.

---

## Which to use
- **Right now, to launch:** Python (Option A). One command, works today, gives you 287 personalized openers.
- **Ongoing, hands-off:** n8n (Option B) once the instance is fixed — for the cert-expiry auto-enrollment and reply-sync that a script can't do.

Either way the brain is identical: each school's real data → Claude → a specific opener. That's what replaces Clay.
