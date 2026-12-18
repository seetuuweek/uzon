import numpy as np, math, os
_B = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'beats.npy'))
def dance(t, ph=0):
    """returns (hop 0..1, squash, sway -1..1) for time t; ball lands on each beat"""
    k = np.searchsorted(_B, t) - 1
    if k < 0: return 0.0, 1.0, 0.0
    if k >= len(_B) - 1: per = 0.5
    else: per = _B[k + 1] - _B[k]
    u = (t - _B[k]) / per
    if u > 1: return 0.0, 1.0, 0.0
    hop = 4 * u * (1 - u)                      # up between beats, down on the beat
    sq = 1 - 0.2 * max(0.0, 1 - u / 0.15)      # squash right on the beat
    sq = sq + 0.06 * math.sin(math.pi * u)     # stretch in the air
    sway = math.sin(math.pi * (k + u + ph))    # side-to-side every beat
    return hop, sq, sway
