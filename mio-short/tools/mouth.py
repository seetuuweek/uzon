# Per-frame mouth openness (0..1) from the voice RMS envelope, 30 fps, voice placed at T0 seconds.
import json, sys, wave, numpy as np
T0, FPS, TOTAL = 1.25, 30, 180
w = wave.open(sys.argv[1]); sr = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
hop = sr // FPS
rms = np.array([np.sqrt(np.mean(x[i*hop:(i+1)*hop]**2)) if i*hop < len(x) else 0 for i in range(int(len(x)/hop)+1)])
v = np.clip((rms - 0.012) / (np.percentile(rms[rms > 0.012], 90) - 0.012 + 1e-9), 0, 1) if (rms > 0.012).any() else rms*0
# syllable chatter: quantise to closed / half / open so the drawn mouth snaps like animation
q = np.where(v < 0.12, 0, np.where(v < 0.5, 1, 2))
out = [0] * TOTAL
start = round(T0 * FPS)
for i, k in enumerate(q):
    if 0 <= start + i < TOTAL: out[start + i] = int(k)
json.dump({"t0": T0, "dur": len(x) / sr, "mouth": out}, open(sys.argv[2], "w"))
print("frames talking:", sum(1 for k in out if k), "voice ends at", round(T0 + len(x)/sr, 2), "s")
