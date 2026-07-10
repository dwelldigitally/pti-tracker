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
import render_plain as P
import voice

RESEND_BATCH = "https://api.resend.com/emails/batch"
BATCH_SIZE = 100
ROOT = Path(__file__).resolve().parent.parent
PAYLOADS = ROOT / "data" / "newsletter-payloads.json"
CONFIG = ROOT / "data" / "newsletter-config.json"
PROVIDERS = ROOT / "data" / "domain-providers.json"
SENT_DIR = ROOT / "data" / "sent"


def sent_log_path() -> Path:
    return SENT_DIR / f"{date.today().isoformat()}.json"


def load_sent_today() -> set:
    """Emails already sent today — so staged batches never double-send. Resets daily
    (we DO want to send again next week)."""
    try:
        return set(json.loads(sent_log_path().read_text(encoding="utf-8")))
    except FileNotFoundError:
        return set()


def record_sent(emails: list[str]) -> None:
    SENT_DIR.mkdir(parents=True, exist_ok=True)
    merged = sorted(load_sent_today() | set(emails))
    sent_log_path().write_text(json.dumps(merged, indent=2), encoding="utf-8")


def load_suppressed() -> set:
    """Emails that must NEVER be sent — unsubscribed or hard-bounced — read LIVE from
    the subscribers table at send time. A final guard so a stale payloads file can
    never re-mail someone who opted out or whose address is dead (CASL + reputation).
    Fails open (empty set) only if the DB is unreachable, and says so loudly."""
    try:
        db = D.open_backend(None)
        try:
            rows = db.rows("SELECT email FROM subscribers WHERE status IN ('unsubscribed', 'bounced')")
        finally:
            db.close()
        return {r["email"].strip().lower() for r in rows if r.get("email")}
    except Exception as e:  # noqa: BLE001 — never block a send on a lookup hiccup, but shout
        print(f"  WARNING: could not load unsubscribe/bounce suppression list ({type(e).__name__}: {e}).")
        print("  Proceeding WITHOUT the live guard — verify no opted-out address is in the payloads.")
        return set()


def load_providers() -> dict:
    """domain -> mail provider ('google'/'microsoft'/'other'/'unknown'). Built by
    classify (PowerShell Resolve-DnsName). Used to route the send by provider."""
    try:
        return json.loads(PROVIDERS.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return {}


def provider_of(email: str, providers: dict) -> str:
    return providers.get(email.split("@")[-1].lower(), "unknown")


def build_messages(data: dict, cfg: dict, send_all: bool = False, plain: bool = False,
                   include: set | None = None, exclude: set | None = None,
                   one_per_school: bool = False, per_school: int | None = None,
                   already_sent: set | None = None, suppressed: set | None = None) -> list[dict]:
    """One Resend message per recipient: unique subject + body + unsubscribe header.
    plain=True sends the personal text-first format (best inboxing); otherwise the
    designed HTML newsletter. include/exclude filter by mail provider.
    per_school caps contacts per institution (one_per_school == per_school=1),
    counting recipients already mailed today so the cap holds ACROSS batches.
    already_sent skips recipients mailed earlier today. Skips briefs too thin to
    send (unless send_all)."""
    R.apply_config_fonts(cfg)
    regulatory = data.get("regulatory", [])
    issue_date = date.today().strftime("%B %d, %Y")
    providers = load_providers() if (include or exclude) else {}
    already_sent = already_sent or set()
    # Live suppression list (unsubscribed + bounced). Loaded once here unless the
    # caller passed one in — so EVERY send path (Resend + Gmail) honors it.
    suppressed = load_suppressed() if suppressed is None else suppressed
    cap = 1 if one_per_school else per_school  # one_per_school is just per_school=1
    from collections import Counter
    school_counts: Counter = Counter()
    already = 0
    suppressed_hits = 0

    def school_key(p: dict) -> str:
        return p.get("institution_num") or p.get("school_name") or p["email"].split("@")[-1]

    # Seed per-school counts with anyone already mailed today, so the cap holds across
    # batches (a school's earlier sends count against its limit).
    if cap and already_sent:
        for p in data["payloads"]:
            if p.get("email") in already_sent:
                school_counts[school_key(p)] += 1
    if plain:
        sender = f'{cfg.get("personal_from_name", cfg["from_name"])} <{cfg.get("personal_from_email", cfg["from_email"])}>'
    else:
        sender = f'{cfg["from_name"]} <{cfg["from_email"]}>'
    messages = []
    skipped = 0
    filtered = 0
    for p in data["payloads"]:
        if p["email"].strip().lower() in suppressed:  # unsubscribed / bounced — never send
            suppressed_hits += 1
            continue
        if not send_all and p.get("sendable") is False:
            skipped += 1
            continue
        if p["email"] in already_sent:
            already += 1
            continue
        if include or exclude:
            prov = provider_of(p["email"], providers)
            if include and prov not in include:
                filtered += 1
                continue
            if exclude and prov in exclude:
                filtered += 1
                continue
        if cap:
            key = school_key(p)
            if school_counts[key] >= cap:
                filtered += 1
                continue
            school_counts[key] += 1
        first = R.display_first_name(p)
        n_moves = sum(len(s.get("competitor_changes") or []) for s in p.get("segments", []))
        unsub = R.unsubscribe_url(p["email"], cfg)
        msg = {
            "from": sender,
            "to": [p["email"]],
            "headers": {
                "List-Unsubscribe": f"<{unsub}>",
                "List-Unsubscribe-Post": "List-Unsubscribe=One-Click",
            },
        }
        if plain:
            msg["subject"] = P.plain_subject(p, regulatory)
            msg["html"] = P.render_plain_html(p, cfg, regulatory)
            msg["text"] = P.render_plain_text(p, cfg, regulatory)
        else:
            msg["subject"] = voice.hook(first, n_moves, regulatory)
            msg["html"] = R.render_email(p, cfg, issue_date, regulatory)
        if cfg.get("reply_to"):
            msg["reply_to"] = cfg["reply_to"]
        messages.append(msg)
    if suppressed_hits:
        print(f"  suppressed {suppressed_hits} brief(s) — unsubscribed or bounced (never sent)")
    if skipped:
        print(f"  skipped {skipped} brief(s) below the change threshold (too thin to send)")
    if already:
        print(f"  skipped {already} brief(s) already sent today")
    if filtered:
        print(f"  filtered {filtered} brief(s) by mail provider")
    return messages


def dry_run(messages: list[dict], open_browser: bool) -> None:
    out_dir = ROOT / "data" / "newsletters" / date.today().isoformat()
    out_dir.mkdir(parents=True, exist_ok=True)
    links = ""
    for m in messages:
        email = m["to"][0]
        path = out_dir / f"{email.replace('@', '_at_')}.html"
        path.write_text(m["html"], encoding="utf-8")
        if m.get("text"):  # plain mode also keeps the text/plain body for review
            (out_dir / f"{email.replace('@', '_at_')}.txt").write_text(m["text"], encoding="utf-8")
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
    p.add_argument("--as", dest="as_email", metavar="EMAIL", default=None,
                   help="with --test: use THIS recipient's brief content for the sample")
    p.add_argument("--send", action="store_true", help="send to all SENDABLE subscribers")
    p.add_argument("--send-all", action="store_true", help="ignore the change threshold; send even thin briefs")
    p.add_argument("--limit", type=int, default=None, help="send only the first N (staged rollout)")
    p.add_argument("--plain", action="store_true",
                   help="personal text-first format (best inboxing) instead of the designed HTML")
    p.add_argument("--provider", default=None,
                   help="send ONLY these mail providers (comma list: google,microsoft,other)")
    p.add_argument("--exclude-provider", default=None,
                   help="skip these mail providers (comma list, e.g. microsoft)")
    p.add_argument("--one-per-school", action="store_true",
                   help="send to only the first contact at each institution")
    p.add_argument("--per-school", type=int, default=None,
                   help="cap contacts per institution (counts today's earlier sends)")
    p.add_argument("--resend", action="store_true",
                   help="ignore today's sent-log (allow re-sending to already-mailed recipients)")
    p.add_argument("--open", action="store_true", help="open the review index (dry run)")
    args = p.parse_args()

    include = {x.strip() for x in args.provider.split(",")} if args.provider else None
    exclude = {x.strip() for x in args.exclude_provider.split(",")} if args.exclude_provider else None
    data = json.loads(args.payloads.read_text(encoding="utf-8"))
    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    already = set() if args.resend else load_sent_today()
    messages = build_messages(data, cfg, send_all=args.send_all, plain=args.plain,
                              include=include, exclude=exclude, one_per_school=args.one_per_school,
                              per_school=args.per_school, already_sent=already)
    if not messages:
        sys.exit("No recipients (all filtered / already sent / too thin). "
                 "Use --resend to override the sent-log.")

    if args.test:
        base = next((m for m in messages if m["to"][0] == args.as_email), messages[0]) \
            if args.as_email else messages[0]
        msg = {**base, "to": [args.test]}
        live_send([msg], require_key())  # tests are NOT recorded in the sent-log
        print(f"Test brief sent to {args.test} (content: {base['to'][0]}, "
              f"{'plain' if args.plain else 'designed'}).")
    elif args.send:
        batch = messages[:args.limit] if args.limit else messages
        print(f"Sending {len(batch)} of {len(messages)} sendable "
              f"({'plain' if args.plain else 'designed'} format).")
        live_send(batch, require_key())
        record_sent([m["to"][0] for m in batch])
        print(f"  recorded {len(batch)} in today's sent-log ({sent_log_path().name})")
    else:
        dry_run(messages, args.open)


if __name__ == "__main__":
    main()
