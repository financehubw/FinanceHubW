"""Posts the day's top story to X through Typefully (official X partner, free plan = 10 posts/month).

Runs every 3rd day. Skips if the month's quota is used up or the story was already posted.
Needs TYPEFULLY_API_KEY (and optionally TYPEFULLY_SOCIAL_SET, default 347703).
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
FEED = ROOT / "site" / "tweets.json"
LOG = ROOT / "social" / "typefully_posted.json"
API = "https://api.typefully.com/v2"
SET = os.environ.get("TYPEFULLY_SOCIAL_SET") or "347703"


def xlen(s: str) -> int:
    return sum(2 if ord(c) > 0x10FF else 1 for c in s)


def fit(text: str) -> str:
    lines = [l for l in text.split("\n") if not re.match(r"\s*https?://", l)]
    t = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    t = re.sub(r"\s*\([^)]{20,}\)", "", t)
    while xlen(t) > 275:
        t = t[:-2].rstrip() + "…" if not t.endswith("…") else t[:-3].rstrip() + "…"
    return t


REPO = os.environ.get("GITHUB_REPOSITORY", "financehubw/FinanceHubW")


def best_short(done: set[str]) -> dict | None:
    """The Short most likely to travel on X: real-footage clips first (they get ~10x the views), then the most-viewed
    recent Short on YouTube. Only Shorts posted in the last 4 days and not yet sent to X."""
    posted = json.loads((ROOT / "social/posted.json").read_text())["posted"]
    try:
        views = {v["file"]: v["views"] for v in json.loads((ROOT / "social/yt_stats.json").read_text())["videos"]}
    except Exception:  # noqa: BLE001
        views = {}
    now = dt.datetime.utcnow()
    fresh = [p for p in posted if "short:" + p["file"] not in done and p.get("results", {}).get("YouTube")
             and now - dt.datetime.strptime(p["date"], "%Y-%m-%dT%H:%M:%SZ") < dt.timedelta(days=4)]
    if not fresh:
        return None
    return max(fresh, key=lambda p: (p["file"].startswith("clip_") * 10_000 + views.get(p["file"], 0), p["date"]))


def video_bytes(name: str) -> bytes | None:
    f = ROOT / "site/media/shorts" / name
    if f.exists():
        return f.read_bytes()
    r = requests.get(f"https://github.com/{REPO}/releases/download/shorts/{name}", timeout=120)
    return r.content if r.ok and len(r.content) > 100_000 else None


def upload_video(h: dict, name: str, data: bytes) -> str | None:
    """Typefully media upload: presigned PUT, then wait until it's processed."""
    import time
    r = requests.post(f"{API}/social-sets/{SET}/media/upload", headers=h, timeout=60, json={"file_name": name}).json()
    mid, url = r.get("media_id"), r.get("upload_url")
    if not (mid and url):
        print("Typefully media upload refused:", r); return None
    requests.put(url, data=data, timeout=300).raise_for_status()      # raw bytes only: extra headers break the signature
    for _ in range(40):
        st = requests.get(f"{API}/social-sets/{SET}/media/{mid}", headers=h, timeout=30).json()
        if st.get("status") in ("ready", "completed", "processed"):
            return mid
        if st.get("status") == "failed":
            print("Typefully media failed:", st); return None
        time.sleep(6)
    print("Typefully media still processing; giving up this run"); return None


def short_text(p: dict) -> str:
    q = json.loads((ROOT / "social/queue.json").read_text())["items"]
    item = next((i for i in q if i["file"] == p["file"]), {})
    first = (item.get("caption") or p.get("title", "")).split("\n")[0].strip()
    t = p.get("title", first)
    body = t if t.endswith(("?", ".", "!")) else t + "."
    src = next((l for l in (item.get("caption") or "").split("\n") if l.startswith("Footage:")), "")
    text = body + ("\n\n" + re.sub(r"\s*https?://\S+", "", src).strip() if src else "")
    return fit(text)


def main() -> None:
    key = os.environ.get("TYPEFULLY_API_KEY")
    if not key:
        sys.exit("TYPEFULLY_API_KEY not set")
    h = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    info = requests.get(f"{API}/social-sets/{SET}", headers=h, timeout=30).json()
    left = (info.get("publishing_quota") or {}).get("remaining")
    if left is not None and left <= 0:
        print("Typefully: monthly quota used up"); return
    log = json.loads(LOG.read_text()) if LOG.exists() else {"posted": []}
    done = {e["id"] for e in log["posted"]}
    if log["posted"] and not os.environ.get("FORCE"):   # 10 free posts a month: one every ~3 days
        last = dt.datetime.fromisoformat(log["posted"][-1]["t"])
        if dt.datetime.utcnow() - last < dt.timedelta(hours=70):
            print("Typefully: last X post was under 3 days ago; waiting"); return
    # Native video travels much further on X than a text post with a link: spend the free posts on the best Short.
    sh = best_short(done)
    if sh and not os.environ.get("TEXT_ONLY"):
        data = video_bytes(sh["file"])
        text = short_text(sh)
        if os.environ.get("DRY_RUN"):
            print("would post video:", sh["file"], "\n" + text); return
        mid = upload_video(h, sh["file"], data) if data else None
        if mid:
            r = requests.post(f"{API}/social-sets/{SET}/drafts", headers=h, timeout=60, json={
                "platforms": {"x": {"enabled": True, "posts": [{"text": text, "media_ids": [mid]}]}}, "publish_at": "now"}).json()
            print("Typefully video:", {k: r.get(k) for k in ("id", "status", "publish_state")} if isinstance(r, dict) else r)
            if isinstance(r, dict) and r.get("id"):
                log["posted"].append({"id": "short:" + sh["file"], "draft": r["id"], "t": dt.datetime.utcnow().isoformat()})
                LOG.write_text(json.dumps(log, indent=1), encoding="utf-8")
                return
        print("video post not possible this run; falling back to the top news story")
    now = dt.datetime.utcnow()
    posts = [p for p in json.loads(FEED.read_text())["posts"]
             if "📍" in p["text"] and p["id"] not in done
             and now - dt.datetime.strptime(p["date"], "%Y-%m-%dT%H:%M:%SZ") < dt.timedelta(hours=24)]
    score = lambda p: ("BREAKING" in p["text"]) * 3 + ("✅" in p["text"]) * 2 + ("Official" in p["text"])
    if not posts:
        print("Typefully: no fresh story"); return
    best = max(posts, key=score)
    text = fit(best["text"])
    if os.environ.get("DRY_RUN"):
        print("would post:\n" + text); return
    r = requests.post(f"{API}/social-sets/{SET}/drafts", headers=h, timeout=60, json={
        "platforms": {"x": {"enabled": True, "posts": [{"text": text}]}}, "publish_at": "now"}).json()
    print("Typefully:", {k: r.get(k) for k in ("id", "status", "publish_state")} if isinstance(r, dict) else r)
    if isinstance(r, dict) and r.get("id"):
        log["posted"].append({"id": best["id"], "draft": r["id"], "t": now.isoformat()})
        LOG.write_text(json.dumps(log, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
