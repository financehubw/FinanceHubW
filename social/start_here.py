"""Keeps a public "Start Here" playlist with the channel's three best real-footage clips (one-off, idempotent).
Logs to logs/start_here.txt."""
from __future__ import annotations

import json
import os
from pathlib import Path

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

ROOT = Path(__file__).resolve().parent.parent
TITLE = "Start Here: Money History in Real Footage"
DESC = "Three clips to start with: real footage of the moments that shaped money, in the speakers' own words."
VIDEOS = ["niYcJfFmCiI", "wQ6Ed_6ahj8", "plzfW_L_v3I"]  # Reagan 1982 debt, Reagan 1981 36 cents, gold $33 1933


def main() -> None:
    yt = build("youtube", "v3", cache_discovery=False,
               credentials=Credentials.from_authorized_user_info(json.loads(os.environ["YT_TOKEN_JSON"])))
    log = []
    pls, tok = [], None
    while True:
        r = yt.playlists().list(part="snippet", mine=True, maxResults=50, pageToken=tok).execute()
        pls += r.get("items", []); tok = r.get("nextPageToken")
        if not tok:
            break
    pl = next((p for p in pls if p["snippet"]["title"] == TITLE), None)
    if pl is None:
        pl = yt.playlists().insert(part="snippet,status", body={
            "snippet": {"title": TITLE, "description": DESC}, "status": {"privacyStatus": "public"}}).execute()
        log.append(f"created playlist {pl['id']}")
    pid = pl["id"]
    have = [i["contentDetails"]["videoId"] for i in yt.playlistItems().list(
        part="contentDetails", playlistId=pid, maxResults=50).execute().get("items", [])]
    for pos, vid in enumerate(VIDEOS):
        if vid in have:
            continue
        yt.playlistItems().insert(part="snippet", body={"snippet": {
            "playlistId": pid, "position": pos, "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute()
        log.append(f"added {vid}")
    log.append(f"playlist {pid}: https://www.youtube.com/playlist?list={pid}")
    (ROOT / "logs").mkdir(exist_ok=True)
    (ROOT / "logs" / "start_here.txt").write_text("\n".join(log) + "\n", encoding="utf-8")
    print("\n".join(log))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        (ROOT / "logs").mkdir(exist_ok=True)
        (ROOT / "logs" / "start_here.txt").write_text(f"FAILED: {str(e)[:400]}\n", encoding="utf-8")
        raise
