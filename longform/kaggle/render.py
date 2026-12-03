"""Runs inside a Kaggle GPU notebook: renders the 3D shots at film quality (high samples, every frame native,
motion blur) and leaves the mp4s in /kaggle/working for the GitHub workflow to collect."""
import json, os, subprocess, sys
W = "/kaggle/working"
cfg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "job.json")))
subprocess.run("pip install -q bpy==4.2.0 pillow", shell=True, check=True)
subprocess.run(f"git clone -q --depth 1 https://github.com/{cfg['repo']}.git {W}/repo", shell=True, check=True)
env = dict(os.environ, CYCLES_GPU="1", FRAME_STEP="1", NOISE="0.005")   # every frame rendered natively, very low noise
for shot in cfg["shots"]:
    for v in cfg["variants"]:
        fr = f"{W}/f_{shot}_{v}"; os.makedirs(fr, exist_ok=True)
        r = subprocess.run([sys.executable, f"{W}/repo/longform/blender/hero.py", shot, fr, str(cfg["frames"]), str(cfg["samples"]), str(v)], env=env)
        if r.returncode: print("FAILED", shot, v); continue
        out = f"{W}/hero_{shot}_{v}.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "25", "-pattern_type", "glob", "-i", f"{fr}/{shot}_{v}_*.png",
                        "-vf", "scale=1920:1080:flags=lanczos,format=yuv420p",
                        "-c:v", "libx264", "-preset", "veryslow", "-crf", "14", "-tune", "film", out], check=True)
        subprocess.run(f"rm -rf {fr}", shell=True); print("DONE", out, flush=True)
