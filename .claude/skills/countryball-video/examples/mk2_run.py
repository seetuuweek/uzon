import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
from mk2 import build, flg
def emo(c): return ''.join(chr(0x1F1E6 + ord(x) - 65) for x in c)
def bt(vic, area, kws):
    return None
# ---------- Romania part 2
rou = dict(
 out='romania2_hungry.mp4', main='ROU', mins=[0, 2.2, 2.2, 2.1, 2.1, 3.0, 0, 3.8],
 lines=["Romania is hungry again.", "Albania!", "Then Bosnia.", "Then Croatia.", "Then Greece.", "And for dessert: Turkey!",
        "Over one million square kilometres. Bigger than South Africa.", "Poland or Italy? Vote below. Romania is still hungry."],
 players=['ROU', 'ALB', 'BIH', 'HRV', 'GRC', 'TUR'],
 home={'ROU': (25.0, 45.9), 'ALB': (20.0, 41.0), 'BIH': (17.8, 44.2), 'HRV': (16.2, 45.6), 'GRC': (22.0, 39.4), 'TUR': (33.5, 39.0)},
 names={'ROU': 'Romania', 'ALB': 'Albania', 'BIH': 'Bosnia', 'HRV': 'Croatia', 'GRC': 'Greece', 'TUR': 'Turkey'},
 order=['ALB', 'BIH', 'HRV', 'GRC', 'TUR'], word={'ALB': 'albania', 'BIH': 'bosnia', 'HRV': 'croatia', 'GRC': 'greece', 'TUR': 'turkey'},
 area={'ROU': 238397, 'ALB': 28748, 'BIH': 51197, 'HRV': 56594, 'GRC': 131957, 'TUR': 783562},
 pop={'ROU': 19.0, 'ALB': 2.8, 'BIH': 3.2, 'HRV': 3.9, 'GRC': 10.4, 'TUR': 85.3},
 size={'ALB': 0.6, 'BIH': 0.6, 'HRV': 0.65, 'GRC': 0.9, 'TUR': 1.6},
 natk={'ALB': 3, 'BIH': 3, 'HRV': 3, 'GRC': 4, 'TUR': 5},
 ct=(12, 46, 33, 50), center=(26.0, 43.0), ub=(12.0, 46.0, 33.0, 50.0), rblu=(230, 50, 50),
 cam={0: [(0, 25.0, 45.9, 120), (2.2, 25.0, 45.9, 62), (None, 25.0, 45.9, 60)],
      1: [(0, 25.0, 45.9, 60), (0.8, 21.0, 42.2, 62), (None, 21.0, 42.2, 64)],
      2: [(0, 21.0, 42.2, 64), (0.8, 18.4, 44.0, 62), (None, 18.4, 44.0, 64)],
      3: [(0, 18.4, 44.0, 64), (0.8, 17.0, 45.0, 60), (None, 17.0, 45.0, 62)],
      4: [(0, 17.0, 45.0, 62), (0.9, 22.0, 40.0, 58), (None, 22.0, 40.0, 60)],
      5: [(0, 22.0, 40.0, 60), (1.0, 30.0, 40.5, 30), (None, 30.0, 40.5, 31)],
      6: [(0, 30.0, 40.5, 31), (1.5, 26.0, 42.5, 26), (None, 26.0, 42.5, 27)],
      7: [(0, 26.0, 42.5, 27), (None, 26.0, 42.5, 27.5)]},
 beats=[
  ('GOLD', 'ROMANIA | IS HUNGRY AGAIN', emo('RO'), '238,397 km\u00b2 \u00b7 19M people', {'HUNGRY', 'AGAIN'}),
  ('GOLD', 'BITE 1: ALBANIA', emo('AL'), '+28,748 km\u00b2', {'ALBANIA'}),
  ('GOLD', 'BITE 2: BOSNIA', emo('BA'), '+51,197 km\u00b2', {'BOSNIA'}),
  ('GOLD', 'BITE 3: CROATIA', emo('HR'), '+56,594 km\u00b2', {'CROATIA'}),
  ('GOLD', 'BITE 4: GREECE', emo('GR'), '+131,957 km\u00b2', {'GREECE'}),
  ('GOLD', 'DESSERT: TURKEY', emo('TR'), '+783,562 km\u00b2', {'DESSERT:', 'TURKEY'}),
  ('RBLU', 'BIGGER THAN | SOUTH AFRICA', '\U0001F30D', '~1.29M km\u00b2 \u00b7 125M people', {'AFRICA.'}),
  ('RBLU', 'POLAND OR | ITALY?', '\U0001F5F3\uFE0F', 'Vote in the comments \u00b7 #countryballs', {'POLAND', 'ITALY?'}),
 ])
# ---------- Hungary part 2
hun = dict(
 out='hungary2_hungry.mp4', main='HUN', mins=[0, 2.2, 2.2, 2.1, 2.1, 3.0, 0, 3.8],
 lines=["Hungary is hungry again.", "Serbia and Kosovo!", "Then Bosnia.", "Then Czechia.", "Then Poland.", "And for dessert: Germany!",
        "Almost one million square kilometres. Bigger than Nigeria.", "Romania or Italy? Vote below. Hungary is still hungry."],
 players=['HUN', 'SRB', 'BIH', 'CZE', 'POL', 'DEU'],
 home={'HUN': (19.2, 47.1), 'SRB': (20.9, 44.0), 'BIH': (17.8, 44.2), 'CZE': (15.5, 49.8), 'POL': (19.6, 52.3), 'DEU': (10.4, 51.2)},
 names={'HUN': 'Hungary', 'SRB': 'Serbia', 'BIH': 'Bosnia', 'CZE': 'Czechia', 'POL': 'Poland', 'DEU': 'Germany'},
 order=['SRB', 'BIH', 'CZE', 'POL', 'DEU'], word={'SRB': 'serbia', 'BIH': 'bosnia', 'CZE': 'czechia', 'POL': 'poland', 'DEU': 'germany'},
 area={'HUN': 93030, 'SRB': 99248, 'BIH': 51197, 'CZE': 78871, 'POL': 312696, 'DEU': 357022},
 pop={'HUN': 9.6, 'SRB': 8.2, 'BIH': 3.2, 'CZE': 10.5, 'POL': 36.6, 'DEU': 83.0},
 size={'SRB': 0.8, 'BIH': 0.6, 'CZE': 0.7, 'POL': 0.9, 'DEU': 1.2},
 natk={'SRB': 3, 'BIH': 3, 'CZE': 3, 'POL': 4, 'DEU': 5},
 ct=(3, 32, 40, 56), center=(15.5, 48.5), ub=(5.0, 28.0, 42.0, 55.0), rblu=(230, 50, 50),
 cam={0: [(0, 19.2, 47.1, 120), (2.2, 19.2, 47.1, 74), (None, 19.2, 47.1, 72)],
      1: [(0, 19.2, 47.1, 72), (0.8, 20.6, 44.2, 66), (None, 20.6, 44.2, 68)],
      2: [(0, 20.6, 44.2, 68), (0.8, 18.0, 44.2, 66), (None, 18.0, 44.2, 68)],
      3: [(0, 18.0, 44.2, 68), (0.8, 16.0, 49.6, 60), (None, 16.0, 49.6, 62)],
      4: [(0, 16.0, 49.6, 62), (0.8, 19.0, 51.8, 52), (None, 19.0, 51.8, 54)],
      5: [(0, 19.0, 51.8, 54), (0.9, 12.0, 50.5, 40), (None, 12.0, 50.5, 41)],
      6: [(0, 12.0, 50.5, 41), (1.5, 15.5, 48.5, 34), (None, 15.5, 48.5, 35)],
      7: [(0, 15.5, 48.5, 35), (None, 15.5, 48.5, 36)]},
 beats=[
  ('GOLD', 'HUNGARY | IS HUNGRY AGAIN', emo('HU'), '93,030 km\u00b2 \u00b7 9.6M people', {'HUNGRY', 'AGAIN'}),
  ('GOLD', 'BITE 1: SERBIA + KOSOVO', emo('RS'), '+99,248 km\u00b2', {'SERBIA', 'KOSOVO'}),
  ('GOLD', 'BITE 2: BOSNIA', emo('BA'), '+51,197 km\u00b2', {'BOSNIA'}),
  ('GOLD', 'BITE 3: CZECHIA', emo('CZ'), '+78,871 km\u00b2', {'CZECHIA'}),
  ('GOLD', 'BITE 4: POLAND', emo('PL'), '+312,696 km\u00b2', {'POLAND'}),
  ('GOLD', 'DESSERT: GERMANY', emo('DE'), '+357,022 km\u00b2', {'DESSERT:', 'GERMANY'}),
  ('RBLU', 'BIGGER THAN | NIGERIA', '\U0001F30D', '~992K km\u00b2 \u00b7 151M people', {'NIGERIA.'}),
  ('RBLU', 'ROMANIA OR | ITALY?', '\U0001F5F3\uFE0F', 'Vote in the comments \u00b7 #countryballs', {'ROMANIA', 'ITALY?'}),
 ])
build('rou2', rou); build('hun2', hun); print('built')
