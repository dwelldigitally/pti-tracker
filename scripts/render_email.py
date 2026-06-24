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
import hashlib
import html
import json
import os
import re
import webbrowser
from datetime import date
from pathlib import Path
from urllib.parse import quote

import voice

ROOT = Path(__file__).resolve().parent.parent
PAYLOADS = ROOT / "data" / "newsletter-payloads.json"
CONFIG = ROOT / "data" / "newsletter-config.json"

# Fonts are config-driven (data/newsletter-config.json -> heading_font / body_font),
# set from config in main(). SERIF = heading stack, SANS = body stack. Defaults below.
SERIF = "'Plus Jakarta Sans', -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
SANS = "-apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
WEB_FONT_URL = "https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap"

# Teaser caps — the free brief shows highlights; the full picture is the CTA hook.
CHANGES_PER_SEGMENT = 5   # competitor moves shown per market before "+N more"
MAX_SEGMENTS = 6          # market cards shown before overflow collapses to a line


def esc(s) -> str:
    return html.escape(str(s)) if s is not None else ""


_NAME_TITLES = {"mba", "phd", "ma", "msc", "bsc", "ba", "dr", "mr", "mrs", "ms",
                "peng", "pmp", "cpa", "rcic", "bcom"}


def clean_first_name(contact_name: str | None, school_name: str = "") -> str:
    """Derive a usable first name. Source data has junk like 'Gbc Chris' (the
    school abbreviation leaked in) and trailing titles ('Evelyn Chang, Mba')."""
    if not contact_name:
        return ""
    base = contact_name.split(",")[0].strip()             # drop ', Mba' etc.
    tokens = [t for t in base.split() if t]
    initials = "".join(w[0] for w in re.findall(r"[A-Za-z]+", school_name or "")).lower()
    out = []
    for t in tokens:
        tl = re.sub(r"[^a-z]", "", t.lower())
        if not tl:
            continue
        if not out and (t.isupper() or tl == initials or len(tl) == 1 or tl in _NAME_TITLES):
            continue  # skip a leading abbreviation / initialism / title
        out.append(t)
    return out[0] if out else (tokens[0] if tokens else "")


_ROLE_LOCALPARTS = {"info", "admin", "office", "registrar", "contact", "hello", "test",
                    "newtest", "noreply", "no-reply", "sales", "support", "enquiries",
                    "inquiries", "reception", "accounts", "account", "general", "mail"}


def display_first_name(payload: dict) -> str:
    """First name for the greeting. Prefer the parsed contact name; if absent, fall
    back to the email local part when it's clearly a personal name (purely alphabetic,
    not a role mailbox like info@/admin@). Else '' (greeting becomes 'Hi there,')."""
    name = clean_first_name(payload.get("contact_name"), payload.get("school_name", ""))
    if name and name.lower() != "there":
        return name
    local = (payload.get("email", "").split("@")[0] or "").strip()
    if local.isalpha() and local.lower() not in _ROLE_LOCALPARTS and len(local) >= 3:
        return local[:1].upper() + local[1:].lower()
    return ""


def apply_config_fonts(cfg: dict) -> None:
    """Set the module font globals from config (used by main() and send.py)."""
    global SERIF, SANS, WEB_FONT_URL
    SERIF = cfg.get("heading_font", SERIF)
    SANS = cfg.get("body_font", SANS)
    WEB_FONT_URL = cfg.get("web_font_url", WEB_FONT_URL)


def unsub_token(email: str) -> str:
    secret = os.environ.get("UNSUBSCRIBE_SECRET", "dev-secret")
    return hashlib.sha256((email + secret).encode("utf-8")).hexdigest()[:24]


def unsubscribe_url(email: str, cfg: dict) -> str:
    """Per-recipient one-click unsubscribe URL (CASL). Falls back to a mailto."""
    base = cfg.get("unsubscribe_base") or ""
    if base.startswith("http"):
        return f"{base}?email={quote(email)}&token={unsub_token(email)}"
    if base.startswith("mailto:"):
        return base
    return f"mailto:{cfg.get('sender_email', 'unsubscribe@example.com')}?subject=Unsubscribe%20{quote(email)}"


def logo_url(website: str | None) -> str | None:
    """Dynamic per-recipient logo from their website domain via Google's favicon
    service (free, no key, returns PNG = email-safe everywhere). 128px."""
    if not website:
        return None
    domain = re.sub(r"^https?://", "", website.strip()).split("/")[0]
    domain = re.sub(r"^www\.", "", domain)
    if not domain or "." not in domain:
        return None
    return f"https://www.google.com/s2/favicons?domain={esc(domain)}&sz=128"


def pill(text, bg, fg, c) -> str:
    return (f'<span style="display:inline-block;background:{bg};color:{fg};font-family:{SANS};'
            f'font-size:11px;font-weight:700;line-height:1;padding:5px 9px;border-radius:20px;'
            f'white-space:nowrap;">{esc(text)}</span>')


def voiced_block(items, c, title, soft, accent, *, dark=False, regulatory=False) -> str:
    """Render changes in marketing voice: catchy lead, verified fact, personalized nudge."""
    if not items:
        return ""
    fact_color = "#E2E8F0" if dark else c["ink_color"]
    nudge_color = "#94A3B8" if dark else c["muted_color"]
    divider = "rgba(255,255,255,.12)" if dark else c["border_color"]
    rows = ""
    for i, it in enumerate(items):
        lead, fact, nudge = (voice.regulatory_copy(it) if regulatory else voice.change_copy(it, "", i))
        link = (f' <a href="{esc(it["url"])}" style="color:{accent};text-decoration:none;">view &rsaquo;</a>'
                if it.get("url") else "")
        nudge_html = (f'<div style="font-family:{SANS};font-size:13px;font-style:italic;'
                      f'color:{nudge_color};margin-top:3px;">{esc(nudge)}</div>') if nudge else ""
        rows += (
            f'<tr><td style="padding:10px 0;border-bottom:1px solid {divider};">'
            f'<span style="font-family:{SANS};font-size:11px;font-weight:700;letter-spacing:.02em;'
            f'color:{accent};">{esc(lead)}</span> '
            f'<span style="font-family:{SANS};font-size:14px;line-height:20px;color:{fact_color};">'
            f'{esc(fact)}{link}</span>{nudge_html}</td></tr>')
    body = f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rows}</table>'
    if dark:
        return body
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" '
            f'style="background:{soft};border-left:3px solid {accent};border-radius:6px;margin:8px 0 12px;">'
            f'<tr><td style="padding:6px 16px 10px;">'
            f'<div style="font-family:{SANS};font-size:14px;font-weight:700;'
            f'color:{accent};margin:8px 0 2px;">{esc(title)}</div>'
            f'{body}</td></tr></table>')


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


_TUITION_PROG = re.compile(r"for '([^']+)'")


def tuition_table(items, c) -> str:
    """Tuition moves render better as a scannable table than as prose."""
    if not items:
        return ""
    rows = ""
    for it in items:
        m = _TUITION_PROG.search(it.get("summary", ""))
        prog, school = (m.group(1) if m else "a program"), it.get("school", "")
        was, now = it.get("before"), it.get("after")
        try:
            col = c["danger_color"] if float(now) > float(was) else "#15803D"
            price = f'${float(was):,.0f} &rarr; <b style="color:{col};">${float(now):,.0f}</b>'
        except (TypeError, ValueError):
            price = esc(it.get("summary", ""))
        rows += (f'<tr><td style="padding:7px 0;border-bottom:1px solid {c["border_color"]};'
                 f'font-family:{SANS};font-size:13px;color:{c["ink_color"]};"><b>{esc(prog)}</b>'
                 f'<div style="color:{c["muted_color"]};font-size:12px;">{esc(school)}</div></td>'
                 f'<td align="right" valign="top" style="padding:7px 0;border-bottom:1px solid {c["border_color"]};'
                 f'font-family:{SANS};font-size:13px;white-space:nowrap;color:{c["muted_color"]};">{price}</td></tr>')
    return (f'<div style="font-family:{SANS};font-size:14px;font-weight:700;color:{c["accent_color"]};'
            f'margin:12px 0 2px;">Tuition moves</div>'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rows}</table>')


def own_block(items, c) -> str:
    """The recipient's OWN PTIRU-listing changes — neutral, second-person framing
    (NOT competitor voice). A courtesy 'we noticed your record changed' note."""
    if not items:
        return ""
    rows = "".join(
        f'<tr><td style="padding:5px 0;font-family:{SANS};font-size:14px;line-height:20px;'
        f'color:{c["ink_color"]};"><b style="color:{c["danger_color"]};">&rsaquo;</b>&nbsp;&nbsp;'
        f'{esc(it["summary"])}</td></tr>' for it in items)
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" '
            f'style="background:{c["danger_soft"]};border-left:3px solid {c["danger_color"]};'
            f'border-radius:6px;margin:8px 0 12px;"><tr><td style="padding:10px 16px;">'
            f'<div style="font-family:{SANS};font-size:11px;font-weight:700;letter-spacing:.06em;'
            f'text-transform:uppercase;color:{c["danger_color"]};margin-bottom:4px;">'
            f'Your PTIRU listing changed</div>'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rows}</table>'
            f'</td></tr></table>')


def no_changes_note(label, c) -> str:
    return (f'<div style="font-family:{SANS};font-size:13px;color:{c["muted_color"]};'
            f'font-style:italic;padding:6px 0 2px;">No competitor moves in {esc(label)} this week.</div>')


def more_line(n, label, c) -> str:
    return (f'<div style="font-family:{SANS};font-size:13px;font-weight:700;color:{c["accent_color"]};'
            f'padding:8px 0 2px;">+ {n} more {esc(label)} move{"s" if n != 1 else ""} this week '
            f'&mdash; in your full brief &darr;</div>')


def cta_block(c) -> str:
    """The conversion block. Leads with the lower-friction CTA (free tools) when
    a tools_url is set and cta_primary='tools'; the demo is the secondary link.
    Falls back to demo-as-primary until a real tools_url exists."""
    demo_url, demo_label = c.get("cta_url", "#"), c.get("cta_button", "Talk to us")
    tools_url, tools_label = (c.get("tools_url") or ""), c.get("tools_label", "See the free tools")
    tools_ready = tools_url.startswith("http")

    def button(url, label):
        return (f'<a href="{esc(url)}" style="display:inline-block;background:{c["accent_color"]};'
                f'color:#ffffff;font-family:{SANS};font-size:14px;font-weight:700;text-decoration:none;'
                f'padding:13px 26px;border-radius:8px;">{esc(label)}</a>')

    def secondary(text, url, label):
        return (f'<div style="margin-top:14px;font-family:{SANS};font-size:13px;color:{c["muted_color"]};">'
                f'{esc(text)} <a href="{esc(url)}" style="color:{c["accent_color"]};font-weight:700;'
                f'text-decoration:none;">{esc(label)} &rsaquo;</a></div>')

    if tools_ready and c.get("cta_primary", "demo") == "tools":
        main = button(tools_url, tools_label)
        sub = secondary(c.get("demo_secondary_text", "Want your full competitive brief?"),
                        demo_url, demo_label)
    else:
        main = button(demo_url, demo_label)
        sub = secondary(c.get("tools_text", "Or explore our free tools for BC colleges"),
                        tools_url, tools_label) if tools_ready else ""

    return (
        f'<tr><td style="background:{c["accent_soft"]};padding:24px 28px;text-align:center;">'
        f'<div style="font-family:{SERIF};font-size:18px;font-weight:800;color:{c["navy"]};">'
        f'{esc(c.get("cta_headline", "Want every move across all your programs?"))}</div>'
        f'<div style="font-family:{SANS};font-size:14px;line-height:21px;color:{c["ink_color"]};margin:8px auto 16px;max-width:420px;">'
        f'{esc(c.get("cta_text", ""))}</div>'
        f'{main}{sub}</td></tr>')


def overflow_line(segments, c) -> str:
    """Collapse markets beyond MAX_SEGMENTS into one line (mega multi-segment schools)."""
    if not segments:
        return ""
    names = ", ".join(esc(s["label"]) for s in segments)
    extra = sum(len(s.get("competitor_changes") or []) for s in segments)
    moves = f" ({extra} more move{'s' if extra != 1 else ''})" if extra else ""
    return (
        f'<tr><td style="padding:4px 28px 18px;"><div style="font-family:{SANS};font-size:13px;'
        f'line-height:20px;color:{c["muted_color"]};background:{c["surface_color"]};border-radius:8px;padding:12px 16px;">'
        f'<b style="color:{c["ink_color"]};">You also compete in {len(segments)} more market(s):</b> '
        f'{names}{moves}. Your full brief covers them all.</div></td></tr>')


def regulatory_section(items, c) -> str:
    if not items:
        return ""
    body = voiced_block(items[:8], c, "", "", c["accent_color"], dark=True, regulatory=True)
    return (
        f'<tr><td style="background:{c["navy"]};padding:18px 28px;">'
        f'<div style="font-family:{SANS};font-size:11px;font-weight:700;letter-spacing:.1em;'
        f'text-transform:uppercase;color:{c["accent_color"]};margin-bottom:4px;">Regulatory &amp; PTIRU updates</div>'
        f'<div style="font-family:{SANS};font-size:12px;color:#94A3B8;margin-bottom:8px;">Across the BC private-college sector this week</div>'
        f'{body}</td></tr>')


def news_block(news, c) -> str:
    if not news:
        return ""
    items = ""
    for n in news[:2]:  # news is garnish — competition is the value; keep it small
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
    changes = seg.get("competitor_changes") or []
    shown = changes[:CHANGES_PER_SEGMENT]
    # Events (new programs, closures, enforcement) keep the punchy voice; tuition
    # moves render as a scannable table.
    if shown:
        events = [c for c in shown if c.get("type") != "tuition_change"]
        tuition = [c for c in shown if c.get("type") == "tuition_change"]
        lead = ""
        if events:
            lead += voiced_block(events, c, f'What {seg["label"]} competitors did',
                                 c["accent_soft"], c["accent_color"])
        lead += tuition_table(tuition, c)
        if len(changes) > len(shown):
            lead += more_line(len(changes) - len(shown), seg["label"], c)
    else:
        lead = no_changes_note(seg["label"], c)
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


def prepared_for(payload, c) -> str:
    """A 'Prepared for [logo] [School]' row — the recipient's own logo, dynamic."""
    school = esc(payload["school_name"])
    url = logo_url(payload.get("website"))
    logo_cell = ""
    if url:
        logo_cell = (f'<td valign="middle" width="36" style="padding-right:10px;">'
                     f'<img src="{url}" width="36" height="36" alt="{school}" '
                     f'style="display:block;border-radius:8px;border:1px solid {c["border_color"]};'
                     f'background:#ffffff;"></td>')
    return (
        f'<table role="presentation" cellpadding="0" cellspacing="0" style="margin-top:16px;">'
        f'<tr>{logo_cell}<td valign="middle">'
        f'<div style="font-family:{SANS};font-size:10px;font-weight:700;letter-spacing:.08em;'
        f'text-transform:uppercase;color:{c["muted_color"]};">Prepared for</div>'
        f'<div style="font-family:{SERIF};font-size:16px;font-weight:700;color:{c["navy"]};">{school}</div>'
        f'</td></tr></table>')


def monogram(c) -> str:
    return (f'<table role="presentation" cellpadding="0" cellspacing="0"><tr>'
            f'<td width="44" height="44" align="center" valign="middle" '
            f'style="background:{c["accent_color"]};border-radius:8px;font-family:{SERIF};'
            f'font-size:20px;font-weight:700;color:#ffffff;">BC</td></tr></table>')


def render_email(payload: dict, cfg: dict, issue_date: str, regulatory: list) -> str:
    c = cfg
    first_name = display_first_name(payload)
    name = esc(first_name or "there")
    school = esc(payload["school_name"])
    banner = cfg.get("banner") or {}
    banner_html = ""
    if banner.get("image_url"):
        img = (f'<img src="{esc(banner["image_url"])}" alt="{esc(banner.get("alt") or "")}" '
               f'width="600" style="display:block;width:100%;max-width:600px;border:0;border-radius:10px;">')
        banner_html = (f'<tr><td style="padding:0 0 16px;">'
                       f'{f"""<a href="{esc(banner["link_url"])}">{img}</a>""" if banner.get("link_url") else img}'
                       f'</td></tr>')

    own = own_block(payload.get("your_school_changes"), c)
    all_segments = payload.get("segments", [])
    segments = "".join(segment_card(s, c) for s in all_segments[:MAX_SEGMENTS])
    n_moves = sum(len(s.get("competitor_changes") or []) for s in payload.get("segments", []))
    hook_line = voice.hook(first_name, n_moves, regulatory)

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="x-apple-disable-message-reformatting">
<title>{esc(c['publication_name'])}</title>
<link href="{WEB_FONT_URL}" rel="stylesheet">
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
    <div style="font-family:{SANS};font-size:14px;color:{c['muted_color']};">Hi {name},</div>
    <div style="font-family:{SERIF};font-size:23px;color:{c['navy']};line-height:30px;font-weight:700;margin-top:4px;">{esc(hook_line)}</div>
    <div style="font-family:{SANS};font-size:14px;line-height:22px;color:{c['ink_color']};margin-top:10px;">{esc(c['intro'])}</div>
    {prepared_for(payload, c)}
  </td></tr>

  <tr><td style="background:#ffffff;padding:8px 28px 0;"><table role="presentation" width="100%">{f'<tr><td style="padding-bottom:8px;">{own}</td></tr>' if own else ''}</table></td></tr>

  {regulatory_section(regulatory, c)}

  <tr><td style="background:{c['surface_color']};padding:22px 28px;border-top:1px solid {c['border_color']};border-bottom:1px solid {c['border_color']};">
    <div style="font-family:{SERIF};font-size:22px;font-weight:800;color:{c['navy']};">What your competitors did</div>
    <div style="font-family:{SANS};font-size:13px;color:{c['muted_color']};margin-top:3px;">Moves across the markets you compete in</div>
  </td></tr>
  <tr><td style="background:#ffffff;padding:18px 28px 8px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0">{segments}</table></td></tr>
  {overflow_line(all_segments[MAX_SEGMENTS:], c)}
  {cta_block(c)}

  <!-- FOOTER -->
  <tr><td style="background:{c['navy']};border-radius:0 0 12px 12px;padding:22px 28px;">
    <div style="font-family:{SERIF};font-size:15px;font-weight:700;color:#ffffff;">{esc(c['publication_name'])}</div>
    <div style="font-family:{SANS};font-size:12px;line-height:18px;color:#CBD5E1;margin-top:10px;">{esc(c.get('about_brief',''))}</div>
    <div style="font-family:{SANS};font-size:12px;line-height:18px;color:#94A3B8;margin-top:12px;">
      {esc(c['footer_note'])}<br><br>
      <span style="color:#E2E8F0;font-weight:600;">{esc(c['sender_name'])}</span> &middot; {esc(c['sender_company'])}<br>
      {esc(c['mailing_address'])}<br>
      <a href="{esc(unsubscribe_url(payload['email'], c))}" style="color:#94A3B8;text-decoration:underline;">Unsubscribe</a>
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
    apply_config_fonts(cfg)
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
