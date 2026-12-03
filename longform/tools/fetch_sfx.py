"""Fetch real recorded sound effects from BigSoundBank (Royalty-Free Sound License, CC0-like: commercial use,
no attribution, not in Content ID) and build an A/B reel: our synthesised effect, then the library one.
Output: sfx/<effect>.wav for each effect found, plus sfx_compare.mp3."""
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sfx  # noqa: E402

TERMS = {"whoosh": ["whoosh", "swoosh"], "whip": ["whip whoosh", "fast whoosh"], "riser": ["riser", "rising tension"],
         "revcym": ["reverse cymbal", "cymbal reverse"], "braam": ["braam", "trailer horn", "cinematic hit"],
         "sub": ["sub drop", "bass drop", "low boom"], "impact": ["impact", "cinematic impact", "boom"],
         "heartbeat": ["heartbeat", "heart beat"], "clock": ["clock ticking", "clock tick"],
         "paper": ["paper rustle", "paper"], "scribble": ["pen writing", "marker writing", "pencil writing"],
         "shutter": ["camera shutter", "camera"], "typing": ["typing keyboard", "keyboard"],
         "glitch": ["glitch", "static noise", "tv static"], "cash": ["cash register", "cash"],
         "thunder": ["thunder"], "glass": ["glass break", "glass"], "tapestop": ["tape stop", "vinyl stop"],
         # ambience beds (looped very quietly under each chapter)
         "amb_city": ["city ambience", "street ambience", "traffic"], "amb_rain": ["rain", "rain window"],
         "amb_office": ["office ambience", "office"], "amb_court": ["crowd murmur", "hall ambience", "murmur"],
         "amb_room": ["room tone", "air conditioning", "ventilation"]}
UA = {"User-Agent": "Mozilla/5.0 (FinanceHubW documentary sound design)"}
OUT = Path("sfx"); OUT.mkdir(exist_ok=True)
MAXLEN = {"amb_city": 30, "amb_rain": 30, "amb_office": 30, "amb_court": 30, "amb_room": 30, "heartbeat": 4, "clock": 4, "typing": 2, "thunder": 3.5, "riser": 3, "braam": 3.5}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()


def find_mp3(term):
    base = "https://bigsoundbank.com"
    html = get(f"{base}/search?q={urllib.parse.quote(term)}").decode("utf-8", "ignore")
    mp3 = re.findall(r'["\'](https?://[^"\']+?\.mp3|/[^"\']+?\.mp3)["\']', html)
    if not mp3:
        pages = re.findall(r'href=["\'](/[^"\']*?sound-\d+[^"\']*?)["\']', html) or re.findall(r'href=["\'](/[^"\']*?\d{4}[^"\']*?\.html)["\']', html)
        for p in pages[:3]:
            h2 = get(base + p).decode("utf-8", "ignore")
            mp3 = re.findall(r'["\'](https?://[^"\']+?\.mp3|/[^"\']+?\.mp3)["\']', h2)
            if mp3:
                break
    if not mp3:
        print("   page sample:", re.sub(r"\s+", " ", html)[:400])
        return None
    u = mp3[0]
    return u if u.startswith("http") else base + u


def main():
    synth_dir = Path("sfx_synth"); synth_dir.mkdir(exist_ok=True)
    reel = []
    for name, terms in TERMS.items():
        url = None
        for t in terms:
            try:
                url = find_mp3(t)
            except Exception as e:
                print(" ", name, t, "error", e)
            if url:
                break
        if name in sfx.FX:
            s = synth_dir / f"{name}.wav"; sfx.build([(0.1, name)], 4.5 if name in MAXLEN else 2.2, s); reel.append(s)
        if not url:
            print("MISS", name); continue
        raw = OUT / f"{name}.mp3"; raw.write_bytes(get(url))
        d = MAXLEN.get(name, 2.0)
        wav = OUT / f"{name}.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-t", str(d), "-af",
                        (f"silenceremove=start_periods=1:start_threshold=-45dB,afade=t=out:st={d - 0.3}:d=0.3,loudnorm=I=-18:TP=-2,aresample=48000"
                         if not name.startswith("amb_") else "loudnorm=I=-24:TP=-6,aresample=48000"),
                        "-ac", "2", str(wav)], check=True)
        raw.unlink()
        print("OK  ", name, url)
        reel.append(wav)
    lst = Path("reel.txt"); gap = Path("gap.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "0.6", str(gap)], check=True)
    lst.write_text("".join(f"file '{p}'\nfile '{gap}'\n" for p in reel))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-ar", "48000", "-b:a", "160k",
                    "sfx_compare.mp3"], check=True)


if __name__ == "__main__":
    main()
