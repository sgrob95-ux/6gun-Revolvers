"""Animations of the XM29 with either of its two weapons in use. Everything is authored in model space; see poses.hand()."""
import json, sys
from poses import *
from guns import HM, KM

Z3 = (0, 0, 0); ZERO = {'scale': [0, 0, 0]}; ROOT = np.array([0, 7, 1.]); BACK, BACK_HE = 3.3, 3.0
S8 = (.8, 1.4, .8); S7 = (.7, 1.5, .7); LONG = (.75, 2.7, .75)
def keys(d, smooth=True):
    f = lambda v: [round(float(x), 3) for x in v]
    return {f'{t:.4f}': ({'post': f(v), 'lerp_mode': 'catmullrom'} if smooth else f(v)) for t, v in sorted(d.items())}
def step(d):                      # hard switch keys for show / hide
    out = {}; prev = None
    for t, v in sorted(d.items()): out[f'{t:.4f}'] = {'pre': [prev if prev is not None else v]*3, 'post': [v]*3}; prev = v
    return out
def hands(seq, smooth=True):
    """seq: {t: hand dict}; keeps euler angles continuous between keys."""
    pos, rot, sc = {}, {}, {}; last = None
    for t, h in sorted(seq.items()):
        r = np.array(h['rotation'], float)
        if last is not None:
            alt = np.array([r[0]+180, 180-r[1], r[2]+180]); r = min((q - 360*np.round((q-last)/360) for q in (r, alt)), key=lambda q: np.abs(q-last).sum())
        last = r; pos[t] = h['position']; rot[t] = r; sc[t] = h['scale']
    return {'position': keys(pos, smooth), 'rotation': keys(rot, smooth), 'scale': keys(sc, False)}
SND = lambda d: {f'{t:.4f}': {'effect': 'tacz:' + s} for t, s in sorted(d.items())}
CON = {'rotation': [.15, .1, .15], 'position': [.15, .15, .15]}
def inv(pose, v, point=True):     # from the space of the camera into the space of the tilted gun
    rot, pos = pose; v = np.array(v, float); v = v - ROOT - np.array(pos) if point else v; v = F*(R(*rot).T @ (F*v)); return v + ROOT if point else v
def held(p, d, back=1.9, sc=S7): d = np.array(d, float); return hand('l', np.array(p, float)+d/np.linalg.norm(d)*back, d, 0, sc)

RH = hand('r', (-.55, 2.9, .9), (-.35, -.6, 1), 0, S8)
LH = hand('l', (1.0, 4.3, -13.4), (.42, -.55, 1), 0, LONG)
AWAY = hand('l', (10, -6, 6), (.6, -.7, 1), 0, S8)
WAIST = np.array([3.5, -9., 6.])

def swap(L, pose, bone, pivot, grab, arm, out, t_out, t_in, t_done, sounds, extra=None):
    """Changes a magazine: it comes out along `out`, goes down to the belt with the hand, and a full one comes up the same way.
    grab: where the palm holds it, arm: direction to the elbow, both in the space of the gun."""
    n = lambda *o: tuple(np.array(pose[0])+o); q = lambda *o: tuple(np.array(pose[1])+o); pivot, out = np.array([0, *pivot]), np.array(out, float)
    belt = inv(pose, WAIST)-pivot; low = out*2.0; up = t_in-.42
    move, T = glide({0: Z3, t_out: Z3, t_out+.14: out, t_out+.26: low, t_out+.5: belt, t_out+.62: belt, up: low, up+.16: out, up+.3: out*.3, t_in: Z3, L: Z3})
    turn, _ = glide({0: Z3, t_out+.14: Z3, t_out+.5: (34, 6, -24), t_out+.62: (34, 6, -24), up: (10, 2, -6), up+.16: Z3, L: Z3})
    grip = lambda t: held(carried(grab, pivot, move(t), turn(t)), arm, 1.3)
    h = {0: LH, .06: LH, t_out-.12: grip(0), t_out: grip(0), **{t: grip(t) for t in T if t_out < t <= t_in}, t_in+.12: held(np.array(grab)+(1.0, -1.2, .3), arm, 1.4)}
    root = {0: Z3, .1: (2, 2, 3), t_out-.1: pose[0], t_out+.08: n(-2.5, 1, 1.5), t_out+.24: n(1, 0, -1), up+.2: n(-.5, .5, 0), t_in: n(-3, 1, 1), t_in+.1: n(1, -.4, -.4)}
    pos = {0: Z3, .1: (0, -.3, .2), t_out-.1: pose[1], t_out+.08: q(0, -.3, 0), t_out+.24: q(0, .2, 0), up+.2: q(0, 0, 0), t_in: q(0, .55, 0), t_in+.1: q(0, -.1, 0)}
    b = {bone[0]: {'position': keys({t: move(t) for t in T}, False), 'rotation': keys({t: turn(t) for t in T}, False)}, bone[1]: {'scale': step(extra['rounds']) if extra and 'rounds' in extra else [1, 1, 1]}}
    if extra and 'charge' in extra:                  # the hand works a handle before it goes back
        bolt, a, z, at, d2 = extra['charge']; t = t_in+.36
        h.update({t: held(np.array(at)+a, d2, 1.6), t+.14: held(np.array(at)+z, d2, 1.6), t+.24: held(np.array(at)+z+(1.6, -.4, .8), d2, 1.6)})
        root.update({t: n(0, 1, 0), t+.14: n(2, -3, 2), t+.26: n(-.6, 1, -.6)}); pos.update({t: q(0, 0, -.1), t+.14: q(.1, 0, .6), t+.26: q(0, 0, -.2)})
        b[bolt] = {'position': keys({0: (0, 0, extra['back']), t: (0, 0, extra['back']), t+.14: (0, 0, extra['back']+.35), t+.22: Z3, L: Z3}, False)}
    h.update({L-.32: LH, L: LH}); root.update({L-.18: (1, .5, 1.2), L: Z3}); pos.update({L-.18: (0, -.15, .1), L: Z3})
    return {'animation_length': L, 'bones': {'root': {'rotation': keys(root), 'position': keys(pos)}, 'lefthand': hands(h), 'righthand': RH, **b}, 'sound_effects': SND(sounds)}

KPOSE = ((-14, -34, -24), (-2.5, 2.6, -8.0))           # muzzle up, the left side with the magazine turned towards the eye
HPOSE = ((-22, 34, 26), (1.5, 4.2, -15.0))           # pushed far forward so that the magazine in the stock can be seen
def reload_ke(empty):
    L = 3.0 if empty else 2.35; G = 'g36k/g36k_'
    snd = {0: G+'reload_lift', .34: G+('reload_empty_magout' if empty else 'reload_magout'), 1.3: G+('reload_empty_magin' if empty else 'reload_magin'), 1.62: G+('reload_empty_maghit' if empty else 'reload_maghit')}
    snd.update({2.05: G+'reload_empty_charge', 2.55: G+'reload_empty_end'} if empty else {1.95: G+'reload_end'})
    ex = {'rounds': {0: 0 if empty else 1, .98: 1, L: 1}}
    if empty: ex.update(charge=('bolt', (0, 0, 0), (0, -.2, .6), (1.95, 6.9, -4.8), (.7, -.5, .6)), back=BACK)
    return swap(L, KPOSE, ('magazine', 'mag_rounds'), KM, (.3, 1.6, -7.0), (.5, -.75, .45), (0, -2.7, .1), .42, 1.7, L, snd, ex)
def reload_he(empty):
    L = 3.6 if empty else 2.9; G = 'aug/aug_reload_'
    snd = {0: G+'raise', .42: G+('empty_magout' if empty else 'magout'), 1.5: G+('empty_magin' if empty else 'magin'), 1.84: G+('empty_maghit' if empty else 'maghitwell')}
    snd.update({2.28: G+'empty_boltlock', 2.42: G+'empty_boltclose', 3.05: G+'empty_end'} if empty else {2.35: G+'end'})
    ex = {'rounds': {0: 0 if empty else 1, 1.06: 1, L: 1}}
    if empty: ex.update(charge=('bolt_he', (0, 0, 0), (0, 0, .4), (2.5, 10.1, -6.0), (.7, -.6, .6)), back=BACK_HE)
    return swap(L, HPOSE, ('mag_he', 'mag_he_round'), HM, (.3, 2.6, 7.2), (.6, -.8, .1), (0, -3.6, 0), .5, 1.9, L, snd, ex)

def inspect():
    L = 5.0; A1, P1 = (-9, -34, -14), (4.5, 1.5, -9); A2, P2 = (-7, 40, 16), (1.5, 2.2, -9); a = np.array
    L2 = dict(LH, scale=[.75, 3.6, .75]); R2 = dict(RH, scale=[.8, 2.4, .8])
    return {'animation_length': L, 'bones': {'root': {'rotation': keys({0: Z3, .14: (2, 4, 3), .55: A1, 1.3: a(A1)+(2, 3, 3), 1.9: a(A1)+(-1, -2, -2), 2.55: (-3, 6, 4), 3.1: A2, 3.7: a(A2)+(3, 4, -3), 4.15: a(A2)+(0, 0, 1), 4.65: (1, -2, -1.5), L: Z3}),
        'position': keys({0: Z3, .14: (0, -.4, .2), .55: P1, 1.9: a(P1)+(0, .3, .3), 2.55: (2.5, 1.0, -7), 3.1: P2, 4.15: a(P2)+(0, .2, .2), 4.65: (0, -.2, .1), L: Z3})}, 'lefthand': hands({0: LH, .4: L2, 4.4: L2, L: LH}), 'righthand': hands({0: RH, .4: R2, 4.4: R2, L: RH})},
        'sound_effects': SND({.05: 'scar_h/p05_ar_schotel_inspect_raise', 2.3: 'scar_h/p05_ar_schotel_inspect_rotate', 4.35: 'scar_h/p05_ar_schotel_inspect_end'})}

def xm29(he):
    A = {}; z3 = [0]*3; trig = lambda T: {'rotation': keys({0: (15, 0, 0), .07: (15, 0, 0), .13: Z3, T: Z3}, False)}
    A['static_idle'] = {'loop': True, 'animation_length': .5, 'bones': {'root': {'rotation': z3, 'position': z3}, 'righthand': RH, 'lefthand': LH, 'constraint': CON, 'selector': {'rotation': [-55 if he else 0, 0, 0]}, 'mag_rounds': {'scale': [1]*3}, 'mag_he_round': {'scale': [1]*3},
        **{n: {'position': z3, 'rotation': z3} for n in ('bolt', 'bolt_he', 'magazine', 'mag_he', 'barrel_he', 'trigger')}}}
    A['static_bolt_caught'] = {'loop': True, 'animation_length': .5, 'bones': {'bolt_he': {'position': [0, 0, BACK_HE]}, 'mag_he_round': ZERO} if he else {'bolt': {'position': [0, 0, BACK]}, 'mag_rounds': ZERO}}
    if he:
        T = .6; A['shoot'] = {'animation_length': T, 'bones': {'root': {'rotation': keys({0: Z3, .03: (-3.4, .7, -2.2), .1: (-4.2, .2, -.4), .24: (.9, 0, .5), .38: (-.2, 0, -.1), T: Z3}), 'position': keys({0: Z3, .03: (0, .1, 2.0), .1: (0, .25, 1.8), .24: (0, -.1, -.35), .38: Z3, T: Z3})}, 'trigger': trig(T),
            'bolt_he': {'position': keys({0: Z3, .05: (0, 0, BACK_HE), .11: (0, 0, BACK_HE), .22: Z3, T: Z3}, False)}, 'barrel_he': {'position': keys({0: Z3, .03: (0, 0, 1.0), .16: Z3, T: Z3}, False)},
            'camera': {'rotation': keys({0: Z3, .03: (-.8, .15, 1.0), .1: (.5, 0, -.6), .2: (-.15, 0, .25), .34: Z3, T: Z3})}}}
    else:
        T = .3; A['shoot'] = {'animation_length': T, 'bones': {'root': {'rotation': keys({0: Z3, .02: (-.75, .3, -1.0), .06: (-.6, -.15, .6), .13: (.15, 0, -.2), T: Z3}), 'position': keys({0: Z3, .02: (0, .03, .8), .06: (0, .05, .45), .13: (0, -.02, -.08), T: Z3})}, 'trigger': trig(T), 'bolt': {'position': keys({0: Z3, .025: (0, 0, BACK), .035: (0, 0, BACK), .065: Z3, T: Z3}, False)},
            'camera': {'rotation': keys({0: Z3, .02: (-.18, .06, .28), .06: (.12, 0, -.2), .12: (-.05, 0, .08), .2: Z3, T: Z3})}}}
    A['draw'] = {'animation_length': .7, 'bones': {'root': {'rotation': keys({0: (44, -12, 24), .24: (18, -7, 13), .46: (-5, 1, -3), .57: (1.2, -.3, .8), .7: Z3}), 'position': keys({0: (-2, -20, 4), .24: (-.6, -6, 1.4), .46: (0, .6, -.2), .7: Z3})}, 'lefthand': hands({0: AWAY, .18: AWAY, .46: LH, .7: LH})}, 'sound_effects': SND({.03: 'g36k/g36k_draw'})}
    A['put_away'] = {'animation_length': .5, 'bones': {'root': {'rotation': keys({0: Z3, .1: (-3, 2, -2), .28: (18, -8, 13), .5: (46, -18, 26)}), 'position': keys({0: Z3, .1: (0, .3, 0), .28: (-.7, -5, 1.4), .5: (-2, -22, 4)})}, 'lefthand': hands({0: LH, .12: LH, .34: AWAY, .5: AWAY})}}
    A['reload_tactical'], A['reload_empty'] = (reload_he(0), reload_he(1)) if he else (reload_ke(0), reload_ke(1))
    A['inspect'] = A['inspect_empty'] = inspect()
    A['melee_push'] = {'animation_length': .7, 'bones': {'root': {'rotation': keys({0: Z3, .12: (6, 6, 4), .24: (-4, -8, -4), .4: (-1, -3, -1), .7: Z3}), 'position': keys({0: Z3, .12: (0, -.6, 2.8), .24: (0, .6, -6.5), .4: (0, .2, -2.5), .7: Z3})}}}
    return A
def dump(he, path): json.dump({'format_version': '1.8.0', 'animations': xm29(he)}, open(path, 'w'), separators=(',', ':'))
