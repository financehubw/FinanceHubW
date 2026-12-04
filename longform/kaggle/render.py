"""Runs inside a Kaggle GPU notebook: renders the 3D shots at film quality (high samples, every frame native,
motion blur) and leaves the mp4s in /kaggle/working for the GitHub workflow to collect."""
import json, os, subprocess, sys
W = "/kaggle/working"
cfg = globals().get("CFG") or json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "job.json")))
subprocess.run("pip install -q bpy==4.2.0 pillow", shell=True, check=True)
subprocess.run(f"git clone -q --depth 1 https://github.com/{cfg['repo']}.git {W}/repo", shell=True, check=True)
env = dict(os.environ, CYCLES_GPU="1", FRAME_STEP="1", NOISE="0.005", DIRECT_MP4="1")   # every frame rendered natively, very low noise
for shot in cfg["shots"]:
    for v in cfg["variants"]:
        fr = f"{W}/f_{shot}_{v}"; os.makedirs(fr, exist_ok=True)
        r = subprocess.run([sys.executable, f"{W}/repo/longform/blender/hero.py", shot, fr, str(cfg["frames"]), str(cfg["samples"]), str(v)], env=env)
        if r.returncode: print("FAILED", shot, v); continue
        subprocess.run(f"mv {fr}/hero_{shot}_{v}.mp4 {W}/ && rm -rf {fr}", shell=True); print("DONE", shot, v, flush=True)
