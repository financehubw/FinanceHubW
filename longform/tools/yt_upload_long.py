"""Upload a rendered documentary from the `longform` release to YouTube, once.
Checks the channel's recent uploads for the same title first; records the id in longform/<name>/yt_posted.json."""
import json, os, sys, pathlib
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

name, title = sys.argv[1], sys.argv[2]
d = pathlib.Path("dl")
rec = pathlib.Path(f"longform/{name}/yt_posted.json")
if rec.exists():
    print("already recorded:", rec.read_text()); sys.exit(0)
yt = build("youtube", "v3", credentials=Credentials.from_authorized_user_info(json.loads(os.environ["YT_TOKEN_JSON"])), cache_discovery=False)
up = yt.channels().list(part="contentDetails", mine=True).execute()["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
for v in yt.playlistItems().list(part="snippet", playlistId=up, maxResults=50).execute().get("items", []):
    if v["snippet"]["title"].strip() == title.strip():
        vid = v["snippet"]["resourceId"]["videoId"]; print("already on YouTube:", vid)
        rec.write_text(json.dumps({"id": vid, "url": f"https://youtu.be/{vid}", "note": "found existing"})); sys.exit(0)
desc = (d / f"{name}_description.txt").read_text().split("\n", 2)[2]
if "Photos:" in desc:
    i, j = desc.index("Footage:") if "Footage:" in desc else desc.index("Photos:"), desc.index("This video is for education")
    desc = desc[:i] + f"Footage and photo credits (Pexels, Pixabay, Wikimedia Commons, Internet Archive, Poly Haven): https://github.com/financehubw/FinanceHubW/blob/main/longform/{name}/CREDITS.md\n" + desc[j:]
pen = [l for l in desc.splitlines() if l.startswith("RBI penalty, ")]
if pen:
    desc = desc.replace(pen[0], f"RBI penalty orders 2020-2026 (5 links): https://github.com/financehubw/FinanceHubW/blob/main/longform/{name}/CREDITS.md")
    for l in pen[1:]: desc = desc.replace(l + "\n", "")
desc = desc.replace("/amp/article/", "/article/").replace("/news/amp/", "/news/")
assert len(desc.encode()) <= 5000, len(desc.encode())
desc = desc.replace("This video is for education", "Narration: AI voice. This video is for education")
body = {"snippet": {"title": title, "description": desc, "categoryId": "27", "defaultLanguage": "en", "defaultAudioLanguage": "en",
                    "tags": ["Central Bank of India", "Indian banking", "RBI", "PCA", "NPA", "bank fraud", "documentary", "Indian economy"]},
        "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}}
r = yt.videos().insert(part="snippet,status", body=body, media_body=MediaFileUpload(str(d / f"{name}.mp4"), chunksize=50 * 1024 * 1024, resumable=True))
resp = None
while resp is None:
    st, resp = r.next_chunk()
    if st: print(f"  {int(st.progress() * 100)}%")
vid = resp["id"]; print("uploaded:", vid)
rec.write_text(json.dumps({"id": vid, "url": f"https://youtu.be/{vid}", "title": title}))
try:
    yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(d / f"{name}_thumb.jpg"), mimetype="image/jpeg")).execute(); print("thumbnail set")
except Exception as e: print("thumbnail failed:", e)
try:
    yt.captions().insert(part="snippet", body={"snippet": {"videoId": vid, "language": "en", "name": "English"}},
                         media_body=MediaFileUpload(str(d / f"{name}.srt"), mimetype="application/octet-stream")).execute(); print("captions set")
except Exception as e: print("captions failed:", e)
