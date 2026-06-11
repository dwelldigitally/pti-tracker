# scripts/ — the scan + diff engine (TO BUILD)

Build order (see HANDOVER.md §6 and §10):
1. `scan.py`  — pull PTIRU (institution-load → details → program-search → program tuition) + fetch
   each school's key pages (plain HTTP, NO Firecrawl). Write to `snapshots/<today>/`.
2. `diff.py`  — compare `snapshots/<today>` vs the previous snapshot → structured changes list.
   Filter to MATERIAL changes only (ignore homepage wording noise).
3. `draft.py` — turn the changes list into per-segment newsletter drafts (LLM = Claude, founder's plan).
4. n8n wrapper — schedule Saturday scan+diff+draft → Sunday approval gate → Monday lemlist send.

ACCURACY RULE: only verifiable PTIRU facts + clear website changes in director-facing output.
NEVER a tech-stack/CRM claim (homepage pixels cause false positives). See CLAUDE.md §1.
