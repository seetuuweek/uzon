import os, sys, json, math, subprocess
from PIL import Image, ImageDraw, ImageFont
SPEC = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else None; OUT = sys.argv[3] if len(sys.argv) > 3 else f'/tmp/b3d/{SPEC}_3d.mp4'
SCR = '/tmp/claude-0/-home-user-uzon/ebeb70db-ae98-5165-9f58-6266d2a6aafe/scratchpad'
ns = {}
for f in ('mk2_run2.py', 'mk2_run3.py'):
    src = '\n'.join(l for l in open(f'{SCR}/{f}').read().split('\n') if not l.startswith('build('))
    exec(src.replace("from mk2 import build", "build=None").replace("sys.path.insert(0, '.')", ""), ns)
sp = ns[SPEC]
TIMES = {'srb': ([0.0, 2.0, 4.2, 6.4, 8.5, 10.6, 13.6, 18.6], 23.1), 'tur': ([0.0, 1.9, 4.1, 6.3, 8.4, 10.5, 13.5, 18.2], 22.4)}[SPEC]
STARTS, TOTAL = TIMES; FPS = 24; W, H = 1080, 1920
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(sz): return ImageFont.truetype(FB, sz)
main = sp['main']; vict = sp['order']; ends = STARTS[1:] + [TOTAL]
def smooth(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def totals(t):
    a, p = sp['area'][main], sp['pop'][main]
    for k, iso in enumerate(vict, 1):
        f = smooth((t - (STARTS[k] + 0.95)) / 0.9); a += sp['area'][iso] * f; p += sp['pop'][iso] * f
    return a, p
flags = {i: Image.open(f'/tmp/b3d/flags/{i}.png').convert('RGB') for i in sp['players']}
def txt(d, xy_, s, font, fill, anchor='mt', stroke=8):
    d.text(xy_, s, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))
def twocolor(d, y, line, font, gold_set, stroke=9):
    words = line.split(' '); wid = [d.textlength(w + ' ', font=font) for w in words]; tot = sum(wid) - d.textlength(' ', font=font)
    x = (W - tot) / 2
    for w, wd in zip(words, wid):
        strip = ''.join(c for c in w.upper() if c.isalnum() or c == ':')
        col = (255, 214, 40) if strip in {''.join(c for c in g if c.isalnum() or c == ':') for g in gold_set} else (255, 255, 255)
        d.text((x, y), w, font=font, fill=col, anchor='lt', stroke_width=stroke, stroke_fill=(0, 0, 0)); x += wd
grad = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(grad)
for y in range(H):
    a = 0
    if y < 420: a = int(170 * (1 - y / 420))
    elif y > 1380: a = int(210 * min(1, (y - 1380) / 200))
    gd.line([(0, y), (W, y)], fill=(5, 8, 20, a))
def frame(i, im3):
    t = (i - 1) / FPS
    im = im3.convert('RGB').resize((W, H), Image.LANCZOS).convert('RGBA'); im.alpha_composite(grad); d = ImageDraw.Draw(im)
    b = max(k for k in range(8) if STARTS[k] <= t + 1e-6); bt = sp['beats'][b]; head = bt[1].split('|')
    for j, ln in enumerate(head):
        ln = ln.strip(); y = 70 + j * 105
        words = ln.split(' '); fnt = F(92)
        while d.textlength(ln, font=fnt) > 1000: fnt = F(fnt.size - 4)
        twocolor(d, y, ln, fnt, {w for w in ln.split(' ') if (bt[0] == 'GOLD' and (j == len(head) - 1 or ':' not in ln) and (w.endswith(':') is False))} if bt[0] == 'GOLD' and len(head) == 1 else ({head[-1].strip().split(' ')[-1]} if j == len(head) - 1 else set()), stroke=10)
    # next pill
    if b < 5:
        nxt = vict[b]; pill = '!  NEXT:  ' + sp['names'][nxt].upper(); f = F(40); w = d.textlength(pill, font=f) + 70
        d.rounded_rectangle([(W - w) / 2, 400, (W + w) / 2, 466], radius=33, fill=(205, 30, 45), outline=(255, 255, 255), width=4); d.text((W / 2, 433), pill, font=f, fill=(255, 255, 255), anchor='mm')
    # pips
    nconq = sum(1 for k in range(1, 6) if t >= STARTS[k] + 0.95)
    for k in range(5):
        cx = W / 2 + (k - 2) * 46; d.ellipse([cx - 14, 1380, cx + 14, 1408], fill=(255, 214, 40) if k < nconq else (40, 46, 70), outline=(255, 255, 255), width=3)
    a, p = totals(t)
    stat = f'{int(a):,} km\u00b2  \u00b7  {p:.1f}M people'; f = F(44); w = d.textlength(stat, font=f) + 60
    d.rounded_rectangle([(W - w) / 2, 1430, (W + w) / 2, 1505], radius=37, fill=(12, 16, 36, 235), outline=(255, 214, 40), width=3); d.text((W / 2, 1468), stat, font=f, fill=(255, 214, 40), anchor='mm')
    # caption
    line = sp['lines'][b]; keys = set(bt[4])
    f = F(64)
    parts = line.split('. ')
    ytxt = 1560
    # wrap
    words = line.split(' '); rows = [[]]
    for w_ in words:
        cand = ' '.join(rows[-1] + [w_])
        if d.textlength(cand, font=f) > 960 and rows[-1]: rows.append([w_])
        else: rows[-1].append(w_)
    for r_i, row in enumerate(rows[:2]):
        twocolor(d, ytxt + r_i * 78, ' '.join(row), f, keys, stroke=8)
    return im.convert('RGB')
tmp = '/tmp/b3d/ov_tmp.mp4'
n = N or int(TOTAL * FPS) + 1
pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
for i in range(1, n + 1):
    p = f'/tmp/b3d/out/{SPEC}/{i:04d}.png'
    if not os.path.exists(p): break
    im = frame(i, Image.open(p)); pr.stdin.write(im.tobytes())
    if i in (1, 60, 150, 300): im.resize((360, 640)).save(f'/tmp/b3d/ov_{SPEC}_{i}.png')
pr.stdin.close(); pr.wait()
# audio from the 2D version's mix
aud = f"{SCR}/{ {'srb': 'srb', 'tur': 'tur'}[SPEC] }/mix.wav"
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', aud, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
print('wrote', OUT)
