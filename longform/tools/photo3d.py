"""Place every archive photo of a film into a 3D set (Blender, longform/blender/hero.py photo_shot).

    python longform/tools/photo3d.py <film> <part> <parts>

People hang as framed portraits; places and buildings lie as prints on a desk or are pinned to an evidence board.
Photos come from Wikimedia Commons under free licences only; the credit is saved next to each clip."""
import importlib.util
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HDR = {"User-Agent": "FinanceHubW/1.0 (financehubw@gmail.com)"}
PEOPLE = re.compile(r"Pochkhanawala|Mehta|Gandhi|Modi|Sitharaman|Choksi|portrait|Sethia|governor", re.I)


def fetch(query, dest):
    if query.startswith("file:"):
        dest.write_bytes((ROOT / FILM / query[5:]).read_bytes())
        return "Central Bank of India, Annual Report 2019-20 (public filing to BSE/NSE)"
    skip = 0
    if "#" in query:
        query, k = query.rsplit("#", 1); skip = int(k)
    r = json.loads(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(
        {"action": "query", "generator": "search", "gsrsearch": f"{query} filetype:bitmap", "gsrnamespace": 6, "gsrlimit": 15,
         "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 2400, "format": "json"}), headers=HDR), timeout=60).read())
    for pg in sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99)):
        ii = pg["imageinfo"][0]; em = ii.get("extmetadata", {})
        lic = re.sub("<[^>]+>", "", em.get("LicenseShortName", {}).get("value", ""))
        if not re.search(r"public domain|PD|CC0|CC BY", lic, re.I) or ii.get("width", 0) < 700:
            continue
        if skip:
            skip -= 1; continue
        dest.write_bytes(urllib.request.urlopen(urllib.request.Request(ii.get("thumburl") or ii["url"], headers=HDR), timeout=120).read())
        artist = re.sub("<[^>]+>", "", em.get("Artist", {}).get("value", "unknown"))[:80].strip()
        return f"{pg['title'].removeprefix('File:')} by {artist} ({lic}), Wikimedia Commons"
    return None


FILM = ""


def main(film, part, parts):
    global FILM
    FILM = film
    spec = importlib.util.spec_from_file_location("script", ROOT / film / "script.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    out = Path("photo3d"); out.mkdir(exist_ok=True)
    items = sorted(mod.PHOTOS.items())[part::parts]
    for k, (i, q) in enumerate(items):
        jpg = out / f"{i:03}.jpg"
        try:
            credit = fetch(q, jpg)
        except Exception as e:
            print("fetch failed", i, q, e); continue
        if not credit:
            print("no photo", i, q); continue
        style = "desk" if q.startswith("file:") else "frame" if PEOPLE.search(q) else ("desk" if (i + k) % 2 == 0 else "board")
        fr = out / f"f{i:03}"; fr.mkdir(exist_ok=True)
        env = dict(os.environ, PHOTO=str(jpg), STYLE=style)
        subprocess.run([sys.executable, str(ROOT / "blender" / "hero.py"), "photo_shot", str(fr), "200", "16", str(i % 2)],
                       check=True, env=env)
        slug = re.sub(r"[^a-z0-9]+", "_", q.lower()).strip("_")[:60]
        mp4 = out / f"photo_{film}_{slug}.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "12.5", "-pattern_type", "glob", "-i", f"{fr}/photo_shot_{i % 2}_*.png",
                        "-vf", "minterpolate=fps=25:mi_mode=mci:mc_mode=aobmc:vsbmc=1,scale=1920:1080:flags=lanczos,format=yuv420p",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "18", str(mp4)], check=True)
        (out / f"photo_{film}_{slug}.json").write_text(json.dumps({"credit": credit, "query": q, "style": style}))
        print("done", i, style, credit, flush=True)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
