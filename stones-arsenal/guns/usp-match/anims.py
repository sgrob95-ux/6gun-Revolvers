"""Animations of the USP Match. Everything is authored in model space; see poses.hand()."""
import json, math
from poses import *
from guns import B, TOP, BOT, AX, BACK, EXT

Z3 = (0, 0, 0); ZERO = {'scale': [0, 0, 0]}; ONE = {'scale': [1, 1, 1]}; ROOT = np.array([0, 7.4, 2.6]); COCK = -32; S8 = (.8, 1.4, .8)
def keys(d, smooth=True):
    f = lambda v: [round(float(x), 3) for x in v]
    return {f'{t:.4f}': ({'post': f(v), 'lerp_mode': 'catmullrom'} if smooth else f(v)) for t, v in sorted(d.items())}
def step(d):                      # hard switch keys for show / hide
    out = {}; prev = None
    for t, v in sorted(d.items()): out[f'{t:.4f}'] = {'pre': [prev if prev is not None else v]*3, 'post': [v]*3}; prev = v
    return out
def hands(seq, smooth=True):
    """seq: {t: hand dict}; keeps euler angles continuous between keys."""
    pos, rot = {}, {}; last = None
    for t, h in sorted(seq.items()):
        r = np.array(h['rotation'], float)
        if last is not None:
            alt = np.array([r[0]+180, 180-r[1], r[2]+180]); r = min((q - 360*np.round((q-last)/360) for q in (r, alt)), key=lambda q: np.abs(q-last).sum())
        last = r; pos[t] = h['position']; rot[t] = r
    return {'position': keys(pos, smooth), 'rotation': keys(rot, smooth), 'scale': seq[min(seq)]['scale']}
SND = lambda d: {f'{t:.4f}': {'effect': 'tacz:m9a4/m9a4_' + s} for t, s in sorted(d.items())}
CON = {'rotation': [.15, .1, .15], 'position': [.15, .15, .15]}
CONK = {'rotation': {'0.0': [.5, .3, .3], '0.25': [.15, .1, .15]}, 'position': {'0.0': [.3, .3, .3], '0.25': [.15, .15, .15]}}

def inv(pose, v, point=True):     # from the space of the camera into the space of the tilted gun
    rot, pos = pose; v = np.array(v, float); v = v - ROOT - np.array(pos) if point else v; v = F*(R(*rot).T @ (F*v)); return v + ROOT if point else v
def near(p, rot=Z3, pos=Z3): return tuple(np.array(p[0])+rot), tuple(np.array(p[1])+pos)

RP = (-.5, 6.15, 3.35); RH = hand('r', RP, (-.14, -.36, 1), 0, S8); LH = hand('l', (1.15, 5.2, 3.1), (.62, -.5, 1), 0, S8)
AWAY = hand('l', (7, -5, 6), (.5, -.8, .8), 0, S8)
LOAD = ((-16, -22, -40), (-.6, 5.2, -4.5))           # raised, the well turned towards the left hand
FORE = (.75, -.8, .5)                             # forearm that carries a magazine, seen by the camera
POUCH = np.array([8.5, -4.5, 1.0])                  # out of the picture
def rh(pose): return hand('r', RP, inv(pose, (-.3, -.6, .8), False), 0, S8)
def holds(pose, off, e=0.):       # left hand under a magazine that is off away from its seat
    d = inv(pose, FORE, False); d = d/np.linalg.norm(d); return hand('l', BOT + AX*(e+.55) + np.array(off, float) + d*1.35, d, 0, S8)
def away(pose): return inv(pose, POUCH) - BOT       # offset of a magazine in the pouch
def slide(d): return {'position': keys({t: (0, 0, v) for t, v in d.items()}, False)}

def reload(e):
    """e: how much lower the hand holds an extended magazine. The timing is the same for every magazine."""
    A = {}; n = lambda *o: near(LOAD, o)[0]; o_ = lambda *o: near(LOAD, pos=o)[1]; P = away(LOAD); d = lambda q: AX*q; LR = rh(LOAD); H = lambda off: holds(LOAD, off, e)
    side = np.array([.5, 0, -.3])
    way = {.3: d(0), .4: d(2.6), .5: d(6.2)+side, .7: P, .84: P, 1.0: d(4.2)+side, 1.08: d(2.6), 1.16: d(.55), 1.2: d(0)}
    L = 1.75
    A['reload_tactical'] = {'animation_length': L, 'bones': {
        'root': {'rotation': keys({0: Z3, .1: (-5, 3, 9), .24: LOAD[0], .3: n(1, 0, -2), .4: n(-2, 1, 2), .6: LOAD[0], .95: n(1, -1, 1), 1.14: n(2, 0, 0), 1.2: n(-5, 1, -3), 1.3: n(1, 0, 1), 1.38: LOAD[0], 1.55: (-1, -1, -3), 1.65: (.8, .3, 1), L: Z3}),
                 'position': keys({0: Z3, .1: (.2, .3, -.6), .24: LOAD[1], .3: o_(0, -.1, 0), .4: o_(0, .1, 0), .6: LOAD[1], .95: LOAD[1], 1.14: o_(0, -.15, 0), 1.2: o_(0, .5, 0), 1.3: o_(0, -.1, 0), 1.38: LOAD[1], 1.55: (.1, .15, -.2), 1.65: (0, -.08, .05), L: Z3})},
        'righthand': hands({0: RH, .08: RH, .24: LR, 1.38: LR, 1.58: RH, L: RH}), 'mag_release': {'position': keys({0: Z3, .24: Z3, .28: (0, -.12, 0), .36: Z3, L: Z3}, False)},
        'magazine': {'position': keys({0: Z3, **way, L: Z3}, False)}, 'fresh_round': ZERO, 'additional_magazine': ZERO,
        'lefthand': hands({0: LH, .08: LH, .2: H(d(1.6)+side*2), .28: H(d(0)), **{t: H(v) for t, v in way.items()}, 1.28: H(d(0)), 1.38: H(d(1.8)+side*2), 1.58: LH, L: LH}, False),
        'camera': {'rotation': keys({0: Z3, .3: (.2, 0, -.3), .5: Z3, 1.16: (.2, 0, 0), 1.21: (-.7, 0, .5), 1.32: Z3, L: Z3})}},
        'sound_effects': SND({.05: 'inspect_start', .26: 'reload_magout', 1.02: 'reload_maghit', 1.14: 'reload_magin', 1.45: 'reload_end'})}
    # empty: the magazine falls free while the hand is already on its way with a new one, then the thumb drops the slide
    L = 2.05; way = {0: P, .62: P, .82: d(4.2)+side, .92: d(2.6), 1.0: d(.55), 1.04: d(0)}; fall = inv(LOAD, (0, -1, 0), False); thumb = hand('l', (1.75, 7.0, 3.6), inv(LOAD, (.75, -.8, .6), False), 0, S8); push = hand('l', (1.7, 6.75, 3.3), inv(LOAD, (.75, -.8, .6), False), 0, S8)
    drop = {t: d(min(4.2, 30*max(0, t-.24)**1.6*2)) + fall*(60*max(0, t-.36)**2) for t in np.arange(.24, .66, .03)}
    back = {0: BACK, 1.4: BACK, 1.45: 0, L: 0}
    A['reload_empty'] = {'animation_length': L, 'bones': {
        'root': {'rotation': keys({0: Z3, .1: (-6, 4, 11), .22: n(-3, 2, 4), .3: n(-6, -3, -10), .42: LOAD[0], .8: LOAD[0], .98: n(2, 0, 0), 1.04: n(-6, 1, -3), 1.14: n(1, 0, 1), 1.24: n(3, -6, -8), 1.4: n(4, -6, -8), 1.46: n(-3, -7, -10), 1.56: n(5, -9, -14), 1.8: (-1, -1, -3), 1.93: (.8, .3, 1), L: Z3}),
                 'position': keys({0: Z3, .1: (.2, .3, -.6), .22: LOAD[1], .3: o_(0, .5, .2), .42: LOAD[1], .8: LOAD[1], .98: o_(0, -.15, 0), 1.04: o_(0, .55, 0), 1.14: o_(0, -.1, 0), 1.24: o_(-.2, 0, .2), 1.4: o_(-.2, 0, .2), 1.46: o_(-.2, .1, -.5), 1.56: o_(-.3, -.3, .5), 1.8: (.1, .15, -.2), 1.93: (0, -.08, .05), L: Z3})},
        'righthand': hands({0: RH, .08: RH, .22: LR, 1.56: LR, 1.8: RH, L: RH}), 'mag_release': {'position': keys({0: Z3, .18: Z3, .22: (0, -.12, 0), .32: Z3, L: Z3}, False)},
        'slide': slide(back), 'hammer': {'rotation': [COCK, 0, 0]}, 'slide_release': {'rotation': keys({0: (8, 0, 0), 1.38: (8, 0, 0), 1.42: (-4, 0, 0), 1.5: Z3, L: Z3}, False)},
        'magazine': {'position': keys({**way, L: Z3}, False)}, 'fresh_round': {'scale': step({0: 0, .66: 1, 1.45: 0, L: 0})},
        'additional_magazine': {'position': keys({0: Z3, **drop, L: drop[max(drop)]}, False), 'scale': step({0: 1, .64: 0, L: 0})},
        'lefthand': hands({0: LH, .05: LH, .22: H(P), **{t: H(v) for t, v in way.items() if t > .5}, 1.12: H(d(0)), 1.24: thumb, 1.36: thumb, 1.42: push, 1.52: push, 1.82: LH, L: LH}, False),
        'camera': {'rotation': keys({0: Z3, .24: (.3, 0, -.4), .36: Z3, 1.0: (.2, 0, 0), 1.05: (-.8, 0, .5), 1.18: Z3, 1.44: (.5, 0, -.5), 1.55: Z3, L: Z3})}},
        'sound_effects': SND({.02: 'inspect_start', .2: 'reload_magout_fast', .62: 'reload_magdrop', .84: 'reload_maghit', .98: 'reload_magin', 1.38: 'reload_charge', 1.7: 'reload_end'})}
    return A

def usp():
    A = {}
    A['static_idle'] = {'loop': True, 'animation_length': .5, 'bones': dict(root={'rotation': list(Z3), 'position': list(Z3)}, slide={'position': list(Z3)}, magazine={'position': list(Z3)}, righthand=RH, lefthand=LH, hammer={'rotation': [COCK, 0, 0]}, constraint=CON, fresh_round=ZERO, additional_magazine=ZERO)}
    A['static_bolt_caught'] = {'loop': True, 'animation_length': .5, 'bones': {'slide': {'position': [0, 0, BACK]}, 'slide_release': {'rotation': [8, 0, 0]}}}
    # the gas leaving upwards holds the muzzle down: mostly a push to the rear, hardly any climb
    A['shoot'] = {'animation_length': .3, 'bones': {
        'root': {'rotation': keys({0: Z3, .017: (-3.4, .5, -1.6), .045: (-4.2, -.4, 1.2), .08: (-1.6, .2, -.4), .13: (.7, 0, .3), .2: (-.2, 0, 0), .3: Z3}), 'position': keys({0: Z3, .017: (0, .02, 1.25), .045: (0, .05, 1.5), .09: (0, 0, .6), .15: (0, -.05, -.08), .3: Z3})},
        'slide': slide({0: 0, .014: BACK, .034: BACK, .07: 0, .3: 0}), 'hammer': {'rotation': keys({0: (-COCK, 0, 0), .006: (-COCK, 0, 0), .014: (-12, 0, 0), .04: (-12, 0, 0), .07: Z3, .3: Z3}, False)},
        'port_flash_illuminated': {'position': {'0.0000': [0, 1.9, 0], '0.0200': [0, 1.75, 0], '0.0400': {'pre': [0, 1.5, 0], 'post': [0, 0, 0]}, '0.3000': [0, 0, 0]}},
        'trigger': {'rotation': keys({0: (12, 0, 0), .07: (12, 0, 0), .11: Z3, .3: Z3}, False)}, 'constraint': CONK,
        'camera': {'rotation': keys({0: Z3, .02: (-.3, .1, .6), .055: (.2, 0, -.35), .1: (-.05, 0, .1), .18: Z3, .3: Z3})}}}
    A['draw'] = {'animation_length': .45, 'bones': {'root': {'rotation': keys({0: (52, -12, 22), .13: (20, -8, 14), .25: (-8, -2, 4), .35: (1.6, .5, -1), .45: Z3}), 'position': keys({0: (-1, -9, 2), .13: (-.4, -2.8, 1), .26: (0, .4, .1), .45: Z3})}, 'lefthand': hands({0: AWAY, .1: AWAY, .28: LH, .45: LH})}}
    A['put_away'] = {'animation_length': .36, 'bones': {'root': {'rotation': keys({0: Z3, .08: (-5, -2, 3), .21: (17, -7, 14), .36: (52, -12, 22)}), 'position': keys({0: Z3, .08: (0, .25, 0), .22: (-.3, -2.8, .9), .36: (-1, -9.5, 2)})}, 'lefthand': hands({0: LH, .1: LH, .26: AWAY, .36: AWAY})}}
    A.update(reload(0)); A.update({k+'_xmag': v for k, v in reload(EXT[1]).items()})
    # inspect: the lettering, a press check with a look at the round, then the compensator held up
    I1, I2, I3 = ((-6, -40, -16), (1.2, 1.7, -2.5)), ((-10, 42, 30), (1.4, 1.9, -3.0)), ((-34, -28, -8), (1.6, 1.6, -2.5))
    def inspect(full):
        L = 4.0; pull = {0: 0, 1.75: 0, 1.95: 1.25, 2.55: 1.25, 2.66: 0, L: 0} if full else {0: BACK, L: BACK}; f = lambda t: float(np.interp(t, sorted(pull), [pull[k] for k in sorted(pull)]))
        i = lambda *o: near(I2, o)[0]; j = lambda *o: near(I2, pos=o)[1]
        on = lambda t: hand('l', (1.55, 9.75, 4.0+f(t)), inv(I2, (.9, -.55, .75), False), 0, S8); off = hand('l', inv(I2, (6, 1, 3)), inv(I2, (.7, -.8, .7), False), 0, S8)
        grab = {t: on(t) for t in (1.68, 1.75, 1.8, 1.85, 1.9, 1.95, 2.2, 2.55, 2.6, 2.66)} if full else {}
        return {'animation_length': L, 'bones': {
            'root': {'rotation': keys({0: Z3, .12: (-3, -8, -4), .35: I1[0], .8: near(I1, (1, -4, -2))[0], 1.1: near(I1, (0, -5, -3))[0], 1.45: I2[0], 1.75: I2[0], 1.95: i(-2, 2, 3), 2.5: i(1, 4, 5), 2.66: i(4, 1, 0), 2.8: i(-1, 0, 0), 3.1: I3[0], 3.55: near(I3, (-2, -5, -2))[0], 3.82: (1.6, .5, 1), L: Z3}),
                     'position': keys({0: Z3, .12: (.2, .4, -.6), .35: I1[1], .8: near(I1, pos=(.1, .1, .1))[1], 1.1: near(I1, pos=(.1, .15, .1))[1], 1.45: I2[1], 1.75: I2[1], 1.95: j(0, .1, .3), 2.5: j(0, .2, .3), 2.66: j(0, 0, -.4), 2.8: I2[1], 3.1: I3[1], 3.55: near(I3, pos=(0, .15, .1))[1], 3.82: (0, -.12, .1), L: Z3})},
            'righthand': hands({0: RH, .1: RH, .35: rh(I1), 1.1: rh(I1), 1.45: rh(I2), 2.75: rh(I2), 3.1: rh(I3), 3.55: rh(I3), 3.82: RH, L: RH}), 'lefthand': hands({0: LH, .1: LH, .32: AWAY, 1.3: AWAY, 1.5: off, **grab, 2.85: off, 3.05: AWAY, 3.55: AWAY, 3.85: LH, L: LH}, False),
            'slide': slide(pull), 'fresh_round': ZERO, 'additional_magazine': ZERO},
            'sound_effects': SND({.02: 'inspect_start', 1.2: 'inspect_rotate', **({1.74: 'inspect_checkchamber', 2.6: 'inspect_release'} if full else {}), 2.85: 'inspect_rotate', 3.6: 'inspect_end'})}
    A['inspect'] = inspect(True); A['inspect_empty'] = inspect(False)
    return A

ALL = {'usp': usp}
def dump(g, path): json.dump({'format_version': '1.8.0', 'animations': ALL[g]()}, open(path, 'w'), separators=(',', ':'))
