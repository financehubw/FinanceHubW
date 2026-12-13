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
import wave, numpy as np
with wave.open("/tmp/a.wav") as wf:
    pcm = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768
segs, _ = m.transcribe(pcm, word_timestamps=True, vad_filter=False)
for s in segs:
    print(f"[{s.start:7.2f} - {s.end:7.2f}] {s.text.strip()}", flush=True)
    print("   W:", " ".join(f"{w.word.strip()}@{w.start:.2f}" for w in s.words), flush=True)
