"""Generate the FINAL narration, one wav per line, for vo.py to assemble (gaps, timings and captions are rebuilt
automatically). Input: voice_lines.tsv (303 lines, ~20,600 characters). Output: out/vo/final/<line_id>.wav

  Chatterbox (free, MIT; GPU strongly advised, e.g. Kaggle T4):
      pip install chatterbox-tts soundfile
      python voice_final.py chatterbox
  ElevenLabs (PAID: needs a plan with >= 21,000 characters left; Kabir's yes required):
      export ELEVENLABS_API_KEY=...  ELEVEN_VOICE_ID=<id chosen in the ElevenLabs voice library>
      python voice_final.py elevenlabs
Both skip lines already on disk, so a stopped run continues where it left off and nothing is paid for twice.
ElevenLabs: stop at the first error. Do not loop retries (each call is billed).
Then:  VO_EXT=out/vo/final python vo.py   &&   python assemble.py --name=nixon_master_final
"""
import os, sys, time
from pathlib import Path
import numpy as np, soundfile as sf

HERE = Path(__file__).parent
OUT = HERE / "out/vo/final"; OUT.mkdir(parents=True, exist_ok=True)
LINES = [l.split("\t", 1) for l in (HERE / "voice_lines.tsv").read_text().splitlines() if "\t" in l]

def todo():
    return [(i, t) for i, t in LINES if not (OUT / f"{i}.wav").exists()]

def chatterbox():
    import torch
    from chatterbox.tts import ChatterboxTTS
    dev = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    m = ChatterboxTTS.from_pretrained(device=dev)       # built-in default voice; no cloning
    for n, (i, t) in enumerate(todo()):
        w = m.generate(t, exaggeration=0.35, cfg_weight=0.45)
        sf.write(OUT / f"{i}.wav", w.squeeze(0).cpu().numpy(), m.sr); print(n, i)

def elevenlabs():
    import requests
    key, voice = os.environ["ELEVENLABS_API_KEY"], os.environ["ELEVEN_VOICE_ID"]
    need = sum(len(t) for _, t in todo()); print("characters to bill:", need)
    if input("type YES to spend them: ") != "YES":
        sys.exit("stopped, nothing billed")
    for i, t in todo():
        r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=pcm_44100",
                          headers={"xi-api-key": key}, timeout=120,
                          json={"text": t, "model_id": "eleven_multilingual_v2",
                                "voice_settings": {"stability": 0.55, "similarity_boost": 0.75, "style": 0.1}})
        if r.status_code != 200:
            sys.exit(f"ElevenLabs error on line {i}: {r.status_code} {r.text[:200]}  (re-run continues from here)")
        sf.write(OUT / f"{i}.wav", np.frombuffer(r.content, dtype=np.int16), 44100); print(i); time.sleep(0.3)

if __name__ == "__main__":
    {"chatterbox": chatterbox, "elevenlabs": elevenlabs}[sys.argv[1]]()
    print("missing lines:", len(todo()))
