#!/usr/bin/env python3
"""
email_stats.py — summarize Resend delivery events logged by the resend-webhook.

Reads public.email_events (filled by the Supabase resend-webhook Edge Function) and
prints counts by event type plus the most recent bounces/complaints — so you can see
deliverability at a glance without opening the Resend dashboard.

    python scripts/email_stats.py            # last 7 days
    python scripts/email_stats.py --days 1   # today
"""
from __future__ import annotations

import argparse

import pti_data as D


def main() -> None:
    p = argparse.ArgumentParser(description="Summarize logged email delivery events.")
    p.add_argument("--days", type=int, default=7, help="look-back window in days")
    args = p.parse_args()

    db = D.open_backend(None)
    try:
        since = f"now() - interval '{int(args.days)} days'"
        by_type = db.rows(
            f"SELECT event_type, COUNT(*) AS c FROM email_events "
            f"WHERE received_at >= {since} GROUP BY event_type ORDER BY c DESC")
        print(f"Events in the last {args.days} day(s):")
        if not by_type:
            print("  (none yet — webhook may not be wired in Resend, or nothing sent)")
        for r in by_type:
            print(f"  {r['event_type']:<22} {r['c']}")

        # Open rate = unique addresses that opened / unique addresses delivered.
        # NOTE: Resend path only. The Google Workspace (Microsoft-schools) path has
        # no tracking, so these numbers cover the Resend recipients, not the whole send.
        deliv = db.rows(
            f"SELECT COUNT(DISTINCT email) AS c FROM email_events "
            f"WHERE event_type = 'email.delivered' AND received_at >= {since}")[0]["c"]
        opened = db.rows(
            f"SELECT COUNT(DISTINCT email) AS c FROM email_events "
            f"WHERE event_type = 'email.opened' AND received_at >= {since}")[0]["c"]
        print("\nEngagement (Resend path only — Google/Microsoft path is untracked):")
        if opened == 0 and deliv:
            print(f"  {opened} opens / {deliv} delivered — 0% (open tracking OFF, or nobody opened)")
        elif deliv:
            print(f"  OPEN RATE: {opened}/{deliv} = {100*opened/deliv:.0f}%")
        else:
            print("  (no delivered events in window)")

        bounces = db.rows(
            f"SELECT email, bounce_type, reason, event_at FROM email_events "
            f"WHERE event_type IN ('email.bounced','email.complained') "
            f"AND received_at >= {since} ORDER BY received_at DESC LIMIT 25")
        if bounces:
            print(f"\nBounces / complaints ({len(bounces)} shown):")
            for b in bounces:
                detail = b.get("reason") or b.get("bounce_type") or ""
                print(f"  {b['email']:<38} {b['event_type'] if 'event_type' in b else ''} {detail}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
