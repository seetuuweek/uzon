"""Music + SFX for 'Вақт тўхтади' (30 s, no voice). Writes audio/bek_raw.wav; ffmpeg loudnorm -> public/bek_mix.wav."""
import numpy as np, wave, subprocess, os
SR = 48000; T = 30.0; N = int(SR * T)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def env(n, a=0.002, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)

def lp(x, k):  # one-pole lowpass, k in (0,1)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc += k * (x[i] - acc); y[i] = acc
    return y

def lp_fast(x, cutoff):
    # FFT brickwall-ish lowpass (smooth roll-off)
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (fr / cutoff) ** 4)
    return np.fft.irfft(X, len(x))

def add(buf, x, at, g=1.0):
    i = int(at * SR); j = min(len(buf), i + len(x))
    if j > i: buf[i:j] += g * x[: j - i]

def mtof(m): return 440 * 2 ** ((m - 69) / 12)

# ---------------- music: playful marimba + pizzicato bass, 120 bpm, C major ----------------
BPM = 120; BEAT = 60 / BPM; BAR = 4 * BEAT
def marimba(m, dur=0.5, g=1.0):
    n = int(SR * dur); t = np.arange(n) / SR; f = mtof(m)
    x = np.sin(2 * np.pi * f * t) * env(n, 0.001, 0.22) + 0.25 * np.sin(2 * np.pi * f * 4 * t) * env(n, 0.001, 0.04)
    return g * x
def pizz(m, dur=0.4, g=1.0):
    n = int(SR * dur); t = np.arange(n) / SR; f = mtof(m)
    x = sum((1 / k) * np.sin(2 * np.pi * f * k * t) for k in range(1, 6)) * env(n, 0.002, 0.12)
    return g * x
def hat(g=1.0):
    n = int(SR * 0.05); x = rng.standard_normal(n) * env(n, 0.0005, 0.012)
    return g * np.diff(np.concatenate([[0], x]))

chords = [(60, [60, 64, 67]), (57, [57, 60, 64]), (53, [53, 57, 60]), (55, [55, 59, 62])]  # C Am F G
melody = [72, 76, 79, 76, 74, 72, 74, 76, 72, 69, 72, 74, 77, 76, 74, 71]  # 8ths, 2 bars per row-ish
music = np.zeros(N)
nbars = int(T / BAR) + 1
for b in range(nbars):
    root, tri = chords[b % 4]; t0 = b * BAR
    for k in range(4):
        add(music, pizz(root - 12 if k % 2 == 0 else root - 5, 0.45, 0.55), t0 + k * BEAT)
        add(music, hat(0.25 if k % 2 else 0.12), t0 + k * BEAT + BEAT / 2)
    for k in range(8):  # arpeggio / melody in 8ths
        m = melody[(b * 8 + k) % len(melody)] if b % 2 else tri[k % 3] + 12
        add(music, marimba(m, 0.5, 0.42 if k % 2 == 0 else 0.3), t0 + k * BEAT / 2)
# final cadence hit on the last beat
add(music, marimba(84, 1.5, 0.6) + marimba(76, 1.5, 0.4), 29.0)

# time sections
S_STOP, S_REW, S_STOP2, S_RUN = (0, 8), (8, 14), (14, 20), (20, 30)
def mask(a, b, fade=0.08):
    m = np.clip((t_all - a) / fade, 0, 1) * np.clip((b - t_all) / fade, 0, 1); return m

# frozen: music muffled + quiet (like heard through glass); run: full
muffled = lp_fast(music, 450) * 0.55
# rewind: the run music reversed and sped up 1.6x, with a slight wobble
seg = music[int(20 * SR): int(30 * SR)][::-1]
idx = np.arange(int(6 * SR)) * 1.6 + 300 * np.sin(np.arange(int(6 * SR)) / SR * 2 * np.pi * 3)
idx = np.clip(idx, 0, len(seg) - 2)
rev = np.interp(idx, np.arange(len(seg)), seg)
rev_full = np.zeros(N); add(rev_full, rev, 8.0)
mix = muffled * (mask(*S_STOP) + mask(*S_STOP2)) + rev_full * mask(*S_REW) * 0.7 + music * mask(*S_RUN, fade=0.02)

# ---------------- SFX ----------------
sfx = np.zeros(N)
def tick(hi=True):
    n = int(SR * 0.03); t = np.arange(n) / SR
    return np.sin(2 * np.pi * (3200 if hi else 2400) * t) * env(n, 0.0003, 0.006)
for a, b in (S_STOP, S_STOP2):
    k = 0; x = a + 0.35
    while x < b - 0.2:
        add(sfx, tick(k % 2 == 0), x, 0.5); x += 0.5; k += 1

def whoosh(dur=0.5, up=True, g=1.0):
    n = int(SR * dur); t = np.arange(n) / SR; x = rng.standard_normal(n)
    sh = np.sin(np.pi * t / dur) ** 2
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR)
    centre = 1500 if up else 800
    X *= np.exp(-((fr - centre) / 900) ** 2)
    return g * np.fft.irfft(X, n) * sh / 3
def stinger_freeze():  # reversed shimmer into a soft "glass" hit
    n = int(SR * 0.6); t = np.arange(n) / SR
    rise = whoosh(0.35, True, 1.0)
    hit = sum(np.sin(2 * np.pi * f * t) * env(n, 0.001, 0.25) for f in (1568, 2093, 2637)) / 3
    out = np.zeros(int(SR * 1.0)); out[: len(rise)] += rise; out[int(0.3 * SR): int(0.3 * SR) + n] += hit * 0.8
    return out
def tape_rewind(dur):
    n = int(SR * dur); t = np.arange(n) / SR
    f = 900 + 500 * np.sin(2 * np.pi * 0.7 * t) + 150 * np.sin(2 * np.pi * 9 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = 0.25 * np.sin(ph) + 0.15 * np.sin(2 * ph) + 0.08 * lp_fast(rng.standard_normal(n), 3000)
    sh = np.clip(t / 0.3, 0, 1) * np.clip((dur - t) / 0.3, 0, 1)
    return x * sh
def play_stinger():
    n = int(SR * 0.4); t = np.arange(n) / SR
    f = np.linspace(400, 1200, n); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * env(n, 0.005, 0.12) * 0.6
def crash():
    n = int(SR * 1.4); t = np.arange(n) / SR
    noise = rng.standard_normal(n) * env(n, 0.001, 0.25)
    thud = np.sin(2 * np.pi * (70 + 60 * np.exp(-t / 0.05)) * t) * env(n, 0.001, 0.18) * 1.5
    metal = sum(np.sin(2 * np.pi * f * t) * env(n, 0.001, d) for f, d in ((523, 0.5), (1210, 0.35), (1987, 0.25), (2811, 0.2))) / 3
    wood = lp_fast(rng.standard_normal(n), 1200) * env(n, 0.001, 0.08) * 2
    rattle = np.zeros(n)
    for k in range(10):
        i = int((0.12 + 0.07 * k + 0.02 * rng.random()) * SR)
        m = int(0.03 * SR); rattle[i:i + m] += rng.standard_normal(m) * env(m, 0.0005, 0.008) * (1 - k / 10)
    return 0.5 * noise + thud + 0.6 * metal + wood + 0.6 * rattle
def plop(g=1.0):
    n = int(SR * 0.12); t = np.arange(n) / SR
    f = 300 * np.exp(-t / 0.03) + 120
    return g * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.04)
def bonk():  # hollow wooden knock + cartoon boing
    n = int(SR * 0.3); t = np.arange(n) / SR
    knock = sum(np.sin(2 * np.pi * f * t) * env(n, 0.0005, 0.05) for f in (420, 910, 1650)) / 2
    m = int(SR * 0.7); tt = np.arange(m) / SR
    fb = 220 + 120 * np.sin(2 * np.pi * 11 * tt) * np.exp(-tt / 0.3)
    boing = np.sin(2 * np.pi * np.cumsum(fb) / SR) * env(m, 0.005, 0.25) * 0.5
    out = np.zeros(m + int(0.05 * SR)); out[:n] += knock * 1.4; out[int(0.04 * SR): int(0.04 * SR) + m] += boing
    return out
def womp():  # sad slide, two notes
    out = np.zeros(int(SR * 1.3))
    for k, (m0, d) in enumerate(((55, 0.35), (53, 0.8))):
        n = int(SR * d); t = np.arange(n) / SR
        f = mtof(m0) * (1 - 0.03 * t / d) * (1 + 0.01 * np.sin(2 * np.pi * 6 * t))
        ph = 2 * np.pi * np.cumsum(f) / SR
        x = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.08)
        add(out, x * 0.35, 0.4 * k)
    return out

add(sfx, stinger_freeze(), 0.0, 0.9)
add(sfx, whoosh(0.5, False, 1.2), 7.85)
add(sfx, tape_rewind(5.9), 8.05, 0.9)
add(sfx, stinger_freeze(), 13.85, 0.8)
add(sfx, play_stinger(), 20.0, 1.0)
add(sfx, whoosh(0.45, True, 0.9), 20.35)       # scooter rushes in
add(sfx, crash(), 623 / 30, 1.0)
for k, at in enumerate((21.05, 21.25, 21.4, 21.6, 21.8, 21.95)):
    add(sfx, plop(0.7 + 0.1 * (k % 3)), at)
add(sfx, bonk(), 660 / 30, 1.2)
add(sfx, plop(0.9), 660 / 30 + 0.25); add(sfx, plop(0.8), 660 / 30 + 0.45)  # somsas land on the lid
add(sfx, womp(), 24.6, 0.9)

out = mix * 0.55 + sfx * 0.8
fade = np.clip((T - t_all) / 0.4, 0, 1); out *= fade
out = out / np.max(np.abs(out)) * 0.9
st = np.stack([out, out], 1)
os.makedirs("audio", exist_ok=True)
with wave.open("audio/bek_raw.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "audio/bek_raw.wav", "-af", "loudnorm=I=-14:TP=-1:LRA=11", "-ar", "48000", "-t", "30", "public/bek_mix.wav"], check=True)
print("ok")
