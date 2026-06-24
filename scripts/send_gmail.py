#!/usr/bin/env python3
"""
send_gmail.py — send briefs through the WARMED Google Workspace mailbox (SMTP).

Why: Microsoft 365 (≈75% of this week's sendable recipients) junks mail sent via
Resend/Amazon SES, because our warmup (lemwarm) is on Google's sending system, not
Amazon's. Sending the Microsoft-school briefs from tushar@learnlynk.ca over Google's
SMTP uses that warmed reputation — Google→Microsoft inboxes far better.

Reuses send.py for everything except transport: same plain personal format, provider
filter, one-per-school dedup, and the shared daily sent-log (so a school never gets
both a Resend and a Gmail copy). Transport here is smtplib over smtp.gmail.com with a
Google App Password (GMAIL_USER / GMAIL_APP_PASSWORD in .env).

    python scripts/send_gmail.py                         # DRY RUN (default), nothing sent
    python scripts/send_gmail.py --test you@outlook.com  # one sample to a test inbox
    python scripts/send_gmail.py --send                  # send to Microsoft schools
"""
from __future__ import annotations

import argparse
import json
import os
import smtplib
import sys
import time
from email.message import EmailMessage
from email.utils import formataddr, parseaddr
from pathlib import Path

import pti_data as D
import send as S  # reuse build_messages, sent-log, paths

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 465  # implicit SSL
POLITE_DELAY_S = 1.5  # gentle pace from a real mailbox


def to_mime(msg: dict) -> EmailMessage:
    """Translate a send.py message dict into a real MIME email (text + HTML)."""
    em = EmailMessage()
    em["From"] = msg["from"]
    em["To"] = msg["to"][0]
    em["Subject"] = msg["subject"]
    if msg.get("reply_to"):
        em["Reply-To"] = msg["reply_to"]
    for k, v in (msg.get("headers") or {}).items():
        em[k] = v
    em.set_content(msg.get("text") or "")
    if msg.get("html"):
        em.add_alternative(msg["html"], subtype="html")
    return em


def smtp_login() -> smtplib.SMTP_SSL:
    user = os.environ.get("GMAIL_USER")
    pw = (os.environ.get("GMAIL_APP_PASSWORD") or "").replace(" ", "")  # Google shows it spaced
    if not user or not pw:
        sys.exit("GMAIL_USER / GMAIL_APP_PASSWORD not set in .env "
                 "(Google Account -> Security -> App passwords).")
    server = smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=30)
    try:
        server.login(user, pw)
    except smtplib.SMTPAuthenticationError as e:
        server.close()
        sys.exit(f"Gmail login failed: {e}. Check the App Password, and that 2-Step "
                 "Verification is ON for the account.")
    return server


def live_send(messages: list[dict]) -> list[str]:
    D.load_dotenv()
    from_addr = parseaddr(messages[0]["from"])[1]
    server = smtp_login()
    sent: list[str] = []
    try:
        for m in messages:
            try:
                server.send_message(to_mime(m), from_addr=from_addr, to_addrs=m["to"])
                sent.append(m["to"][0])
                print(f"  sent {len(sent)}/{len(messages)}  -> {m['to'][0]}")
            except smtplib.SMTPException as e:
                print(f"  FAILED {m['to'][0]}: {type(e).__name__}: {e}")
            time.sleep(POLITE_DELAY_S)
    finally:
        server.quit()
    print(f"Done. {len(sent)} brief(s) sent via Google Workspace.")
    return sent


def main() -> None:
    p = argparse.ArgumentParser(description="Send per-recipient briefs via Google Workspace SMTP.")
    p.add_argument("--payloads", type=Path, default=S.PAYLOADS)
    p.add_argument("--config", type=Path, default=S.CONFIG)
    p.add_argument("--test", metavar="EMAIL", default=None, help="send one sample to this address")
    p.add_argument("--as", dest="as_email", metavar="EMAIL", default=None,
                   help="with --test: use THIS recipient's brief content")
    p.add_argument("--send", action="store_true", help="send to the selected provider group")
    p.add_argument("--provider", default="microsoft",
                   help="provider group to send (default: microsoft)")
    p.add_argument("--limit", type=int, default=None, help="send only the first N (staged)")
    p.add_argument("--one-per-school", action="store_true", help="one contact per institution")
    p.add_argument("--per-school", type=int, default=None,
                   help="cap contacts per institution (counts today's earlier sends)")
    p.add_argument("--exclude-domain", default=None,
                   help="comma list of recipient domains to skip (e.g. burned test domains)")
    p.add_argument("--resend", action="store_true", help="ignore today's sent-log")
    args = p.parse_args()

    data = json.loads(args.payloads.read_text(encoding="utf-8"))
    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    include = {x.strip() for x in args.provider.split(",")} if args.provider else None
    already = set() if args.resend else S.load_sent_today()
    # Always plain format over Gmail (personal mailbox => personal email).
    messages = S.build_messages(data, cfg, plain=True, include=include,
                                one_per_school=args.one_per_school, per_school=args.per_school,
                                already_sent=already)
    if args.exclude_domain:
        skip = {x.strip().lower() for x in args.exclude_domain.split(",")}
        messages = [m for m in messages if m["to"][0].split("@")[-1].lower() not in skip]
    if not messages:
        sys.exit("No recipients (all filtered / already sent / too thin). Use --resend to override.")

    if args.test:
        base = next((m for m in messages if m["to"][0] == args.as_email), messages[0]) \
            if args.as_email else messages[0]
        live_send([{**base, "to": [args.test]}])  # tests are NOT recorded
        print(f"Test sent to {args.test} (content: {base['to'][0]}).")
    elif args.send:
        batch = messages[:args.limit] if args.limit else messages
        print(f"Sending {len(batch)} of {len(messages)} via Google Workspace "
              f"(provider={args.provider}).")
        sent = live_send(batch)
        S.record_sent(sent)
        print(f"  recorded {len(sent)} in today's sent-log ({S.sent_log_path().name})")
    else:
        print(f"DRY RUN — {len(messages)} brief(s) would send via Google Workspace "
              f"(provider={args.provider}). Use --test or --send.")
        for m in messages[:args.limit or 15]:
            print(f"  {m['to'][0]:<40} | {m['subject']}")


if __name__ == "__main__":
    main()
