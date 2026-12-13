"""Documentary editor: real footage under hand-built motion graphics, like a human-cut faceless channel.

    python longform/edit.py cboi

Footage: Pexels videos (free licence, needs the PEXELS_API_KEY secret) for modern B-roll, and public-domain films
from archive.org for history. Graphics, all drawn here: kinetic headlines, paper documents with highlighter sweeps
and rubber stamps, animated maps with routes drawing in, number counters, growing bar charts and timelines.
Look: newsroom black, off-white paper and deep red, Oswald / Inter / Courier Prime type.
"""
from __future__ import annotations

import asyncio
import importlib.util
import json
import shutil
import math
import os
import random
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import render as R  # noqa: E402  (voice, subtitles helpers)

W, H, FPS = 1920, 1080, 25
INK, PAPER, RED, GREY, WHITE = (14, 14, 16), (236, 231, 219), (196, 28, 36), (125, 125, 130), (250, 250, 248)
FD = HERE / "fonts"
_F: dict = {}
SYM = set("₹→≈")


def font(kind: str, size: int):
    key = (kind, size)
    if key not in _F:
        if kind in ("head", "head_m"):
            f = ImageFont.truetype(str(FD / "Oswald[wght].ttf"), size)
            f.set_variation_by_name("Bold" if kind == "head" else "Medium")
        elif kind in ("body", "body_b"):
            f = ImageFont.truetype(str(FD / "Inter[opsz,wght].ttf"), size)
            f.set_variation_by_name("SemiBold" if kind == "body_b" else "Regular")
        elif kind in ("serif", "serif_b"):
            f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/" + ("DejaVuSerif-Bold.ttf" if kind == "serif_b" else "DejaVuSerif.ttf"), size)
        elif kind == "type":
            f = ImageFont.truetype(str(FD / "CourierPrime-Regular.ttf"), size)
        elif kind == "type_b":
            f = ImageFont.truetype(str(FD / "CourierPrime-Bold.ttf"), size)
        else:
            f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)
        _F[key] = f
    return _F[key]


def runs(s):
    cur, sym = "", None
    for ch in s:
        k = ch in SYM
        if sym is not None and k != sym:
            yield cur, sym; cur = ""
        cur += ch; sym = k
    if cur:
        yield cur, bool(sym)


def tw(d, s, f):
    fb = font("sym", f.size)
    return sum(d.textlength(r, font=fb if k else f) for r, k in runs(s))


def put(d, xy, s, f, fill, center=False):
    x, y = xy
    if center:
        x -= tw(d, s, f) / 2
    fb = font("sym", int(f.size * 0.86))
    for r, k in runs(s):
        ff = fb if k else f
        yy = y + (f.getbbox("0")[3] - ff.getbbox("₹")[3]) if k else y
        d.text((x, yy), r, font=ff, fill=fill)
        x += d.textlength(r, font=ff)


def wrap(d, s, f, width):
    out, cur = [], ""
    for w in s.split():
        t = (cur + " " + w).strip()
        if tw(d, t, f) <= width or not cur:
            cur = t
        else:
            out.append(cur); cur = w
    return out + ([cur] if cur else [])


def ease(t):
    t = min(1.0, max(0.0, t)); return 1 - (1 - t) ** 3


def ease_back(t):
    t = min(1.0, max(0.0, t)); c = 1.7
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def rgba(w=W, h=H):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)


def arr(im):
    return np.asarray(im).astype(np.float32) / 255


def comp(frame, ov, a=1.0, dx=0, dy=0):
    """Alpha-composite an RGBA float layer onto the frame, shifted by (dx, dy)."""
    if a <= 0:
        return frame
    if dx or dy:
        ov = np.roll(ov, (int(dy), int(dx)), axis=(0, 1))
        if dy > 0: ov[:int(dy)] = 0
        if dy < 0: ov[int(dy):] = 0
        if dx > 0: ov[:, :int(dx)] = 0
        if dx < 0: ov[:, int(dx):] = 0
    al = ov[..., 3:] * a
    return frame * (1 - al) + ov[..., :3] * 255 * al


# ------------------------------------------------------------------ footage
def pexels(query: str, dest: Path) -> Path | None:
    key = os.environ.get("PEXELS_API_KEY")
    if not key:
        return None
    try:
        req = urllib.request.Request("https://api.pexels.com/videos/search?" + urllib.parse.urlencode(
            {"query": query, "orientation": "landscape", "size": "medium", "per_page": 8}), headers={"Authorization": key})
        vids = json.loads(urllib.request.urlopen(req, timeout=60).read())["videos"]
        random.Random(query).shuffle(vids)
        words = {w for w in re.findall(r"[a-z]+", query.lower()) if len(w) > 3}
        for v in vids:
            slug = (v.get("url") or "").lower().replace("-", " ")
            if any(b in slug for b in BAD_TAGS + ("note", "notes", "piano", "sheet")) or (words and not any(w in slug for w in words)):
                continue
            files = [f for f in v["video_files"] if (f.get("width") or 0) >= 1280 and f.get("file_type") == "video/mp4"]
            if not files or v.get("duration", 0) < 5:
                continue
            f = min(files, key=lambda f: abs(f["width"] - 1920))
            dest.write_bytes(urllib.request.urlopen(f["link"], timeout=180).read())
            return dest
    except Exception as e:
        print("  pexels failed:", query, e)
    return None


def pixabay(query: str, dest: Path) -> Path | None:
    key = os.environ.get("PIXABAY_API_KEY")
    if not key:
        return None
    try:
        u = "https://pixabay.com/api/videos/?" + urllib.parse.urlencode(
            {"key": key, "q": query[:90], "per_page": 10, "safesearch": "true"})
        ua = {"User-Agent": "Mozilla/5.0 (FinanceHubW documentary bot)"}
        hits = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=ua), timeout=60).read()).get("hits", [])
        random.Random(query).shuffle(hits)
        words = {w for w in re.findall(r"[a-z]+", query.lower()) if len(w) > 3}
        for h in hits:
            tags = h.get("tags", "").lower()
            if any(b in tags for b in BAD_TAGS) or (words and not any(w in tags for w in words)):
                continue
            v = h["videos"].get("large") or {}
            if not v.get("url") or (v.get("width") or 0) < 1280:
                v = h["videos"].get("medium") or {}
            if v.get("url") and (v.get("width") or 0) >= 1280 and h.get("duration", 0) >= 5:
                dest.write_bytes(urllib.request.urlopen(urllib.request.Request(v["url"], headers=ua), timeout=180).read())
                return dest
    except Exception as e:
        print("  pixabay failed:", query, e)
    return None


def commons_video(query: str, dest: Path) -> Path | None:
    """Free-licence video from Wikimedia Commons (no key needed), converted to mp4."""
    try:
        hdr = {"User-Agent": "FinanceHubW/1.0 (financehubw@gmail.com)"}
        r = json.loads(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(
            {"action": "query", "generator": "search", "gsrsearch": f"{query} filetype:video", "gsrnamespace": 6,
             "gsrlimit": 15, "prop": "imageinfo", "iiprop": "url|extmetadata|size", "format": "json"}), headers=hdr),
            timeout=60).read())
        for pg in sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99)):
            ii = pg["imageinfo"][0]; em = ii.get("extmetadata", {})
            lic = re.sub("<[^>]+>", "", em.get("LicenseShortName", {}).get("value", ""))
            if not re.search(r"public domain|PD|CC0|CC BY", lic, re.I) or ii.get("size", 0) > 3e8 or ii.get("width", 0) < 640:
                continue
            raw = dest.with_suffix(".src")
            raw.write_bytes(urllib.request.urlopen(urllib.request.Request(ii["url"], headers=hdr), timeout=300).read())
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-t", "60", "-an", "-c:v", "libx264",
                            "-preset", "veryfast", str(dest)], check=True)
            raw.unlink(missing_ok=True)
            artist = re.sub("<[^>]+>", "", em.get("Artist", {}).get("value", "unknown"))[:80].strip()
            CREDITS.append(f"{pg['title'].removeprefix('File:')} by {artist} ({lic}), Wikimedia Commons")
            return dest
    except Exception as e:
        print("  commons video failed:", query, e)
    return None


def archive(query: str, dest: Path) -> Path | None:
    """A public-domain film from archive.org (licence checked), first 400 MB-or-smaller mp4."""
    try:
        q = f"({query}) AND mediatype:movies AND licenseurl:(*publicdomain*)"
        u = "https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(
            {"q": q, "fl[]": "identifier", "rows": 10, "output": "json", "sort[]": "downloads desc"})
        docs = json.loads(urllib.request.urlopen(u, timeout=60).read())["response"]["docs"]
        for d in docs:
            meta = json.loads(urllib.request.urlopen(f"https://archive.org/metadata/{d['identifier']}", timeout=60).read())
            files = [f for f in meta.get("files", []) if f["name"].lower().endswith(".mp4") and int(f.get("size", 0) or 0) < 4e8]
            if not files:
                continue
            f = min(files, key=lambda f: int(f.get("size", 0) or 0))
            url = f"https://archive.org/download/{d['identifier']}/{urllib.parse.quote(f['name'])}"
            dest.write_bytes(urllib.request.urlopen(url, timeout=300).read())
            print("  archive film:", d["identifier"])
            return dest
    except Exception as e:
        print("  archive failed:", query, e)
    return None


CREDITS: list = []


def commons_photo(query: str, dest: Path) -> Path | None:
    if query.startswith("file:"):                    # a public document page kept in the repo (annual report, filing)
        img = HERE / FILM["name"] / query[5:]
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(img), "-t", "12", "-vf",
                        f"scale={W - 160}:{H - 120}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x101012,"
                        "format=yuv420p", "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", str(dest)], check=True)
        return dest
    """A free-licence photo from Wikimedia Commons, turned into a 12 s slow-zoom clip; credit is recorded.
    "query#k" takes the k-th usable result, so two scenes on the same subject get different pictures."""
    skip = 0
    if "#" in query:
        query, k = query.rsplit("#", 1); skip = int(k)
    try:
        api = "https://commons.wikimedia.org/w/api.php?"
        hdr = {"User-Agent": "FinanceHubW/1.0 (financehubw@gmail.com)"}
        r = json.loads(urllib.request.urlopen(urllib.request.Request(api + urllib.parse.urlencode(
            {"action": "query", "generator": "search", "gsrsearch": f"{query} filetype:bitmap", "gsrnamespace": 6,
             "gsrlimit": 15, "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 2400,
             "format": "json"}), headers=hdr), timeout=60).read())
        pages = sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
        for pg in pages:
            ii = pg["imageinfo"][0]; em = ii.get("extmetadata", {})
            lic = re.sub("<[^>]+>", "", em.get("LicenseShortName", {}).get("value", ""))
            if not re.search(r"public domain|PD|CC0|CC BY", lic, re.I) or ii.get("width", 0) < 700:
                continue
            if skip:
                skip -= 1; continue
            img = dest.with_suffix(".jpg")
            img.write_bytes(urllib.request.urlopen(urllib.request.Request(ii.get("thumburl") or ii["url"], headers=hdr),
                                                   timeout=120).read())
            artist = re.sub("<[^>]+>", "", em.get("Artist", {}).get("value", "unknown"))[:80].strip()
            CREDITS.append(f"{pg['title'].removeprefix('File:')} by {artist} ({lic}), Wikimedia Commons")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(img), "-t", "12", "-vf",
                            f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x101012,"
                            "format=yuv420p", "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", str(dest)], check=True)
            return dest
    except Exception as e:
        print("  commons failed:", query, e)
    return None


# Procedural 3D shots (Blender, longform/blender/shots.py) for scenes no footage source could fill.
SHOT_FOR = [("coin", "coins"), ("rupee", "notes"), ("money", "notes_fall"), ("vault", "vault"), ("bank", "bank"),
            ("reserve bank", "bank"), ("graph", "bars"), ("chart", "bars"), ("stock", "bars"), ("file", "archive"),
            ("document", "archive"), ("archive", "archive"), ("library", "archive"), ("court", "gavel"),
            ("judge", "gavel"), ("gavel", "gavel"), ("prison", "lock"), ("lock", "lock"), ("tape", "lock"),
            ("alarm", "lock"), ("city", "skyline"), ("building", "skyline"), ("mumbai", "skyline"),
            ("london", "skyline"), ("night", "skyline"), ("scale", "scales"), ("justice", "scales")]
DEFAULT_3D = ["notes", "archive", "coins", "skyline", "vault", "bank", "scales", "bars", "notes_fall", "gavel", "lock"]


def shot3d(i: int, query: str, dest: Path) -> Path | None:
    q = query.lower()
    name = next((s for k, s in SHOT_FOR if k in q), DEFAULT_3D[i % len(DEFAULT_3D)])
    repo = os.environ.get("GITHUB_REPOSITORY", "financehubw/FinanceHubW")
    try:
        data = urllib.request.urlopen(f"https://github.com/{repo}/releases/download/broll3d/{name}.mp4", timeout=120).read()
        if len(data) > 50_000:
            dest.write_bytes(data); print("  3d shot:", i, name); return dest
    except Exception as e:
        print("  3d shot missing:", name, e)
    return None


BAD_TAGS = ("green screen", "greenscreen", "chroma", "music", "musical", "cartoon", "animation", "loop background",
            "green background", "keying", "piano", "melody")


def ok_clip(p: Path) -> bool:
    """Reject green-screen / blank stock clips: sample frames and check for a dominant chroma green."""
    try:
        n = max(probe_len(str(p)), 1.0)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-vf", f"fps={8 / n:.4f},scale=64:36", "-frames:v", "8",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, timeout=120).stdout
        a = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(int)
        fr = a.reshape(-1, 64 * 36, 3)
        g = ((fr[..., 1] > 110) & (fr[..., 1] > fr[..., 0] + 40) & (fr[..., 1] > fr[..., 2] + 40)).mean(axis=1)
        return len(a) > 0 and g.max() < 0.15 and a.std() > 8
    except Exception:
        return False


def hero_shot(name: str, dest: Path) -> Path | None:
    """A story-specific 3D shot from longform/blender/hero.py (rendered by the 3D B-roll workflow)."""
    repo = os.environ.get("GITHUB_REPOSITORY", "financehubw/FinanceHubW")
    local = Path(__file__).parent / "hero" / f"hero_{name}.mp4"   # shots rendered on the laptop, committed directly
    if local.exists():
        dest.write_bytes(local.read_bytes()); print("  3d hero (repo):", name); return dest
    try:
        data = urllib.request.urlopen(f"https://github.com/{repo}/releases/download/broll3d/hero_{name}.mp4", timeout=120).read()
        if len(data) > 50_000:
            dest.write_bytes(data); print("  3d hero:", name); return dest
    except Exception as e:
        print("  3d hero missing:", name, e)
    return None


FILM = {"name": ""}

# One cinematic grade over every shot so 3D, photos, archive film and graphics read as one film:
# lifted blacks and gentle S-curve, warm highlights / cool shadows, soft halation, fine 35mm-style grain, light vignette.
GRADE = ("format=gbrp,curves=r='0/0.012 0.25/0.235 0.5/0.51 0.75/0.775 1/0.985':g='0/0.012 0.25/0.235 0.5/0.5 0.75/0.765 1/0.975':"
         "b='0/0.02 0.25/0.245 0.5/0.495 0.75/0.75 1/0.95',"
         "split[g0][g1];[g1]gblur=sigma=14,curves=all='0/0 0.7/0 1/0.35'[h];[g0][h]blend=all_mode=screen:all_opacity=0.3,"
         "vignette=angle=PI/6:mode=forward,"
         "noise=c0s=6:c0f=t+u:c1s=6:c1f=t+u:c2s=6:c2f=t+u,unsharp=5:5:0.3,format=yuv420p")

# The 2015 hinge (script.HINGE): before it the bank is a story (warm brass), after it a case file (grey-green).
WARM = "colorbalance=rs=.04:gs=.01:bs=-.05:rh=.05:bh=-.04,eq=saturation=1.05,"
COLD = "colorbalance=rs=-.03:gs=.02:bs=.03:rh=-.03:gh=.02,eq=saturation=0.8,"


def photo_slug(query: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", query.lower()).strip("_")[:60]


def photo3d(i: int, dest: Path, query: str = "") -> Path | None:
    """The scene's archive photo already placed in a 3D set (longform/tools/photo3d.py, `broll3d` release),
    looked up by what the photo is, so adding or moving scenes never puts a photo on the wrong scene."""
    repo = os.environ.get("GITHUB_REPOSITORY", "financehubw/FinanceHubW")
    base = f"https://github.com/{repo}/releases/download/broll3d/photo_{FILM['name']}_{photo_slug(query)}"
    try:
        data = urllib.request.urlopen(base + ".mp4", timeout=120).read()
        if len(data) > 50_000:
            dest.write_bytes(data)
            cr = json.loads(urllib.request.urlopen(base + ".json", timeout=60).read())["credit"]
            CREDITS.append(cr); print("  3d photo:", i); return dest
    except Exception as e:
        print("  3d photo missing:", i, e)
    return None


import threading
_AV_LOCK: dict = {}


def av_file(key: str, spec: dict, work: Path) -> Path | None:
    """A named archival source for the whole film (script AV): a public-domain or credited film, downloaded once
    and kept with its sound, so scenes can cut exact moments from it (CLIPS) and play real soundbites (BITES).
    spec: {"archive": identifier, "file": name} | {"commons": "File title.webm"} | {"local": "path in film folder"},
    plus "credit"."""
    dest = work / f"av_{key}.mp4"
    lock = _AV_LOCK.setdefault(key, threading.Lock())
    with lock:
        if dest.exists() and dest.stat().st_size > 100_000:
            return dest
        hdr = {"User-Agent": "FinanceHubW/1.0 (documentary; financehubw@gmail.com)"}
        raw = work / f"av_{key}.src"
        try:
            if "local" in spec:
                raw = HERE / FILM["name"] / spec["local"]
            else:
                if "archive" in spec:
                    meta = json.loads(urllib.request.urlopen(urllib.request.Request(
                        f"https://archive.org/metadata/{spec['archive']}", headers=hdr), timeout=60).read())
                    files = [f for f in meta.get("files", []) if f["name"].lower().endswith((".mp4", ".mpeg", ".mpg", ".ogv"))]
                    f = next((f for f in files if f["name"] == spec.get("file")), None) or max(
                        (f for f in files if int(f.get("size", 0) or 0) < 1.5e9), key=lambda f: int(f.get("size", 0) or 0))
                    url = f"https://archive.org/download/{spec['archive']}/{urllib.parse.quote(f['name'])}"
                else:
                    r = json.loads(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(
                        {"action": "query", "titles": "File:" + spec["commons"].removeprefix("File:"), "prop": "imageinfo",
                         "iiprop": "url", "format": "json"}), headers=hdr), timeout=60).read())
                    url = next(iter(r["query"]["pages"].values()))["imageinfo"][0]["url"]
                for attempt in range(4):
                    try:
                        with urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=600) as resp, open(raw, "wb") as o:
                            shutil.copyfileobj(resp, o, 1 << 20)
                        break
                    except Exception as e:
                        print("  av retry", key, e)
            # one even, constant-frame-rate H.264 file with sound, so exact seeks land where the transcript says
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-vf", f"scale=-2:'min(1080,ih)',fps={FPS}",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-b:a", "192k",
                            "-ar", "48000", str(dest)], check=True)
            if raw.suffix == ".src":
                raw.unlink(missing_ok=True)
            print("  av source:", key, flush=True)
            return dest
        except Exception as e:
            print("  av source failed:", key, e, flush=True)
            return None


def get_footage(i: int, query: str, work: Path, photo: str | None = None, hero: str | None = None,
                av: tuple | None = None) -> str | None:
    if av:                                   # (key, spec): an exact moment of a named archival source
        got = av_file(av[0], av[1], work)
        if got:
            if av[1].get("credit") and av[1]["credit"] not in CREDITS:
                CREDITS.append(av[1]["credit"])
            return str(got)
    # Key the cached clip by what it shows, so changing a scene's hero/photo/query never reuses a stale clip.
    import hashlib
    key = hashlib.md5(f"{hero}|{photo}|{query}".encode()).hexdigest()[:8]
    dest = work / f"{i:03}_{key}_clip.mp4"
    if photo and not dest.exists():
        if photo3d(i, dest, photo):
            return str(dest)
    if hero and not photo:
        if dest.exists() and dest.stat().st_size > 50_000:
            return str(dest)
        got = hero_shot(hero, dest)
        if got:
            return str(got)
    if photo and not dest.exists():
        got = commons_photo(photo, dest)
        if got:
            return str(got)
    if dest.exists() and dest.stat().st_size > 50_000:
        if ok_clip(dest):
            return str(dest)
        print("  rejected cached clip:", i, query); dest.unlink()
    if query.startswith("archive:"):
        q = query[8:]; mq = re.sub(r"\b1\d{3}s?\b", "", q)
        tries = [lambda: archive(q, dest), lambda: commons_video(q, dest), lambda: pixabay(mq, dest), lambda: pexels(mq, dest)]
    else:
        tries = [lambda: pexels(query, dest), lambda: pixabay(query, dest), lambda: commons_video(query, dest)]
    got = None
    for t in tries + [lambda: shot3d(i, query, dest)]:
        got = t()
        if got and ok_clip(dest):
            break
        if got:
            print("  rejected clip (green screen / blank):", i, query)
            dest.unlink(missing_ok=True); got = None
    return str(got) if got else None


def probe_len(p):
    try:
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                    capture_output=True, text=True).stdout.strip())
    except ValueError:
        return 0.0


def footage_frames(clip: str | None, dur: float, seed: int, archive_look: bool, cstart: float | None = None,
                   fit: bool = False):
    """Yield graded 1920x1080 float frames of the clip (looped), or of a moving paper/ink texture if none.
    cstart: an exact start second (a soundbite or a chosen moment). fit: keep the whole 4:3 frame (a speaker's head
    is never cropped), with a blurred copy of the picture filling the sides."""
    n = int(dur * FPS) + 1
    if clip:
        L = probe_len(clip)
        start = cstart if cstart is not None else (random.Random(seed).uniform(0, max(0.0, L - dur - 1)) if L > dur + 2 else 0)
        grade = "eq=saturation=0.0:contrast=1.15" if archive_look else "eq=saturation=0.72:contrast=1.08:brightness=-0.02"
        if fit:
            vf = (f"fps={FPS},{grade},split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                  f"gblur=sigma=28,eq=brightness=-0.12[bg];[b]scale=-2:{H}[fg];[bg][fg]overlay=(W-w)/2:0,"
                  f"zoompan=z='1.0+0.03*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}")
        else:
            vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},{grade},"
                  f"zoompan=z='1.0+0.05*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}")
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-stream_loop", "-1", "-ss", f"{start:.2f}", "-i", clip, "-t",
                              f"{dur + 0.2:.2f}", "-filter_complex" if fit else "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             stdout=subprocess.PIPE)
        sz, k = W * H * 3, 0
        last = None
        while k < n:
            b = p.stdout.read(sz)
            if len(b) < sz:
                break
            last = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
            yield last; k += 1
        p.stdout.close(); p.wait()
        while k < n:
            yield last if last is not None else np.full((H, W, 3), 20, np.float32); k += 1
        return
    rng = np.random.default_rng(seed)       # no footage: dark ink texture with a drifting light
    base = rng.normal(0, 1, (H // 8, W // 8)).astype(np.float32)
    import cv2
    base = cv2.GaussianBlur(cv2.resize(base, (W, H)), (0, 0), 30)
    base = (base - base.min()) / (base.max() - base.min() + 1e-6)
    for k in range(n):
        t = k / FPS
        x = np.linspace(0, 1, W)[None, :]; y = np.linspace(0, 1, H)[:, None]
        light = np.exp(-(((x - 0.3 - 0.2 * math.sin(t / 5)) ** 2) + (y - 0.4) ** 2) * 3)
        v = 16 + 26 * base * 0.6 + 34 * light
        yield np.repeat(v[..., None], 3, axis=2).astype(np.float32)


# ------------------------------------------------------------------ graphics
def chrome(chapter):
    im, d = rgba()
    if chapter:
        d.rectangle((90, 70, 98, 104), fill=RED)
        put(d, (112, 66), chapter.upper(), font("head_m", 32), WHITE)
    f = font("head", 30)
    put(d, (W - 90 - tw(d, "FINANCEHUBW", f), 66), "FINANCEHUBW", f, (220, 220, 220))
    return arr(im)


def headline_layers(head, lines):
    """Kinetic lower third: red tab + white headline bar, and at most ONE supporting fact (a number, date or name)
    sliding in. No bullet lists: the narration carries the detail, the screen carries the picture."""
    layers = []
    key = next((l for l in lines if re.search(r"[0-9₹%$]", l)), None)
    lines = [key] if key else []
    im, d = rgba()
    hf = font("head", 92)
    hl = wrap(d, head.upper(), hf, 1500)[:2]
    lf = font("body_b", 54)
    wrapped = [wrap(d, l, lf, 1400) for l in lines]
    total = len(hl) * 150 + 40 + sum(len(w) * 58 + 22 for w in wrapped)
    y = H - 110 - total
    top0 = y
    for l in hl:
        wdt = tw(d, l, hf)
        bb = d.textbbox((0, 0), l, font=hf)
        d.rectangle((90, y, 90 + wdt + 60, y + bb[3] + 22), fill=PAPER)
        put(d, (120, y + 6), l, hf, INK)
        y += bb[3] + 30
    d.rectangle((90, top0, 104, y - 8), fill=RED)
    layers.append(("wipe", arr(im), 90, 90 + 1700))
    y += 30
    for w in wrapped:
        im, d = rgba()
        for l in w:
            put(d, (104, y), l, lf, WHITE); y += 68
        y += 22
        layers.append(("slide", arr(im), 0, 0))
    return layers


def news_clip(headline, outlet, date, lines, seed):
    """A cut-out press clipping: the real published headline, typeset (no masthead or logo), with outlet and date."""
    rng = random.Random(seed)
    dw = 1180
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    hf = font("serif_b", 66 if len(headline) < 70 else 56); bf = font("serif", 30)
    hl = wrap(tmp, headline, hf, dw - 140)[:4]
    body = [l for line in lines for l in wrap(tmp, line, bf, (dw - 170) // 2)][:10]
    dh = 200 + len(hl) * 78 + 40 + ((len(body) + 1) // 2) * 42 + 80
    tone = (236, 230, 214)
    im = Image.new("RGBA", (dw, dh), tone + (255,))
    noise = (np.random.default_rng(seed).normal(0, 7, (dh, dw, 1))).clip(-20, 20)
    a = np.asarray(im).astype(np.float32); a[..., :3] += noise
    a[..., :3] *= (1 - 0.06 * np.linspace(0, 1, dh)[:, None, None])          # slight yellowing towards the bottom
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    put(d, (70, 52), outlet.upper(), font("body_b", 26), (60, 58, 54))
    put(d, (dw - 70 - tw(d, date, font("body", 26)), 52), date, font("body", 26), (90, 86, 78))
    d.line((70, 98, dw - 70, 98), fill=(40, 40, 40), width=3); d.line((70, 106, dw - 70, 106), fill=(40, 40, 40), width=1)
    y = 140; boxes = []
    for l in hl:
        put(d, (70, y), l, hf, (16, 16, 18)); boxes.append((70, y, 70 + tw(d, l, hf), y + 70, 0)); y += 78
    y += 30; col = (dw - 170) // 2
    for k, l in enumerate(body):
        x = 70 if k < (len(body) + 1) // 2 else 100 + col
        yy = y + (k if k < (len(body) + 1) // 2 else k - (len(body) + 1) // 2) * 42
        put(d, (x, yy), l, bf, (55, 53, 50))
    d.line((85 + col, y, 85 + col, dh - 60), fill=(150, 146, 136), width=1)
    put(d, (70, dh - 50), f"Headline as published by {outlet}, {date}", font("body", 20), (120, 116, 106))
    # torn, slightly uneven edges
    mask = Image.new("L", (dw, dh), 0); md = ImageDraw.Draw(mask)
    edge = [(rng.uniform(0, 8), 0)] + [(rng.uniform(0, 10), yy) for yy in range(0, dh, 18)]
    right = [(dw - rng.uniform(0, 10), yy) for yy in range(dh, 0, -18)]
    md.polygon(edge + [(rng.uniform(0, 8), dh)] + right, fill=255)
    im.putalpha(mask)
    shadow = Image.new("RGBA", (dw + 80, dh + 80), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rectangle((40, 50, dw + 40, dh + 50), fill=(0, 0, 0, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22)); shadow.alpha_composite(im, (40, 40))
    return shadow, [(x0 + 40, y0 + 40, x1 + 40, y1 + 40, k) for x0, y0, x1, y1, k in boxes], None


def paper_doc(head, lines, stamp, seed, news=None):
    """A paper document (A4-ish card) with typewriter text; returns (doc RGBA, highlight boxes, stamp RGBA)."""
    if news:
        return news_clip(news[0], news[1], news[2], lines, seed)
    rng = random.Random(seed)
    dw, dh = 1100, 860
    im = Image.new("RGBA", (dw, dh), PAPER + (255,))
    noise = (np.random.default_rng(seed).normal(0, 6, (dh, dw, 1))).clip(-18, 18)
    a = np.asarray(im).astype(np.float32); a[..., :3] += noise; im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, dw - 1, dh - 1), outline=(200, 194, 180), width=3)
    put(d, (70, 60), FILM.get("doc_header", "CASE FILE  ·  CENTRAL BANK OF INDIA"), font("type_b", 26), (90, 86, 78))
    d.line((70, 104, dw - 70, 104), fill=(170, 165, 150), width=2)
    hf = font("type_b", 52)
    y = 140
    for l in wrap(d, head.upper(), hf, dw - 140)[:2]:
        put(d, (70, y), l, hf, INK); y += 62
    y += 30
    bf = font("type", 38)
    boxes = []
    for k, line in enumerate(lines):
        for l in wrap(d, line, bf, dw - 140):
            boxes.append((70, y - 4, 70 + tw(d, l, bf), y + 46, k))
            put(d, (70, y), l, bf, (30, 30, 32)); y += 54
        y += 18
    st = None
    if stamp:
        sf = font("head", 120)
        s_im, sd = rgba(int(tw(ImageDraw.Draw(im), stamp, sf) + 120), 230)
        sd.rectangle((10, 10, s_im.width - 10, 220), outline=RED + (235,), width=12)
        put(sd, (60, 30), stamp, sf, RED + (235,))
        st = s_im.rotate(rng.uniform(-14, -6), expand=True, resample=Image.BICUBIC)
    shadow = Image.new("RGBA", (dw + 80, dh + 80), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rectangle((40, 50, dw + 40, dh + 50), fill=(0, 0, 0, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    shadow.alpha_composite(im, (40, 40))
    return shadow, [(x0 + 40, y0 + 40, x1 + 40, y1 + 40, k) for x0, y0, x1, y1, k in boxes], st


_GEO = [None]


def world():
    if _GEO[0] is None:
        _GEO[0] = json.loads((HERE / "ne_countries.geojson").read_text())["features"]
    return _GEO[0]


def map_frame(origin, dests, places, t, dur):
    """Animated map: camera framed on the route, routes draw from the origin, pins pop."""
    pts = [places[origin]] + [places[x] for x in dests]
    lons = [p[0] for p in pts]; lats = [p[1] for p in pts]
    cx, cy = (min(lons) + max(lons)) / 2, (min(lats) + max(lats)) / 2
    span = max(max(lons) - min(lons), (max(lats) - min(lats)) * 1.8, 30) * 1.5
    span *= 1.12 - 0.12 * ease(t / max(dur, 1))          # slow push in
    sc = W / span

    def P(lon, lat):
        return (W / 2 + (lon - cx) * sc, H / 2 - (lat - cy) * sc)
    im = Image.new("RGB", (W, H), (18, 20, 24))
    d = ImageDraw.Draw(im)
    for x in range(-180, 181, 10):
        d.line([P(x, -80), P(x, 85)], fill=(28, 30, 35), width=1)
    for y in range(-80, 86, 10):
        d.line([P(-180, y), P(180, y)], fill=(28, 30, 35), width=1)
    hot = FILM.get("hot") or {"India", "United Kingdom", "Myanmar", "Tanzania", "Nigeria", "Sudan"}
    for ft in world():
        g = ft["geometry"]; name = ft["properties"].get("NAME", "")
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            ring = [P(x, y) for x, y in poly[0]]
            if len(ring) > 2:
                d.polygon(ring, fill=(70, 72, 78) if name in hot else (44, 46, 52), outline=(90, 92, 98))
    ox, oy = P(*places[origin])
    for k, name in enumerate(dests):
        e = ease((t - 0.6 - k * 0.8) / 1.6)
        if e <= 0:
            continue
        tx, ty = P(*places[name])
        mx, my = (ox + tx) / 2, min(oy, ty) - abs(tx - ox) * 0.22
        steps = max(2, int(80 * e))
        curve = [((1 - s) ** 2 * ox + 2 * (1 - s) * s * mx + s * s * tx, (1 - s) ** 2 * oy + 2 * (1 - s) * s * my + s * s * ty)
                 for s in [j / 80 for j in range(steps + 1)]]
        d.line(curve, fill=RED, width=6, joint="curve")
        if e >= 1:
            r = 12 * ease_back((t - 0.6 - k * 0.8 - 1.6) / 0.4)
            d.ellipse((tx - r, ty - r, tx + r, ty + r), fill=WHITE, outline=RED, width=4)
            put(d, (tx + 22, ty - 26), name.upper(), font("head", 44), WHITE)
    r = 16 * ease_back(t / 0.5)
    d.ellipse((ox - r, oy - r, ox + r, oy + r), fill=RED, outline=WHITE, width=4)
    put(d, (ox + 26, oy - 30), origin.upper(), font("head", 52), WHITE)
    return np.asarray(im).astype(np.float32)


NUM = re.compile(r"^(\D*?)(\d[\d,]*(?:\.\d+)?)(\D*)$")


def stat_img(shown, label, note, big_ref):
    im, d = rgba()
    f = font("head", 250)
    while tw(d, big_ref, f) > 1700 and f.size > 100:
        f = font("head", f.size - 10)
    put(d, (W / 2, 230), shown, f, WHITE, True)
    y = 230 + d.textbbox((0, 0), big_ref, font=f)[3] + 50
    d.rectangle((W / 2 - 70, y - 26, W / 2 + 70, y - 18), fill=RED)
    y += 10
    lf = font("body_b", 56)
    for l in wrap(d, label, lf, 1500)[:2]:
        put(d, (W / 2, y), l, lf, WHITE, True); y += 70
    if note:
        put(d, (W / 2, y + 26), note.upper(), font("head_m", 34), (190, 190, 190), True)
    return arr(im)


def chart_img(title, labels, values, note, p):
    im, d = rgba()
    put(d, (110, 150), title.upper(), font("head", 70), WHITE)
    labels = labels.split(","); vals = [float(v) for v in values.split(",")]
    x0, x1, top, bot = 150, W - 150, 300, 900
    lo, hi = min(0, min(vals)), max(0, max(vals))
    sc = (bot - top) / (hi - lo)
    zero = top + hi * sc
    d.line((x0, zero, x1, zero), fill=(200, 200, 200), width=3)
    bw = (x1 - x0) / len(vals)
    for k, (lab, v) in enumerate(zip(labels, vals)):
        e = ease((p - k * 0.06) / 0.5)
        if e <= 0:
            continue
        bx = x0 + k * bw + bw * 0.18
        h = v * sc * e
        d.rectangle((bx, min(zero, zero - h), bx + bw * 0.64, max(zero, zero - h)), fill=RED if v < 0 else PAPER)
        lf = font("head_m", 30)
        put(d, (bx + bw * 0.32, zero + 14 if v >= 0 else zero - 50), lab, lf, (200, 200, 200), True)
        if e > 0.95:
            vf = font("head", 34)
            vt = f"{v:,.0f}" if all(float(x).is_integer() for x in vals) else f"{v:,.1f}"
            put(d, (bx + bw * 0.32, zero - h - 46 if v >= 0 else zero - h + 10), vt, vf, WHITE, True)
    if note:
        put(d, (110, 980), note, font("body", 28), (170, 170, 170))
    return arr(im)


def timeline_layers(items):
    pairs = list(zip(items[::2], items[1::2]))
    out = []
    n = len(pairs)
    for k, (yr, ev) in enumerate(pairs):
        im, d = rgba()
        x = 160 + k * (1600 / max(1, n - 1) if n > 1 else 0)
        d.ellipse((x - 14, 520 - 14, x + 14, 520 + 14), fill=RED, outline=WHITE, width=4)
        put(d, (x, 420), yr, font("head", 64), WHITE, True)
        ef = font("body_b", 30)
        yy = 570
        for l in wrap(d, ev, ef, 1500 / max(1, n) + 40)[:4]:
            put(d, (x, yy), l, ef, (225, 225, 225), True); yy += 40
        out.append(arr(im))
    return out


def chapter_layers(num, title):
    im, d = rgba()
    put(d, (W / 2, 330), num.upper(), font("head_m", 60), RED, True)
    im2, d2 = rgba()
    f = font("head", 170)
    ls = wrap(d2, title.upper(), f, 1700)
    y = 430
    for l in ls[:2]:
        put(d2, (W / 2, y), l, f, WHITE, True); y += 190
    return arr(im), arr(im2)


# ------------------------------------------------------------------ one scene
def render_scene(job):
    import cv2
    i, kind, args, dur, out = job["i"], job["kind"], job["args"], job["dur"], job["out"]
    import hashlib, json as _j
    sig = hashlib.sha1(_j.dumps({k: v for k, v in job.items() if k not in ("out", "clip", "mp3")}, sort_keys=True, default=str).encode()).hexdigest()
    keyf = Path(out).with_suffix(".key")
    if os.environ.get("JOIN") and Path(out).exists():
        return out  # join stage only stitches what the scene jobs rendered
    c = job.get("clip")
    sig = hashlib.sha1((sig + str(Path(c).stat().st_size if c and Path(c).exists() else 0)).encode()).hexdigest()
    if Path(out).exists() and keyf.exists() and keyf.read_text() == sig:
        return out  # already rendered by an earlier (interrupted) run
    if job.get("plate"):
        # A HyperFrames plate (longform/hyperframes/build.py: HTML + GSAP, rendered in headless Chrome) replaces this
        # scene's drawing. Its last frame is held if the narration runs longer than the plate.
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", job["plate"], "-i", job["mp3"], "-filter_complex",
                        f"[0:v]{job.get('tint','')}fps={FPS},scale={W}:{H},tpad=stop_mode=clone:stop_duration=600,trim=0:{dur:.3f},setpts=PTS-STARTPTS[v];"
                        f"[1:a]apad,atrim=0:{dur:.3f},aresample=48000[a]", "-map", "[v]", "-map", "[a]",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", out],
                       check=True)
        keyf.write_text(sig)
        return out
    rng = np.random.default_rng(i)
    grain = [cv2.resize(rng.normal(0, 6, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None] for _ in range(5)]
    x = np.linspace(-1, 1, W)[None, :]; y = np.linspace(-1, 1, H)[:, None]
    vign = (1 - np.clip((x ** 2 + y ** 2) * 0.28, 0, 0.5)).astype(np.float32)[..., None]
    ch = chrome(job["chapter"])
    is_map = job.get("map")
    doc = job.get("doc")
    if job.get("news") and doc is None:
        doc = ""
    if kind == "bite":                       # a real soundbite: the speaker at full brightness, a name strap, no text
        mode = "bite"
        dim = (0.97 * vign).astype(np.float32)
        layers = []
        if not job.get("label"):
            job["label"] = args[0]
    elif kind == "card" and doc is None:
        mode = "lower"
        dim = np.clip(0.55 + 0.45 * (1 - np.clip((y + 0.2) / 1.0, 0, 1)), 0, 1)[..., None] * vign
        dim = (0.95 * dim).astype(np.float32)          # let the picture breathe
        layers = headline_layers(args[0], args[1:])
    else:
        mode = kind
        dim = (0.55 * vign).astype(np.float32)          # brighter: the 3D/photo behind the text has to read
        layers = []
    if doc is not None:
        dimg, boxes, stamp = paper_doc(args[0], list(args[1:]) if kind == "card" else [args[0]] + list(args[1:]), doc, i,
                                       job.get("news"))
        if job.get("news") and dimg.height > H - 60:
            k = (H - 60) / dimg.height
            dimg = dimg.resize((int(dimg.width * k), int(dimg.height * k)), Image.LANCZOS)
            boxes = [(int(a * k), int(b * k), int(c * k), int(e * k), g) for a, b, c, e, g in boxes]
        dlayer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ang = random.Random(i).uniform(-3, 3)
        dimg_r = dimg.rotate(ang, expand=True, resample=Image.BICUBIC)
        ox, oy = (W - dimg_r.width) // 2, (H - dimg_r.height) // 2 + 20
        dlayer.alpha_composite(dimg_r, (ox, oy))
        D = arr(dlayer)
        hl = []
        key_line = 1 if len(set(b[4] for b in boxes)) > 1 else 0
        for (x0, y0, x1, y1, k) in boxes:
            if k == key_line:
                hl.append((x0, y0, x1, y1))
        S = None
        if stamp is not None:
            sl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            sl.alpha_composite(stamp, (W // 2 + 60 - stamp.width // 2, H // 2 + 120 - stamp.height // 2))
            S = arr(sl)
        # rotation of highlight boxes is small; draw highlights on the unrotated doc then rotate the same way
        def doc_with_hl(p):
            im = dimg.copy(); mk = Image.new("RGBA", im.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(mk)
            for (x0, y0, x1, y1) in hl:
                if p > 0:
                    dd.rectangle((x0 - 6, y0 + 6, x0 - 6 + (x1 - x0 + 12) * p, y1), fill=(255, 214, 0, 95))
            im.alpha_composite(mk)
            r = im.rotate(ang, expand=True, resample=Image.BICUBIC)
            L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); L.alpha_composite(r, (ox, oy)); return arr(L)
        hl_cache = {}
    stat_cache, chart_cache = {}, {}
    # a big number and a press clipping never share the screen: the number plays first, then the clipping drops in
    split = dur * 0.45 if kind in ("stat", "chart") and doc is not None else 0.0
    if kind == "stat":
        mb = NUM.match(args[0])
        if mb and re.search(r"\d", mb.group(3)):
            mb = None
    if kind == "timeline":
        tl = timeline_layers(args)
    if kind == "title":
        if args[0].lower().startswith("chapter"):
            c1, c2 = chapter_layers(args[0], args[1])
        else:
            c1, c2 = chapter_layers(args[1] if len(args) > 1 else "", args[0])
    n = len(layers)
    starts = [0.2 + k * min(1.3, max(0.6, dur * 0.55 / max(1, n))) for k in range(n)]
    frames = int(dur * FPS) + 1
    bg_iter = None if is_map or kind == "chart" else footage_frames(job["clip"], dur, i, job["archive"], job.get("cstart"),
                                                                     job.get("fit", False))
    if kind == "chart":
        bg_iter = footage_frames(job["clip"], dur, i, job["archive"], job.get("cstart"))
        dim = (0.22 * vign).astype(np.float32)
    proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-i", job["mp3"], "-filter_complex",
                             f"[0:v]{job.get('tint','')}{GRADE}[v];[1:a]apad=pad_dur=3,atrim=0:{dur:.3f},aresample=48000[a]", "-map", "[v]", "-map", "[a]",
                             "-threads", "2", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high",
                             "-tune", "film", "-g", "50", "-bf", "3", "-pix_fmt", "yuv420p",
                             "-c:a", "aac", "-b:a", "160k", out], stdin=subprocess.PIPE)
    lab = None
    if job.get("label"):   # honest tag on illustrative pictures, e.g. "FILE PHOTO: a 2020 nationwide strike"
        im_, d_ = rgba(); f_ = font("body_b", 22 if job["label"].upper().startswith("SOURCE") else 26)
        tw = d_.textlength(job["label"].upper(), font=f_)
        d_.rectangle((40, H - 78, 40 + tw + 28, H - 36), fill=(0, 0, 0, 170))
        d_.text((54, H - 74), job["label"].upper(), font=f_, fill=(230, 226, 218, 255))
        lab = arr(im_)
    caps, cap_cache = [], {}
    if kind == "bite":                       # burned-in captions for archival speech (old recordings can be hard to hear)
        try:
            ws = json.loads(Path(job["mp3"]).with_suffix(".json").read_text())
            grp = []
            for w in ws:
                grp.append(w)
                if len(grp) >= 7 or w["w"].endswith((".", "?", "!", ",")) and len(grp) >= 4:
                    caps.append((grp[0]["t"], grp[-1]["t"] + grp[-1]["d"] + 0.25, " ".join(g["w"] for g in grp))); grp = []
            if grp:
                caps.append((grp[0]["t"], grp[-1]["t"] + grp[-1]["d"] + 0.4, " ".join(g["w"] for g in grp)))
        except Exception as e:
            print("  bite captions skipped:", e)

    def cap_layer(txt):
        if txt not in cap_cache:
            im_, d_ = rgba(); f_ = font("body_b", 50)
            w_ = int(d_.textlength(txt, font=f_))
            d_.rectangle(((W - w_) // 2 - 22, H - 196, (W + w_) // 2 + 22, H - 124), fill=(0, 0, 0, 175))
            put(d_, ((W - w_) // 2, H - 190), txt, f_, WHITE)
            cap_cache[txt] = arr(im_)
        return cap_cache[txt]
    for fno in range(frames):
        t = fno / FPS
        sfade = 0.0
        if is_map:
            frame = map_frame(is_map[0], is_map[1], job["places"], t, dur)
        else:
            fr = next(bg_iter)
            if dur > 16 and not is_map and kind not in ("chart", "bite"):
                seg = int(t // 11)            # punch in on every new 11 s segment: a visual change without a new shot
                if seg % 2 == 1:
                    zz = 1.14
                    fr = cv2.resize(fr, None, fx=zz, fy=zz)[int(H * (zz - 1) / 2):int(H * (zz - 1) / 2) + H,
                                                             int(W * (zz - 1) / 2):int(W * (zz - 1) / 2) + W]
            # a big number lands, then gets out of the way: after ~4.5 s it fades and the picture comes up to full
            # brightness while the narration carries on (no 12-second static number on screen)
            sfade = ease((t - 4.5) / 0.6) if kind == "stat" and not split and dur > 7 else 0.0
            frame = fr * (dim * (1 - sfade) + (0.95 * vign) * sfade) if sfade else fr * dim
        if lab is not None:
            frame = comp(frame, lab)
        if caps:
            cur = next((c for c in caps if c[0] <= t < c[1]), None)
            if cur:
                frame = comp(frame, cap_layer(cur[2]))
        if mode == "lower":
            for k, (style, L, *_r) in enumerate(layers):
                e = ease((t - starts[k]) / 0.55)
                if e <= 0:
                    continue
                if style == "wipe":       # headline bar wipes in left to right
                    cut = int(80 + (W - 80) * e)
                    Lw = L.copy(); Lw[:, cut:] = 0
                    frame = comp(frame, Lw)
                else:
                    frame = comp(frame, L, e, dx=-(1 - e) * 60)
        if doc is not None:
            e = ease_back((t - 0.15 - split) / 0.7) if t > split else 0.0
            hp = round(ease((t - 1.2 - split) / 1.0) * 16) / 16
            if hp not in hl_cache:
                hl_cache[hp] = doc_with_hl(hp) if hl else D
            frame = comp(frame, hl_cache[hp], min(1, e * 1.5), dy=(1 - e) * 500)
            if S is not None:
                ts = t - split - max(1.6, min(2.6, dur * 0.45))
                if ts > 0:
                    s = 1 + 1.2 * (1 - ease(ts / 0.18))
                    if s > 1.01:
                        Ss = cv2.resize(S, None, fx=s, fy=s)
                        hh, ww = Ss.shape[:2]
                        y0, x0 = (hh - H) // 2, (ww - W) // 2
                        Ss = Ss[y0:y0 + H, x0:x0 + W]
                        frame = comp(frame, Ss, min(1, ts / 0.1))
                    else:
                        frame = comp(frame, S)
                    if ts < 0.12:
                        frame = frame * (1 + 0.25 * (1 - ts / 0.12))   # impact flash
        if kind == "stat" and t < (job.get("sdelay") or 0):
            pass   # cold open: room tone and picture first, the number lands after the delay
        elif kind == "stat":
            ts = t - (job.get("sdelay") or 0)
            if mb:
                pre, num, suf = mb.groups(); val = float(num.replace(",", ""))
                dec = len(num.split(".")[1]) if "." in num else 0
                a0 = job.get("sfrom") or 0.0
                cur = a0 + (val - a0) * ease(ts / 1.6)   # counters start from a sourced figure, never invent steps
                shown = (f"{pre}{cur:,.{dec}f}{suf}" if "," in num else f"{pre}{cur:.{dec}f}{suf}")
            else:
                shown = args[0]
            key = shown
            if key not in stat_cache:
                stat_cache[key] = stat_img(shown, args[1] if len(args) > 1 else "", args[2] if len(args) > 2 else "", args[0])
            so = 1 - ease((ts - split + 0.35) / 0.35) if split else 1.0
            so *= 1 - sfade
            if so > 0:
                frame = comp(frame, stat_cache[key], ease(ts / 0.3) * so, dy=(1 - ease(ts / 0.5)) * 30)
        if kind == "chart":
            q = round(ease(t / 2.6) * 30) / 30
            if q not in chart_cache:
                chart_cache[q] = chart_img(args[0], args[1], args[2], args[4] if len(args) > 4 else "", q * 1.8)
            frame = comp(frame, chart_cache[q])
        if kind == "timeline":
            e = ease(t / 1.2)
            line = np.zeros((H, W, 4), np.float32)
            line[518:523, 160:int(160 + 1600 * e)] = [1, 1, 1, 0.8]
            frame = comp(frame, line)
            for k, L in enumerate(tl):
                ek = ease((t - 0.4 - k * min(1.6, dur * 0.6 / len(tl))) / 0.5)
                frame = comp(frame, L, ek, dy=(1 - ek) * 30)
        if kind == "quote":
            pass
        if kind == "title":
            e1 = ease((t - 0.1) / 0.5); e2 = ease((t - 0.35) / 0.6)
            frame = comp(frame, c1, e1)
            sc_ = 1.08 - 0.08 * e2
            C2 = c2 if sc_ <= 1.001 else cv2.resize(c2, None, fx=sc_, fy=sc_)[
                int((H * sc_ - H) / 2):int((H * sc_ - H) / 2) + H, int((W * sc_ - W) / 2):int((W * sc_ - W) / 2) + W]
            frame = comp(frame, C2, e2)
            bar = np.zeros((H, W, 4), np.float32)
            bw_ = int(240 * ease((t - 0.5) / 0.6))
            bar[418:426, W // 2 - bw_ // 2:W // 2 + bw_ // 2] = [RED[0] / 255, RED[1] / 255, RED[2] / 255, 1]
            frame = comp(frame, bar)
        frame = comp(frame, ch)
        frame = frame + grain[fno % 5]
        if t < 0.12:
            frame = frame * (t / 0.12)
        proc.stdin.write(np.clip(frame, 0, 255).astype(np.uint8).tobytes())
    proc.stdin.close(); proc.wait()
    if proc.returncode == 0:
        keyf.write_text(sig)
    return out


# ------------------------------------------------------------------ whole film
def main(name):
    FILM["name"] = name
    CREDITS.append("3D materials and lighting: Poly Haven (CC0), Powered by Poly Haven - https://polyhaven.com")
    spec = importlib.util.spec_from_file_location("script", HERE / name / "script.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    out = HERE / "out"; work = out / f"{name}_work"; work.mkdir(parents=True, exist_ok=True)
    print("pexels key:", bool(os.environ.get("PEXELS_API_KEY")), "pixabay key:", bool(os.environ.get("PIXABAY_API_KEY")), flush=True)
    pool = ThreadPoolExecutor(4)
    photos = getattr(mod, "PHOTOS", {})
    # Split mode so no single runner works for hours: STAGE=voice | PART=k/N (render every N-th scene) | JOIN=1
    stage, part, join = os.environ.get("STAGE"), os.environ.get("PART"), os.environ.get("JOIN")
    pk, pn = (int(x) for x in part.split("/")) if part else (0, 1)
    mine = lambda i: i % pn == pk
    heroes = getattr(mod, "HERO3D", {})
    AV, CLIPS, BITES = getattr(mod, "AV", {}), getattr(mod, "CLIPS", {}), getattr(mod, "BITES", {})
    if getattr(mod, "DOC_HEADER", None):
        FILM["doc_header"] = mod.DOC_HEADER
    if getattr(mod, "MAP_HOT", None):
        FILM["hot"] = set(mod.MAP_HOT)
    if getattr(mod, "NARRATOR", None):
        os.environ["NARRATOR_VOICE"] = mod.NARRATOR
    avof = lambda i: (lambda k: (k, AV[k]))(BITES[i][0] if i in BITES else CLIPS[i][0]) if (i in BITES or i in CLIPS) else None
    futs = [pool.submit(get_footage, i, mod.BROLL[i], work, photos.get(i), heroes.get(i), avof(i)) if (mine(i) and not stage and not join) else None
            for i in range(len(mod.SCENES))]
    jobs, chapter, chapters, t0, cues, spans = [], "", [], 0.0, [], []
    for i, (vis, say) in enumerate(mod.SCENES):
        kind, *args = vis.split("|")
        if kind == "title" and args[0].lower().startswith("chapter"):
            chapter = f"{args[0]} · {args[1]}"; chapters.append((t0, args[1]))
        elif kind == "title" and not chapters:
            chapters.append((0.0, "Intro"))
        mp3, js = work / f"{i:03}.mp3", work / f"{i:03}.json"
        if stage == "voice" and part and not mine(i):
            continue
        if i in BITES and not (mp3.exists() and js.exists()):
            # a real soundbite: the speaker's own words, cut from the archival source to the second
            k_, a_, b_, said = BITES[i]
            src = av_file(k_, AV[k_], work)
            d_ = b_ - a_
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{a_:.2f}", "-t", f"{d_:.2f}", "-i", str(src), "-vn",
                            "-af", f"highpass=f=70,afade=t=in:d=0.04,afade=t=out:st={max(0, d_ - 0.15):.2f}:d=0.15,"
                            "loudnorm=I=-16:TP=-1.5:LRA=9", "-ac", "1", "-ar", "44100", "-b:a", "192k", str(mp3)], check=True)
            toks = said.split(); tot = sum(len(t_) + 1 for t_ in toks) or 1; t_ = 0.1; words = []
            for tk in toks:
                dd = (d_ - 0.3) * (len(tk) + 1) / tot
                words.append({"t": t_, "d": dd * 0.9, "w": tk}); t_ += dd
            js.write_text(json.dumps(words))
        if not (mp3.exists() and js.exists()):
            try:
                words = (R.speak_chatterbox if os.environ.get("VOICE_ENGINE") == "chatterbox" else R.speak_kokoro)(say, mp3)
            except Exception as e:
                if os.environ.get("VOICE_ENGINE") == "chatterbox":
                    raise                      # never mix two narrator voices in one film
                print("kokoro failed, edge-tts:", e)
                words = asyncio.run(R.speak(say, mp3))
            js.write_text(json.dumps(words))
        words = json.loads(js.read_text())
        # pacing: 1.6 s on chapter cards (music swells), ~1 s after big reveals, 0.4 s between ordinary beats
        dur = R.dur(mp3) + (1.6 if kind == "title" else 1.0 if kind in ("stat", "chart") or i in mod.DOCS else 0.4)
        dur = max(dur, getattr(mod, "HOLD", {}).get(i, 0))   # e.g. the 20 s end screen YouTube needs for end-screen elements
        _h = getattr(mod, "HINGE", None)
        tint = "" if _h is None else (WARM if i < _h else COLD)
        jobs.append({"sdelay": getattr(mod, "STAT_DELAY", {}).get(i), "sfrom": getattr(mod, "STAT_FROM", {}).get(i), "tint": tint, "i": i, "kind": kind, "args": args, "chapter": "" if kind == "title" else chapter, "dur": dur,
                     "mp3": str(mp3), "out": str(work / f"{i:03}.mp4"), "doc": mod.DOCS.get(i), "news": getattr(mod, "NEWS", {}).get(i),
                     "map": mod.MAPS.get(i), "places": mod.PLACES, "label": getattr(mod, "LABELS", {}).get(i),
                     "plate": str(HERE / name / "hf" / f"scene_{i:02d}.mp4") if (HERE / name / "hf" / f"scene_{i:02d}.mp4").exists() else None,
                     "cstart": (BITES[i][1] if i in BITES else CLIPS[i][1]) if (i in BITES or i in CLIPS) else None,
                     "fit": bool((i in BITES or i in CLIPS) and AV[(BITES.get(i) or CLIPS.get(i))[0]].get("fit")),
                     "archive": (mod.BROLL[i].startswith("archive:") or i in getattr(mod, "PHOTOS", {}))
                                and not (i in BITES or (i in CLIPS and AV[CLIPS[i][0]].get("color")))})
        if words:
            spans.append((t0 + words[0]["t"], t0 + words[-1]["t"] + words[-1]["d"]))
        else:
            spans.append((t0, t0 + dur))
        group = []
        for w in words:
            group.append(w)
            if len(group) >= 8 or w["w"].endswith((".", "?", "!")):
                cues.append((t0 + group[0]["t"], t0 + group[-1]["t"] + group[-1]["d"], " ".join(g["w"] for g in group))); group = []
        if group:
            cues.append((t0 + group[0]["t"], t0 + group[-1]["t"] + group[-1]["d"], " ".join(g["w"] for g in group)))
        t0 += dur
        print(f"voice {i + 1}/{len(mod.SCENES)}  {t0 / 60:.1f} min", flush=True)
    if stage == "voice":
        print("voice done", f"{t0 / 60:.1f} min"); return
    clips = [f.result() if f else None for f in futs]
    print(f"footage: {sum(1 for c in clips if c)}/{len(clips)} scenes", flush=True)
    for j, c in zip(jobs, clips):
        j["clip"] = c
    todo = [j for j in jobs if mine(j["i"])]
    with ProcessPoolExecutor(2) as ex:
        for k, _ in enumerate(ex.map(render_scene, todo)):
            print(f"scene {k + 1}/{len(todo)} rendered", flush=True)
    if part:
        (work / f"credits_{pk}.json").write_text(json.dumps(CREDITS))
        print("part done", part); return
    for f in sorted(work.glob("credits_*.json")):
        CREDITS.extend(c for c in json.loads(f.read_text()) if c not in CREDITS)
    lst = work / "list.txt"
    lst.write_text("".join(f"file '{Path(j['out']).name}'\n" for j in jobs))
    joined, final = work / "joined.mp4", out / f"{name}.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(joined)],
                   check=True, cwd=work)
    import sfx
    if getattr(mod, "SOUND2", False):
        # 10/10 sound (sound.py): act score + room beds (ducked under the voice) and stamps/subs (never ducked).
        import sound
        music, fx = sound.design(jobs, t0, work / "design.wav", work / "hits.wav")
        amb = eer = music
    else:
        music = soundtrack(work, chapters, t0)
        fx = sfx.build(sfx.place(jobs), t0, work / "sfx.wav", str(work / "sfxlib"))
        amb = sfx.ambience(chapters, t0, work / "amb.wav", str(work / "sfxlib"))
        eer = sfx.eerie_bed(t0, chapters, work / "eerie.wav")
    # Film-scoring trick: the music drops out for a breath right before every big reveal, so the hit lands in silence,
    # then swells back in underneath it.
    starts, t = [], 0.0
    for j in jobs:
        if j["kind"] in ("stat", "title") or j.get("doc") is not None:
            starts.append(t)
        t += j["dur"]
    dips = "+".join(f"between(t,{a - 1.1:.2f},{a + 0.15:.2f})*min(1,(t-{a - 1.1:.2f})/0.5)" for a in starts if a > 2) or "0"
    swells = "+".join(f"between(t,{a + 0.15:.2f},{a + 2.2:.2f})*(1-(t-{a + 0.15:.2f})/2.05)" for a in starts if a > 2) or "0"
    shape = f"volume='max(0.08,1-0.92*min(1,{dips}))*(1+0.35*min(1,{swells}))':eval=frame"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(joined), "-i", str(music), "-i", str(fx), "-i", str(amb), "-i", str(eer), "-filter_complex",
                    (f"[0:a]aformat=channel_layouts=mono,asplit=2[vm][sc];[vm]pan=stereo|c0=c0|c1=c0[v];[1:a]aformat=channel_layouts=stereo,volume=0.55[m];"
                     "[m][sc]sidechaincompress=threshold=0.05:ratio=2.5:attack=30:release=500[md];"   # ~3-4 dB under the voice
                     "[2:a]aformat=channel_layouts=stereo,volume=1.0[fx];[3:a]volume=0[amb];[4:a]volume=0[eer];"
                     if getattr(mod, "SOUND2", False) else
                     f"[0:a]aformat=channel_layouts=mono,asplit=2[vm][sc];[vm]pan=stereo|c0=c0|c1=c0[v];[1:a]aformat=channel_layouts=stereo,lowpass=f=3000,{shape},volume=0.24[m];"
                     "[m][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[md];"
                     "[2:a]aformat=channel_layouts=stereo,volume=0.9[fx];[3:a]aformat=channel_layouts=stereo,extrastereo=m=2.2,volume=0.6[amb];"
                     "[4:a]aformat=channel_layouts=stereo,lowpass=f=4000,extrastereo=m=1.6[eer];") +
                    f"anoisesrc=c=brown:a=0.004:d={t0:.2f}:r=48000,lowpass=f=900,aformat=channel_layouts=mono,asplit=2[rl][rr0];[rr0]adelay=11[rr];[rl][rr]join=inputs=2:channel_layout=stereo[room];"
                    "[v][md][fx][amb][eer][room]amix=inputs=6:duration=first:normalize=0,aformat=channel_layouts=stereo,"
                    "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]",   # style bible §4: -14 LUFS, true peak -1.5 dB,
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ac", "2",
                    "-movflags", "+faststart", str(final)], check=True)
    # Translated subtitles: longform/<name>/subs_<lang>.json holds one translated narration per scene; each is cut
    # into short lines and spread over that scene's speech by length, so it stays in step with the voice.
    for tf in sorted((HERE / name).glob("subs_*.json")):
        lang = tf.stem.split("_", 1)[1]; tr = json.loads(tf.read_text(encoding="utf-8")); lc = []
        if len(tr) != len(spans):                    # stale translation (scenes added since): never ship misaligned subtitles
            print("subtitles skipped, out of date:", lang, len(tr), "vs", len(spans)); continue
        for (a, b), text in zip(spans, tr):
            ws = text.split()
            if len(ws) * 4 < len(text):            # Japanese etc. have no spaces: split by ~22 characters at punctuation
                parts = re.split(r"(?<=[。、！？])", text); chunks, cur = [], ""
                for p_ in parts:
                    while len(cur + p_) > 22 and cur: chunks.append(cur); cur = ""
                    cur += p_
                    while len(cur) > 22: chunks.append(cur[:22]); cur = cur[22:]
                if cur: chunks.append(cur)
            else:
                chunks = [" ".join(ws[k:k + 7]) for k in range(0, len(ws), 7)]
            tot = sum(len(c) for c in chunks) or 1; t = a
            for c in chunks:
                d = (b - a) * len(c) / tot; lc.append((t, t + d, c)); t += d
        (out / f"{name}.{lang}.srt").write_text("".join(f"{k + 1}\n{R.srt_time(a)} --> {R.srt_time(b)}\n{t}\n\n"
                                                        for k, (a, b, t) in enumerate(lc)), encoding="utf-8")
        print("subtitles:", lang, len(lc), "lines")
    (out / f"{name}.srt").write_text("".join(f"{k + 1}\n{R.srt_time(a)} --> {R.srt_time(b)}\n{t}\n\n"
                                             for k, (a, b, t) in enumerate(cues)), encoding="utf-8")
    stamp = lambda t: f"{int(t // 60)}:{int(t % 60):02}"
    intro = getattr(mod, "DESC_INTRO", "The full story of India's first fully Indian-owned bank: founded in 1911, nationalised in "
                    "1969, then record losses, five years of RBI restrictions, fraud cases and repeated fines. Every claim is "
                    "sourced below; allegations are labelled as allegations.")
    desc = (f"{getattr(mod, 'YT_TITLE', mod.TITLE)}\n\n{intro}\n\nChapters\n"
            + "\n".join(f"{stamp(t)} {c}" for t, c in chapters) + "\n\nSources\n" + "\n".join(mod.SOURCES)
            + "\n\n" + getattr(mod, "FOOTAGE_NOTE", "Footage: Pexels and Pixabay (free licences), Wikimedia Commons and public-domain films from the Internet Archive.") + "\n"
            + ("Photos: " + "; ".join(dict.fromkeys(CREDITS)) + "\n" if CREDITS else "")
            + ("Music: " + ", ".join(f'"{m}"' for m in dict.fromkeys(MUSIC_CREDITS)) + " by Kevin MacLeod (incompetech.com), "
               "licensed under Creative Commons: By Attribution 4.0 (creativecommons.org/licenses/by/4.0/)\n"
               if MUSIC_CREDITS else "")
            + getattr(mod, "DISCLOSURE", "")
            + "This video is for education and information only, not financial advice. If anything here is wrong, "
              "tell us in the comments and we will correct it.\n\n"
            + getattr(mod, "HASHTAGS", "#CentralBankOfIndia #Banking #IndianEconomy #RBI"))
    (out / f"{name}_description.txt").write_text(desc, encoding="utf-8")
    if (HERE / name / "thumb.jpg").exists():          # a hand-picked thumbnail beats the generated one
        shutil.copy(HERE / name / "thumb.jpg", out / f"{name}_thumb.jpg")
    elif getattr(mod, "THUMB", None):
        thumb_spec(mod.THUMB, mod.AV, work, out / f"{name}_thumb.jpg")
    else:
        thumb(work, out / f"{name}_thumb.jpg")
    print("done", final, f"{t0 / 60:.1f} min")


# Cinematic tracks by Kevin MacLeod (incompetech.com), CC BY 4.0: free to use with the credit line in the description.
# Dark ambient drones only: low, slow tension pads with no melody or beat, so they sit under the narration.
TRACKS = ["Long Note Two", "Lightless Dawn", "Ossuary 1 - A Beginning", "Long Note Four", "Ossuary 6 - Air", "Dark Fog",
          "Long Note Three", "Ossuary 5 - Rest", "Darkness Speaks", "Long Note One"]
MUSIC_CREDITS: list = []
# The score builds with the story instead of one flat mood: per segment (cold open, then each chapter) a level 0..1
# that sets loudness and how open/bright the music is. Quiet 1911 origins, rising through the bad-loan years and the
# cage, peaking at the cases, and a release when the bank crawls back.
ARC = [0.85, 0.35, 0.45, 0.6, 0.8, 0.9, 1.0, 1.0, 0.7, 0.8, 0.5, 0.4]


def arc(k):
    x = ARC[min(k, len(ARC) - 1)]
    return f"lowpass=f={int(1200 + 3800 * x)},volume={0.55 + 0.6 * x:.2f},"


def soundtrack(work, chapters, total):
    """One track per chapter (looped to fit, crossfaded); a synthesised drone if the downloads fail."""
    got = []
    for name in TRACKS:
        f = work / f"music_{re.sub('[^a-z0-9]+', '_', name.lower())}.mp3"
        if not f.exists():
            try:
                url = "https://incompetech.com/music/royalty-free/mp3-royaltyfree/" + urllib.parse.quote(name) + ".mp3"
                data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read()
                if len(data) > 100_000:
                    f.write_bytes(data)
            except Exception as e:
                print("  music failed:", name, e)
        if f.exists():
            got.append((name, f))
    out = work / "music.m4a"
    if not got:
        drone = ("aevalsrc='0.5*sin(2*PI*55*t)*(0.6+0.4*sin(2*PI*0.05*t))+0.35*sin(2*PI*82.41*t)*(0.6+0.4*sin(2*PI*0.031*t))'"
                 f":s=48000:d={total + 1:.0f},lowpass=f=700,volume=0.15")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", drone, str(out)], check=True)
        return out
    print(f"music: {len(got)} tracks", flush=True)
    bounds = [c[0] for c in chapters] + [total]
    if bounds[0] > 0:
        bounds = [0.0] + bounds
    parts = []
    for k in range(len(bounds) - 1):
        name, f = got[k % len(got)]
        MUSIC_CREDITS.append(name)
        seg = work / f"music_seg{k:02}.wav"
        d = bounds[k + 1] - bounds[k] + 2
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", str(f), "-t", f"{d:.2f}", "-af",
                        f"afade=t=in:d=2,afade=t=out:st={max(0, d - 2.5):.2f}:d=2.5,{arc(k)}aresample=48000",
                        "-ac", "2", str(seg)], check=True)
        parts.append((bounds[k], seg))
    inputs, filt = [], []
    for k, (st, seg) in enumerate(parts):
        inputs += ["-i", str(seg)]
        filt.append(f"[{k}:a]adelay={int(st * 1000)}|{int(st * 1000)}[p{k}]")
    filt.append("".join(f"[p{k}]" for k in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,atrim=0:{total:.2f}[o]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filt), "-map", "[o]",
                    "-c:a", "aac", "-b:a", "192k", str(out)], check=True)
    return out


def thumb_spec(spec, av, work, path):
    """Packaging for a 45+ audience on phones: one real archival frame, the date huge, three or four words."""
    key, t = spec["frame"]
    src = av_file(key, av[key], work)
    fr = work / "thumb_frame.jpg"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(src), "-frames:v", "1", "-vf",
                    "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720", str(fr)], check=True)
    im = Image.open(fr).convert("RGB")
    if spec.get("frame_right"):              # keep the speaker whole on the right; a dark blurred copy on the left
        sub = subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(src), "-frames:v", "1", "-vf",
                              "scale=-2:720", str(fr)], check=True)
        face = Image.open(fr).convert("RGB")
        bg = face.resize((1280, int(1280 * face.height / face.width))).crop((0, 0, 1280, 720))
        bg = Image.eval(bg.filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(24)), lambda v: int(v * 0.35))
        bg.paste(face, (1280 - face.width + spec.get("frame_dx", 0), 0))
        im = bg
    im = Image.eval(im, lambda v: int(v * 0.82))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    for x in range(0, 760):                       # dark gradient on the text side so the words read at thumb size
        sd.line([(x, 0), (x, 720)], fill=(8, 8, 10, int(235 * max(0.0, 1 - x / 760) ** 0.8)))
    im = Image.alpha_composite(im.convert("RGBA"), sh).convert("RGB")
    d = ImageDraw.Draw(im)
    y = 70
    for txt, size, col in spec["lines"]:
        f = font("head", size)
        if col == "box":
            w_ = tw(d, txt, f)
            d.rectangle((52, y - 6, 52 + w_ + 40, y + size + 8), fill=RED)
            put(d, (72, y - 4), txt, f, WHITE)
        else:
            put(d, (60, y), txt, f, {"gold": (240, 190, 60), "white": WHITE, "paper": PAPER}[col])
        y += int(size * 1.08) + 14
    if spec.get("stamp"):                         # a red rubber stamp across the gold window
        st = Image.new("RGBA", (560, 170), (0, 0, 0, 0)); s_ = ImageDraw.Draw(st)
        s_.rounded_rectangle((6, 6, 554, 164), 14, outline=(214, 30, 40, 255), width=12)
        f = font("head", 120); w_ = tw(s_, spec["stamp"], f)
        put(s_, ((560 - w_) // 2, 12), spec["stamp"], f, (214, 30, 40))
        st = st.rotate(-12, expand=True, resample=Image.BICUBIC)
        im.paste(st, (spec.get("stamp_x", 690), spec.get("stamp_y", 470)), st)
    im.save(path, quality=92)


def thumb(work, path):
    im = Image.new("RGB", (1280, 720), INK)
    clip = next(iter(sorted(work.glob("000_*clip.mp4"))), work / "000_clip.mp4")
    if clip.exists():
        fr = work / "thumb_src.jpg"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "2", "-i", str(clip), "-frames:v", "1", "-vf",
                        "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,eq=saturation=0.6", str(fr)])
        if fr.exists():
            im = Image.eval(Image.open(fr).convert("RGB"), lambda v: int(v * 0.45))
    d = ImageDraw.Draw(im)
    d.rectangle((60, 70, 76, 330), fill=RED)
    put(d, (100, 60), "CENTRAL BANK", font("head", 130), WHITE)
    put(d, (100, 200), "OF INDIA", font("head", 130), WHITE)
    d.rectangle((60, 400, 1000, 560), fill=PAPER)
    put(d, (90, 405), "₹6,430 CR LOST", font("head", 130), INK)
    put(d, (90, 600), "IN ONE YEAR. HOW?", font("head", 70), WHITE)
    im.save(path, quality=92)


if __name__ == "__main__":
    main(sys.argv[1])
