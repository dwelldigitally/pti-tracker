#!/usr/bin/env python3
"""
send_issue.py — send THIS issue's already-reviewed briefs, both paths, in order.

Run this when you're ready to send the newsletter you approved:

    python scripts/send_issue.py

It sends in the proven order:
  1. Non-Microsoft schools via Resend
  2. Microsoft schools via your Google Workspace mailbox

against the frozen, reviewed data/newsletter-payloads.json. The live suppression
list (unsubscribed + bounced) and today's sent-log both apply, so it is SAFE to
re-run — anyone already sent today, or opted out, is skipped automatically.
Nothing is re-scanned; this only sends what you already reviewed.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable


def run(desc: str, script: str, *args: str) -> None:
    print(f"\n{'='*56}\n  {desc}\n{'='*56}", flush=True)
    result = subprocess.run([PY, str(ROOT / "scripts" / script), *args], cwd=ROOT)
    if result.returncode != 0:
        sys.exit(f"STOPPED: {script} failed (exit {result.returncode}). "
                 "Nothing further sent — rerun after fixing; already-sent recipients are skipped.")


def main() -> None:
    run("1/2 — Non-Microsoft schools via Resend",
        "send.py", "--plain", "--send", "--exclude-provider", "microsoft")
    run("2/2 — Microsoft schools via Google Workspace",
        "send_gmail.py", "--send", "--provider", "microsoft")
    print("\n[done] Issue sent. Check tushar@learnlynk.ca over the next day for replies/bounces.")


if __name__ == "__main__":
    main()
