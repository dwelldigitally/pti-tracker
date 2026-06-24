#!/usr/bin/env python3
"""
sync_bounces.py — mark hard-bounced addresses so we stop emailing dead inboxes.

Reads email_events (filled by the resend-webhook) for permanent/hard bounces and
sets those subscribers to status='bounced'. draft.py then excludes them. Soft
(transient) bounces are left alone — they often clear up. Run after a send, or on a
schedule. Resend marks hard bounces with bounce.type = 'Permanent'.

    python scripts/sync_bounces.py            # apply
    python scripts/sync_bounces.py --dry-run  # show what would change
"""
from __future__ import annotations

import argparse

import pti_data as D

# Resend/SES permanent-bounce markers (case-insensitive substring match on bounce_type)
HARD_MARKERS = ("permanent", "hardbounce", "hard")


def main() -> None:
    ap = argparse.ArgumentParser(description="Mark hard-bounced subscribers as bounced.")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    db = D.open_backend(None)
    try:
        rows = db.rows(
            "SELECT DISTINCT email, bounce_type, reason FROM email_events "
            "WHERE event_type = 'email.bounced' AND email IS NOT NULL")
        hard = [r for r in rows
                if any(m in (r.get("bounce_type") or "").lower() for m in HARD_MARKERS)
                or "hard bounce" in (r.get("reason") or "").lower()]
        if not hard:
            print("No hard bounces to sync.")
            return
        print(f"Hard-bounced addresses ({len(hard)}):")
        for r in hard:
            print(f"  {r['email']}")
        if args.dry_run:
            print("\n(dry run — no changes made)")
            return
        for r in hard:
            db.execute("UPDATE subscribers SET status='bounced' WHERE email=? AND status<>'bounced'",
                       (r["email"],))
        db.commit()
        print(f"\nMarked {len(hard)} subscriber(s) as bounced. They'll be excluded from future sends.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
