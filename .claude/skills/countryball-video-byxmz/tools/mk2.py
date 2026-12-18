import os, shutil, sys
S = os.path.dirname(os.path.abspath(__file__))
def build(d, spec):
    D = os.path.join(os.environ.get('CB_WORK', os.getcwd()), d)
    if os.path.exists(D): shutil.rmtree(D)
    os.makedirs(D)
    for f in ['build_eat.py', 'build_dance.py', 'flags_common.py', 'flags_extra.py']:
        shutil.copy(os.path.join(S, '..', 'engine', f), D)
    # CZE flag
    fe = open(os.path.join(D, 'flags_extra.py')).read()
    if "iso == 'CZE'" not in fe:
        fe = fe.replace("    if iso == 'ITA':", """    if iso == 'CZE':
        im, d = _tri_h(w, h, [(255, 255, 255), (215, 20, 26)]); d.polygon([(0, 0), (w * 0.5, h / 2), (0, h)], fill=(17, 69, 126)); return im
    if iso == 'ITA':""", 1)
    open(os.path.join(D, 'flags_extra.py'), 'w').write(fe)
    open(os.path.join(D, 'lines.py'), 'w').write('LINES = [\n' + ''.join(' %r,\n' % l for l in spec['lines']) + ']\n')
    open(os.path.join(D, 'config_early.py'), 'w').write('MINS = %r\nMAINISO = %r\n' % (spec['mins'], spec['main']))
    head = open(os.path.join(S, '..', 'engine', 'config_head_template.py')).read().split("MAINISO = 'MKD'")[0]
    P = spec['players']; main = spec['main']
    order = ',\n         '.join('(%r, %d, %r)' % (iso, i + 1, spec['word'][iso]) for i, iso in enumerate(spec['order']))
    cam = ''
    for k, seq in spec['cam'].items():
        cam += '%d: [%s],\n        ' % (k, ', '.join('(%s, %s, %s, %s)' % t for t in seq))
    beats = ''
    for b in spec['beats']:
        beats += '  dict(ac=%s, head=%r, emo=%r, stat=%r, key=%r),\n' % b
    txt = head + f"""MAINISO = {main!r}; OUTNAME = {spec['out']!r}
CT = _load_ct3({spec['ct'][0]}, {spec['ct'][1]}, {spec['ct'][2]}, {spec['ct'][3]}, 'SRB', ('Kosovo',))
PLAYERS = {P!r}
HOME = {spec['home']!r}
NAMES = {spec['names']!r}
ORDER = [{order}]
CONQ = {{iso: starts[b_] + word_t(b_, w) + 0.15 for iso, b_, w in ORDER}}
AREA = {spec['area']!r}
POPM = {spec['pop']!r}
SIZE = {spec['size']!r}
NATK = {spec['natk']!r}
BIGREV = {tuple(spec['order'][-2:])!r}
CENTER = {spec['center']!r}
COS0 = math.cos(math.radians({spec['center'][1]}))
UB = {spec['ub']!r}
GFLAG = flag({main!r}, 1900, 1200)
BALLS = {{iso: ball_base(iso) for iso in PLAYERS}}
CAMK = {{{cam}}}
RBLU = {spec['rblu']!r}
BEATS = [
{beats}]
PRE_HEAD = None; PRE_KEY = set(); PRE_T = 0.0
"""
    open(os.path.join(D, 'config.py'), 'w').write(txt)
E = lambda *cp: ''.join(chr(0x1F1E6 + ord(c) - 65) for c in cp)
def flg(code): return E(*code)
GOLD = 'GOLD'
def beats(main, vics, extra):
    pass
