#!/usr/bin/env python3
"""
render_plain.py — render each brief as a PLAIN, personal-looking email.

Why this exists: the designed HTML newsletter (render_email.py) looks like bulk
marketing to Microsoft 365 and Gmail, so it lands in Junk / the Promotions tab.
~43% of our list is Microsoft 365 (the strictest filter). A plain, personal note
from a real person — no banner, no logo image, no buttons, few links, and a real
text/plain part — inboxes far better on both Microsoft and Google.

Same verified data as the designed version (draft.py payloads); only the *form*
changes. Accuracy discipline still applies: facts come straight from the change,
voice stays factual (we drop the punchy leads/nudges here — a personal note doesn't
shout). Two outputs per recipient:
  render_plain_text() -> the text/plain body (primary; what most filters score on)
  render_plain_html() -> a minimal, image-free HTML body (clickable links)
"""
from __future__ import annotations

import html
import re
from urllib.parse import quote

import voice
from render_email import clean_first_name, display_first_name, unsubscribe_url

# Competition is the value; news is garnish. Lead with ALL the competitor moves,
# keep news to a small tail. (Competitor moves are scarce — ~11 for the busiest
# school in a week — so showing them all stays short and personal.)
MAX_SEGMENTS = 12         # effectively show every segment that has moves
CHANGES_PER_SEGMENT = 6   # moves listed per segment
MAX_NEWS = 2              # total industry headlines — a small tail, not the body


def _esc(s) -> str:
    return html.escape(str(s)) if s is not None else ""


def _facts_for_segment(seg: dict) -> list[str]:
    """Plain factual sentences for a segment's competitor moves (no hooks/nudges)."""
    out = []
    for i, ch in enumerate(seg.get("competitor_changes") or []):
        _lead, fact, _nudge = voice.change_copy(ch, "", i)
        fact = fact.strip()
        if fact:
            out.append(fact)
        if len(out) >= CHANGES_PER_SEGMENT:
            break
    return out


def _own_facts(payload: dict) -> list[str]:
    return [it["summary"].strip() for it in (payload.get("your_school_changes") or []) if it.get("summary")]


def _reg_facts(regulatory: list) -> list[str]:
    out = []
    for it in regulatory or []:
        _lead, fact, _nudge = voice.regulatory_copy(it)
        if fact.strip():
            out.append(fact.strip())
    return out


# Google News RSS is fuzzy: even Canada-scoped queries occasionally return a US/
# foreign article (e.g. "Building Miami's Tech Talent"). Drop items that carry a
# clearly-foreign marker and no Canadian one — the brief must read as BC-relevant.
# NB: omit ambiguous place names that are also Canadian (e.g. "London" -> London,
# Ontario / London Free Press; "Windsor", "Hamilton"). Only clearly-foreign markers.
_FOREIGN = re.compile(
    r"\b(miami|texas|california|florida|new york|chicago|ohio|atlanta|seattle|"
    r"u\.s\.|usa|u\.s\.a|america|american|u\.k\.|australia|australian|"
    r"india|indian|nigeria|philippines|singapore)\b", re.I)
_CANADA = re.compile(
    r"\b(canada|canadian|b\.?c\.?|british columbia|vancouver|surrey|victoria|burnaby|"
    r"richmond|kelowna|kamloops|nanaimo|ontario|alberta|quebec|toronto|calgary|"
    r"ottawa|montreal|\.ca\b)\b", re.I)


# Not news: encyclopedias, wikis, and US college-aggregator/SEO sites that Google
# News sometimes returns. A director-facing "industry headline" shouldn't be a
# Britannica entry or a "20 in-demand jobs" listicle.
_LOWVALUE = re.compile(
    r"(encyclopedia|britannica|wikipedia|bestcolleges|investopedia|indeed\.com|"
    r"coursera|shiksha|studyin|geeksforgeeks|20 in-demand|best (colleges|jobs))", re.I)


# POSITIVE filter: an "industry headline" for a BC director must actually be about
# BC or Canada. A blocklist can't catch every US town (e.g. "Tillamook, Oregon") or
# off-topic province ("Saskatchewan Immigration"), so require an explicit marker.
_BC_RELEVANT = re.compile(
    r"\b(canada|canadian|british columbia|b\.?c\.?|vancouver|surrey|victoria|burnaby|"
    r"richmond|kelowna|kamloops|nanaimo|abbotsford|coquitlam|langley|prince george|"
    r"whistler|okanagan|fraser valley|vancouver island|new westminster)\b", re.I)


def _bc_relevant(item: dict) -> bool:
    blob = f"{item.get('title','')} {item.get('source','')}"
    return bool(_BC_RELEVANT.search(blob)) and not _LOWVALUE.search(blob)


# Editorial policy (founder, 2026-09-17): DO NOT publish the industry-news block.
# Google-News-by-keyword is structurally leaky — Canadian stories that merely share a
# segment keyword (real-estate coaching, an Ontario hotel, an airport anniversary) get
# through and make a director-facing brief look auto-generated. The verifiable PTIRU
# competitive intel is the product; news added noise and credibility risk. The raw feed
# is still scanned and stored in the DB for internal use — we simply never render it.
PUBLISH_NEWS = False


def _top_news(payload: dict) -> list[dict]:
    """A few genuinely BC/Canada-relevant headlines across the segments, de-duped."""
    if not PUBLISH_NEWS:
        return []
    seen, news = set(), []
    for seg in payload.get("segments", []):
        for n in seg.get("news") or []:
            url = n.get("url")
            if not url or url in seen or not _bc_relevant(n):
                continue
            seen.add(url)
            news.append(n)
            if len(news) >= MAX_NEWS:
                return news
    return news


def plain_subject(payload: dict, regulatory: list) -> str:
    """A quiet, personal subject — no marketing punctuation, no 'free', no emoji."""
    first = display_first_name(payload)
    segs = [s for s in payload.get("segments", []) if (s.get("competitor_changes") or [])]
    topic = segs[0]["label"] if segs else "your BC college market"
    if first and first.lower() != "there":
        return f"{first} — a few moves in {topic} this week"
    return f"A few moves in {topic} this week"


# ---------- text/plain ----------

def render_plain_text(payload: dict, cfg: dict, regulatory: list) -> str:
    first = display_first_name(payload) or "there"
    school = payload.get("school_name", "your school")
    signoff = cfg.get("personal_signoff", "Tushar")
    sender = cfg.get("personal_sender_name", "Tushar Malhotra")
    company = cfg.get("sender_name", "LearnLynk")
    addr = cfg.get("mailing_address", "")
    unsub = unsubscribe_url(payload["email"], cfg)
    tools = cfg.get("tools_url", "")

    lines = [f"Hi {first},", ""]
    lines.append(f"A few things moved in {school}'s market over the past week — "
                 "sharing in case it's useful.")
    lines.append("")

    own = _own_facts(payload)
    if own:
        lines.append("On your own PTIRU listing:")
        lines += [f"  - {f}" for f in own]
        lines.append("")

    seg_with_moves = [s for s in payload.get("segments", []) if _facts_for_segment(s)]
    for seg in seg_with_moves[:MAX_SEGMENTS]:
        lines.append(f"{seg['label']}:")
        lines += [f"  - {f}" for f in _facts_for_segment(seg)]
        lines.append("")
    extra = seg_with_moves[MAX_SEGMENTS:]
    if extra:
        lines.append("(Plus moves in " + ", ".join(s["label"] for s in extra) + ".)")
        lines.append("")

    reg = _reg_facts(regulatory)
    if reg:
        lines.append("Across the BC sector this week:")
        lines += [f"  - {f}" for f in reg[:3]]
        lines.append("")

    news = _top_news(payload)
    if news:
        # Title + source only — the raw Google-News redirect URLs are ugly in plain
        # text and the kind of long redirect links spam filters dislike. Links live
        # in the HTML part, behind the headline.
        lines.append("A couple of industry headlines worth a glance:")
        for n in news:
            src = f" ({n['source']})" if n.get("source") else ""
            lines.append(f"  - {n['title']}{src}")
        lines.append("")

    lines.append("I put this together each week for BC private colleges from the PTIRU "
                 "registry. If it's helpful I'll keep it coming.")
    if tools.startswith("http"):
        lines.append(f"We also build free tools for BC colleges (tuition benchmarks, "
                     f"compliance checklists): {tools}")
    lines.append("")
    lines.append(f"— {signoff}")
    lines.append("")
    lines.append(f"{sender}, {company}")
    if addr:
        lines.append(addr)
    # Forward-to-a-colleague signup: the brief gets passed around internally, and
    # without this line those readers have no way to subscribe themselves.
    sub_url = cfg.get("subscribe_url", "")
    if sub_url.startswith("http"):
        lines.append(f"{cfg.get('subscribe_text', 'Was this forwarded to you? Get your own brief')}: {sub_url}")
    lines.append(f"Unsubscribe: {unsub}")
    return "\n".join(lines)


# ---------- minimal HTML (image-free, few links) ----------

def _p(text: str, c: dict) -> str:
    return (f'<p style="margin:0 0 14px;font-family:{_FONT};font-size:15px;'
            f'line-height:22px;color:#1a1a1a;">{text}</p>')


_FONT = "-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"


def _section(label: str, facts: list[str]) -> str:
    if not facts:
        return ""
    items = "".join(f'<li style="margin:0 0 6px;">{_esc(f)}</li>' for f in facts)
    return (f'<p style="margin:0 0 6px;font-family:{_FONT};font-size:15px;line-height:22px;'
            f'color:#1a1a1a;"><strong>{_esc(label)}</strong></p>'
            f'<ul style="margin:0 0 14px;padding-left:20px;font-family:{_FONT};font-size:15px;'
            f'line-height:22px;color:#1a1a1a;">{items}</ul>')


def render_plain_html(payload: dict, cfg: dict, regulatory: list) -> str:
    first = display_first_name(payload) or "there"
    school = _esc(payload.get("school_name", "your school"))
    signoff = _esc(cfg.get("personal_signoff", "Tushar"))
    sender = _esc(cfg.get("personal_sender_name", "Tushar Malhotra"))
    company = _esc(cfg.get("sender_name", "LearnLynk"))
    addr = _esc(cfg.get("mailing_address", ""))
    unsub = unsubscribe_url(payload["email"], cfg)
    tools = cfg.get("tools_url", "")

    body = [_p(f"Hi {_esc(first)},", cfg)]
    body.append(_p(f"A few things moved in {school}'s market over the past week — "
                   "sharing in case it's useful.", cfg))

    body.append(_section("On your own PTIRU listing", _own_facts(payload)))

    seg_with_moves = [s for s in payload.get("segments", []) if _facts_for_segment(s)]
    for seg in seg_with_moves[:MAX_SEGMENTS]:
        body.append(_section(seg["label"], _facts_for_segment(seg)))
    extra = seg_with_moves[MAX_SEGMENTS:]
    if extra:
        body.append(_p("<span style=\"color:#555;\">Plus moves in "
                       + _esc(", ".join(s["label"] for s in extra)) + ".</span>", cfg))

    body.append(_section("Across the BC sector this week", _reg_facts(regulatory)[:3]))

    news = _top_news(payload)
    if news:
        # Headlines as PLAIN TEXT (no links). The only links Google News exposes are
        # long opaque redirect URLs (news.google.com/rss/articles/...), which Microsoft
        # Defender treats as a spam signal. Keeping news as text leaves just two clean
        # links in the whole email (tools + unsubscribe) — cleaner and more personal.
        items = ""
        for n in news:
            src = f' <span style="color:#777;">({_esc(n["source"])})</span>' if n.get("source") else ""
            items += f'<li style="margin:0 0 6px;">{_esc(n["title"])}{src}</li>'
        body.append(f'<p style="margin:0 0 6px;font-family:{_FONT};font-size:15px;color:#1a1a1a;">'
                    f'<strong>A couple of industry headlines worth a glance</strong></p>'
                    f'<ul style="margin:0 0 14px;padding-left:20px;font-family:{_FONT};'
                    f'font-size:15px;line-height:22px;color:#1a1a1a;">{items}</ul>')

    closing = ("I put this together each week for BC private colleges from the PTIRU "
               "registry. If it's helpful I'll keep it coming.")
    if tools.startswith("http"):
        closing += (f' We also build <a href="{_esc(tools)}" style="color:#0b66c2;">free tools '
                    "for BC colleges</a> (tuition benchmarks, compliance checklists).")
    body.append(_p(closing, cfg))
    body.append(_p(f"— {signoff}", cfg))

    # Forward-to-a-colleague signup: the brief gets passed around internally, and
    # without this line those readers have no way to subscribe themselves.
    sub_url = cfg.get("subscribe_url", "")
    sub_line = ""
    if sub_url.startswith("http"):
        sub_line = (f'{_esc(cfg.get("subscribe_text", "Was this forwarded to you? Get your own brief"))} '
                    f'<a href="{_esc(sub_url)}" style="color:#0b66c2;">here</a>.<br>')
    footer = (f'<p style="margin:18px 0 0;font-family:{_FONT};font-size:12px;line-height:18px;'
              f'color:#888;">{sub_line}{sender}, {company}<br>{addr}<br>'
              f'<a href="{_esc(unsub)}" style="color:#888;">Unsubscribe</a></p>')

    return (f'<!DOCTYPE html><html><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"></head>'
            f'<body style="margin:0;padding:0;background:#ffffff;">'
            f'<div style="max-width:600px;margin:0 auto;padding:20px 16px;background:#ffffff;">'
            f'{"".join(body)}{footer}</div></body></html>')
