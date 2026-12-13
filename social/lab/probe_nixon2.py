"""Second probe for the Nixon 1971 documentary: the address itself (files, rights, transcript with timings) and
public-domain Nixon Library videos on Wikimedia Commons."""
import re, subprocess, time
import requests

H = {"User-Agent": "FinanceHubW-research/1.0 (documentary research)"}


def ia_files(ident):
    j = requests.get(f"https://archive.org/metadata/{ident}", headers=H, timeout=60).json()
    md = j.get("metadata", {})
    print(f"\n--- {ident}: {md.get('title')} | creator={md.get('creator')} | date={md.get('date')} | rights={str(md.get('rights',''))[:200]} | license={md.get('licenseurl')}")
    print("    desc:", re.sub(r"<[^>]+>", " ", str(md.get("description", "")))[:900].replace("\n", " "))
    for f in j.get("files", []):
        if f["name"].lower().endswith((".mp4", ".mpeg", ".mpg", ".ogv", ".mov", ".mkv", ".webm")):
            print(f"    {f['name']} | {int(f.get('size', 0) or 0) / 1e6:.0f} MB | {f.get('length', '')} s | {f.get('width', '')}x{f.get('height', '')} | {f.get('format')}")
    return j


for ident in ["1971-president-nixon-address-to-the-nation-outlining-a-new-economic-policy-the-challenge-of-peace",
              "1971-president-nixon-address-to-the-nation-outlining-a-new-economic-policy-the-c"]:
    try:
        ia_files(ident)
    except Exception as e:
        print("ERR", ident, e)


def commons(q, kind="video", n=20):
    for attempt in range(3):
        r = requests.get("https://commons.wikimedia.org/w/api.php", headers=H, timeout=60, params={
            "action": "query", "generator": "search", "gsrsearch": f"{q} filetype:{kind}", "gsrnamespace": 6,
            "gsrlimit": n, "prop": "imageinfo", "iiprop": "url|extmetadata|size", "format": "json"})
        if r.ok and r.text.startswith("{"):
            break
        time.sleep(5)
    else:
        print("ERR commons", q, r.status_code); return
    print(f"\n### Commons {kind}: {q}", flush=True)
    for pg in sorted(r.json().get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99)):
        ii = pg["imageinfo"][0]; em = ii.get("extmetadata", {})
        lic = re.sub("<[^>]+>", "", em.get("LicenseShortName", {}).get("value", ""))
        art = re.sub("<[^>]+>", "", em.get("Artist", {}).get("value", ""))[:40]
        print(f"  {pg['title']} | {lic} | {art} | {ii.get('width')}x{ii.get('height')} | {ii.get('size', 0) / 1e6:.0f} MB | {ii.get('duration', '')}")
    time.sleep(2)


for q, k in [("Nixon 1971", "video"), ("Nixon economy", "video"), ("Nixon address nation 1971", "video"),
             ("RichardNixonLibrary 1971", "video"), ("Nixon Camp David", "bitmap"), ("Arthur F. Burns", "bitmap"),
             ("John Connally Treasury", "bitmap"), ("Paul Volcker 1971", "bitmap"), ("Bretton Woods 1944 delegates", "bitmap"),
             ("Smithsonian Agreement 1971", "bitmap"), ("Nixon Oval Office 1971", "bitmap"), ("gold window 1971", "bitmap"),
             ("1970s gas line", "bitmap"), ("Ford gold ownership 1974", "bitmap"), ("New York Stock Exchange 1971", "bitmap"),
             ("Charles de Gaulle press conference 1965", "bitmap"), ("Keynes White Bretton Woods", "bitmap")]:
    try:
        commons(q, k)
    except Exception as e:
        print("ERR", q, e)

# Transcribe the address (smallest mp4) with timings.
ident = "1971-president-nixon-address-to-the-nation-outlining-a-new-economic-policy-the-challenge-of-peace"
j = requests.get(f"https://archive.org/metadata/{ident}", headers=H, timeout=60).json()
files = [f for f in j["files"] if f["name"].lower().endswith(".mp4")]
f = min(files, key=lambda f: int(f.get("size", 0) or 0))
url = f"https://archive.org/download/{ident}/{requests.utils.quote(f['name'])}"
print("\n### TRANSCRIBE", url, flush=True)
with requests.get(url, headers=H, timeout=600, stream=True) as r:
    with open("/tmp/a.mp4", "wb") as o:
        for c in r.iter_content(1 << 20):
            o.write(c)
print(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height,codec_name,r_frame_rate:format=duration",
                      "-of", "compact", "/tmp/a.mp4"], capture_output=True, text=True).stdout)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/a.mp4", "-ac", "1", "-ar", "16000", "/tmp/a.wav"], check=True)
# scene cuts, so we know where the Oval Office shot starts and ends
sc = subprocess.run(["ffmpeg", "-i", "/tmp/a.mp4", "-vf", "select='gt(scene,0.35)',showinfo", "-an", "-f", "null", "-"],
                    capture_output=True, text=True).stderr
print("CUTS:", [round(float(m), 1) for m in re.findall(r"pts_time:([\d.]+)", sc)])
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8")
segs, _ = m.transcribe("/tmp/a.wav", word_timestamps=True, vad_filter=False)
for s in segs:
    print(f"[{s.start:7.2f} - {s.end:7.2f}] {s.text.strip()}", flush=True)
    print("   W:", " ".join(f"{w.word.strip()}@{w.start:.2f}" for w in s.words), flush=True)
