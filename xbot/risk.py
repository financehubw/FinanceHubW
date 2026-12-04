"""Editorial risk gate for automated finance posts (runs after the AI fact-check).

block  - never posted: advice, price targets, urgency or guarantee language.
hold   - saved to xbot/held.json for a human to approve: crypto, single stocks, breaking/unconfirmed
         stories, or a fact-check that only just passed.
post   - goes out automatically.
"""
from __future__ import annotations

import re

ADVICE = re.compile(r"\b((you|investors|traders) should (buy|sell|invest|exit|hold)|(?<!to )(?<!will )(buy|sell|grab|dump) ([\w&.-]+ ){0,2}(now|today)\b|"
                    r"time to (buy|sell|invest)|target price|price target|stop[- ]loss|multibagger|must[- ]buy|"
                    r"strong buy|accumulate on dips|book profits|go long|go short)\b", re.I)
URGENCY = re.compile(r"\b(act now|hurry|don'?t miss|last chance|before it'?s too late|guaranteed|risk[- ]free|"
                     r"sure[- ]shot|will (definitely|surely) (rise|fall|crash|soar))\b", re.I)
CRYPTO = re.compile(r"\b(bitcoin|btc|ethereum|eth|crypto(currency|currencies)?|solana|dogecoin|xrp|altcoin|memecoin|"
                    r"stablecoin|token)\b", re.I)
SINGLE_STOCK = re.compile(r"(\$[A-Z]{1,5}\b|\bNSE:\s*[A-Z]+|\bBSE:\s*\d+|\bshares? of [A-Z][\w&.-]+|"
                          r"\b[A-Z][\w&.-]+ shares? (jump|surge|soar|plunge|crash|tank|rally|slump)\w*)")
BREAKING = re.compile(r"\b(breaking|just in|developing|unconfirmed|reportedly|sources say|rumou?r)\b", re.I)


def assess(text: str, passes: int = 99, min_passes: int = 2) -> tuple[str, list[str]]:
    """Returns ("block" | "hold" | "post", reasons)."""
    reasons = []
    if ADVICE.search(text):
        reasons.append("reads like investment advice: " + ADVICE.search(text).group(0))
    if URGENCY.search(text):
        reasons.append("urgency/guarantee language: " + URGENCY.search(text).group(0))
    if reasons:
        return "block", reasons
    if CRYPTO.search(text):
        reasons.append("crypto: " + CRYPTO.search(text).group(0))
    if SINGLE_STOCK.search(text):
        reasons.append("single stock: " + SINGLE_STOCK.search(text).group(0).strip())
    if BREAKING.search(text):
        reasons.append("breaking/unconfirmed: " + BREAKING.search(text).group(0))
    if passes <= min_passes:
        reasons.append(f"fact-check only just passed ({passes} checkers)")
    return ("hold" if reasons else "post"), reasons
