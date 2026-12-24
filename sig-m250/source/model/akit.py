"""Animations for both revolvers. All poses are authored in model space; see poses.hand()."""
import json, copy
from poses import *

ZERO = {'scale': [0, 0, 0]}
def K(cat=True, **_): pass
def keys(d, smooth=True):
    if not isinstance(d, dict): return d
    f = lambda v: [round(float(x), 3) for x in v]
    return {f'{t:.4f}'.rstrip('0').ljust(3, '0') if '.' in f'{t:.4f}' else str(t): ({'post': f(v), 'lerp_mode': 'catmullrom'} if smooth else f(v)) for t, v in sorted(d.items())}
def step(d):                      # hard switch keys for show / hide
    out = {}
    prev = None
    for t, v in sorted(d.items()):
        out[f'{t:.4f}'] = {'pre': [prev]*3 if prev is not None else [v]*3, 'post': [v]*3}; prev = v
    return out
def hands(side, seq, smooth=True):
    """seq: {t: hand dict}; keeps euler angles continuous between keys."""
    pos, rot = {}, {}; last = None
    for t, h in sorted(seq.items()):
        r = np.array(h['rotation'], float)
        if last is not None:
            alt = np.array([r[0]+180, 180-r[1], r[2]+180]); c = []
            for q in (r, alt): c.append(q - 360*np.round((q-last)/360))
            r = min(c, key=lambda q: np.abs(q-last).sum())
        last = r; pos[t] = h['position']; rot[t] = r
    return {'position': keys(pos, smooth), 'rotation': keys(rot, smooth), 'scale': seq[min(seq)]['scale']}
def world_dir(w, root):           # forearm direction given in view space -> root space
    return F * (R(*root).T @ (np.array(w, float) * F))
SND = lambda d: {f'{t:.4f}': {'effect': 'tacz:' + s} for t, s in sorted(d.items())}
CON = {'rotation': [.15, .1, .15], 'position': [.15, .15, .15]}
CONK = {'rotation': {'0.0': [.5, .3, .3], '0.3': [.15, .1, .15]}, 'position': {'0.0': [.3, .3, .3], '0.3': [.15, .15, .15]}}
