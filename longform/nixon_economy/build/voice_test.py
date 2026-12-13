"""Narrator A/B: Chatterbox (default voice, no cloning) vs Kokoro am_michael.
Text: voice_test_text.txt (cold open + chapter 1, ~3,000 chars).

Laptop (NVIDIA GPU, or Apple MPS; CPU works but is slow):
    pip install chatterbox-tts kokoro-onnx soundfile numpy
    python voice_test.py
Kaggle (free GPU): new notebook -> Settings: Accelerator GPU T4, Internet ON ->
    !pip -q install chatterbox-tts kokoro-onnx soundfile
    upload voice_test.py + voice_test_text.txt, then  !python voice_test.py
Outputs: vt_chatterbox.wav, vt_kokoro.wav (24 kHz). Listen, score, keep the winner.
Kokoro models: kokoro-v1.0.onnx + voices-v1.0.bin from
github.com/thewh1teagle/kokoro-onnx/releases (model-files-v1.0), placed next to this file.
Note: Chatterbox adds Resemble's inaudible PerTh watermark to every output.
"""
import os, numpy as np, soundfile as sf
lines = [l.strip() for l in open(os.path.join(os.path.dirname(__file__) or ".", "voice_test_text.txt")) if l.strip()]
gap = lambda sr, s: np.zeros(int(sr * s), dtype=np.float32)

def chatterbox():
    import torch
    from chatterbox.tts import ChatterboxTTS
    dev = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    m = ChatterboxTTS.from_pretrained(device=dev)          # built-in default voice; no audio_prompt_path
    out = []
    for i, t in enumerate(lines):
        w = m.generate(t, exaggeration=0.35, cfg_weight=0.45)  # calm, measured documentary read
        out += [w.squeeze(0).cpu().numpy().astype(np.float32), gap(m.sr, 0.35)]
        print(f"chatterbox {i+1}/{len(lines)}")
    sf.write("vt_chatterbox.wav", np.concatenate(out), m.sr)

def kokoro():
    from kokoro_onnx import Kokoro
    k = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin"); out = []; sr = 24000
    for t in lines:
        a, sr = k.create(t, voice="am_michael", speed=0.95, lang="en-us")
        out += [a.astype(np.float32), gap(sr, 0.35)]
    sf.write("vt_kokoro.wav", np.concatenate(out), sr)

if __name__ == "__main__":
    for f in (kokoro, chatterbox):
        try: f()
        except Exception as e: print(f.__name__, "FAILED:", e)
