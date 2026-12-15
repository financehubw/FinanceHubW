"""Static-hold check: flags any stretch longer than --max seconds where the picture does not move.
Grain is removed first (heavy blur on a 96x54 copy), so only real motion counts: a push-in, a pan, an animation or a cut.
    python qc_motion.py VIDEO [--max 5.5]"""
import subprocess, sys
import numpy as np
v = sys.argv[1]; MAX = float(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 5.5
FPS, W, H = 5, 96, 54
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", v, "-vf", f"fps={FPS},scale={W * 4}:{H * 4},gblur=sigma=6,scale={W}:{H}",
                      "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
d = np.abs(fr[FPS:] - fr[:-FPS]).mean(axis=(1, 2))          # change over 1 s
still = d < 0.35
runs, i = [], 0
while i < len(still):
    if still[i]:
        j = i
        while j < len(still) and still[j]: j += 1
        if (j - i) / FPS + 1 > MAX: runs.append((i / FPS, (j / FPS) + 1))
        i = j
    else: i += 1
print(f"{v}: {len(fr) / FPS:.1f}s analysed; 1-s change median {np.median(d):.2f}, min {d.min():.2f}")
print("static holds >", MAX, "s:", "none" if not runs else ", ".join(f"{a:.1f}-{b:.1f}s" for a, b in runs))
