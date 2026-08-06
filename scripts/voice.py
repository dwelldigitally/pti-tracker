#!/usr/bin/env python3
"""
voice.py — turn verified facts into catchy, personalized newsletter copy.

The hard rule (CLAUDE.md accuracy discipline): the PUNCH goes in the framing
("They raised it — are you?"), never in the facts. Every number/name/date here
comes straight from the verified change; voice.py only reframes it with a hook
and a nudge. No invented facts, no tech-stack/CRM claims.

Each change -> (lead, fact, nudge):
  lead  = a short catchy hook        ("Fresh competition.")
  fact  = the verified detail        ("LaSalle launched Sustainable Fashion Marketing.")
  nudge = a personalized provocation ("Are you visible to the same students?")
"""
from __future__ import annotations

import re

_MONEY = re.compile(r"\$([\d,]+)\s*->\s*\$([\d,]+)")
_PROGRAM = re.compile(r"for '([^']+)'")
_NEWPROG = re.compile(r"New program:\s*(.+)")
_RMPROG = re.compile(r"Program removed:\s*(.+)")
_ENF = re.compile(r"Enforcement:\s*(.+?)\s*\((.+)\)")


def _money(s):
    m = _MONEY.search(s)
    return (int(m.group(1).replace(",", "")), int(m.group(2).replace(",", ""))) if m else None


# small variant pools so repeated change types don't read identically (cheap variety)
_TUITION_UP_LEAD = ["They just raised the bar.", "Pricing power play.", "They nudged fees up."]
_TUITION_UP_NUDGE = [
    "Holding your pricing? That's room you may be leaving on the table.",
    "Your tuition's been flat — a deliberate choice, or an oversight?",
    "When rivals raise prices, your value story has to work harder.",
]
_NEWPROG_LEAD = ["Fresh competition.", "New entrant in your lane.", "They expanded the menu."]
_NEWPROG_NUDGE = [
    "New competition for your enrolments — are you visible to the same students?",
    "Are prospective students seeing you right next to this?",
    "One more option chasing the students you want.",
]
_ENF_LEAD = ["Trouble down the street.", "The regulator came knocking.", "Compliance slip next door."]
_ENF_NUDGE = [
    "The regulator is watching records and advertising. Is yours airtight?",
    "Could your files survive the same review?",
    "A reminder: clean records and honest ads are non-negotiable.",
]


def _pick(pool, i):
    return pool[i % len(pool)]


def change_copy(change: dict, you: str, i: int = 0) -> tuple[str, str, str]:
    """(lead, fact, nudge) for a competitor change, in marketing voice."""
    t = change.get("type")
    s = change.get("summary", "")
    who = change.get("school", "A competitor")

    if t == "tuition_change":
        money = _money(s)
        prog = (_PROGRAM.search(s) or [None, "a program"])[1]
        if money and money[1] > money[0]:
            delta = money[1] - money[0]
            return (_pick(_TUITION_UP_LEAD, i),
                    f"{who} pushed tuition on {prog} to ${money[1]:,} — up ${delta:,}.",
                    _pick(_TUITION_UP_NUDGE, i))
        if money:
            return ("Price war signal.",
                    f"{who} dropped tuition on {prog} to ${money[1]:,}.",
                    "They're competing on price. Will you, or win on something else?")
        return ("Pricing moved next door.", f"{who}: {s}", "Worth a glance at your own fees.")

    if t == "new_program":
        prog = (_NEWPROG.search(s) or [None, "a new program"])[1]
        return (_pick(_NEWPROG_LEAD, i), f"{who} just launched {prog}.", _pick(_NEWPROG_NUDGE, i))

    if t == "removed_program":
        prog = (_RMPROG.search(s) or [None, "a program"])[1]
        return ("A gap just opened.",
                f"{who} quietly dropped {prog}.",
                "That's demand looking for a new home. Yours to take?")

    if t == "enforcement_action":
        m = _ENF.search(s)
        detail = f"{who} was hit with {m.group(1).lower()} ({m.group(2)})." if m else f"{who}: {s}"
        return (_pick(_ENF_LEAD, i), detail, _pick(_ENF_NUDGE, i))

    if t in ("cert_status_change", "removed_institution"):
        if any(w in s.lower() for w in ("closure", "cancel", "left the registry")):
            return ("A rival just left the field.",
                    f"{who} is winding down.",
                    "Their students need a new school. Are you the obvious next call?")
        return ("Certification shift.", f"{who}: {s}", "Changes like this ripple through the market.")

    if t == "cert_type_change":
        return ("Status change next door.", f"{who}: {s}",
                "Certification tier shapes who they can recruit. Worth watching.")

    return ("Heads up.", f"{who}: {s}", "")


def regulatory_copy(item: dict) -> tuple[str, str, str]:
    """(lead, fact, nudge) for a global regulatory/PTIRU item."""
    if item.get("kind") == "rule":
        return ("Did you know?",
                f"PTIRU just updated the {item['summary']}.",
                "Worth a read before your next renewal.")
    s = item.get("summary", "")
    who = item.get("title", "A BC institution")
    low = s.lower()
    if any(w in low for w in ("penalty", "enforcement", "compliance order", "suspension", "cancellation", "undertaking")):
        # ALWAYS name the school — an unattributed "Compliance Order" is useless (and alarming).
        return ("Regulator on the move.", f"{who} — {s}", "Compliance is back in the spotlight this week.")
    if "closure" in low or "cancel" in low or "no longer a certified" in low:
        return ("One fewer competitor.", f"{who} — {s}", "The market just shifted. Are you ready to absorb the demand?")
    return ("Sector update.", f"{who} — {s}", "")


def hook(name: str, n_competitor_moves: int, regulatory: list) -> str:
    """A personalized 'here's what happened' opener headline."""
    reg_flavor = ""
    if any("penalty" in (r.get("summary", "").lower()) for r in regulatory):
        reg_flavor = " — and the regulator was busy"
    elif any("closure" in (r.get("summary", "").lower()) for r in regulatory):
        reg_flavor = " — including a school that just exited"
    if n_competitor_moves <= 0:
        core = "here's your market map and the news worth watching this week"
    else:
        moves = "move" if n_competitor_moves == 1 else "moves"
        core = f"{n_competitor_moves} competitor {moves} across your markets this week{reg_flavor}"
    name = (name or "").strip()
    if name and name.lower() != "there":
        return f"{name}, {core}."
    return core[:1].upper() + core[1:] + "."  # no name -> clean standalone sentence
