"""One-off research probe for the Nixon 1971 documentary: find public-domain footage of the 15 Aug 1971 address and
supporting archive film, then transcribe the address with word timings so soundbites can be cut to the second."""
import json, re, subprocess, sys
import requests

H = {"User-Agent": "FinanceHubW-research/1.0"}


def ia(q, n=15):
    r = requests.get("https://archive.org/advancedsearch.php", headers=H, timeout=60, params={
        "q": q, "fl[]": ["identifier", "title", "year", "collection", "licenseurl", "downloads", "creator"],
        "rows": n, "sort[]": "downloads desc", "output": "json"})
    print(f"\n### IA: {q}", flush=True)
    docs = r.json()["response"]["docs"]
    for d in docs:
        col = d.get("collection"); col = ",".join(col) if isinstance(col, list) else col
        print(f"  {d['identifier']} | {d.get('year','')} | {str(d.get('title',''))[:90]} | {col} | {d.get('licenseurl','')} | {str(d.get('creator',''))[:40]} | dl={d.get('downloads')}")
    return docs


def ia_files(ident):
    j = requests.get(f"https://archive.org/metadata/{ident}", headers=H, timeout=60).json()
    md = j.get("metadata", {})
    print(f"\n--- {ident}: {md.get('title')} | rights={str(md.get('rights',''))[:120]} | license={md.get('licenseurl')}")
    print("    desc:", re.sub(r"<[^>]+>", " ", str(md.get("description", "")))[:600].replace("\n", " "))
    vids = [f for f in j.get("files", []) if f["name"].lower().endswith((".mp4", ".mpeg", ".mpg", ".ogv", ".mov"))]
    for f in vids[:12]:
        print(f"    {f['name']} | {int(f.get('size', 0) or 0) / 1e6:.0f} MB | {f.get('length', '')} s | {f.get('width', '')}x{f.get('height', '')} | {f.get('format')}")
    return j


def commons(q, kind="video", n=12):
    r = requests.get("https://commons.wikimedia.org/w/api.php", headers=H, timeout=60, params={
        "action": "query", "generator": "search", "gsrsearch": f"{q} filetype:{kind}", "gsrnamespace": 6,
        "gsrlimit": n, "prop": "imageinfo", "iiprop": "url|extmetadata|size", "format": "json"}).json()
    print(f"\n### Commons {kind}: {q}", flush=True)
    for pg in sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99)):
        ii = pg["imageinfo"][0]; em = ii.get("extmetadata", {})
        lic = re.sub("<[^>]+>", "", em.get("LicenseShortName", {}).get("value", ""))
        art = re.sub("<[^>]+>", "", em.get("Artist", {}).get("value", ""))[:50]
        print(f"  {pg['title']} | {lic} | {art} | {ii.get('width')}x{ii.get('height')} | {ii.get('size', 0) / 1e6:.0f} MB | {ii.get('duration', '')}")


QUERIES = [
    'mediatype:movies AND nixon AND (1971 OR economic OR gold OR dollar OR "wage and price" OR freeze)',
    'mediatype:movies AND ("new economic policy" OR "challenge of peace")',
    'mediatype:movies AND ("bretton woods" OR "monetary conference" OR "international monetary fund")',
    'mediatype:movies AND ("fort knox" OR "gold reserve" OR "gold bars" OR "bullion")',
    'mediatype:movies AND (connally OR volcker OR "arthur burns")',
    'mediatype:movies AND collection:universal_newsreels AND (gold OR dollar OR monetary OR devaluation OR inflation)',
    'mediatype:movies AND (prelinger) AND (inflation OR dollar OR gold OR "cost of living" OR prices) AND year:[1945 TO 1985]',
    'mediatype:movies AND ("stock exchange" OR "wall street") AND year:[1960 TO 1980]',
    'mediatype:movies AND (supermarket OR groceries OR "price freeze" OR "price controls") AND year:[1965 TO 1980]',
    'mediatype:movies AND (de gaulle) AND (gold OR dollar OR press)',
    'mediatype:movies AND (nixon) AND (speech OR address) AND year:[1969 TO 1974]',
]
for q in QUERIES:
    try:
        ia(q)
    except Exception as e:
        print("  ERR", e)

for q in ["Nixon 1971 address economy", "Nixon new economic policy", "Richard Nixon speech", "Bretton Woods conference",
          "Fort Knox gold", "Paul Volcker", "John Connally", "gold bars", "Nixon address nation"]:
    for kind in ("video", "bitmap"):
        try:
            commons(q, kind)
        except Exception as e:
            print("  ERR", e)

# Candidate items for the address itself: print their files and rights.
cands = []
for q in ['mediatype:movies AND nixon AND (1971 OR economic OR gold OR dollar OR "new economic")',
          'mediatype:movies AND ("new economic policy" OR "challenge of peace")']:
    try:
        r = requests.get("https://archive.org/advancedsearch.php", headers=H, timeout=60, params={
            "q": q, "fl[]": ["identifier"], "rows": 25, "output": "json"}).json()
        cands += [d["identifier"] for d in r["response"]["docs"]]
    except Exception as e:
        print("ERR", e)
for ident in list(dict.fromkeys(cands))[:25]:
    try:
        ia_files(ident)
    except Exception as e:
        print("ERR", ident, e)

# Transcribe the IDs passed on the command line (first run: none; second run: the chosen address file).
for arg in sys.argv[1:]:
    ident, _, fname = arg.partition("/")
    j = requests.get(f"https://archive.org/metadata/{ident}", headers=H, timeout=60).json()
    files = [f for f in j["files"] if f["name"].lower().endswith(".mp4")]
    f = next((x for x in files if x["name"] == fname), None) or min(files, key=lambda f: int(f.get("size", 0) or 0))
    url = f"https://archive.org/download/{ident}/{requests.utils.quote(f['name'])}"
    print("\n### TRANSCRIBE", url, flush=True)
    with requests.get(url, headers=H, timeout=300, stream=True) as r:
        with open("/tmp/a.mp4", "wb") as o:
            for c in r.iter_content(1 << 20):
                o.write(c)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/a.mp4", "-ac", "1", "-ar", "16000", "/tmp/a.wav"], check=True)
    print(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height,codec_name,r_frame_rate:format=duration",
                          "-of", "compact", "/tmp/a.mp4"], capture_output=True, text=True).stdout)
    from faster_whisper import WhisperModel
    m = WhisperModel("base.en", device="cpu", compute_type="int8")
    segs, _ = m.transcribe("/tmp/a.wav", word_timestamps=False, vad_filter=True)
    for s in segs:
        print(f"[{s.start:7.1f} - {s.end:7.1f}] {s.text.strip()}", flush=True)
