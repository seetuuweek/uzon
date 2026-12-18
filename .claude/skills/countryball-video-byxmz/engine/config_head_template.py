exec(open(os.path.join(_HERE, 'flags_extra.py')).read())
MAINISO = 'MKD'; OUTNAME = 'north_macedonia_hungry.mp4'
CT = _load_ct3(8, 40, 36, 53, 'SRB', ('Kosovo',))
PLAYERS = ['MKD', 'ALB', 'SRB', 'BGR', 'GRC', 'ROU']
HOME = {'MKD': (21.7, 41.6), 'ALB': (20.0, 41.0), 'SRB': (20.9, 44.0), 'BGR': (25.3, 42.7), 'GRC': (22.0, 39.4), 'ROU': (25.0, 45.9)}
NAMES = {'MKD': 'N. Macedonia', 'ALB': 'Albania', 'SRB': 'Serbia', 'BGR': 'Bulgaria', 'GRC': 'Greece', 'ROU': 'Romania'}
ORDER = [('ALB', 1, 'albania'), ('SRB', 2, 'serbia'), ('BGR', 3, 'bulgaria'), ('GRC', 4, 'greece'), ('ROU', 5, 'romania')]
CONQ = {iso: starts[b_] + word_t(b_, w) + 0.15 for iso, b_, w in ORDER}
AREA = {'MKD': 25713, 'ALB': 28748, 'SRB': 99248, 'BGR': 110879, 'GRC': 131957, 'ROU': 238397}
POPM = {'MKD': 1.8, 'ALB': 2.8, 'SRB': 8.2, 'BGR': 6.8, 'GRC': 10.4, 'ROU': 19.0}
SIZE = {'ALB': 0.6, 'SRB': 0.8, 'BGR': 0.8, 'GRC': 0.9, 'ROU': 1.1}
NATK = {'ALB': 3, 'SRB': 3, 'BGR': 4, 'GRC': 4, 'ROU': 5}
BIGREV = ('ROU', 'GRC')
CENTER = (22.5, 42.6)
COS0 = math.cos(math.radians(42.5))
UB = (15.0, 31.0, 34.0, 50.0)
GFLAG = flag('MKD', 1900, 1200)
BALLS = {iso: ball_base(iso) for iso in PLAYERS}
CAMK = {0: [(0, 21.7, 41.6, 120), (2.2, 21.7, 41.6, 74), (None, 21.7, 41.6, 72)],
        1: [(0, 21.7, 41.6, 72), (0.7, 20.4, 41.2, 78), (None, 20.4, 41.2, 80)],
        2: [(0, 20.4, 41.2, 80), (0.8, 20.9, 43.4, 66), (None, 20.9, 43.4, 68)],
        3: [(0, 20.9, 43.4, 68), (0.8, 24.2, 42.6, 66), (None, 24.2, 42.6, 68)],
        4: [(0, 24.2, 42.6, 68), (0.8, 22.4, 40.2, 62), (None, 22.4, 40.2, 64)],
        5: [(0, 22.4, 40.2, 64), (0.9, 24.6, 44.8, 52), (None, 24.6, 44.8, 53)],
        6: [(0, 24.6, 44.8, 53), (1.5, 22.8, 42.7, 47), (None, 22.8, 42.7, 48)],
        7: [(0, 22.8, 42.7, 48), (None, 22.8, 42.7, 49)]}
RBLU = (210, 0, 0)
BEATS = [
  dict(ac=GOLD, head="NORTH MACEDONIA | IS HUNGRY", emo="\U0001F1F2\U0001F1F0", stat="25,713 km\u00b2 \u00b7 1.8M people", key={"HUNGRY"}),
  dict(ac=GOLD, head="BITE 1: ALBANIA", emo="\U0001F1E6\U0001F1F1", stat="+28,748 km\u00b2", key={"ALBANIA"}),
  dict(ac=GOLD, head="BITE 2: SERBIA + KOSOVO", emo="\U0001F1F7\U0001F1F8", stat="+99,248 km\u00b2", key={"SERBIA", "KOSOVO"}),
  dict(ac=GOLD, head="BITE 3: BULGARIA", emo="\U0001F1E7\U0001F1EC", stat="+110,879 km\u00b2", key={"BULGARIA"}),
  dict(ac=GOLD, head="BITE 4: GREECE", emo="\U0001F1EC\U0001F1F7", stat="+131,957 km\u00b2", key={"GREECE"}),
  dict(ac=GOLD, head="DESSERT: ROMANIA", emo="\U0001F1F7\U0001F1F4", stat="+238,397 km\u00b2", key={"DESSERT:", "ROMANIA"}),
  dict(ac=RBLU, head="BIGGER THAN SPAIN", emo="\U0001F30D", stat="~635K km\u00b2 \u00b7 49M people", key={"SPAIN"}),
  dict(ac=RBLU, head="TURKEY OR | HUNGARY?", emo="\U0001F5F3\uFE0F", stat="Vote in the comments \u00b7 #countryballs", key={"TURKEY", "HUNGARY?"}),
]
PRE_HEAD = None; PRE_KEY = set(); PRE_T = 0.0
