#!/usr/bin/env python3
"""
render_email.py — turn per-recipient payloads into premium HTML newsletter emails.

Reads draft.py's output (data/newsletter-payloads.json) + the editable look-and-feel
settings (data/newsletter-config.json) and renders one email-safe HTML file per
recipient. Email-safe = table layout + inline styles, ~600px, web font with system
fallback, so it renders in Gmail / Outlook / Apple Mail.

Design: light editorial / premium (a high-end financial intelligence briefing).
Navy masthead + serif wordmark (Georgia, universally email-safe) over IBM Plex Sans
body; card-based market sections; pill badges; accent "what changed" callouts.

    python scripts/render_email.py --open

The DESIGN lives here (code, version-controlled). The few things you change weekly
live in newsletter-config.json (banner image, headline, accent colour, address).
"""
from __future__ import annotations

import argparse
import html
import json
import webbrowser
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAYLOADS = ROOT / "data" / "newsletter-payloads.json"
CONFIG = ROOT / "data" / "newsletter-config.json"

# Serif masthead (gravitas, email-safe everywhere) + IBM Plex Sans body w/ fallbacks
SERIF = "Georgia, 'Times New Roman', serif"
SANS = "'IBM Plex Sans', -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"


def esc(s) -> str:
    return html.escape(str(s)) if s is not None else ""


def pill(text, bg, fg, c) -> str:
    return (f'<span style="display:inline-block;background:{bg};color:{fg};font-family:{SANS};'
            f'font-size:11px;font-weight:700;line-height:1;padding:5px 9px;border-radius:20px;'
            f'white-space:nowrap;">{esc(text)}</span>')


def callout(items, c, title, soft, accent) -> str:
    if not items:
        return ""
    rows = ""
    for x in items:
        prefix = (esc(x["school"]) + ": ") if x.get("school") else ""
        rows += (f'<tr><td style="padding:5px 0;font-family:{SANS};font-size:14px;line-height:20px;'
                 f'color:{c["ink_color"]};"><b style="color:{accent};">&rsaquo;</b>&nbsp;&nbsp;'
                 f'{prefix}{esc(x["summary"])}</td></tr>')
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" '
            f'style="background:{soft};border-left:3px solid {accent};border-radius:6px;margin:12px 0;">'
            f'<tr><td style="padding:12px 16px;">'
            f'<div style="font-family:{SANS};font-size:10px;font-weight:700;letter-spacing:.08em;'
            f'text-transform:uppercase;color:{accent};margin-bottom:5px;">{esc(title)}</div>'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rows}</table>'
            f'</td></tr></table>')


def compact_roster(comps, total, c) -> str:
    """Secondary context line: who you compete with — NOT the main content."""
    if not comps:
        return ""
    names = ", ".join(esc(x["name"]) for x in comps[:4])
    extra = f" + {total-4} more" if total > 4 else ""
    return (f'<div style="font-family:{SANS};font-size:12px;line-height:18px;color:{c["muted_color"]};'
            f'margin-top:14px;padding-top:12px;border-top:1px dashed {c["border_color"]};">'
            f'<span style="font-weight:700;text-transform:uppercase;letter-spacing:.06em;font-size:10px;">'
            f'Who you\'re up against &middot; </span>{names}{extra}</div>')


def no_changes_note(label, c) -> str:
    return (f'<div style="font-family:{SANS};font-size:13px;color:{c["muted_color"]};'
            f'font-style:italic;padding:6px 0 2px;">No competitor moves in {esc(label)} this week.</div>')


def regulatory_section(items, c) -> str:
    if not items:
        return ""
    rows = ""
    for it in items[:8]:
        link = (f' <a href="{esc(it["url"])}" style="color:{c["accent_color"]};text-decoration:none;">view &rsaquo;</a>'
                if it.get("url") else "")
        rows += (
            f'<tr><td style="padding:8px 0;border-bottom:1px solid rgba(255,255,255,.12);">'
            f'<span style="font-family:{SANS};font-size:10px;font-weight:700;letter-spacing:.06em;'
            f'text-transform:uppercase;color:{c["accent_color"]};">{esc(it.get("title",""))}</span>'
            f'<div style="font-family:{SANS};font-size:14px;line-height:20px;color:#E2E8F0;margin-top:2px;">'
            f'{esc(it["summary"])}{link}</div></td></tr>')
    return (
        f'<tr><td style="background:{c["navy"]};padding:18px 28px;">'
        f'<div style="font-family:{SANS};font-size:11px;font-weight:700;letter-spacing:.1em;'
        f'text-transform:uppercase;color:{c["accent_color"]};margin-bottom:4px;">Regulatory &amp; PTIRU updates</div>'
        f'<div style="font-family:{SANS};font-size:12px;color:#94A3B8;margin-bottom:8px;">Across the BC private-college sector this week</div>'
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rows}</table>'
        f'</td></tr>')


def news_block(news, c) -> str:
    if not news:
        return ""
    items = ""
    for n in news[:4]:
        items += (
            f'<tr><td style="padding:8px 0;border-bottom:1px solid {c["border_color"]};">'
            f'<a href="{esc(n["url"])}" style="font-family:{SANS};color:{c["ink_color"]};font-size:14px;'
            f'line-height:19px;text-decoration:none;font-weight:600;">{esc(n["title"])}</a>'
            f'<div style="font-family:{SANS};color:{c["muted_color"]};font-size:11px;margin-top:3px;'
            f'text-transform:uppercase;letter-spacing:.04em;">{esc(n.get("source") or "")}</div></td></tr>')
    return (f'<div style="font-family:{SANS};font-size:10px;font-weight:700;letter-spacing:.08em;'
            f'text-transform:uppercase;color:{c["muted_color"]};margin:16px 0 2px;">Industry news</div>'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{items}</table>')


def segment_card(seg, c) -> str:
    badges = (pill(f'{int(seg["your_program_count"])} of your programs', c["accent_soft"], c["accent_color"], c)
              + '&nbsp;&nbsp;'
              + pill(f'{int(seg["competitor_total"])} competitors', c["surface_color"], c["muted_color"], c))
    changes = seg.get("competitor_changes")
    # LEAD with what competitors did, then industry news; roster is secondary context
    lead = (callout(changes, c, f'What {seg["label"]} competitors did',
                    c["accent_soft"], c["accent_color"])
            if changes else no_changes_note(seg["label"], c))
    inner = lead + news_block(seg.get("news"), c) + compact_roster(
        seg.get("competitors"), seg["competitor_total"], c)
    return (
        f'<tr><td style="padding:0 0 16px;">'
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" '
        f'style="background:#ffffff;border:1px solid {c["border_color"]};border-radius:10px;">'
        f'<tr><td style="height:4px;background:{c["accent_color"]};border-radius:10px 10px 0 0;font-size:0;">&nbsp;</td></tr>'
        f'<tr><td style="padding:16px 18px 6px;">'
        f'<div style="font-family:{SERIF};font-size:20px;font-weight:700;color:{c["navy"]};">{esc(seg["label"])}</div>'
        f'<div style="margin-top:8px;">{badges}</div></td></tr>'
        f'<tr><td style="padding:4px 18px 16px;">{inner}</td></tr>'
        f'</table></td></tr>')


def monogram(c) -> str:
    return (f'<table role="presentation" cellpadding="0" cellspacing="0"><tr>'
            f'<td width="44" height="44" align="center" valign="middle" '
            f'style="background:{c["accent_color"]};border-radius:8px;font-family:{SERIF};'
            f'font-size:20px;font-weight:700;color:#ffffff;">BC</td></tr></table>')


def render_email(payload: dict, cfg: dict, issue_date: str, regulatory: list) -> str:
    c = cfg
    name = esc(payload.get("contact_name") or "there")
    school = esc(payload["school_name"])
    banner = cfg.get("banner") or {}
    banner_html = ""
    if banner.get("image_url"):
        img = (f'<img src="{esc(banner["image_url"])}" alt="{esc(banner.get("alt") or "")}" '
               f'width="600" style="display:block;width:100%;max-width:600px;border:0;border-radius:10px;">')
        banner_html = (f'<tr><td style="padding:0 0 16px;">'
                       f'{f"""<a href="{esc(banner["link_url"])}">{img}</a>""" if banner.get("link_url") else img}'
                       f'</td></tr>')

    own = callout(payload.get("your_school_changes"), c, "Updates to your own PTIRU listing",
                  c["danger_soft"], c["danger_color"])
    segments = "".join(segment_card(s, c) for s in payload.get("segments", []))

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="x-apple-disable-message-reformatting">
<title>{esc(c['publication_name'])}</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
</head>
<body style="margin:0;padding:0;background:{c['page_bg']};font-family:{SANS};">
<span style="display:none!important;max-height:0;overflow:hidden;opacity:0;color:{c['page_bg']};">{esc(c['intro'][:100])}</span>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{c['page_bg']};padding:24px 12px;">
<tr><td align="center">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;">

  <!-- MASTHEAD -->
  <tr><td style="background:{c['navy']};border-radius:12px 12px 0 0;padding:22px 28px;">
    <table role="presentation" width="100%"><tr>
      <td width="44" valign="middle">{monogram(c)}</td>
      <td valign="middle" style="padding-left:14px;">
        <div style="font-family:{SERIF};font-size:21px;font-weight:700;color:#ffffff;line-height:24px;letter-spacing:-.01em;">{esc(c['publication_name'])}</div>
        <div style="font-family:{SANS};font-size:12px;color:#94A3B8;margin-top:3px;">{esc(c.get('tagline',''))}</div>
      </td>
      <td align="right" valign="top" style="white-space:nowrap;">
        <div style="font-family:{SANS};font-size:10px;font-weight:700;letter-spacing:.1em;color:{c['accent_color']};text-transform:uppercase;">Market Brief</div>
        <div style="font-family:{SANS};font-size:12px;color:#CBD5E1;margin-top:3px;">{esc(issue_date)}</div>
      </td>
    </tr></table>
  </td></tr>

  <!-- BODY -->
  <tr><td style="background:#ffffff;padding:24px 28px 8px;">
    <table role="presentation" width="100%">{banner_html}</table>
    <div style="font-family:{SERIF};font-size:22px;color:{c['navy']};line-height:28px;">Hi {name},</div>
    <div style="font-family:{SANS};font-size:15px;line-height:23px;color:{c['ink_color']};margin-top:8px;">{esc(c['intro'])}</div>
    <div style="margin-top:14px;">{pill('Prepared for '+payload['school_name'], c['accent_soft'], c['accent_color'], c)}</div>
  </td></tr>

  <tr><td style="background:#ffffff;padding:8px 28px 0;"><table role="presentation" width="100%">{f'<tr><td style="padding-bottom:8px;">{own}</td></tr>' if own else ''}</table></td></tr>

  {regulatory_section(regulatory, c)}

  <tr><td style="background:#ffffff;padding:18px 28px 4px;">
    <div style="font-family:{SANS};font-size:11px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:{c['muted_color']};border-bottom:2px solid {c['navy']};padding-bottom:8px;">What your competitors did, by market</div>
  </td></tr>
  <tr><td style="background:#ffffff;padding:16px 28px 8px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0">{segments}</table></td></tr>

  <!-- FOOTER -->
  <tr><td style="background:{c['navy']};border-radius:0 0 12px 12px;padding:22px 28px;">
    <div style="font-family:{SERIF};font-size:15px;font-weight:700;color:#ffffff;">{esc(c['publication_name'])}</div>
    <div style="font-family:{SANS};font-size:12px;line-height:18px;color:#94A3B8;margin-top:10px;">
      {esc(c['footer_note'])}<br><br>
      <span style="color:#E2E8F0;font-weight:600;">{esc(c['sender_name'])}</span> &middot; {esc(c['sender_company'])}<br>
      {esc(c['mailing_address'])}<br>
      <a href="{esc(c['unsubscribe_token'])}" style="color:#94A3B8;text-decoration:underline;">Unsubscribe</a>
    </div>
  </td></tr>

</table>
</td></tr></table>
</body></html>"""


def main() -> None:
    p = argparse.ArgumentParser(description="Render per-recipient newsletter HTML.")
    p.add_argument("--payloads", type=Path, default=PAYLOADS)
    p.add_argument("--config", type=Path, default=CONFIG)
    p.add_argument("--open", action="store_true", help="open the first rendered email in a browser")
    args = p.parse_args()

    data = json.loads(args.payloads.read_text(encoding="utf-8"))
    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    regulatory = data.get("regulatory", [])
    issue_date = date.today().strftime("%B %d, %Y")
    out_dir = ROOT / "data" / "newsletters" / date.today().isoformat()
    out_dir.mkdir(parents=True, exist_ok=True)

    written = []
    for payload in data["payloads"]:
        path = out_dir / f"{payload['email'].replace('@', '_at_').replace('/', '_')}.html"
        path.write_text(render_email(payload, cfg, issue_date, regulatory), encoding="utf-8")
        written.append(path)
    print(f"Rendered {len(written)} email(s) -> {out_dir}")
    if args.open and written:
        webbrowser.open(written[0].as_uri())


if __name__ == "__main__":
    main()
