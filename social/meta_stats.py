"""Views for every Short on Instagram and Facebook (YouTube is in yt_stats.py).

Reads the post ids publish.py saved in social/posted.json and asks the Graph API for each one's numbers.
Writes social/meta_stats.json: per Short {file, title, ig: {views, reach, likes, comments, shares, saved}, fb: {views}}
plus platform totals. Needs META_TOKEN (Instagram) and FB_PAGE_TOKEN or META_TOKEN + FB_PAGE_ID (Facebook)."""
from __future__ import annotations

import json
import os
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
G = "https://graph.facebook.com/v21.0"


def page_token() -> str | None:
    if os.environ.get("FB_PAGE_TOKEN"):
        return os.environ["FB_PAGE_TOKEN"]
    pid, tok = os.environ.get("FB_PAGE_ID"), os.environ.get("META_TOKEN")
    if not (pid and tok):
        return None
    return requests.get(f"{G}/{pid}", params={"fields": "access_token", "access_token": tok}, timeout=30).json().get("access_token")


def ig_numbers(mid: str, tok: str) -> dict:
    out = {}
    for metrics in ("views,reach,likes,comments,shares,saved", "plays,reach,likes,comments,shares,saved",
                    "reach,likes,comments,shares,saved"):
        r = requests.get(f"{G}/{mid}/insights", params={"metric": metrics, "access_token": tok}, timeout=30).json()
        if "data" in r:
            for m in r["data"]:
                out["views" if m["name"] == "plays" else m["name"]] = (m.get("values") or [{}])[0].get("value", 0)
            return out
    return {"error": (r.get("error") or {}).get("message", "unavailable")[:120]}


def fb_numbers(vid: str, tok: str) -> dict:
    # Facebook Reels report plays under their own metrics; plain videos use total_video_views
    rr = requests.get(f"{G}/{vid}/video_insights", params={"metric": "fb_reels_total_plays,blue_reels_play_count,post_impressions_unique",
                                                            "access_token": tok}, timeout=30).json()
    if "data" in rr and rr["data"]:
        d = {m["name"]: (m.get("values") or [{}])[0].get("value", 0) for m in rr["data"]}
        v = d.get("fb_reels_total_plays") or d.get("blue_reels_play_count") or 0
        if v:
            return {"views": v, "reach": d.get("post_impressions_unique", 0)}
    r = requests.get(f"{G}/{vid}/video_insights", params={"metric": "total_video_views,total_video_views_unique",
                                                           "access_token": tok}, timeout=30).json()
    if "data" in r:
        d = {m["name"]: (m.get("values") or [{}])[0].get("value", 0) for m in r["data"]}
        return {"views": d.get("total_video_views", 0), "viewers": d.get("total_video_views_unique", 0)}
    r2 = requests.get(f"{G}/{vid}", params={"fields": "views", "access_token": tok}, timeout=30).json()
    if "views" in r2:
        return {"views": r2["views"]}
    return {"error": (r.get("error") or {}).get("message", "unavailable")[:120]}


def main() -> None:
    posted = json.loads((ROOT / "social/posted.json").read_text())["posted"]
    ig_tok, fb_tok = os.environ.get("META_TOKEN"), page_token()
    rows, tot = [], {"ig_views": 0, "fb_views": 0}
    for p in posted[-120:]:
        res = p.get("results", {})
        row = {"file": p["file"], "title": p.get("title", ""), "posted": p.get("date")}
        if ig_tok and res.get("Instagram"):
            row["ig"] = ig_numbers(str(res["Instagram"]), ig_tok); tot["ig_views"] += row["ig"].get("views", 0) or 0
        if fb_tok and res.get("Facebook"):
            row["fb"] = fb_numbers(str(res["Facebook"]), fb_tok); tot["fb_views"] += row["fb"].get("views", 0) or 0
        rows.append(row)
    errs = [r for r in rows if "error" in r.get("ig", {}) or "error" in r.get("fb", {})]
    (ROOT / "social/meta_stats.json").write_text(json.dumps({"totals": tot, "shorts": rows}, indent=1, ensure_ascii=False))
    print(f"Instagram views: {tot['ig_views']}, Facebook views: {tot['fb_views']} across {len(rows)} Shorts; {len(errs)} with errors")
    for r in errs[:3]:
        print("  e.g.", r["file"], r.get("ig", {}).get("error") or r.get("fb", {}).get("error"))


if __name__ == "__main__":
    main()
