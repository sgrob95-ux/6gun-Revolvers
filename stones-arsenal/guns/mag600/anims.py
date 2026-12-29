"""Animations of the .600 Magnum, in the manner of Daffa's Arsenal: the gun is thrown around by its own weight, every knock shakes gun and camera,
and the thumb cocks the hammer for each round. All keys are our own. Everything is authored in model space; see poses.hand()."""
import json, math
from poses import *
from guns import B, C, SHOTS, OUT

Z3 = (0, 0, 0); ZERO = {'scale': [0, 0, 0]}; COCK = -42; TURN = 360/SHOTS; FPS = 40
def keys(d, smooth=False):
    f = lambda v: [round(float(x), 3) for x in v]
    return {f'{t:.4f}': ({'post': f(v), 'lerp_mode': 'catmullrom'} if smooth else f(v)) for t, v in sorted(d.items())}
def step(d):                      # hard switch keys for show / hide
    out = {}; prev = None
    for t, v in sorted(d.items()): out[f'{t:.4f}'] = {'pre': [prev if prev is not None else v]*3, 'post': [v]*3}; prev = v
    return out
def hands(seq):
    """seq: {t: hand dict}; keeps euler angles continuous between keys."""
    pos, rot = {}, {}; last = None
    for t, h in sorted(seq.items()):
        r = np.array(h['rotation'], float)
        if last is not None:
            alt = np.array([r[0]+180, 180-r[1], r[2]+180]); r = min((q - 360*np.round((q-last)/360) for q in (r, alt)), key=lambda q: np.abs(q-last).sum())
        last = r; pos[t] = h['position']; rot[t] = r
    return {'position': keys(pos, True), 'rotation': keys(rot, True), 'scale': seq[min(seq)]['scale']}
def world_dir(w, root): return F * (R(*root).T @ (np.array(w, float) * F))      # forearm direction given in view space -> root space
SND = lambda d: {f'{t:.4f}': {'effect': 'tacz:taurus500/taurus500_' + s} for t, s in sorted(d.items())}
CON = {'rotation': [.12, .1, .12], 'position': [.12, .12, .12]}
CONK = {'rotation': {'0.0': [.4, .25, .25], '0.8': [.12, .1, .12]}, 'position': {'0.0': [.25, .25, .25], '0.8': [.12, .12, .12]}}
RH = hand('r', (-.75, 6.4, 3.5), (-.12, -.32, 1)); LH = hand('l', (1.9, 5.2, 3.3), (.62, -.5, 1)); AWAY = hand('l', (7, -4, 9), (.6, -.7, 1))
THUMB = hand('r', (-.75, 8.3, 4.5), (-.2, -.2, 1))                              # up on the hammer
FRESH = [f'fresh{i+1}' for i in range(SHOTS)]; CASES = [f'case{i+1}' for i in range(SHOTS)]
swung = lambda w: tuple(F * (R(0, 0, 84).T @ (np.array(w, float) * F)))          # direction in the gun -> space of the swung-out cylinder
n = lambda p, *o: tuple(np.array(p)+o)

def knock(hits, t):
    """What is left at time t of all the knocks {time: (pitch, yaw, roll)} so far: a quick shake that dies away."""
    v = np.zeros(3)
    for h, a in hits.items():
        u = t-h
        if 0 <= u < .5: v += np.array(a, float)*math.exp(-u*9)*np.array([math.sin(u*44), math.sin(u*38+.4)-math.sin(.4)*math.exp(-u*30), math.sin(u*50)])
    return v
def times(L): return [round(float(t), 4) for t in np.arange(0, L, 1/FPS)]+[L]
def body(rot, pos, L, hits, cam=.32, extra=None):
    """The way of the whole gun, with every knock laid over it, and the camera that feels a part of it."""
    cr, _ = glide(rot); r = keys(rot, True); p = keys(pos, True); T = times(L); out = {}
    fade = lambda t: min(1, (L-t)/.12)
    out['root'] = {'rotation': keys({t: sample(r, t)+knock(hits, t)*fade(t) for t in T}), 'position': keys({t: sample(p, t)+np.array([.03, .05, .04])*knock(hits, t)[[2, 0, 1]]*fade(t) for t in T})}
    c = keys(extra, True) if extra else None
    out['camera'] = {'rotation': keys({t: (knock(hits, t-.012)*cam*(1, 1, -1) + (sample(c, t) if c else .035*(sample(r, t)-np.array(rot[min(rot)]))*(1, 1, 1)))*fade(t) for t in T})}
    return out
def smooth(way, L):                # glide, sampled, so that turns of any size keep their direction
    at, T = glide(way, 1/FPS); return keys({t: at(t) for t in T})

def shoot(last):
    """Thrown up past the vertical, hangs there, drops back hard. Then the gun rolls to the thumb, which cocks it."""
    L = 1.05 if not last else .85
    rot = {0: Z3, .02: (-9, 2, 3), .055: (-37, 6, -8), .1: (-54, 10, -7), .16: (-57, 8, -2), .24: (-47, 5, 1), .36: (-9, 1, 2), .43: (6, -2, 1), .5: (3, -3, 8), .58: (3, -4, 14), .64: (5, -2, 8), .72: (1, 0, -1.5), .85: (-.6, 0, .5), 1.05: Z3}
    pos = {0: Z3, .02: (0, .1, 1.8), .06: (-.2, .8, 3.2), .15: (-.8, 1.7, 3.0), .24: (-.6, 1.3, 2.0), .36: (0, .1, .5), .44: (.1, -.6, 0), .58: (.2, -1.0, .2), .66: (.1, -.9, .1), .8: (0, .1, 0), 1.05: Z3}
    if last: rot = {**{t: v for t, v in rot.items() if t < .45}, .55: (-2.4, 1, -1.6), .68: (.8, 0, .5), .85: Z3}; pos = {**{t: v for t, v in pos.items() if t < .4}, .44: (.1, -.5, 0), .58: (0, .15, 0), .7: (0, -.05, 0), .85: Z3}
    hits = {.012: (6, 3, 9), .4: (3, 1, 3)}
    if not last: hits[.6] = (2.2, .8, 2.5)
    b = body(rot, pos, L, hits, .3, {0: Z3, .04: (-2.6, .5, -1.2), .13: (-3.4, .8, .4), .26: (-2.2, .4, .3), .42: (.5, -.1, .2), .6: (.1, 0, 0), L: Z3})
    b['constraint'] = CONK; b['trigger'] = {'rotation': keys({0: (24, 0, 0), .2: (24, 0, 0), .3: Z3, L: Z3})}
    if not last:
        d = np.array(THUMB['position'])-np.array(RH['position']); b['righthand'] = {'position': keys({0: Z3, .4: Z3, .49: d, .57: n(d, 0, -.5, .5), .66: Z3, L: Z3}, True)}
        b['hammer'] = {'rotation': keys({0: (-COCK, 0, 0), .5: (-COCK, 0, 0), .59: (-6, 0, 0), .63: Z3, L: Z3})}
        b['cylinder'] = {'rotation': keys({0: Z3, .5: Z3, .59: (0, 0, -TURN-4), .63: (0, 0, -TURN), L: (0, 0, -TURN)})}
    return {'animation_length': L, 'bones': b, 'sound_effects': SND({.5: 'cocked'}) if not last else {}}

def draw(full):
    """Comes up lying on its side, is whipped upright, and the thumb pulls the hammer on the way."""
    L = 1.15; h = COCK if full else 0
    rot = {0: (24, -46, 74), .1: (4, -44, 82), .24: (-26, -25, 56), .36: (-24, -9, 22), .46: (4, 3, -7), .57: (2.5, -1, 5), .7: (-1.4, .5, -2), .88: (.4, 0, .5), L: Z3}
    pos = {0: (2, -21, -5), .1: (1.2, -14, -4), .17: (.4, -6, -1.5), .24: (-.3, -1.0, .3), .36: (-.3, 1.0, .5), .46: (0, -.6, 0), .57: (0, -.45, 0), .72: (0, .1, 0), L: Z3}
    b = body(rot, pos, L, {.2: (1.5, 1, 2), .44: (3, 1.2, 3.5)}, .34, {0: Z3, .15: (.5, .6, 1.2), .3: (-1.1, .2, -.8), .46: (.4, -.4, .4), .7: Z3, L: Z3})
    b['lefthand'] = hands({0: AWAY, .3: AWAY, .5: LH, L: LH}); b['hammer'] = {'rotation': keys({0: Z3, .14: Z3, .24: (h, 0, 0), L: (h, 0, 0)})}
    b['righthand'] = hands({0: RH, .06: THUMB, .16: THUMB, .3: RH, L: RH})
    return {'animation_length': L, 'bones': b, 'sound_effects': SND({.02: 'draw', **({.16: 'cocked'} if full else {}), .46: 'inspect_end'})}
def put_away():
    L = .62; b = body({0: Z3, .1: (4, 1, -4), .24: (-12, -10, 20), .42: (8, -30, 52), L: (30, -46, 74)}, {0: Z3, .1: (0, -.4, 0), .24: (0, .5, .3), .42: (.8, -5, .8), L: (3, -13, 1)}, L, {.05: (1.2, .5, 1.5)}, .3, {0: Z3, .2: (-.5, .3, .6), .4: (.4, .2, .5), L: Z3})
    b['lefthand'] = hands({0: LH, .16: AWAY, L: AWAY}); return {'animation_length': L, 'bones': b}

def reload(live):
    """The wrist flicks the cylinder out, the palm slaps the rod, the loader is rocked in, pushed home and tossed, the palm slaps the cylinder shut and the thumb cocks.
    live: rounds that were left. They are thrown out with their bullets, and the hammer has to be let down first."""
    S = .25 if live else 0; L = 3.9+S; h = COCK if live else 0; k = lambda d: {(t+S if t > 0 else 0): v for t, v in d.items()}
    UP, DN = (-60, 10, 12), (13, 14, 9); PU, PD = (.6, -1.9, -4.6), (2.2, 1.3, -5.2)
    def lh(off, w=(.55, -1.0, .22), root=DN): d = world_dir(w, root); d = d/np.linalg.norm(d); return hand('l', OUT + np.array(off) + d*.4, d, 0, (.72, 1.6, .72))
    rot = {0: Z3, .1: (-12, 2, -7), .2: (-17, 5, -11), .3: (-13, 8, 20), .4: (-12, 11, 31), .52: (-17, 9, 20), .66: n(UP, 6, -2, -2), .76: UP, .82: n(UP, 11, 0, 3), .92: n(UP, -4, 1, -3), 1.02: n(UP, 5, 0, 2),
           1.24: (-14, 13, 14), 1.42: (15, 15, 7), 1.58: DN, 1.76: n(DN, -2, -1, 2), 1.84: n(DN, 6, 1, -4), 1.94: n(DN, 1, 0, -8), 2.03: n(DN, 3, 2, -3), 2.12: n(DN, 10, 0, -9), 2.24: n(DN, 2, 1, -14), 2.36: n(DN, 5, -1, -3), 2.52: (4, 11, 19), 2.63: (2, 9, 22), 2.7: (3, 0, -15), 2.8: (-4, -2, 4), 2.94: (-3, -2, 9),
           3.06: (5, -4, 17), 3.16: (6, -5, 19), 3.24: (8, -3, 10), 3.36: (-1, 1, -3), 3.52: (1.4, 0, 1.2), 3.7: (-.4, 0, -.3), 3.9: Z3}
    pos = {0: Z3, .15: (-.3, .2, -.4), .32: (1.1, -.3, -1.6), .46: (1.3, -.5, -2.0), .66: PU, .76: PU, .82: n(PU, 0, -.9, .2), .92: n(PU, 0, .1, 0), 1.24: (1.6, -.6, -5.2), 1.58: PD, 1.84: n(PD, 0, -.3, -.4), 2.03: PD, 2.12: n(PD, 0, -.4, -.8), 2.36: PD, 2.62: (1.6, .8, -3.4), 2.7: (.7, .5, -2.6), 2.9: (.2, .1, -.8),
           3.08: (.3, -.7, 0), 3.24: (.2, -.9, .1), 3.4: (0, .1, 0), 3.6: Z3, 3.9: Z3}
    hits = {.3: (1, 1, 3), .42: (1.4, .8, 3), .8: (4.5, 1.2, 3), 1.42: (1, .5, 1), 1.82: (2, .8, 2), 2.11: (3.4, 1, 2.6), 2.68: (2.4, 2.4, 6), 3.2: (2, .7, 2.4)}
    if live: rot = {**k(rot), .12: (3, -3, 10), .2: (4, -3, 12)}; rot[S] = (-1, 0, -1); pos = {**k(pos), .15: (.1, -.6, 0)}; pos[S] = (0, 0, 0)
    b = body(rot, pos, L, {t+S: v for t, v in hits.items()}, .3); K = lambda d, end=None: keys(k({**d, 3.9: d[max(d)]}))
    b['righthand'] = hands(k({0: RH, 2.86: RH, 3.02: THUMB, 3.14: n_hand(THUMB, 0, -.5, .5), 3.28: RH, 3.9: RH}) | ({.08: THUMB, .16: n_hand(THUMB, 0, .3, -.3), .26: RH} if live else {}))
    b['hammer'] = {'rotation': keys({0: (h, 0, 0), **({.1: (h, 0, 0), .2: Z3} if live else {}), 3.04+S: Z3, 3.15+S: (COCK-4, 0, 0), 3.2+S: (COCK, 0, 0), L: (COCK, 0, 0)})}
    b['latch'] = {'position': K({0: Z3, .17: Z3, .22: (0, 0, -.25), .4: Z3})}
    b['crane'] = {'rotation': K({0: Z3, .24: Z3, .37: (0, 0, 96), .44: (0, 0, 78), .51: (0, 0, 87), .58: (0, 0, 84), 2.58: (0, 0, 84), 2.61: (0, 0, 86), 2.68: Z3})}
    b['cylinder'] = {'rotation': K({0: Z3, .26: Z3, .5: (0, 0, 40), .75: (0, 0, 72), 1.8: (0, 0, 72), 2.66: (0, 0, 72), 2.78: (0, 0, 108), 2.95: (0, 0, 144)})}
    b['ejector'] = {'position': K({0: Z3, .78: Z3, .82: (0, 0, 2.5), .94: (0, 0, 2.5), 1.02: Z3})}
    down = lambda q: tuple(R(0, 0, 0) @ np.array(swung(q)))
    b['cases'] = {'position': K({0: Z3, .78: Z3, .82: (0, 0, 2.7), .92: (0, 0, 5.4), 1.04: n(down((.4, -2, 9)), 0, 0, 0), 1.22: down((1.2, -9, 17)), 1.23: Z3}), 'scale': step(k({0: 1, 1.22: 0, 2.28: 1, 3.9: 1}))}
    for i, c in enumerate(CASES):       # they part and tumble on the way down
        a = math.radians(TURN*i); x, y = math.sin(a), math.cos(a); is_live = i < live
        b[c] = {'position': K({0: Z3, .9: Z3, 1.04: (.9*x, .9*y, .5*i), 1.22: (3*x, 3*y, 1.1*i), 1.23: Z3}), 'rotation': K({0: Z3, .9: Z3, 1.04: (30-22*i, 24*(i % 2)-12, 0), 1.22: (110-75*i, 70*(i % 2)-35, 0), 1.23: Z3})}
        b[c+'_head'] = {'scale': step(k({0: 1 if is_live else 0, 2.28: 1, 3.9: 1}))}
    b['loader'] = {'position': K({0: swung((5, -14, 7)), 1.38: swung((5, -14, 7)), 1.62: swung((1.4, -4.2, 7)), 1.75: (.1, .1, 5.2), 1.83: (0, 0, 3.4), 1.9: (0, 0, 3.0), 1.98: (0, 0, 2.7), 2.06: (0, 0, 2.6), 2.115: (0, 0, -.02), 2.3: Z3, 2.37: (.1, 0, 1.6), 2.44: swung((1.8, 1.0, 4.5)), 2.58: swung((6, 2.4, 3.5)), 2.72: swung((10.5, 1.4, 2)), 2.9: swung((16, -4, 0))}),
                   'rotation': K({0: (0, 0, 20), 1.62: (0, 0, 20), 1.75: (6, 0, 10), 1.83: (5, 5, 0), 1.9: (-5, -3, 0), 1.98: (4, -2, 0), 2.06: Z3, 2.18: Z3, 2.27: (0, 0, -30), 2.37: (0, 0, -30), 2.44: (30, 20, -30), 2.58: (110, 50, -30), 2.72: (200, 80, -30), 2.9: (310, 120, -30)}), 'scale': step(k({0: 0, 1.38: 1, 2.9: 0, 3.9: 0}))}
    for f in FRESH: b[f] = {'scale': step(k({0: 1, 2.28: 0, 3.9: 0}))}
    seq = {0: LH, .16: lh((1.6, -.8, 1.4), root=(-15, 5, -8)), .28: lh((2.8, -.4, .9), root=(-13, 8, 18)), .42: lh((5, -.6, -2), root=(-12, 10, 28)), .62: lh((1.6, 1.2, -10.6), root=UP), .75: lh((1.0, 1.0, -10.6), root=UP), .81: lh((.7, .5, -7.6), root=UP), .92: lh((1.2, .3, -7.6), root=UP), 1.08: lh((5, -3, -5), root=UP),
        1.36: lh((6, -15, 9)), 1.62: lh((1.8, -6.1, 8.6)), 1.75: lh((.5, -1.8, 7.0)), 1.83: lh((.4, -1.7, 5.2)), 1.98: lh((.4, -1.7, 4.5)), 2.06: lh((.4, -1.7, 4.5)), 2.115: lh((.4, -1.6, 1.9)), 2.28: lh((.4, -1.6, 1.9)), 2.37: lh((.6, -1.7, 3.4)), 2.46: lh((3.0, -1.6, 4.4)), 2.56: lh((4.6, -.8, 0.4)), 2.62: lh((3.4, -.8, -1.0), root=(2, 9, 22)), 2.69: lh((-.2, -1.0, -1.2), root=(3, 0, -12)), 2.82: lh((.4, -2.0, -1.0), root=(-4, -2, 4)), 3.0: LH, 3.9: LH}
    b['lefthand'] = hands(k(seq) | ({.2: LH} if live else {}))
    snd = {.02: 'inspect_mvt1', .27: 'reload_cylinder_off', .8: 'reload_bullet_eject', .98: 'reload_shell', 2.02: 'reload_bullet_in', 2.6: 'reload_cylinder_turn', 3.08: 'cocked', 3.3: 'reload_end'}
    return {'animation_length': L, 'bones': b, 'sound_effects': SND({t+S: v for t, v in snd.items()} | ({.12: 'cocked'} if live else {}))}
def n_hand(h, *o): return {**h, 'position': list(np.array(h['position'])+o)}

def inspect():
    """Hammer down, cylinder out with a flick and spun, flicked shut, then a slow look at the top and at the left side, and cocked again."""
    L = 8.6; I0, I1, I2 = (-16, 16, 26), (9, 54, 64), (-12, 48, 18); P0, P1, P2 = (1.2, .4, -5.4), (2.2, 1.6, -8.5), (1.4, .8, -10.5)
    rot = {0: Z3, .18: (4, -4, 13), .36: (5, -5, 17), .5: (-1, 1, -3), .72: (-6, 1, -9), .86: (-12, 9, 20), .96: (-14, 13, 34), 1.15: I0, 1.6: n(I0, 1, 2, 1), 2.1: n(I0, -1, 3, -1), 2.45: n(I0, 2, 0, 3), 2.62: (-8, 14, 38), 2.74: (-4, -6, -20), 2.9: (-7, 0, 3), 3.1: (-2, 6, 4),
           3.5: n(I1, 3, 4, 6), 3.75: I1, 4.4: n(I1, -1, 3, 2), 4.9: n(I1, 1, 5, -1), 5.25: (-4, 50, 34), 5.6: n(I2, -4, -3, -5), 5.85: I2, 6.4: n(I2, 1, 3, 2), 6.95: n(I2, 0, 5, 0), 7.2: (4, 20, 4), 7.42: (6, -3, 14), 7.62: (6, -5, 18), 7.74: (8, -2, 9), 7.9: (-2, 1, -3), 8.12: (1, 0, 1), L: Z3}
    pos = {0: Z3, .3: (.2, -.8, 0), .5: (0, -.2, 0), .9: (.9, .1, -3.5), 1.2: P0, 2.45: n(P0, 0, .3, 0), 2.74: (.6, .1, -3.2), 3.1: (.8, .4, -4), 3.6: P1, 4.9: n(P1, 0, .25, 0), 5.7: P2, 6.95: n(P2, 0, .25, 0), 7.25: (.4, -.6, -2.5), 7.5: (.2, -1.0, 0), 7.75: (.1, -.9, 0), 7.95: (0, .15, 0), L: Z3}
    b = body(rot, pos, L, {.33: (1.2, .5, 1.5), .9: (1.4, 1, 3), 2.72: (2.4, 1.6, 5), 3.55: (.8, .8, 1), 5.7: (.8, .8, 1), 7.68: (2, .7, 2.4)}, .3)
    b['righthand'] = hands({0: RH, .16: THUMB, .3: n_hand(THUMB, 0, .3, -.3), .46: RH, 7.2: RH, 7.4: THUMB, 7.58: n_hand(THUMB, 0, -.5, .5), 7.76: RH, L: RH})
    b['lefthand'] = hands({0: LH, .5: LH, .72: AWAY, 7.75: AWAY, 8.05: LH, L: LH})
    b['hammer'] = {'rotation': keys({0: (COCK, 0, 0), .2: (COCK, 0, 0), .33: Z3, 7.42: Z3, 7.6: (COCK-4, 0, 0), 7.66: (COCK, 0, 0), L: (COCK, 0, 0)})}
    b['latch'] = {'position': keys({0: Z3, .74: Z3, .8: (0, 0, -.25), 1.0: Z3, L: Z3})}
    b['crane'] = {'rotation': keys({0: Z3, .82: Z3, .94: (0, 0, 96), 1.02: (0, 0, 78), 1.09: (0, 0, 87), 1.16: (0, 0, 84), 2.62: (0, 0, 84), 2.72: Z3, L: Z3})}
    b['cylinder'] = {'rotation': smooth({0: Z3, 1.25: Z3, 1.45: (0, 0, -300), 1.8: (0, 0, -680), 2.2: (0, 0, -930), 2.6: (0, 0, -1000), 2.78: (0, 0, -1080), L: (0, 0, -1080)}, L)}
    return {'animation_length': L, 'bones': b, 'sound_effects': SND({.05: 'inspect_mvt1', .3: 'cocked', .84: 'reload_cylinder_off', 1.24: 'inspect_rotate_1', 2.64: 'reload_cylinder_turn', 3.2: 'inspect_mvt2', 5.2: 'inspect_mvt3', 7.05: 'inspect_mvt1', 7.54: 'cocked', 7.8: 'inspect_end'})}
def inspect_empty():
    """Nothing in it, so it can be twirled: backward on the finger, laid flat and around, forward again, and caught."""
    L = 3.5
    rot = {0: Z3, .14: (9, -2, 3), .3: (-10, 5, 8), .9: (-6, 7, 10), 1.06: (4, 4, -6), 1.2: (-4, 24, 40), 1.38: (0, 34, 72), 1.95: (2, 34, 70), 2.12: (-8, 12, 24), 2.26: (-8, 6, 8), 2.72: (-4, 3, 4), 2.86: (9, -3, -7), 3.0: (-3, 1, 3), 3.2: (1, 0, -.8), L: Z3}
    pos = {0: Z3, .14: (0, -.9, .2), .3: (.6, .9, -5), .9: (.8, 1.3, -6), 1.06: (.8, .4, -5.5), 1.38: (1.5, 2.2, -7.5), 1.95: (1.5, 2.4, -7.5), 2.2: (.9, 1.6, -6), 2.7: (.6, .8, -4), 2.88: (0, -.8, 0), 3.05: (0, .2, 0), L: Z3}
    b = body(rot, pos, L, {.16: (1, .5, 1), 1.0: (3, 1, 2), 2.0: (2, 2, 3), 2.82: (4, 1.2, 3.5)}, .3)
    b['gun'] = {'rotation': smooth({0: Z3, .16: (12, 0, 0), .34: (-150, 0, 0), .62: (-500, 0, 0), .86: (-690, 0, 0), 1.0: (-720, 0, 0), 1.36: (-720, 0, 0), 1.55: (-930, 0, 0), 1.78: (-1260, 0, 0), 2.0: (-1440, 0, 0), 2.2: (-1440, 0, 0), 2.45: (-1240, 0, 0), 2.7: (-1100, 0, 0), 2.82: (-1080, 0, 0), L: (-1080, 0, 0)}, L)}
    FINGER = hand('r', (-1.0, 5.2, 1.4), (-.25, -.75, 1))
    b['righthand'] = hands({0: RH, .14: RH, .26: FINGER, .9: FINGER, 1.02: RH, 1.3: RH, 1.44: FINGER, 1.9: FINGER, 2.02: RH, 2.2: RH, 2.32: FINGER, 2.7: FINGER, 2.84: RH, L: RH})
    b['lefthand'] = hands({0: LH, .2: AWAY, 2.9: AWAY, 3.2: LH, L: LH}); b['hammer'] = {'rotation': [0, 0, 0]}
    return {'animation_length': L, 'bones': b, 'sound_effects': SND({.05: 'inspect_mvt1', .3: 'inspect_rotate_1', 1.1: 'inspect_mvt2', 1.45: 'inspect_rotate_2', 2.25: 'inspect_rotate_1', 2.84: 'inspect_end'})}

def running():
    """Held up beside the shoulder. The game sets the place in `run` by the way walked: two steps for each round."""
    H, P = np.array((-52, 6, -4)), np.array((-.6, -2.2, -1.5)); at = lambda u: (H+(4.5*math.cos(4*math.pi*u), 3*math.sin(2*math.pi*u), 5*math.sin(2*math.pi*u+.5)), P+(.6*math.sin(2*math.pi*u), .55*math.cos(4*math.pi*u+.5), 0)); A = {}
    r0, p0 = at(0)
    A['run_start'] = {'animation_length': .25, 'bones': {'root': {'rotation': keys({0: Z3, .06: (5, 0, 3), .18: r0*1.05, .25: r0}, True), 'position': keys({0: Z3, .06: (0, -.4, 0), .25: p0}, True)}, 'camera': {'rotation': keys({0: Z3, .12: (-.6, 0, .7), .25: Z3}, True)}}}
    A['run'] = {'loop': True, 'animation_length': 1.0, 'bones': {'root': {'rotation': keys({i/16: at(i/16)[0] for i in range(17)}), 'position': keys({i/16: at(i/16)[1] for i in range(17)})}}}
    A['run_hold'] = {'loop': True, 'animation_length': 1.0, 'bones': {'root': {'rotation': keys({0: H, 1: H}), 'position': keys({0: P, 1: P})}}}
    A['run_end'] = {'animation_length': .55, 'bones': {'root': {'rotation': keys({0: r0, .15: (-12, 2, 4), .25: (6, -2, -4), .38: (-2, 0, 1.5), .55: Z3}, True), 'position': keys({0: p0, .16: (0, -.3, 0), .25: (0, -.7, 0), .4: (0, .15, 0), .55: Z3}, True)}, 'camera': {'rotation': keys({0: Z3, .22: (.7, 0, -.8), .33: (-.3, 0, .4), .55: Z3}, True)}}}
    return A

def mag600():
    idle = lambda h: {'loop': True, 'animation_length': .5, 'bones': dict(root={'rotation': [0]*3, 'position': [0]*3}, righthand=RH, lefthand=LH, hammer={'rotation': [h, 0, 0]}, loader=ZERO, constraint=CON)}
    A = {'static_idle': idle(COCK), 'static_bolt_caught': {'loop': True, 'animation_length': .5, 'bones': {'hammer': {'rotation': [0, 0, 0]}}}}
    A['shoot'], A['shoot_last'], A['draw'], A['draw_empty'], A['put_away'] = shoot(False), shoot(True), draw(True), draw(False), put_away()
    A['reload_empty'] = reload(0); A['reload_tactical'] = reload(4)
    for i in range(1, SHOTS): A[f'reload_tactical_{i}'] = reload(i)
    A['inspect'], A['inspect_empty'] = inspect(), inspect_empty(); A.update(running())
    for a in A.values():
        if 'loop' not in a: a['bones'].setdefault('loader', ZERO)
    return A
def dump(path): json.dump({'format_version': '1.8.0', 'animations': mag600()}, open(path, 'w'), separators=(',', ':'))
