# Sales HQ

The single home for all LearnLynk sales activity. Prospect data, campaigns, decks, and a
cross-channel activity ledger — all on top of the master database (`../data/pti-tracker.db`).

**Start every session here:**
1. Read **`ACTIVITY-LEDGER.md`** — who's in play, their stage, last touch, channels used.
2. Do the work (reply, book, send a deck, run a campaign).
3. **Log it:** `python ledger.py add "College" "Contact" <channel> <action> "detail" YYYY-MM-DD <stage>`
4. **Regenerate:** `python ledger.py report`

## What's where
| Folder | Contents |
|---|---|
| `ACTIVITY-LEDGER.md` | Generated per-institution tracker (source of truth for "what did I send whom") |
| `ledger.py` | Log activity + render the ledger |
| `prospects/` | Per-institution briefs & meeting preps |
| `decks/` | Client decks (Eton, Focus, LCC, Product Overview) + `assets/` (logo + 34 screenshots) |
| `campaigns/` | lemlist audits, sequences, the Direct-v2 scrub |
| `strategy/` | GTM strategy, pilot offer, demo/close script, launch to-do |
| `emails/` | Drafted emails |

## Channels
- **Newsletter** → this repo's tracker (`../scripts`, `../data/sent`) — auto-ingests to the ledger.
- **lemlist** (cold email + LinkedIn) → lemlist MCP connector; log touches manually.
- **Gmail** (personal replies, `tushar@learnlynk.ca`) → Gmail MCP (draft-only); log manually.
- **Decks/meetings** → `decks/`; log manually.

See `../CLAUDE.md` → "SALES HQ" for the full operating manual and the pricing-reconciliation note.
