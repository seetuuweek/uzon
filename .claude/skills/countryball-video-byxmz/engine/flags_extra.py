exec(open(os.path.join(_HERE, 'flags_common.py')).read())
_flag_cm = flag
def _eagle(d, cx, cy, s_, col):
    d.polygon([(cx, cy - s_ * 0.9), (cx + s_ * 0.25, cy - s_ * 0.3), (cx + s_ * 1.0, cy - s_ * 0.8), (cx + s_ * 0.7, cy + s_ * 0.1), (cx + s_ * 0.3, cy + s_ * 0.2), (cx + s_ * 0.35, cy + s_ * 0.9), (cx, cy + s_ * 0.6),
               (cx - s_ * 0.35, cy + s_ * 0.9), (cx - s_ * 0.3, cy + s_ * 0.2), (cx - s_ * 0.7, cy + s_ * 0.1), (cx - s_ * 1.0, cy - s_ * 0.8), (cx - s_ * 0.25, cy - s_ * 0.3)], fill=col)
def _tri_h(w, h, cols):
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    for k, c in enumerate(cols): d.rectangle([0, h * k / len(cols), w, h * (k + 1) / len(cols) + 1], fill=c)
    return im, d
def _star5(cx, cy, r):
    return [(cx + (r if i % 2 == 0 else r * 0.382) * math.cos(-math.pi / 2 + i * math.pi / 5), cy + (r if i % 2 == 0 else r * 0.382) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
def flag(iso, w, h):
    if iso == 'ALB':
        im = Image.new('RGB', (w, h), (225, 0, 25)); d = ImageDraw.Draw(im); _eagle(d, w / 2, h / 2, h * 0.3, (0, 0, 0)); return im
    if iso == 'MKD':
        im = Image.new('RGB', (w, h), (210, 0, 0)); d = ImageDraw.Draw(im); cx, cy = w / 2, h / 2
        for k in range(8):
            a = k * math.pi / 4; L = max(w, h) * 1.2; sp = 0.13 if k % 2 == 0 else 0.09
            d.polygon([(cx, cy), (cx + math.cos(a - sp) * L, cy + math.sin(a - sp) * L), (cx + math.cos(a + sp) * L, cy + math.sin(a + sp) * L)], fill=(255, 230, 0))
        r = h * 0.17; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(210, 0, 0)); r2 = h * 0.13; d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=(255, 230, 0)); return im
    if iso == 'SRB':
        im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im); hstripes(d, w, h, [(198, 54, 60), (12, 64, 118), (255, 255, 255)])
        shield(d, w * 0.36, h * 0.5, h * 0.2, h * 0.28, (198, 54, 60), (255, 255, 255)); return im
    if iso == 'MNE':
        im = Image.new('RGB', (w, h), (212, 175, 55)); d = ImageDraw.Draw(im); b = h * 0.06
        d.rectangle([b, b, w - b, h - b], fill=(200, 16, 46)); _eagle(d, w / 2, h / 2, h * 0.26, (212, 175, 55)); return im
    if iso == 'BIH':
        im = Image.new('RGB', (w, h), (0, 35, 149)); d = ImageDraw.Draw(im)
        d.polygon([(w * 0.27, 0), (w * 0.73, 0), (w * 0.73, h)], fill=(254, 203, 0))
        for k in range(9): d.polygon(star_pts(w * (0.2 + k * 0.058), h * (-0.05 + k * 0.125), h * 0.05), fill=(255, 255, 255))
        return im
    if iso == 'PRT':
        im = Image.new('RGB', (w, h), (218, 41, 28)); d = ImageDraw.Draw(im); d.rectangle([0, 0, w * 0.4, h], fill=(0, 102, 0))
        cx, cy, r = w * 0.4, h * 0.5, h * 0.25; Y = (255, 225, 0)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=Y, width=max(2, int(h * 0.04)))
        d.line([(cx - r, cy), (cx + r, cy)], fill=Y, width=max(2, int(h * 0.025))); d.arc([cx - r, cy - r * 0.5, cx + r, cy + r * 0.5], 0, 360, fill=Y, width=max(2, int(h * 0.02)))
        sw, sh = h * 0.15, h * 0.19
        d.rounded_rectangle([cx - sw / 2, cy - sh / 2, cx + sw / 2, cy + sh / 2], radius=int(sw * 0.3), fill=(218, 41, 28), outline=Y, width=max(1, int(h * 0.012)))
        d.rounded_rectangle([cx - sw * 0.3, cy - sh * 0.3, cx + sw * 0.3, cy + sh * 0.3], radius=int(sw * 0.2), fill=(255, 255, 255))
        return im
    if iso == 'ESP':
        im = Image.new('RGB', (w, h), (170, 21, 27)); d = ImageDraw.Draw(im); d.rectangle([0, h / 4, w, h * 3 / 4], fill=(241, 191, 0))
        cx, cy = w * 0.32, h * 0.5; sw, sh = h * 0.2, h * 0.26
        d.rounded_rectangle([cx - sw / 2, cy - sh / 2, cx + sw / 2, cy + sh / 2], radius=int(sw * 0.25), fill=(170, 21, 27), outline=(120, 20, 20), width=max(1, int(h * 0.01)))
        d.rectangle([cx - sw * 0.35, cy - sh * 0.62, cx + sw * 0.35, cy - sh * 0.5], fill=(200, 150, 0))
        return im
    if iso == 'MAR':
        im = Image.new('RGB', (w, h), (193, 39, 45)); d = ImageDraw.Draw(im)
        cx, cy, r = w / 2, h / 2, h * 0.28; pts = [(cx + r * math.sin(k * 4 * math.pi / 5), cy - r * math.cos(k * 4 * math.pi / 5)) for k in range(6)]
        d.line(pts, fill=(0, 98, 51), width=max(2, int(h * 0.045)), joint='curve')
        return im
    if iso == 'FRA':
        im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
        for k, c in enumerate([(0, 38, 150), (255, 255, 255), (237, 41, 57)]): d.rectangle([w * k / 3, 0, w * (k + 1) / 3, h], fill=c)
        return im
    if iso == 'CHE':
        im = Image.new('RGB', (w, h), (255, 0, 0)); d = ImageDraw.Draw(im); a = h * 0.18; b = h * 0.3
        d.rectangle([w / 2 - a / 2, h / 2 - b, w / 2 + a / 2, h / 2 + b], fill=(255, 255, 255)); d.rectangle([w / 2 - b, h / 2 - a / 2, w / 2 + b, h / 2 + a / 2], fill=(255, 255, 255))
        return im
    if iso == 'NLD':
        im, d = _tri_h(w, h, [(174, 28, 40), (255, 255, 255), (33, 70, 139)]); return im
    if iso == 'LUX':
        im, d = _tri_h(w, h, [(237, 41, 57), (255, 255, 255), (0, 161, 222)]); return im
    if iso == 'DEU':
        im, d = _tri_h(w, h, [(0, 0, 0), (221, 0, 0), (255, 206, 0)]); return im
    if iso == 'BEL':
        im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
        for k, c in enumerate([(0, 0, 0), (253, 218, 36), (239, 51, 64)]): d.rectangle([w * k / 3, 0, w * (k + 1) / 3, h], fill=c)
        return im
    if iso == 'DNK':
        im = Image.new('RGB', (w, h), (200, 16, 46)); d = ImageDraw.Draw(im); t = h * 0.14; x0 = w * 0.36
        d.rectangle([x0 - t / 2, 0, x0 + t / 2, h], fill=(255, 255, 255)); d.rectangle([0, h / 2 - t / 2, w, h / 2 + t / 2], fill=(255, 255, 255))
        return im
    if iso == 'THA':
        im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im); y = 0
        for c, r in (((165, 25, 49), 1), ((244, 245, 248), 1), ((45, 42, 74), 2), ((244, 245, 248), 1), ((165, 25, 49), 1)):
            d.rectangle([0, y, w, y + h * r / 6 + 1], fill=c); y += h * r / 6
        return im
    if iso == 'LAO':
        im, d = _tri_h(w, h, [(206, 17, 38), (0, 40, 104), (0, 40, 104), (206, 17, 38)]); r = h * 0.2
        d.ellipse([w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r], fill=(255, 255, 255)); return im
    if iso == 'KHM':
        im, d = _tri_h(w, h, [(3, 46, 161), (224, 0, 37), (224, 0, 37), (3, 46, 161)]); W_ = (255, 255, 255)
        bx, by, s_ = w / 2, h * 0.62, h * 0.3
        d.rectangle([bx - s_ * 0.9, by - s_ * 0.08, bx + s_ * 0.9, by + s_ * 0.08], fill=W_)
        for k, (dx, hh) in enumerate(((-0.6, 0.45), (-0.3, 0.6), (0, 0.8), (0.3, 0.6), (0.6, 0.45))):
            x = bx + dx * s_; d.polygon([(x - s_ * 0.12, by), (x + s_ * 0.12, by), (x, by - hh * s_)], fill=W_)
        return im
    if iso == 'MMR':
        im, d = _tri_h(w, h, [(254, 203, 0), (52, 178, 51), (234, 40, 57)])
        d.polygon(_star5(w / 2, h * 0.53, h * 0.4), fill=(255, 255, 255)); return im
    if iso == 'VNM':
        im = Image.new('RGB', (w, h), (218, 37, 29)); d = ImageDraw.Draw(im)
        d.polygon(_star5(w / 2, h * 0.52, h * 0.3), fill=(255, 205, 0)); return im
    if iso == 'MYS':
        im = Image.new('RGB', (w, h), (255, 255, 255)); d = ImageDraw.Draw(im)
        for k in range(14):
            if k % 2 == 0: d.rectangle([0, h * k / 14, w, h * (k + 1) / 14 + 1], fill=(204, 0, 1))
        cw, ch = w / 2, h * 8 / 14; d.rectangle([0, 0, cw, ch], fill=(1, 0, 102)); Y = (255, 204, 0)
        r = ch * 0.32; cx, cy = cw * 0.38, ch / 2
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=Y); r2 = r * 0.82
        d.ellipse([cx - r2 + r * 0.28, cy - r2, cx + r2 + r * 0.28, cy + r2], fill=(1, 0, 102))
        d.polygon(_star5(cw * 0.72, cy, ch * 0.24), fill=Y); return im
    if iso == 'LTU':
        im, d = _tri_h(w, h, [(253, 185, 19), (0, 106, 68), (193, 39, 45)]); return im
    if iso == 'LVA':
        im = Image.new('RGB', (w, h), (158, 48, 57)); d = ImageDraw.Draw(im)
        d.rectangle([0, h * 0.4, w, h * 0.6], fill=(255, 255, 255)); return im
    if iso == 'EST':
        im, d = _tri_h(w, h, [(0, 114, 206), (0, 0, 0), (255, 255, 255)]); return im
    if iso == 'FIN':
        im = Image.new('RGB', (w, h), (255, 255, 255)); d = ImageDraw.Draw(im); B = (0, 47, 108)
        d.rectangle([0, h * 0.4, w, h * 0.6], fill=B); d.rectangle([w * 0.28, 0, w * 0.46, h], fill=B); return im
    if iso == 'ITA':
        im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
        for k, c in enumerate([(0, 146, 70), (255, 255, 255), (206, 43, 55)]): d.rectangle([w * k / 3, 0, w * (k + 1) / 3, h], fill=c)
        return im
    if iso == 'AUT':
        im, d = _tri_h(w, h, [(200, 16, 46), (255, 255, 255), (200, 16, 46)]); return im
    if iso == 'HRV':
        im, d = _tri_h(w, h, [(255, 0, 0), (255, 255, 255), (23, 23, 150)])
        s = h * 0.075; x0 = w / 2 - 2.5 * s; y0 = h * 0.3
        for i in range(5):
            for j in range(5):
                d.rectangle([x0 + i * s, y0 + j * s, x0 + (i + 1) * s, y0 + (j + 1) * s], fill=(255, 0, 0) if (i + j) % 2 == 0 else (255, 255, 255))
        d.rectangle([x0, y0, x0 + 5 * s, y0 + 5 * s], outline=(23, 23, 150), width=max(2, int(h * 0.012)))
        return im
    if iso == 'SVN':
        im, d = _tri_h(w, h, [(255, 255, 255), (0, 86, 179), (237, 28, 36)])
        cx, cy = w * 0.3, h * 0.36; sw, sh = h * 0.16, h * 0.2
        d.polygon([(cx - sw, cy - sh), (cx + sw, cy - sh), (cx + sw, cy + sh * 0.3), (cx, cy + sh), (cx - sw, cy + sh * 0.3)], fill=(0, 86, 179), outline=(237, 28, 36))
        d.polygon([(cx - sw * 0.8, cy + sh * 0.25), (cx - sw * 0.3, cy - sh * 0.3), (cx, cy + sh * 0.05), (cx + sw * 0.3, cy - sh * 0.3), (cx + sw * 0.8, cy + sh * 0.25)], fill=(255, 255, 255))
        return im
    return _flag_cm(iso, w, h)
def _load_ct3(lo0, lo1, la0, la1, merge_into=None, merge=()):
    out = {}
    rd = shapefile.Reader(os.environ.get('CB_NE', '/tmp/ne_data/wheel/geopandas/datasets/naturalearth_lowres/naturalearth_lowres.shp'))
    for sr in rd.iterShapeRecords():
        b_ = sr.shape.bbox
        if not (b_[2] > lo0 and b_[0] < lo1 and b_[3] > la0 and b_[1] < la1): continue
        p = sr.shape.points; parts = list(sr.shape.parts) + [len(p)]
        key = sr.record[3] if sr.record[3] != '-99' else sr.record[2]
        out.setdefault(key, []).extend([np.array(p[a_:c_]) for a_, c_ in zip(parts, parts[1:]) if c_ - a_ > 3])
    for k in merge:
        if k in out: out[merge_into] = out[merge_into] + out.pop(k)
    return out
