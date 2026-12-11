"""Applies social/retitles.json to the channel's own videos (title only) and logs the result to logs/retitle.txt."""
from __future__ import annotations

import datetime as dt
import json
import os
from pathlib import Path

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    want = json.loads((ROOT / "social" / "retitles.json").read_text(encoding="utf-8"))["titles"]
    yt = build("youtube", "v3", cache_discovery=False,
               credentials=Credentials.from_authorized_user_info(json.loads(os.environ["YT_TOKEN_JSON"])))
    lines = [f"run {dt.datetime.now(dt.timezone.utc).isoformat(timespec='minutes')}"]
    items = yt.videos().list(part="snippet", id=",".join(want)).execute().get("items", [])
    for v in items:
        vid, sn, new = v["id"], v["snippet"], want[v["id"]][:100]
        if sn.get("title") == new:
            lines.append(f"{vid} already: {new}")
            continue
        body = {"id": vid, "snippet": {"title": new, "categoryId": sn.get("categoryId", "27"),
                                       "description": sn.get("description", ""), "tags": sn.get("tags", []),
                                       **({"defaultLanguage": sn["defaultLanguage"]} if sn.get("defaultLanguage") else {})}}
        try:
            yt.videos().update(part="snippet", body=body).execute()
            lines.append(f"{vid} updated: {sn.get('title')} -> {new}")
        except Exception as e:  # noqa: BLE001
            lines.append(f"{vid} FAILED: {str(e)[:200]}")
    for vid in set(want) - {v["id"] for v in items}:
        lines.append(f"{vid} not found")
    out = ROOT / "logs" / "retitle.txt"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
