# Frame QA: black / white / frozen spans and pop (big jump) frames, plus loudness. usage: python3 tools/qa.py video.mp4
import subprocess, sys, numpy as np
v = sys.argv[1]
W, H = 108, 192
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", v, "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32) / 255
print("frames", len(fr))
m = fr.mean((1, 2))
print("black frames", int((m < 0.03).sum()), " white frames", int((m > 0.95).sum()))
d = np.abs(np.diff(fr, axis=0)).mean((1, 2))
frozen = 0; run = 0
for x in d:
    run = run + 1 if x < 0.0015 else 0
    frozen = max(frozen, run)
print("longest frozen span (frames)", frozen)
cuts = [i + 1 for i, x in enumerate(d) if x > 0.12]
print("big jumps at frames", cuts, "(expected cuts: 30)")
print("luma mean min/max", round(float(m.min()), 3), round(float(m.max()), 3))
out = subprocess.run(["ffmpeg", "-hide_banner", "-i", v, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print([l.strip() for l in out.splitlines() if "I:" in l or "Peak:" in l][-2:])
