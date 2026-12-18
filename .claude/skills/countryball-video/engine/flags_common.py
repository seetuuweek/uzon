def flag(iso, w, h):
    im = Image.new('RGB', (w, h), (255, 255, 255)); d = ImageDraw.Draw(im)
    if iso == 'HUN': hstripes(d, w, h, [(205, 42, 62), (255, 255, 255), (67, 111, 77)])
    elif iso == 'UKR': hstripes(d, w, h, [(0, 87, 183), (255, 215, 0)])
    elif iso == 'POL': hstripes(d, w, h, [(255, 255, 255), (220, 20, 60)])
    elif iso == 'RUS': hstripes(d, w, h, [(255, 255, 255), (0, 57, 166), (213, 43, 30)])
    elif iso == 'BGR': hstripes(d, w, h, [(255, 255, 255), (0, 150, 110), (214, 38, 18)])
    elif iso == 'SVK':
        hstripes(d, w, h, [(255, 255, 255), (11, 78, 162), (238, 28, 37)])
        cx, cy = w * 0.36, h * 0.5; shield(d, cx, cy, h * 0.36, h * 0.48, (238, 28, 37))
        d.rectangle([cx - h * 0.02, cy - h * 0.18, cx + h * 0.02, cy + h * 0.1], fill=(255, 255, 255))
        for yy, ww in ((-0.1, 0.1), (-0.02, 0.13)): d.rectangle([cx - h * ww, cy + h * yy - h * 0.015, cx + h * ww, cy + h * yy + h * 0.015], fill=(255, 255, 255))
        d.ellipse([cx - h * 0.14, cy + h * 0.08, cx + h * 0.14, cy + h * 0.3], fill=(11, 78, 162))
    elif iso == 'ROU':
        for k, c in enumerate([(0, 43, 127), (252, 209, 22), (206, 17, 38)]): d.rectangle([w * k / 3, 0, w * (k + 1) / 3, h], fill=c)
    elif iso == 'MDA':
        for k, c in enumerate([(0, 70, 174), (255, 210, 30), (204, 9, 47)]): d.rectangle([w * k / 3, 0, w * (k + 1) / 3, h], fill=c)
        shield(d, w * 0.5, h * 0.52, h * 0.22, h * 0.3, (176, 100, 50), (120, 70, 30))
    elif iso == 'BLR':
        d.rectangle([0, 0, w, h * 2 / 3], fill=(200, 49, 61)); d.rectangle([0, h * 2 / 3, w, h], fill=(0, 122, 61))
        d.rectangle([0, 0, w * 0.11, h], fill=(255, 255, 255))
        for k in range(6):
            cy = h * (0.08 + k * 0.17); d.polygon([(w * 0.055, cy - h * 0.06), (w * 0.1, cy), (w * 0.055, cy + h * 0.06), (w * 0.01, cy)], fill=(200, 49, 61))
    elif iso == 'TUR':
        d.rectangle([0, 0, w, h], fill=(227, 10, 23))
        r = h * 0.25; cx, cy = w * 0.36, h * 0.5
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255)); r2 = r * 0.8
        d.ellipse([cx - r2 + r * 0.25, cy - r2, cx + r2 + r * 0.25, cy + r2], fill=(227, 10, 23))
        d.polygon(star_pts(cx + r * 0.95, cy, h * 0.1, -0.31), fill=(255, 255, 255))
    elif iso == 'GRC':
        for k in range(9): d.rectangle([0, h * k / 9, w, h * (k + 1) / 9 + 1], fill=(13, 94, 175) if k % 2 == 0 else (255, 255, 255))
        d.rectangle([0, 0, h * 5 / 9, h * 5 / 9], fill=(13, 94, 175))
        d.rectangle([h * 2 / 9, 0, h * 3 / 9, h * 5 / 9], fill=(255, 255, 255)); d.rectangle([0, h * 2 / 9, h * 5 / 9, h * 3 / 9], fill=(255, 255, 255))
    elif iso == 'GEO':
        d.rectangle([0, 0, w, h], fill=(255, 255, 255)); t = h * 0.2
        d.rectangle([w / 2 - t / 2, 0, w / 2 + t / 2, h], fill=(255, 0, 0)); d.rectangle([0, h / 2 - t / 2, w, h / 2 + t / 2], fill=(255, 0, 0))
        for cx, cy in ((w * 0.22, h * 0.22), (w * 0.78, h * 0.22), (w * 0.22, h * 0.78), (w * 0.78, h * 0.78)):
            s_ = h * 0.08; d.rectangle([cx - s_ * 0.3, cy - s_, cx + s_ * 0.3, cy + s_], fill=(255, 0, 0)); d.rectangle([cx - s_, cy - s_ * 0.3, cx + s_, cy + s_ * 0.3], fill=(255, 0, 0))
    elif iso == 'SYR':
        hstripes(d, w, h, [(0, 122, 61), (255, 255, 255), (0, 0, 0)])
        for k in range(3): d.polygon(star_pts(w * (0.33 + k * 0.17), h * 0.5, h * 0.11), fill=(206, 17, 38))
    elif iso == 'IRQ':
        hstripes(d, w, h, [(206, 17, 38), (255, 255, 255), (0, 0, 0)])
        try: d.text((w * 0.5, h * 0.5), "الله أكبر", font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', int(h * 0.2)), fill=(0, 122, 61), anchor='mm')
        except Exception: pass
    elif iso == 'IRN':
        hstripes(d, w, h, [(35, 159, 64), (255, 255, 255), (218, 0, 0)])
        r = h * 0.11; d.ellipse([w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r], outline=(218, 0, 0), width=max(2, int(h * 0.03)))
        d.line([(w / 2, h / 2 - r * 1.1), (w / 2, h / 2 + r * 1.1)], fill=(218, 0, 0), width=max(2, int(h * 0.03)))
    return im
def load_ct(lo0, lo1, la0, la1):
    out = {}
    rd = shapefile.Reader(os.environ.get('CB_NE', '/tmp/ne_data/wheel/geopandas/datasets/naturalearth_lowres/naturalearth_lowres.shp'))
    for sr in rd.iterShapeRecords():
        b_ = sr.shape.bbox
        if not (b_[2] > lo0 and b_[0] < lo1 and b_[3] > la0 and b_[1] < la1): continue
        p = sr.shape.points; parts = list(sr.shape.parts) + [len(p)]
        out[sr.record[3]] = [np.array(p[a_:c_]) for a_, c_ in zip(parts, parts[1:]) if c_ - a_ > 3]
    return out
