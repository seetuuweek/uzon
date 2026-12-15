# Synthesized sound for the Mio clip (48 kHz stereo, exactly 6.0 s): rain bed, paper tear, rain-on-paper patter,
# paper flaps, whoosh; the voice line at T0. No music, no narration. Writes public/mix.wav + audio/stems/*.wav.
import json, wave, numpy as np
SR, DUR = 48000, 6.0
N = int(SR * DUR)
rng = np.random.default_rng(7)
t = np.arange(N) / SR

def onepole(x, a):  # simple low-pass
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
def lp(x, fc): return onepole(x, 1 - np.exp(-2 * np.pi * fc / SR))
def hp(x, fc): return x - lp(x, fc)
def env(n, a, d): e = np.ones(n); na = int(a * SR); e[:na] = np.linspace(0, 1, na); e *= np.exp(-np.arange(n) / (d * SR)) ** 1; return e
def place(buf, x, at):
    i = int(at * SR); j = min(len(buf), i + len(x)); buf[i:j] += x[: j - i]

# ---- rain bed: pink-ish noise + dense droplet clicks, stereo decorrelated
def rain(seed):
    r = np.random.default_rng(seed)
    w = r.standard_normal(N)
    bed = hp(lp(w, 5200), 300) * 0.22
    drops = np.zeros(N)
    for _ in range(int(DUR * 900)):
        at = r.random() * DUR; n = int(SR * 0.012)
        d = r.standard_normal(n) * np.exp(-np.arange(n) / (SR * 0.0025)) * (0.05 + r.random() * 0.25)
        place(drops, d, at)
    return bed + hp(drops, 1500)
rainL, rainR = rain(1), rain(2)
# heavier during shot 1 (close to the asphalt), steady after; slight duck under the voice
gain = np.interp(t, [0, 1.0, 1.15, 6], [1.15, 1.15, 0.8, 0.8])
rainL *= gain; rainR *= gain

sfx = np.zeros(N)
# ---- paper tearing as the hand pushes through (0.3-0.9 s): band-passed crackle bursts with rising density
tear = np.zeros(int(SR * 0.65))
for k in range(220):
    at = (k / 220) ** 0.7 * 0.6; n = int(SR * (0.004 + rng.random() * 0.01))
    b = rng.standard_normal(n) * np.exp(-np.arange(n) / (SR * 0.003)) * (0.3 + rng.random())
    i = int(at * SR); tear[i:i + n] += b[: len(tear) - i]
tear = hp(lp(tear, 6500), 900) * np.interp(np.arange(len(tear)) / SR, [0, 0.1, 0.5, 0.65], [0.3, 1, 0.9, 0])
place(sfx, tear * 0.5, 0.30)
# ---- raindrops on paper (1.0-4.3 s): dry, crisp "tik" on a flat card, sparse
pat = np.zeros(N)
for _ in range(110):
    at = 1.0 + rng.random() * 3.3; n = int(SR * 0.02)
    d = np.sin(2 * np.pi * (1800 + rng.random() * 1400) * np.arange(n) / SR) * np.exp(-np.arange(n) / (SR * 0.004)) * (0.15 + rng.random() * 0.25)
    place(pat, d, at)
sfx += hp(pat, 900)
# ---- soft paper flap (turn out at 4.33 s, back at 4.80 s): low swish + papery flutter
def flap(length=0.22):
    n = int(SR * length); w = rng.standard_normal(n)
    e = np.sin(np.pi * np.arange(n) / n) ** 2
    flutter = 1 + 0.6 * np.sin(2 * np.pi * 28 * np.arange(n) / SR)
    return lp(hp(w, 250), 2600) * e * flutter * 0.55
place(sfx, flap(), 4.33); place(sfx, flap(0.2) * 0.8, 4.80)
# ---- whoosh for the whip-pan (5.0-5.35 s): noise swept band, rising then falling
n = int(SR * 0.45); w = rng.standard_normal(n); u = np.arange(n) / n
sweep = np.zeros(n); acc = 0.0
fc = 300 + 3200 * np.sin(np.pi * u) ** 1.5
for i in range(n):
    a = 1 - np.exp(-2 * np.pi * fc[i] / SR); acc += a * (w[i] - acc); sweep[i] = acc
whoosh = hp(sweep, 150) * np.sin(np.pi * u) ** 1.2 * 0.6
place(sfx, whoosh, 4.98)

# ---- voice
vw = wave.open("audio/voice.wav"); vsr = vw.getframerate()
v = np.frombuffer(vw.readframes(vw.getnframes()), dtype=np.int16).astype(np.float64) / 32768
assert vsr == SR, vsr
T0 = json.load(open("src/mio/mouth.json"))["t0"]
voice = np.zeros(N); place(voice, v * 1.9, T0)

# whoosh pans left->right, everything else centred
pan = np.zeros(N); i0 = int(4.98 * SR); pan[i0:i0 + n] = np.linspace(-0.8, 0.8, n)
L = rainL * 0.33 + sfx * (1 - np.clip(pan, 0, 1)) + voice
R = rainR * 0.33 + sfx * (1 + np.clip(pan, -1, 0)) + voice
mix = np.stack([L, R], 1)
mix *= 0.9 / np.abs(mix).max()   # peak-normalise (no clipping); final loudness by ffmpeg loudnorm
mix = np.clip(mix, -0.99, 0.99)
fade = np.ones(N); fade[-int(0.08 * SR):] = np.linspace(1, 0, int(0.08 * SR)); mix *= fade[:, None]

def save(path, x):
    x = np.atleast_2d(x.T).T if x.ndim == 1 else x
    w = wave.open(path, "wb"); w.setnchannels(x.shape[1] if x.ndim == 2 else 1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
import os; os.makedirs("audio/stems", exist_ok=True)
save("audio/stems/rain.wav", np.stack([rainL, rainR], 1) * 0.5)
save("audio/stems/sfx.wav", sfx * 0.5)
save("audio/stems/voice.wav", voice)
save("audio/mix_raw.wav", mix)
print("ok", mix.shape, "peak", float(np.abs(mix).max()))
