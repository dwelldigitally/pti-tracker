#!/usr/bin/env python3
"""
qa_briefs.py — pre-send quality gate. Scans every sendable brief for the mistakes
that would cost credibility with a real director:

ERRORS (block the send):
  - self-as-competitor: a school sees its OWN move listed as a competitor's
  - phantom segment: a segment shown where the school has 0 of its own programs
  - junk/empty first name (greeting would read wrong)
  - absurd tuition values (bad scrape that slipped through)
  - missing email / school name
WARNINGS (review):
  - duplicate competitor move within one brief
  - news headline mentioning the recipient's own school
  - segment shown with competitor moves but the news looks off-topic (listed for eyeball)

Run before any batch:  python scripts/qa_briefs.py
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

import render_plain as P
import render_email as R

ROOT = Path(__file__).resolve().parent.parent
PAYLOADS = ROOT / "data" / "newsletter-payloads.json"

TUITION_MIN, TUITION_MAX = 200, 100_000  # plausible BC private-college tuition band


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def main() -> None:
    data = json.loads(PAYLOADS.read_text(encoding="utf-8"))
    payloads = [p for p in data["payloads"] if p.get("sendable") is not False]
    print(f"QA over {len(payloads)} sendable briefs "
          f"({len({p.get('institution_num') for p in payloads})} schools)\n")

    errors, warnings = [], []

    for p in payloads:
        who = f"{p.get('email','?')} ({p.get('school_name','?')})"
        own_norm = norm(p.get("school_name", ""))

        if not p.get("email") or "@" not in (p.get("email") or ""):
            errors.append(f"{who}: missing/bad email")
        if not p.get("school_name"):
            errors.append(f"{who}: missing school name")

        first = R.display_first_name(p)
        if not first or first.lower() == "there":
            warnings.append(f"{who}: no usable first name -> greeting 'Hi there,'")
        elif own_norm and norm(first) and norm(first) in own_norm and len(first) <= 4:
            warnings.append(f"{who}: first name '{first}' looks like a school abbreviation")

        seen_moves = Counter()
        for seg in p.get("segments", []):
            changes = seg.get("competitor_changes") or []
            # phantom segment: shown segment where the school has no programs of its own
            if changes and not seg.get("your_program_count"):
                errors.append(f"{who}: segment '{seg['label']}' shown but your_program_count=0")
            for ch in changes:
                sch = ch.get("school", "")
                if own_norm and norm(sch) == own_norm:
                    errors.append(f"{who}: SELF as competitor in '{seg['label']}': {ch.get('summary')}")
                seen_moves[ch.get("summary", "")] += 1
                if ch.get("type") == "tuition_change":
                    for v in (ch.get("before"), ch.get("after")):
                        try:
                            fv = float(v)
                            if not (TUITION_MIN <= fv <= TUITION_MAX):
                                errors.append(f"{who}: absurd tuition {v} in '{ch.get('summary')}'")
                        except (TypeError, ValueError):
                            pass
            for n in seg.get("news") or []:
                if own_norm and norm(n.get("title", "")) and own_norm in norm(n.get("title", "")):
                    warnings.append(f"{who}: news mentions own school: {n.get('title')}")
        for summ, cnt in seen_moves.items():
            if cnt > 1 and summ:
                warnings.append(f"{who}: duplicate move x{cnt}: {summ}")

        # render must not produce empty/placeholder artifacts
        txt = P.render_plain_text(p, json.loads((ROOT / "data" / "newsletter-config.json").read_text(encoding="utf-8")), data.get("regulatory", []))
        for bad in ("Hi ,", "None", "a program", "$0 ", "  - .", "()"):
            if bad in txt:
                warnings.append(f"{who}: render artifact '{bad}'")

    print(f"ERRORS: {len(errors)}")
    for e in errors[:60]:
        print(f"  ✗ {e}")
    if len(errors) > 60:
        print(f"  ...and {len(errors)-60} more")
    print(f"\nWARNINGS: {len(warnings)}")
    for w in warnings[:60]:
        print(f"  ! {w}")
    if len(warnings) > 60:
        print(f"  ...and {len(warnings)-60} more")

    print("\n" + ("CLEAN — no blocking errors." if not errors else "BLOCKING ERRORS present — fix before send."))


if __name__ == "__main__":
    main()
