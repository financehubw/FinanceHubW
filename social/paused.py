"""Series switch: social/paused_series.json lists series that should not be posted right now (reversible).

Mirrors yt_extras.series_of without importing it (that module loads fonts). Real-footage clips, Fed Watch,
Money Truth, India and true money stories never fall into a paused bucket unless named in the file.
"""
from __future__ import annotations

import json
from pathlib import Path

CONF = Path(__file__).resolve().parent / "paused_series.json"


def paused() -> set[str]:
    try:
        return set(json.loads(CONF.read_text(encoding="utf-8")).get("paused", []))
    except (FileNotFoundError, json.JSONDecodeError):
        return set()


def series(item: dict) -> str:
    f, t, tag = item.get("file", ""), item.get("title", ""), item.get("thumb_tag", "")
    if item.get("series"):
        return item["series"]
    if item.get("format") in ("clip", "campaign", "micro") or f.startswith(("clip_", "loop_")) or item.get("loop"):
        return "Money History, in Real Footage" if f.startswith("clip_") else item.get("format", "other")
    if "Money Stories" in t or tag in ("TRUE STORY", "SECRET MILLIONAIRE", "DOT-COM CRASH", "2008 CRASH"):
        return "Money Stories"
    if "Compound Interest" in t or f.startswith("compound_"):
        return "Compound Interest, Explained"
    if f.startswith("mistakes_") or "mistake" in t.lower():
        return "Money Mistakes"
    if f.startswith(("whatif_", "monthly_")) or "now worth this" in t:
        return "What If You Invested?"
    if f.startswith(("vs_", "race_", "top5_", "realestate_")):
        return "Head to Head"
    if f.startswith("news_"):
        return "Today's Money News"
    return "Money Basics"


def is_paused(item: dict) -> bool:
    return series(item) in paused()
