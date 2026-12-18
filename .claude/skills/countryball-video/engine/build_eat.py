import sys, math, subprocess, re, os
import numpy as np, soundfile as sf, cv2, shapefile
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines import LINES
_HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_HERE, 'config_early.py')).read())
D = sys.argv[1]
PREVIEW = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
W, H, FPS = 1080, 1920, 30
CX, CY = 540.0, 880.0
cv2.setNumThreads(1)
# ---------------- timing / narration ----------------
VO = [sf.read(f"{D}/vo/l{i}.wav") for i in range(len(LINES))]
SR = VO[0][1]
vlen = [len(a) / SR for a, _ in VO]
mins = MINS
durs = [round(max(v + 0.6, m), 1) for v, m in zip(vlen, mins)]
starts = [float(x) for x in np.cumsum([0] + durs[:-1])]
NB = len(durs); TOTAL = float(sum(durs)); VO_OFF = 0.3

def voiced_bounds(a):
    a = a.mean(1) if a.ndim > 1 else a
    idx = np.where(np.abs(a) > 0.02)[0]
    return idx[0] / SR, idx[-1] / SR
WORDS = []
for i, line in enumerate(LINES):
    v0, v1 = voiced_bounds(VO[i][0]); ws = line.split(); wts = []
    for w in ws:
        wts.append(len(re.sub(r'[^\w]', '', w)) + 2.5)
        wts.append(4 if w[-1] in ',:;' else 7 if w[-1] in '.?!' else 0)
    tot = sum(wts); t = starts[i] + VO_OFF + v0; span = v1 - v0
    for j, w in enumerate(ws):
        d = wts[2 * j] / tot * span; p = wts[2 * j + 1] / tot * span
        WORDS.append((t, t + d, w, i)); t += d + p
CHUNKS = []; cur = []
for wd in WORDS:
    if cur and (len(cur) >= 3 or cur[-1][2][-1] in ',.?!:' or wd[3] != cur[-1][3]):
        CHUNKS.append(cur); cur = []
    cur.append(wd)
if cur: CHUNKS.append(cur)
def word_t(beat, word):
    return next(w[0] for w in WORDS if w[3] == beat and w[2].lower().startswith(word)) - starts[beat]

BG = (8, 14, 26); WHITE = (255, 255, 255); CYAN = (0, 214, 255); GOLD = (255, 206, 40); YEL = (255, 226, 60)
RED = (255, 96, 60); ORANGE = (255, 150, 60)
UZB_BLUE = (0, 153, 181)
HRED = (205, 42, 62); HGRN = (67, 111, 77)
BEATS = [
  dict(ac=HRED, head="HUNGARY IS HUNGRY", emo="\U0001F1ED\U0001F1FA", stat="93,030 km² · 9.6M people", key={"HUNGRY"}),
  dict(ac=GOLD, head="STEP 1: AUSTRIA", emo="\U0001F1E6\U0001F1F9", stat="Austria-Hungary, 1867–1918", key={"AUSTRIA"}),
  dict(ac=GOLD, head="STEP 2: SLOVAKIA", emo="\U0001F1F8\U0001F1F0", stat="+49,035 km² in one bite", key={"SLOVAKIA"}),
  dict(ac=GOLD, head="STEP 3: A BEACH!", emo="\U0001F3D6\uFE0F", stat="Landlocked → Adriatic coast", key={"BEACH!"}),
  dict(ac=GOLD, head="STEP 4: TWO SEAS", emo="\U0001F30A", stat="Adriatic + Black Sea", key={"SEAS"}),
  dict(ac=GOLD, head="THE BIGGEST MEAL", emo="\U0001F1FA\U0001F1E6", stat="+603,550 km²", key={"BIGGEST"}),
  dict(ac=HRED, head="13× BIGGER", emo="\U0001F30D", stat="~1.22M km² > France + Spain", key={"13×"}),
  dict(ac=HRED, head="WHO'S NEXT?", emo="\u26A0\uFE0F", stat="Fictional scenario · #countryballs", key={"NEXT?"}),
]
def drop(bi, bt): return 0.0
# ---------------- easing ----------------
def clamp01(x): return min(max(x, 0.0), 1.0)
def ease_out(x): x = clamp01(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp01(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def back(x):
    x = clamp01(x); c1 = 1.9; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def lerp_ang(a, b, k):
    d = (b - a + 180) % 360 - 180
    return a + d * k

# ---------------- text ----------------
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FS = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
FE = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
_fc = {}
def F(p, s):
    k = (p, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(p, s)
    return _fc[k]
def word_img(text, font, fill, stroke=6):
    d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    bb = d.textbbox((0, 0), text, font=font, stroke_width=stroke)
    im = Image.new('RGBA', (int(bb[2] - bb[0] + 24), int(bb[3] - bb[1] + 24)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((12 - bb[0], 12 - bb[1]), text, font=font, fill=fill + (255,), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    return im
_wc = {}
def cword(text, fk, fill, stroke=6):
    k = (text, fk, fill, stroke)
    if k not in _wc: _wc[k] = word_img(text, F(*fk), fill, stroke)
    return _wc[k]
_ec = {}
def emoji(ch):
    if ch not in _ec:
        im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10, 10), ch, font=F(FE, 109), embedded_color=True)
        _ec[ch] = im.crop(im.getbbox())
    return _ec[ch]
def paste_scaled(out, im, cx, cy, sc, alpha):
    if sc <= 0.02 or alpha <= 0.01: return
    if abs(sc - 1) > 0.01:
        im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
    if alpha < 0.99:
        a = np.array(im); a[..., 3] = (a[..., 3] * alpha).astype(np.uint8); im = Image.fromarray(a)
    out.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

HFK = (FB, 100)
PRE_HEAD = None; PRE_T = 0.0
def headline(out, bi, bt):
    b = BEATS[bi]
    if bi == 0 and PRE_HEAD:
        if bt < PRE_T:
            b = dict(ac=GOLD, head=PRE_HEAD, key=PRE_KEY)
            pf = 1 - clamp01((bt - (PRE_T - 0.2)) / 0.2)
        else:
            bt = bt - PRE_T; pf = 1.0
    else: pf = 1.0
    words = b['head'].split(); n = None
    if b.get('live'):
        n = f"{int(round(drop(bi, bt))):,}"
    elif 'count' in b:
        n = str(int(round(b.get('cfrom', 0) + (b['count'] - b.get('cfrom', 0)) * ease_io((bt - b.get('cstart', 0.2)) / b.get('cdur', 1.6)))))
    disp = [w.replace('{N}', n) if n is not None else w for w in words]
    ref = [w.replace('{N}', f"{b.get('count', 0):,}") for w in words]
    sp = 26; lines = [[]]; widths = [0]
    for i, w in enumerate(ref):
        if w == '|':
            lines.append([]); widths.append(0); continue
        ww = cword(w, HFK, WHITE).width - 24
        if lines[-1] and widths[-1] + sp + ww > 960: lines.append([]); widths.append(0)
        widths[-1] += (sp if lines[-1] else 0) + ww; lines[-1].append(i)
    lh = 114; y0 = 235 - (len(lines) - 1) * lh / 2
    fo = (1 - clamp01((bt - (durs[bi] - 0.25)) / 0.25) if bi < NB - 1 else 1) * pf
    for li, line in enumerate(lines):
        x = CX - widths[li] / 2
        for i in line:
            ww = cword(ref[i], HFK, WHITE).width - 24
            col = b['ac'] if words[i] in b['key'] else WHITE
            k = (bt - (0.08 + i * 0.09)) / 0.35
            paste_scaled(out, cword(disp[i], HFK, col), x + ww / 2, y0 + li * lh, back(k) if k < 1 else 1.0, clamp01(k * 2.5) * fo)
            x += ww + sp

CFK = (FB, 64)
def captions(out, t):
    for ch in CHUNKS:
        st = ch[0][0]; en = ch[-1][1] + 0.12
        if st - 0.05 <= t <= en:
            ims = [cword(w[2], CFK, WHITE, 7) for w in ch]
            sp = 18; tw = sum(i.width - 24 for i in ims) + sp * (len(ims) - 1)
            fit = min(1.0, 960 / max(tw, 1)); tw *= fit
            x = CX - tw / 2; k0 = (t - st + 0.05) / 0.18; csc = (0.85 + 0.15 * back(k0)) * fit
            for wd, im in zip(ch, ims):
                ww = (im.width - 24) * fit; active = wd[0] <= t <= wd[1] + 0.06
                if active: im = cword(wd[2], CFK, YEL, 7)
                paste_scaled(out, im, x + ww / 2, 1480, csc * (1.12 if active else 1.0), clamp01(k0 * 3))
                x += ww + sp * fit
            return
_chip = {}
def chip(text, color):
    k = (text, color)
    if k in _chip: return _chip[k]
    font = F(FS, 40); d = ImageDraw.Draw(Image.new('RGBA', (1, 1))); bb = d.textbbox((0, 0), text, font=font)
    px, py = 36, 20; w, h = int(bb[2] - bb[0] + 2 * px), int(bb[3] - bb[1] + 2 * py)
    im = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([10, 14, w + 9, h + 13], radius=h // 2, fill=(0, 0, 0, 120))
    dr.rounded_rectangle([10, 10, w + 9, h + 9], radius=h // 2, fill=(10, 18, 32, 235), outline=color + (255,), width=3)
    dr.text((10 + px - bb[0], 10 + py - bb[1]), text, font=font, fill=color + (255,))
    _chip[k] = im; return im


# ---------------- countries ----------------
RED = (206, 17, 38)
CT = {}
_rd = shapefile.Reader(os.environ.get('CB_NE', '/tmp/ne_data/wheel/geopandas/datasets/naturalearth_lowres/naturalearth_lowres.shp'))
for _sr in _rd.iterShapeRecords():
    b = _sr.shape.bbox
    if not (b[2] > -12 and b[0] < 60 and b[3] > 25 and b[1] < 72): continue
    _p = _sr.shape.points; _parts = list(_sr.shape.parts) + [len(_p)]
    CT[_sr.record[3]] = [np.array(_p[a:b_]) for a, b_ in zip(_parts, _parts[1:]) if b_ - a > 3]
PLAYERS = ['HUN', 'AUT', 'SVK', 'SVN', 'HRV', 'SRB', 'ROU', 'UKR']
PASTEL = {'UZB': (120, 200, 215), 'KAZ': (150, 200, 240), 'KGZ': (240, 150, 150), 'TJK': (245, 210, 140), 'TKM': (150, 220, 160),
          'AFG': (200, 170, 230), 'PAK': (130, 200, 150)}
OTHER = (232, 222, 196)
OCEAN = (126, 182, 214)
HOME = {'HUN': (19.3, 47.15), 'AUT': (14.4, 47.55), 'SVK': (19.6, 48.75), 'SVN': (14.8, 46.1), 'HRV': (16.6, 45.45),
        'SRB': (20.8, 44.0), 'ROU': (25.0, 45.9), 'UKR': (31.5, 49.0)}
NAMES = {'AUT': 'Austria', 'SVK': 'Slovakia', 'SVN': 'Slovenia', 'HRV': 'Croatia', 'SRB': 'Serbia', 'ROU': 'Romania', 'UKR': 'Ukraine', 'HUN': 'Hungary'}
ORDER = [('AUT', 1, 'austria'), ('SVK', 2, 'slovakia'), ('SVN', 3, 'slovenia'), ('HRV', 3, 'croatia'), ('SRB', 4, 'serbia'), ('ROU', 4, 'romania'), ('UKR', 5, 'ukraine')]
CONQ = {}
AREA = {'HUN': 93030, 'AUT': 83879, 'SVK': 49035, 'SVN': 20271, 'HRV': 56594, 'SRB': 77474, 'ROU': 238397, 'UKR': 603550}
POPM = {'HUN': 9.6, 'AUT': 9.1, 'SVK': 5.4, 'SVN': 2.1, 'HRV': 3.9, 'SRB': 6.6, 'ROU': 19.0, 'UKR': 38.0}
SIZE = {'AUT': 1.0, 'SVK': 0.85, 'SVN': 0.65, 'HRV': 0.85, 'SRB': 0.9, 'ROU': 1.2, 'UKR': 1.5}
CENTER = (24.0, 47.2)

# ---------------- flags ----------------
def star_pts(cx, cy, r, rot=0):
    return [(cx + (r if i % 2 == 0 else r * 0.42) * math.cos(-math.pi / 2 + rot + i * math.pi / 5),
             cy + (r if i % 2 == 0 else r * 0.42) * math.sin(-math.pi / 2 + rot + i * math.pi / 5)) for i in range(10)]
def crescent(d, cx, cy, r, bg, off=0.3, col=(255, 255, 255)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    d.ellipse([cx - r + r * off, cy - r * 0.9, cx + r * (1 + off * 0.85), cy + r * 0.9], fill=bg)
def sun(d, cx, cy, r, col, rays=32, ray_len=0.45):
    for i in range(rays):
        a = i * 2 * math.pi / rays; a2 = a + math.pi / rays
        d.polygon([(cx + r * 1.02 * math.cos(a - 0.05), cy + r * 1.02 * math.sin(a - 0.05)), (cx + r * (1 + ray_len) * math.cos(a2 - math.pi / rays / 2), cy + r * (1 + ray_len) * math.sin(a2 - math.pi / rays / 2)),
                   (cx + r * 1.02 * math.cos(a + 0.12), cy + r * 1.02 * math.sin(a + 0.12))], fill=col)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
def shield(d, cx, cy, w_, h_, fill, outline=(255, 255, 255)):
    d.polygon([(cx - w_ / 2, cy - h_ / 2), (cx + w_ / 2, cy - h_ / 2), (cx + w_ / 2, cy + h_ * 0.15), (cx, cy + h_ / 2), (cx - w_ / 2, cy + h_ * 0.15)], fill=fill, outline=outline)
def hstripes(d, w, h, cols):
    n = len(cols)
    for k, c in enumerate(cols): d.rectangle([0, h * k / n, w, h * (k + 1) / n + 1], fill=c)
def flag(iso, w, h):
    im = Image.new('RGB', (w, h), (255, 255, 255)); d = ImageDraw.Draw(im)
    if iso == 'HUN': hstripes(d, w, h, [HRED, (255, 255, 255), HGRN])
    elif iso == 'AUT': hstripes(d, w, h, [(237, 41, 57), (255, 255, 255), (237, 41, 57)])
    elif iso == 'SVK':
        hstripes(d, w, h, [(255, 255, 255), (11, 78, 162), (238, 28, 37)])
        cx, cy = w * 0.36, h * 0.5; shield(d, cx, cy, h * 0.36, h * 0.48, (238, 28, 37))
        d.rectangle([cx - h * 0.02, cy - h * 0.18, cx + h * 0.02, cy + h * 0.1], fill=(255, 255, 255))
        for yy, ww in ((-0.1, 0.1), (-0.02, 0.13)): d.rectangle([cx - h * ww, cy + h * yy - h * 0.015, cx + h * ww, cy + h * yy + h * 0.015], fill=(255, 255, 255))
        d.ellipse([cx - h * 0.14, cy + h * 0.08, cx + h * 0.14, cy + h * 0.3], fill=(11, 78, 162))
    elif iso == 'SVN':
        hstripes(d, w, h, [(255, 255, 255), (0, 93, 164), (237, 28, 36)])
        cx, cy = w * 0.3, h * 0.38; shield(d, cx, cy, h * 0.24, h * 0.3, (0, 93, 164), (237, 28, 36))
        d.polygon([(cx - h * 0.1, cy + h * 0.06), (cx - h * 0.03, cy - h * 0.06), (cx, cy - h * 0.02), (cx + h * 0.03, cy - h * 0.06), (cx + h * 0.1, cy + h * 0.06)], fill=(255, 255, 255))
    elif iso == 'HRV':
        hstripes(d, w, h, [(255, 0, 0), (255, 255, 255), (23, 23, 150)])
        cx, cy = w * 0.5, h * 0.52; sw = h * 0.3; cell = sw / 5
        for i in range(5):
            for j in range(5): d.rectangle([cx - sw / 2 + i * cell, cy - sw / 2 + j * cell, cx - sw / 2 + (i + 1) * cell, cy - sw / 2 + (j + 1) * cell], fill=(255, 0, 0) if (i + j) % 2 == 0 else (255, 255, 255))
    elif iso == 'SRB':
        hstripes(d, w, h, [(198, 54, 60), (12, 64, 118), (255, 255, 255)])
        cx, cy = w * 0.33, h * 0.5; shield(d, cx, cy, h * 0.26, h * 0.34, (198, 54, 60), (255, 215, 0))
        d.rectangle([cx - h * 0.015, cy - h * 0.12, cx + h * 0.015, cy + h * 0.1], fill=(255, 255, 255)); d.rectangle([cx - h * 0.09, cy - h * 0.015, cx + h * 0.09, cy + h * 0.015], fill=(255, 255, 255))
    elif iso == 'ROU':
        for k, c in enumerate([(0, 43, 127), (252, 209, 22), (206, 17, 38)]): d.rectangle([w * k / 3, 0, w * (k + 1) / 3, h], fill=c)
    elif iso == 'UKR': hstripes(d, w, h, [(0, 87, 183), (255, 215, 0)])
    return im

UB = (13.0, 40.6, 41.6, 52.6)
GFLAG = flag(MAINISO, 1740, 1000)

def ball_base(iso, R=110):
    S = 2 * R + 20; im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    f = flag(iso, int(2 * R * 1.6), 2 * R).crop((int(R * 0.3), 0, int(R * 0.3) + 2 * R, 2 * R))
    m = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * R - 1, 2 * R - 1], fill=255)
    im.paste(f, (10, 10), m)
    sh = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(sh).ellipse([int(R * 0.15), int(R * 0.1), int(R * 2.1), int(R * 2.05)], fill=0)
    d = ImageDraw.Draw(im); d.ellipse([10, 10, 10 + 2 * R, 10 + 2 * R], outline=(20, 20, 20, 255), width=7)
    d.ellipse([10 + R * 0.35, 10 + R * 0.25, 10 + R * 0.75, 10 + R * 0.5], fill=(255, 255, 255, 70))
    return im
BALLS = {iso: ball_base(iso) for iso in PLAYERS}

def draw_ball(img, iso, x, y, r, look=(0, 0), squash=1.0, alpha=1.0, scared=False):
    if r < 3 or alpha <= 0.02: return
    b = BALLS[iso]; w_ = int(2 * r * 1.09 * (2 - squash)); h_ = int(2 * r * 1.09 * squash)
    bi_ = b.resize((max(2, w_), max(2, h_)), Image.BILINEAR)
    sh = Image.new('RGBA', (int(r * 2.2), int(r * 0.5)), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([0, 0, sh.width - 1, sh.height - 1], fill=(0, 0, 0, int(80 * alpha)))
    img.alpha_composite(sh, (int(x - sh.width / 2), int(y + r * squash * 0.95 - sh.height / 2)))
    if alpha < 1:
        a = np.array(bi_); a[..., 3] = (a[..., 3] * alpha).astype(np.uint8); bi_ = Image.fromarray(a)
    img.alpha_composite(bi_, (int(x - bi_.width / 2), int(y - bi_.height / 2 - (h_ - 2 * r * 1.09) / 2)))
    d = ImageDraw.Draw(img)
    ey = y - r * 0.18 * squash; ew, eh = r * 0.22, r * (0.3 if not scared else 0.36) * squash
    for ex in (x - r * 0.33, x + r * 0.33):
        d.ellipse([ex - ew, ey - eh, ex + ew, ey + eh], fill=(255, 255, 255, int(255 * alpha)), outline=(0, 0, 0, int(255 * alpha)), width=max(2, int(r * 0.05)))
        pr = r * (0.09 if not scared else 0.06); lx, ly = look
        d.ellipse([ex + lx * ew * 0.45 - pr, ey + ly * eh * 0.45 - pr, ex + lx * ew * 0.45 + pr, ey + ly * eh * 0.45 + pr], fill=(0, 0, 0, int(255 * alpha)))

# ---------------- camera ----------------
COS0 = math.cos(math.radians(47)); MAPCY = 880
CAMK = {0: [(0, 19.4, 47.2, 95), (2.4, 20.5, 47.0, 58), (None, 20.5, 47.0, 55)],
        1: [(0, 20.5, 47.0, 55), (0.8, 17.0, 47.5, 72), (None, 17.0, 47.5, 74)],
        2: [(0, 17.0, 47.5, 74), (0.6, 19.0, 48.2, 78), (None, 19.0, 48.2, 80)],
        3: [(0, 19.0, 48.2, 80), (0.9, 16.8, 46.0, 64), (None, 16.8, 45.9, 66)],
        4: [(0, 16.8, 45.9, 66), (0.9, 22.5, 45.6, 46), (None, 23.0, 45.6, 47)],
        5: [(0, 23.0, 45.6, 47), (0.8, 27.5, 47.8, 32), (None, 28.0, 47.8, 33)],
        6: [(0, 28.0, 47.8, 33), (1.5, 26.5, 47.0, 29), (None, 26.5, 47.0, 30)],
        7: [(0, 26.5, 47.0, 30), (None, 26.5, 47.0, 31)]}
def camera(bi, bt):
    keys = [((k[0] + (PRE_T if bi == 0 and k[0] > 0 else 0)) if k[0] is not None else durs[bi],) + k[1:] for k in CAMK[bi]]
    if bt <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if bt <= b[0]:
            k = ease_io((bt - a[0]) / max(1e-3, b[0] - a[0]))
            return tuple(x + (y - x) * k for x, y in zip(a[1:], b[1:]))
    return keys[-1][1:]

_TX0 = cv2.imread('/tmp/sat/bmng.jpg')
TEXL = [(_TX0, 60.0), (cv2.resize(_TX0, (10800, 5400), interpolation=cv2.INTER_AREA), 30.0), (cv2.resize(_TX0, (5400, 2700), interpolation=cv2.INTER_AREA), 15.0)]
GX1, GY1 = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))

def eaten_n(t): return sum(1 for T in CONQ.values() if t >= T)
NATK = {'AUT': 3, 'SVK': 3, 'SVN': 3, 'HRV': 3, 'SRB': 3, 'ROU': 4, 'UKR': 5}
def attackers(t, bi):
    """list of (lon, lat, hop, squash, look_target, scale) for small Uzbek balls"""
    home = HOME[MAINISO] if bi < 6 else CENTER
    out = []
    for iso, T in CONQ.items():
        n = NATK[iso]; tgt = HOME[iso]
        for j in range(n):
            ang = 2 * math.pi * j / n + 0.6
            off = (math.cos(ang) * 1.0 * SIZE[iso] / COS0, math.sin(ang) * 1.0 * SIZE[iso])
            dest = (tgt[0] + off[0], tgt[1] + off[1])
            t0 = T - 1.15 + 0.12 * j; t1 = T - 0.2 + 0.04 * j; t2 = T + 0.45 + 0.06 * j; t3 = T + 1.15 + 0.06 * j
            if t < t0 or t >= t3: continue
            if t < t1:
                u = ease_io((t - t0) / (t1 - t0)); p = (home[0] + (dest[0] - home[0]) * u, home[1] + (dest[1] - home[1]) * u)
                out.append((p, math.sin(u * math.pi), 1.0, tgt, min(1.0, (t - t0) / 0.15)))
            elif t < t2:
                q = (t - t1) / (t2 - t1); out.append((dest, abs(math.sin(q * math.pi * 3)) * 0.25, 1 - 0.25 * math.sin(q * math.pi * 3), tgt, 1.0))
            else:
                u = ease_io((t - t2) / (t3 - t2)); p = (dest[0] + (home[0] - dest[0]) * u, dest[1] + (home[1] - dest[1]) * u)
                out.append((p, math.sin(u * math.pi), 1.0, home, max(0.0, 1 - max(0, u - 0.8) / 0.2)))
    return out
def main_pos(t, bi, bt):
    if bi < 6: return HOME[MAINISO]
    u = ease_io(bt / 1.5) if bi == 6 else 1.0; h0 = HOME[MAINISO]; c = CENTER
    return (h0[0] + (c[0] - h0[0]) * u, h0[1] + (c[1] - h0[1]) * u)

def frame(t):
    bi = max(i for i in range(NB) if starts[i] <= t + 1e-6); bt = t - starts[bi]
    clon, clat, s = camera(bi, bt)
    m = 1 + 0.18 * (1 - ease_out(bt / 0.35)) if bi > 0 else 1
    s *= m; S2_ = 2
    clat = min(clat, 83.5 - 440 / s)
    lon = clon + (GX1 - W / 2) / (s * COS0); lat = clat - (GY1 - MAPCY) / s
    tex, k = TEXL[0] if s > 32 else (TEXL[1] if s > 14 else TEXL[2])
    sat = cv2.remap(tex, (((lon + 180) % 360) * k).astype(np.float32), ((90 - np.clip(lat, -89, 89)) * k).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    sat = cv2.cvtColor(sat, cv2.COLOR_BGR2RGB).astype(np.float32)
    lum = sat.mean(2, keepdims=True); sat = np.clip((lum + (sat - lum) * 1.15) * 0.95 + 6, 0, 255)
    base = Image.fromarray(sat.astype(np.uint8)).convert('RGBA')
    def P(lo, la): return ((W / 2 + (np.asarray(lo) - clon) * s * COS0) * S2_, (MAPCY - (np.asarray(la) - clat) * s) * S2_)
    ov = Image.new('RGBA', (W * S2_, H * S2_), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    # conquered flag (multi-point reveal)
    fx0, fy0 = P(UB[0], UB[3]); fx1, fy1 = P(UB[1], UB[2])
    mask = np.zeros((H * S2_, W * S2_), np.uint8); any_ = False
    for iso in [MAINISO] + [o[0] for o in ORDER]:
        T = CONQ.get(iso, -99)
        if t < T: continue
        k_ = 1.0 if iso == MAINISO else ease_out((t - T) / 1.0)
        if iso == MAINISO and bi == 0: k_ = ease_out((bt - 2.5 - PRE_T) / 1.0)
        if k_ <= 0: continue
        cm = Image.new('L', ov.size, 0); dc = ImageDraw.Draw(cm)
        for r in CT[iso]:
            x, y = P(r[:, 0], r[:, 1]); dc.polygon(list(zip(x, y)), fill=255)
        if k_ < 1:
            circ = Image.new('L', ov.size, 0); dcc = ImageDraw.Draw(circ)
            pts = [HOME[iso]] if iso == MAINISO else [(HOME[iso][0] + math.cos(2 * math.pi * j / NATK[iso] + 0.6) * SIZE[iso] / COS0, HOME[iso][1] + math.sin(2 * math.pi * j / NATK[iso] + 0.6) * SIZE[iso]) for j in range(NATK[iso])]
            for pp in pts:
                cx, cy = P(*pp); rr = (3000 if iso in BIGREV else 2000) * k_ * S2_ / 2
                dcc.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=255)
            cm = Image.fromarray(np.minimum(np.array(cm), np.array(circ)))
        mask = np.maximum(mask, np.array(cm)); any_ = True
    if any_ and fx1 - fx0 > 4:
        fl = GFLAG.resize((max(2, int(fx1 - fx0)), max(2, int(fy1 - fy0))), Image.BILINEAR).convert('RGBA')
        layer = Image.new('RGBA', ov.size, (0, 0, 0, 0)); layer.paste(fl, (int(fx0), int(fy0)))
        la = np.array(layer); la[..., 3] = (mask.astype(np.float32) * 0.8).astype(np.uint8) * (la[..., 3] > 0)
        ov.alpha_composite(Image.fromarray(la)); d = ImageDraw.Draw(ov)
    final = ease_out((bt - 0.8) / 1.2) if bi == 6 else (1.0 if bi == 7 else 0.0)
    for iso, rings in CT.items():
        inner = iso in PLAYERS
        for r in rings:
            x, y = P(r[:, 0], r[:, 1]); pts = list(zip(x, y))
            if inner: d.line(pts + [pts[0]], fill=(255, 255, 255, int(235 * (1 - 0.85 * final))), width=6)
            else: d.line(pts + [pts[0]], fill=(255, 255, 255, 110), width=3)
    if final > 0:
        for iso in PLAYERS:
            for r in CT[iso]:
                x, y = P(r[:, 0], r[:, 1]); pts = list(zip(x, y))
        outer = Image.new('L', ov.size, 0)
    base_r = 54 * S2_ * (s / 50) ** 0.3
    atk = attackers(t, bi)
    # enemy balls
    for iso in PLAYERS[1:]:
        T = CONQ[iso]
        if t >= T + 0.2: continue
        idx = PLAYERS.index(iso)
        appear = back((t - 0.4 - idx * 0.18) / 0.35) if t < 1.2 + idx * 0.18 else 1.0
        sc = 1.0 if t < T - 0.15 else max(0.0, 1 - (t - T + 0.15) / 0.35)
        x, y = P(*HOME[iso]); mx, my = P(*HOME[MAINISO])
        near = [a_ for a_ in atk if a_[3] == HOME[iso]]
        if near: mx, my = P(*near[0][0])
        lv = np.array([mx - x, my - y]); lv = lv / (np.hypot(*lv) + 1e-6)
        scared = T - 1.6 < t < T
        jit = (math.sin(t * 60) * 8 * S2_) if scared else 0
        draw_ball(ov, iso, x + jit, y, base_r * SIZE[iso] * appear * sc, tuple(lv), 1.0, 1.0, scared)
    # main Uzbek ball
    nE = eaten_n(t)
    mp = main_pos(t, bi, bt); ux, uy = P(*mp)
    ur = base_r * (1 + 0.08 * nE) * (1 + 0.7 * final)
    appear_u = back((t - 0.3) / 0.4) if t < 0.7 else 1.0
    lookm = (0, 0)
    if atk:
        tx, ty = P(*atk[0][3]); lv = np.array([tx - ux, ty - uy]); lookm = tuple(lv / (np.hypot(*lv) + 1e-6))
    draw_ball(ov, MAINISO, ux, uy, ur * appear_u, lookm, 1.0)
    # attackers
    for (p, hop, sq, look_t, a_) in atk:
        x, y = P(*p); y -= hop * 120 * S2_
        tx, ty = P(*look_t); lv = np.array([tx - x, ty - y]); lv = lv / (np.hypot(*lv) + 1e-6)
        draw_ball(ov, MAINISO, x, y, base_r * 0.75 * a_, tuple(lv), sq)
    # celebration squad
    if final > 0:
        for j in range(6):
            ang = 2 * math.pi * j / 6 + t * 0.6
            x = ux + math.cos(ang) * ur * 2.1; y = uy + math.sin(ang) * ur * 1.3 - abs(math.sin(t * 6 + j)) * 30 * S2_
            draw_ball(ov, MAINISO, x, y, base_r * 0.55 * final, (math.cos(ang + math.pi), 0), 1.0)
        cr = emoji("\U0001F451"); sc_ = ur * 1.1 / cr.width * (back((bt - 1.6) / 0.4) if bi == 5 else 1)
        if sc_ > 0.02:
            c2 = cr.resize((max(1, int(cr.width * sc_)), max(1, int(cr.height * sc_))), Image.BILINEAR)
            ov.alpha_composite(c2, (int(ux - c2.width / 2), int(uy - ur * 1.05 - c2.height * 0.8)))
    for iso, T in CONQ.items():
        if T <= t < T + 0.7:
            x, y = P(*HOME[iso]); k_ = back((t - T) / 0.25); a = 1 - clamp01((t - T - 0.45) / 0.25)
            if k_ > 0.05: ImageDraw.Draw(ov).text((x + 110 * S2_, y - 120 * S2_), "NOM!", font=F(FB, int(64 * S2_ * k_)), fill=(255, 230, 0, int(255 * a)), anchor='mm', stroke_width=8, stroke_fill=(0, 0, 0, int(255 * a)))
    base.alpha_composite(ov.reduce(2))
    out = base; dd = ImageDraw.Draw(out)
    for iso in PLAYERS[1:]:
        if t < CONQ[iso] - 0.2:
            x, y = P(*HOME[iso]); x /= 2; y /= 2
            dd.text((x, y + base_r / 2 * SIZE[iso] + 22), NAMES[iso], font=F(FB, 24), fill=(255, 255, 255, 255), anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0, 220))
    def rmp(i): return ease_out((t - CONQ[i]) / 0.6) if t >= CONQ[i] else 0.0
    area = AREA[MAINISO] + sum(AREA[i] * rmp(i) for i in CONQ)
    popm = POPM[MAINISO] + sum(POPM[i] * rmp(i) for i in CONQ)
    pulse = max([math.exp(-(t - T) * 7) for T in CONQ.values() if t >= T] + [0.0])
    eaten = eaten_n(t)
    if bi >= 1:
        txt = (f"{area / 1e6:.2f}M km²" if area >= 1e6 else f"{int(area):,} km²") + (f"  ·  {popm / 1000:.2f}B people" if popm >= 1000 else f"  ·  {popm:.0f}M people")
        fsz = int(40 * (1 + 0.22 * pulse)); fcol = tuple(int(a + (b - a) * pulse) for a, b in zip(YEL, (255, 255, 255)))
        bb = dd.textbbox((W / 2, 1290), txt, font=F(FB, fsz), anchor='mm')
        dd.rounded_rectangle([bb[0] - 22, bb[1] - 14, bb[2] + 22, bb[3] + 14], radius=22, fill=(15, 25, 45, 225))
        dd.text((W / 2, 1290), txt, font=F(FB, fsz), fill=fcol + (255,), anchor='mm')
        # progress pips: 1/N .. N/N (loop-closure cue)
        N_ = len(CONQ); gap = 54; x0_ = W / 2 - gap * (N_ - 1) / 2
        for k_ in range(N_):
            r_ = 15; cxp = x0_ + gap * k_; cyp = 1222
            if k_ < eaten:
                tk = sorted(CONQ.values())[k_]; sc2 = 1 + 0.5 * math.exp(-(t - tk) * 8)
                rr = r_ * sc2; dd.ellipse([cxp - rr, cyp - rr, cxp + rr, cyp + rr], fill=GOLD + (255,), outline=(255, 255, 255, 255), width=3)
            else:
                dd.ellipse([cxp - r_, cyp - r_, cxp + r_, cyp + r_], fill=(15, 25, 45, 200), outline=(255, 255, 255, 170), width=3)
    for k_, (iso_, b_, w_) in enumerate(ORDER):
        tl = starts[k_] + durs[k_]
        if tl - 1.05 <= t < tl:
            a_ = clamp01((t - (tl - 1.05)) / 0.18) * (1 - clamp01((t - (tl - 0.18)) / 0.18)); pz = 1 + 0.08 * math.sin((t - tl) * 26)
            txt_ = f"!  NEXT:  {NAMES[iso_].upper()}"; fz = int(44 * pz); bb_ = dd.textbbox((W / 2, 1128), txt_, font=F(FB, fz), anchor='mm')
            dd.rounded_rectangle([bb_[0] - 28, bb_[1] - 16, bb_[2] + 28, bb_[3] + 16], radius=30, fill=(200, 30, 45, int(235 * a_)), outline=(255, 255, 255, int(255 * a_)), width=4)
            dd.text((W / 2, 1128), txt_, font=F(FB, fz), fill=(255, 255, 255, int(255 * a_)), anchor='mm')
    dd.text((W - 30, 1360), "Fictional scenario · not a forecast", font=F(FR, 18), fill=(235, 240, 245, 200), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0, 160))
    arr = np.array(out.convert('RGB')).astype(np.float32)
    for y0_, y1_, rev in ((0, 400, False), (1330, 1500, True)):
        ys = np.arange(y0_, y1_); a = (ys - y0_) / (y1_ - y0_); a = a if rev else 1 - a
        a = np.clip(a * 1.6, 0, 1) ** 1.3
        arr[ys] = arr[ys] * (1 - a[:, None, None] * 0.93) + np.array([10, 16, 30], np.float32) * a[:, None, None] * 0.93
    arr[1500:] = np.array([10, 16, 30], np.float32)
    if bi > 0 and bt < 0.12: fl_ = 0.4 * (1 - bt / 0.12); arr = arr * (1 - fl_) + 255 * fl_
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
    headline(out, bi, bt); captions(out, t)
    ck = (bt - 0.9 - (PRE_T if bi == 0 else 0)) / 0.4
    if ck > 0:
        fo = 1 - clamp01((bt - (durs[bi] - 0.25)) / 0.25) if bi < NB - 1 else 1
        paste_scaled(out, chip_e(BEATS[bi]['emo'], BEATS[bi]['stat'], BEATS[bi]['ac']), CX, 1625 + 40 * (1 - ease_out(ck)), back(ck) if ck < 1 else 1, clamp01(ck * 2) * fo)
    return np.array(out.convert('RGB'))

_che = {}
def chip_e(emo, text, color):
    k = (emo, text)
    if k in _che: return _che[k]
    font = F(FS, 42); d = ImageDraw.Draw(Image.new('RGBA', (1, 1))); bb = d.textbbox((0, 0), text, font=font)
    e = emoji(emo); eh = 56; e = e.resize((int(e.width * eh / e.height), eh), Image.BILINEAR)
    px, py = 30, 18; tw, th = bb[2] - bb[0], bb[3] - bb[1]
    w, h = int(e.width + 18 + tw + 2 * px), int(max(eh, th) + 2 * py)
    im = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([10, 14, w + 9, h + 13], radius=h // 2, fill=(0, 0, 0, 120))
    dr.rounded_rectangle([10, 10, w + 9, h + 9], radius=h // 2, fill=(255, 255, 255, 245), outline=color + (255,), width=4)
    im.alpha_composite(e, (10 + px, 10 + (h - eh) // 2))
    dr.text((10 + px + e.width + 18 - bb[0], 10 + (h - th) // 2 - bb[1]), text, font=font, fill=(20, 25, 40, 255))
    _che[k] = im; return im

exec(open(os.path.join(_HERE, 'config.py')).read())

def render_idx(i): return frame(i / FPS).tobytes()
def build_audio():
    n = int(round(TOTAL * SR)); vo = np.zeros(n, np.float32)
    for i, (a, _) in enumerate(VO):
        a = a.astype(np.float32); a = a.mean(1) if a.ndim > 1 else a
        s0 = int((starts[i] + VO_OFF) * SR); vo[s0:s0 + len(a)] += a[:n - s0]
    vo *= 0.9 / max(1e-6, np.abs(vo).max())
    rng = np.random.default_rng(7); sfx = np.zeros(n, np.float32)
    def whoosh(t0, L=0.55, amp=0.25):
        m = int(L * SR); noise = rng.standard_normal(m).astype(np.float32)
        spec = np.fft.rfft(noise); fr_ = np.fft.rfftfreq(m, 1 / SR)
        spec *= np.exp(-((fr_ - 1500) / 1500) ** 2); x = np.fft.irfft(spec, m)
        x = x * np.sin(np.linspace(0, np.pi, m)) ** 2 * (0.5 + 0.5 * np.linspace(0, 1, m)); x /= np.abs(x).max() + 1e-6
        s0 = max(0, int(t0 * SR)); e = min(n, s0 + m); sfx[s0:e] += amp * x[:e - s0]
    for i in range(1, NB): whoosh(starts[i] - 0.35)
    for kq, T in enumerate(sorted(CONQ.values())):
        m = int(0.30 * SR); tt = np.arange(m) / SR; up = 1 + 0.14 * kq
        f = (520 * np.exp(-tt * 9) + 110) * up
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 12)
        x += 0.5 * np.sin(2 * np.pi * 1320 * up * tt) * np.exp(-tt * 18)
        s0 = int(T * SR); e = min(n, s0 + m); sfx[s0:e] += (0.5 + 0.06 * kq) * x[:e - s0].astype(np.float32)
    for k_ in range(len(ORDER)):
        tl = starts[k_] + durs[k_]
        for off in (1.0, 0.7):
            m = int(0.28 * SR); tt = np.arange(m) / SR
            x = np.sin(2 * np.pi * (62 + 20 * np.exp(-tt * 18)) * tt) * np.exp(-tt * 9) + 0.25 * np.sin(2 * np.pi * 124 * tt) * np.exp(-tt * 14)
            s0 = max(0, int((tl - off) * SR)); e = min(n, s0 + m); sfx[s0:e] += 0.7 * x[:e - s0].astype(np.float32)
    PAY = starts[NB - 2]
    for kq, fr in enumerate((523.25, 659.25, 783.99, 1046.5)):
        m = int(0.5 * SR); tt = np.arange(m) / SR
        x = np.sin(2 * np.pi * fr * tt) * np.exp(-tt * 5)
        s0 = int((PAY + 0.12 * kq) * SR); e = min(n, s0 + m); sfx[s0:e] += 0.4 * x[:e - s0].astype(np.float32)
    for k in range(7):
        T = 0.4 + k * 0.18; m = int(0.08 * SR); tt = np.arange(m) / SR
        x = np.sin(2 * np.pi * (900 + 300 * k) * tt) * np.exp(-tt * 45)
        s0 = int(T * SR); e = min(n, s0 + m); sfx[s0:e] += 0.25 * x[:e - s0].astype(np.float32)
    mix = vo + 0.6 * sfx; mix *= 0.95 / max(1e-6, np.abs(mix).max())
    sf.write(f"{D}/mix_raw.wav", mix, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{D}/mix_raw.wav", "-af", "highpass=f=90,lowpass=f=15000,loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", f"{D}/mix.wav"], check=True)


if __name__ == '__main__':
    if PREVIEW:
        ims = [Image.fromarray(frame(t)).resize((360, 640)) for t in PREVIEW]
        cols = 5; rows = (len(ims) + cols - 1) // cols
        g = Image.new('RGB', (360 * cols, 640 * rows))
        for i, im in enumerate(ims): g.paste(im, ((i % cols) * 360, (i // cols) * 640))
        g.save(f"{D}/grid.png"); print("starts", [round(s, 1) for s in starts], "total", TOTAL); sys.exit()
    build_audio()
    out = f"{D}/{OUTNAME}"; nf = int(round(TOTAL * FPS))
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-i', f"{D}/mix.wav", '-c:v', 'libx264', '-preset', 'medium',
                           '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                           '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for i, buf in enumerate(pool.imap(render_idx, range(nf), chunksize=6)):
            ff.stdin.write(buf)
    ff.stdin.close(); ff.wait(); print("DONE", out, TOTAL)
