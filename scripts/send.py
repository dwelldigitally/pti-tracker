#!/usr/bin/env python3
"""
send.py — render each director's personalized brief and send it via Resend.

Resend lets every email carry unique HTML (per-recipient), with a List-Unsubscribe
header for CASL one-click unsubscribe. The subject line is the personalized hook.

Three modes (default is the safe one):
    python scripts/send.py                       # DRY RUN: render previews + index, send nothing
    python scripts/send.py --test you@email.com  # send ONE sample brief to yourself
    python scripts/send.py --send                # send to all active subscribers

Approval flow: Saturday the pipeline runs the dry run (previews + a test to you);
you review; then --send goes out. Needs RESEND_API_KEY in .env / GitHub Secrets,
and a verified sending domain configured in newsletter-config.json (from_email).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.request
import webbrowser
from datetime import date
from pathlib import Path

import pti_data as D
import render_email as R
import voice

RESEND_BATCH = "https://api.resend.com/emails/batch"
BATCH_SIZE = 100
ROOT = Path(__file__).resolve().parent.parent
PAYLOADS = ROOT / "data" / "newsletter-payloads.json"
CONFIG = ROOT / "data" / "newsletter-config.json"


def build_messages(data: dict, cfg: dict, send_all: bool = False) -> list[dict]:
    """One Resend message per recipient: unique subject + HTML + unsubscribe header.
    Skips briefs flagged as too thin to send (unless send_all)."""
    R.apply_config_fonts(cfg)
    regulatory = data.get("regulatory", [])
    issue_date = date.today().strftime("%B %d, %Y")
    sender = f'{cfg["from_name"]} <{cfg["from_email"]}>'
    messages = []
    skipped = 0
    for p in data["payloads"]:
        if not send_all and p.get("sendable") is False:
            skipped += 1
            continue
        first = R.clean_first_name(p.get("contact_name"), p.get("school_name", ""))
        n_moves = sum(len(s.get("competitor_changes") or []) for s in p.get("segments", []))
        subject = voice.hook(first, n_moves, regulatory)
        unsub = R.unsubscribe_url(p["email"], cfg)
        msg = {
            "from": sender,
            "to": [p["email"]],
            "subject": subject,
            "html": R.render_email(p, cfg, issue_date, regulatory),
            "headers": {
                "List-Unsubscribe": f"<{unsub}>",
                "List-Unsubscribe-Post": "List-Unsubscribe=One-Click",
            },
        }
        if cfg.get("reply_to"):
            msg["reply_to"] = cfg["reply_to"]
        messages.append(msg)
    if skipped:
        print(f"  skipped {skipped} brief(s) below the change threshold (too thin to send)")
    return messages


def dry_run(messages: list[dict], open_browser: bool) -> None:
    out_dir = ROOT / "data" / "newsletters" / date.today().isoformat()
    out_dir.mkdir(parents=True, exist_ok=True)
    links = ""
    for m in messages:
        email = m["to"][0]
        path = out_dir / f"{email.replace('@', '_at_')}.html"
        path.write_text(m["html"], encoding="utf-8")
        links += f'<li><a href="{path.name}">{email}</a> — <b>{esc_subject(m["subject"])}</b></li>'
    index = out_dir / "index.html"
    index.write_text(
        f"<h2>PTI Tracker — {len(messages)} briefs ready for review ({date.today()})</h2>"
        f"<p>From: {messages[0]['from'] if messages else ''}</p><ul>{links}</ul>",
        encoding="utf-8")
    print(f"DRY RUN — {len(messages)} brief(s) rendered, nothing sent.")
    print(f"  Review them: {index}")
    if open_browser and messages:
        webbrowser.open(index.as_uri())


def esc_subject(s: str) -> str:
    return s.replace("<", "&lt;").replace(">", "&gt;")


def post_batch(batch: list[dict], key: str) -> dict:
    req = urllib.request.Request(
        RESEND_BATCH, data=json.dumps(batch).encode("utf-8"),
        # User-Agent is required — Resend's Cloudflare blocks the default urllib UA (error 1010)
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                 "User-Agent": "PTI-Tracker/1.0", "Accept": "application/json"},
        method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def live_send(messages: list[dict], key: str) -> None:
    sent = 0
    for i in range(0, len(messages), BATCH_SIZE):
        batch = messages[i:i + BATCH_SIZE]
        try:
            post_batch(batch, key)
            sent += len(batch)
            print(f"  sent {sent}/{len(messages)}")
        except urllib.error.HTTPError as e:
            sys.exit(f"Resend error {e.code}: {e.read()[:300].decode('utf-8','replace')}")
        time.sleep(0.5)
    print(f"Done. {sent} brief(s) sent via Resend.")


def require_key() -> str:
    D.load_dotenv()
    key = os.environ.get("RESEND_API_KEY")
    if not key:
        sys.exit("RESEND_API_KEY not set. Add it to .env / GitHub Secrets "
                 "(Resend dashboard -> API Keys).")
    return key


def main() -> None:
    p = argparse.ArgumentParser(description="Render + send per-recipient briefs via Resend.")
    p.add_argument("--payloads", type=Path, default=PAYLOADS)
    p.add_argument("--config", type=Path, default=CONFIG)
    p.add_argument("--test", metavar="EMAIL", default=None, help="send one sample brief to this address")
    p.add_argument("--send", action="store_true", help="send to all SENDABLE subscribers")
    p.add_argument("--send-all", action="store_true", help="ignore the change threshold; send even thin briefs")
    p.add_argument("--open", action="store_true", help="open the review index (dry run)")
    args = p.parse_args()

    data = json.loads(args.payloads.read_text(encoding="utf-8"))
    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    messages = build_messages(data, cfg, send_all=args.send_all)
    if not messages:
        sys.exit("No recipients. Add subscribers and run draft.py first.")

    if args.test:
        msg = {**messages[0], "to": [args.test]}
        live_send([msg], require_key())
        print(f"Test brief sent to {args.test}.")
    elif args.send:
        live_send(messages, require_key())
    else:
        dry_run(messages, args.open)


if __name__ == "__main__":
    main()
