"""Runs inside a Kaggle GPU notebook: renders the 3D shots at film quality (high samples, every frame native,
motion blur) and leaves the mp4s in /kaggle/working for the GitHub workflow to collect."""
import json, os, subprocess, sys
W = "/kaggle/working"
cfg = globals().get("CFG") or json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "job.json")))
# Kaggle's Python moved past what bpy 4.2 supports, so use the real Blender 4.2 LTS build (same version as the laptop).
BL = f"{W}/blender-4.2.3-linux-x64/blender"
if not os.path.exists(BL):
    subprocess.run(f"cd {W} && wget -q https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz"
                   " && tar xf blender-4.2.3-linux-x64.tar.xz && rm blender-4.2.3-linux-x64.tar.xz", shell=True, check=True)
    subprocess.run("apt-get install -y -q libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libsm6 libxkbcommon0 > /dev/null 2>&1", shell=True)
subprocess.run(f"{BL} -b --python-expr \"import ensurepip,subprocess,sys;ensurepip.bootstrap();subprocess.run([sys.executable,'-m','pip','install','-q','pillow'])\"", shell=True)
subprocess.run(f"git clone -q --depth 1 https://github.com/{cfg['repo']}.git {W}/repo", shell=True, check=True)
env = dict(os.environ, CYCLES_GPU="1", FRAME_STEP="1", NOISE="0.005", DIRECT_MP4="1")   # every frame rendered natively, very low noise
for shot in cfg["shots"]:
    for v in cfg["variants"]:
        fr = f"{W}/f_{shot}_{v}"; os.makedirs(fr, exist_ok=True)
        r = subprocess.run([BL, "-b", "--python", f"{W}/repo/longform/blender/hero.py", "--", shot, fr, str(cfg["frames"]), str(cfg["samples"]), str(v)], env=env)
        if r.returncode: print("FAILED", shot, v); continue
        subprocess.run(f"mv {fr}/hero_{shot}_{v}.mp4 {W}/ && rm -rf {fr}", shell=True); print("DONE", shot, v, flush=True)
# Leave only the finished mp4s in the output, so collecting them is fast (not the whole Blender install).
subprocess.run(f"rm -rf {W}/blender-4.2.3-linux-x64 {W}/repo {W}/f_*", shell=True)
