"""Animations of the modular rifle in its three modes. Everything is authored in model space; see poses.hand()."""
import json, math
from poses import *
from guns import B, HY, HZ, MX, MY, MZ, UZ, EXT, SHELL, NADE

Z3 = (0, 0, 0); ZERO = {'scale': [0, 0, 0]}; ROOT = np.array([0, 7, 1.]); BACK = 3.6       # travel of the bolt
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
S = 'scar_h/p05_ar_schotel_'
CON = {'rotation': [.15, .1, .15], 'position': [.15, .15, .15]}
def inv(pose, v, point=True):     # from the space of the camera into the space of the tilted gun
    rot, pos = pose; v = np.array(v, float); v = v - ROOT - np.array(pos) if point else v; v = F*(R(*rot).T @ (F*v)); return v + ROOT if point else v
def near(p, rot=Z3, pos=Z3): return tuple(np.array(p[0])+rot), tuple(np.array(p[1])+pos)
def track(k): T = sorted(k); return lambda t: np.array([np.interp(t, T, [k[q][i] for q in T]) for i in range(3)])
def held(p, d, back=1.9, sc=S7, off=Z3): d = np.array(d, float); return hand('l', np.array(p, float)+d/np.linalg.norm(d)*back+np.array(off, float), d, 0, sc)

RH = hand('r', (-.55, 2.9, .9), (-.35, -.6, 1), 0, S8)
PUMP = 2.7
def pumphand(p): return hand('l', (.95, 4.75, UZ-1.7+p), (.36, -.5, 1), 0, LONG)
LHS = {'rifle': hand('l', (4.3, 5.0, -10.0), (.32, -.55, 1), 0, S8), 'shotgun': pumphand(0), 'launcher': hand('l', (1.1, 4.6, UZ-1.5), (.36, -.5, 1), 0, LONG)}
AWAY = hand('l', (10, -6, 6), (.6, -.7, 1), 0, S8)

# ---- the rifle's own magazine: pulled out to the side, taken down to the belt, and a full one comes up from there
TILT = ((-6, 9, -13), (-.6, 1.2, -4.5))              # muzzle to the left and the magazine side lifted towards the eye
WAIST = np.array([7.5, -8.5, 6.])
def magreload(empty):
    L = 3.0 if empty else 2.4; n = lambda *o: near(TILT, o)[0]; q = lambda *o: near(TILT, pos=o)[1]; LH = LHS['rifle']; d = (.55, -.65, .75)
    pivot = np.array([MX, MY, MZ]); belt = inv(TILT, WAIST)-pivot-(2, 0, 0); SEAT = 1.74
    move, T = glide({0: Z3, .42: Z3, .56: (6.0, -.2, .2), .68: (8.0, -2.6, 1.8), .98: belt, 1.13: belt, 1.42: (7.8, -2.2, 1.4), 1.54: (5.6, 0, 0), 1.68: (.9, 0, 0), SEAT: Z3, L: Z3})
    turn, _ = glide({0: Z3, .54: Z3, .68: (4, 6, -14), .98: (12, 18, -52), 1.13: (12, 18, -52), 1.42: (4, 6, -12), 1.54: Z3, L: Z3})
    grip = lambda t: held(carried((9.6, MY-.4, MZ+.3), pivot, move(t), turn(t)), d, 1.5)
    h = {0: LH, .08: LH, .22: hand('l', (9.5, 6.0, -7), (.45, -.6, 1), 0, S7), .34: grip(0), .42: grip(0), **{t: grip(t) for t in T if .42 < t <= SEAT}}
    h[1.82] = held((10.6, MY-.4, MZ+.4), d, 1.5); b = {}
    root = {0: Z3, .12: (2, 2, -3), .34: TILT[0], .5: n(1.5, 2, 4), .62: n(-2, -1, -3), 1.36: n(-1, 1, -1), 1.68: n(-1, 0, 0), 1.74: n(1, -3, -4), 1.84: n(-.5, 1, 1)}
    pos = {0: Z3, .12: (0, -.3, .2), .34: TILT[1], .5: q(.4, 0, 0), .62: q(-.2, .1, 0), 1.36: q(-.1, .2, .1), 1.68: q(0, 0, 0), 1.74: q(-.7, .1, 0), 1.84: q(.1, 0, 0)}
    snd = {0: S+'reload_raise', .38: S+'reload_ubgl_magout', 1.38: S+'branched_reload_magin'}
    if empty:                     # the lever behind the magazine lets the bolt go forward
        e = (.6, -.5, .75); K = np.array([2.7, 10.5, -.4]); h.update({1.98: held(K+(1.4, .6, .5), e, 1.6), 2.1: held(K+(.15, 0, .2), e, 1.6), 2.2: held(K+(.1, -.5, -1.3), e, 1.6), 2.34: held(K+(2, -.8, -.8), e, 1.6), 2.66: LH, L: LH})
        root.update({2.08: n(-1, 1, 0), 2.2: n(1.6, -2.5, -3), 2.32: n(0, 1, 1), 2.7: (1, .5, 1.5), L: Z3}); pos.update({2.08: q(0, 0, .1), 2.2: q(-.3, 0, -.5), 2.32: q(0, 0, .1), 2.7: (0, -.15, .1), L: Z3}); snd.update({1.82: S+'reload_empty_charge', 2.4: S+'reload_empty_end'})
        b['bolt'] = {'position': keys({0: (0, 0, BACK), 2.17: (0, 0, BACK), 2.23: Z3, L: Z3}, False)}; b['lever'] = {'rotation': keys({0: (-32, 0, 0), 2.08: (-32, 0, 0), 2.2: (22, 0, 0), 2.32: Z3, L: Z3}, False)}
    else: h.update({2.16: LH, L: LH}); root.update({2.12: (1, .5, 1.5), L: Z3}); pos.update({2.12: (0, -.15, .1), L: Z3}); snd[1.78] = S+'reload_end'
    b.update({'root': {'rotation': keys(root), 'position': keys(pos)}, 'lefthand': hands(h), 'righthand': RH, 'magazine': {'position': keys({t: move(t) for t in T}, False), 'rotation': keys({t: turn(t) for t in T}, False)}, 'mag_rounds': {'scale': step({0: 0 if empty else 1, 1.05: 1, L: 1})}, 'mag_catch': {'position': keys({0: Z3, .36: Z3, .42: (0, 0, -.18), .55: Z3, L: Z3}, False)}})
    return {'animation_length': L, 'bones': b, 'sound_effects': SND(snd)}

# ---- the under-barrel weapons sit far out, so the muzzle comes up and the gun is drawn back
UP = ((-20, 63, -2), (9.0, 1.6, -7.0))
FOREW = (.1, -.9, .6); POUCHW = np.array([-4.0, -8.0, -3.])
def rhw(pose): return hand('r', (-.55, 2.9, .9), inv(pose, (-.3, -.8, .8), False), 0, S8)
def pouch(pose): return hand('l', inv(pose, POUCHW), inv(pose, FOREW, False), 0, S7)
def raised(L, end, tail):         # gun up at .4, down again from `end`
    n = lambda *o: near(UP, o)[0]; q = lambda *o: near(UP, pos=o)[1]
    r = {0: Z3, .12: (3, 3, 4), .4: UP[0], **{t: n(*v) for t, v in tail.items()}, end: UP[0], end+.32: (-1, -1.5, -3), end+.44: (.6, .4, .8), L: Z3}
    p = {0: Z3, .12: (0, -.3, .3), .4: UP[1], end: UP[1], end+.32: (0, .2, -.3), end+.44: (0, -.1, .1), L: Z3}
    return {'rotation': keys(r), 'position': keys(p)}, hands({0: RH, .1: RH, .4: rhw(UP), end: rhw(UP), end+.34: RH, L: RH})
def shells(empty):
    """Two trips with two shells each, thumbed in from below. After the last shot the pump is worked at the end."""
    L = 3.2 if empty else 2.7; end = 2.35 if empty else 1.85; LH = LHS['shotgun']; P = pouch(UP); d = inv(UP, (.1, -.95, .5), False); c = SHELL+np.array([0, 0, 1.0]); f_ = lambda *o: c+np.array(o, float)
    h = {0: LH, .1: LH, .38: P}; s1 = {0: P0(UP)}; sc = {0: 0}; tail = {}; snd = {0: 'm870/m870_reload_start_twist'}
    for i, t in enumerate((.42, 1.12)):
        way = {t: P0(UP), t+.22: f_(.6, -3.6, .6), t+.3: f_(0, -1.7, .2), t+.36: f_(0, -.5, 0), t+.46: f_(0, 0, -2.6)}
        s1.update(way); sc.update({t: 1, t+.46: 0}); g = {k: held(v+np.array([.1, -.5, .9]), d, 1.7) for k, v in way.items()}; g[t] = P; h.update(g); h[t+.52] = held(f_(1.0, -2, -1.4), d, 1.7); h[t+.68] = P; tail.update({t+.33: (0, 0, 0), t+.44: (2.5, -1.2, -1.5), t+.58: (-.5, 0, .5)}); snd[t+.24] = 'm870/m870_reload_loop_shellin_0%d' % (i+1)
    b = {}
    if empty:
        pump = {0: 0, 2.42: 0, 2.52: PUMP, 2.58: PUMP, 2.7: 0, L: 0}; T = sorted(pump); v = lambda t: float(np.interp(t, T, [pump[k] for k in T]))
        h.update({2.1: pumphand(0), 2.42: pumphand(0), 2.52: pumphand(PUMP), 2.58: pumphand(PUMP), 2.7: pumphand(0), L: LH}); b['ub_pump'] = {'position': keys({t: (0, 0, v(t)) for t in T}, False)}; snd.update({2.42: 'm870/m870_bolt_out', 2.58: 'm870/m870_bolt_in'})
    else: h.update({2.15: LH, L: LH}); snd[1.85] = 'm870/m870_reload_end_turnover'
    b['root'], b['righthand'] = raised(L, end, tail); b['lefthand'] = hands(h)
    b['ub_shell_1'] = {'position': keys({t: p-SHELL for t, p in s1.items()}, False), 'rotation': keys({0: Z3, L: Z3}, False), 'scale': step({**sc, L: 0})}; b['ub_shell_2'] = b['ub_shell_1']
    return {'animation_length': L, 'bones': b, 'sound_effects': SND(snd)}
def P0(pose): return inv(pose, POUCHW+np.array([-.4, .8, -1.4]))
SLIDE = 4.4
def nade():
    """Barrel forward, the new grenade goes into its rear end, barrel shut."""
    L = 3.1; end = 2.3; LH = LHS['launcher']; P = pouch(UP); d = inv(UP, (.1, -.95, .5), False); g0 = NADE+np.array([0, 0, -.5]); f_ = lambda *o: g0+np.array(o, float); th = lambda z: hand('l', (1.1, 4.6, UZ-1.5+z), (.36, -.5, 1), 0, LONG)
    tube = {0: 0, .5: 0, .66: -SLIDE, 1.82: -SLIDE, 1.98: 0, L: 0}
    way = {.86: P0(UP), 1.14: f_(2.6, -2.8, .6), 1.26: f_(.4, -.4, 0), 1.32: f_(0, 0, 0), 1.44: f_(0, 0, -3.6), 1.82: f_(0, 0, -3.9), 1.98: NADE}
    h = {0: LH, .5: LH, .66: th(-SLIDE), .84: P, .88: P, **{t: held(way[t]+np.array([.3, -.9, 1.0]), d, 1.9) for t in (1.14, 1.26, 1.32, 1.44)}, 1.56: held(f_(2.4, -2.6, -.6), d, 1.9), 1.72: th(-SLIDE), 1.82: th(-SLIDE), 1.98: th(0), L: LH}
    b = {'ub_tube': {'position': keys({t: (0, 0, v) for t, v in tube.items()}, False)}, 'ub_grenade': {'position': keys({0: P0(UP)-NADE, **{t: v-NADE for t, v in way.items()}, L: Z3}, False), 'scale': step({0: 0, .86: 1, 1.99: 0, L: 0})}, 'lefthand': hands(h)}
    b['root'], b['righthand'] = raised(L, end, {.64: (-2, 1, 1), .8: (.6, 0, 0), 1.32: (0, 0, 0), 1.44: (2, -1, -1), 1.6: Z3, 1.97: (3.5, -2, -2), 2.1: (-.6, .4, .4)})
    return {'animation_length': L, 'bones': b, 'sound_effects': SND({0: S+'reload_raise', .48: 'm870/m870_inspect_empty_open', 1.18: S+'branched_reload_magin', 1.8: 'm870/m870_inspect_empty_close', 2.35: S+'reload_end'})}

def inspect(LH, mode):
    L = 4.8; A1, P1 = (-8, -38, -12), (5.5, 1.5, -9); A2, P2 = (-6, 42, 14), (0, 2.2, -9); long = mode != 'rifle'; k = np.array([1.5 if long else 0, 0, -3 if long else 0]); P1, P2 = np.array(P1)+k, np.array(P2)+k
    L2 = dict(LH, scale=[LH['scale'][0], LH['scale'][1]*1.5, LH['scale'][2]]); R2 = dict(RH, scale=[.8, 2.2, .8])
    return {'animation_length': L, 'bones': {'root': {'rotation': keys({0: Z3, .14: (2, 4, 3), .55: A1, 1.3: np.array(A1)+(2, 3, 3), 1.9: np.array(A1)+(-1, -2, -2), 2.5: (-3, 10, 4), 3.0: A2, 3.6: np.array(A2)+(3, 4, -3), 4.0: np.array(A2)+(0, 0, 1), 4.5: (1, -2, -1.5), L: Z3}),
        'position': keys({0: Z3, .14: (0, -.4, .2), .55: P1, 1.9: P1+np.array([0, .3, .3]), 2.5: (2.5, 1.5, -6), 3.0: P2, 4.0: P2+np.array([0, .2, .2]), 4.5: (0, -.2, .1), L: Z3})}, 'lefthand': hands({0: LH, .4: L2, 4.3: L2, L: LH}), 'righthand': hands({0: RH, .4: R2, 4.3: R2, L: RH})},
        'sound_effects': SND({.05: S+'inspect_raise', 2.2: S+'inspect_rotate', 4.2: S+'inspect_end'})}

def modular(mode):
    A = {}; LH = LHS[mode]; z3 = [0]*3
    A['static_idle'] = {'loop': True, 'animation_length': .5, 'bones': {'root': {'rotation': z3, 'position': z3}, 'righthand': RH, 'lefthand': LH, 'constraint': CON, **{n: {'position': z3, 'rotation': z3} for n in ('bolt', 'lever', 'magazine', 'ub_pump', 'ub_tube', 'trigger')}, **{n: ZERO for n in ('ub_shell_1', 'ub_shell_2', 'ub_grenade')}}}
    A['static_bolt_caught'] = {'loop': True, 'animation_length': .5, 'bones': {'bolt': {'position': [0, 0, BACK]}, 'lever': {'rotation': [-32, 0, 0]}, 'mag_rounds': ZERO} if mode == 'rifle' else {}}
    trig = lambda T: {'rotation': keys({0: (16, 0, 0), .08: (16, 0, 0), .14: Z3, T: Z3}, False)}
    if mode == 'rifle':
        T = .36; A['shoot'] = {'animation_length': T, 'bones': {'root': {'rotation': keys({0: Z3, .02: (-1.7, .5, -1.6), .07: (-1.5, -.2, .9), .15: (.4, 0, -.3), T: Z3}), 'position': keys({0: Z3, .02: (0, .05, 1.5), .07: (0, .1, .9), .15: (0, -.05, -.15), T: Z3})}, 'trigger': trig(T), 'bolt': {'position': keys({0: Z3, .03: (0, 0, BACK), .05: (0, 0, BACK), .1: Z3, T: Z3}, False)},
            'camera': {'rotation': keys({0: Z3, .02: (-.35, .1, .5), .06: (.25, 0, -.35), .12: (-.1, 0, .15), .2: Z3, T: Z3})}}}
    if mode == 'shotgun':         # recoil, then straight into working the pump; the left hand travels with it
        T = .84; tr = {0: 0, .24: 0, .36: PUMP, .42: PUMP, .56: 0, T: 0}; dz = {k: (0, 0, v) for k, v in tr.items()}
        A['shoot'] = {'animation_length': T, 'bones': {'root': {'rotation': keys({0: Z3, .02: (-5.5, 1.2, -3), .06: (-7, .8, -2), .14: (-3, 0, 0), .24: (.5, .6, 1), .36: (-2.2, 2.4, 5), .44: (-1, 1.5, 4), .57: (1.4, -.4, -.8), .68: (-.2, 0, 0), T: Z3}), 'position': keys({0: Z3, .02: (0, .1, 1.8), .06: (0, .25, 2.2), .14: (0, .1, .7), .24: Z3, .36: (0, -.1, .5), .57: (0, 0, -.7), .68: Z3, T: Z3})}, 'trigger': trig(T), 'ub_pump': {'position': keys(dz, False)}, 'lefthand': {'position': keys(dz, False)},
            'camera': {'rotation': keys({0: Z3, .03: (-1.0, .2, 1.2), .08: (.6, 0, -.8), .16: (-.2, 0, .3), .28: Z3, .36: (.25, .1, -.3), .57: (-.35, 0, .2), .68: Z3, T: Z3})}}, 'sound_effects': SND({.24: 'm870/m870_bolt_out', .42: 'm870/m870_bolt_in'})}
    if mode == 'launcher':
        T = .5; A['shoot'] = {'animation_length': T, 'bones': {'root': {'rotation': keys({0: Z3, .03: (-3.5, .8, -2), .1: (-4, .3, -.6), .22: (.8, 0, .4), T: Z3}), 'position': keys({0: Z3, .03: (0, .1, 1.7), .1: (0, .2, 1.5), .22: (0, -.1, -.3), T: Z3})}, 'trigger': trig(T), 'camera': {'rotation': keys({0: Z3, .03: (-.6, .1, .8), .1: (.4, 0, -.5), .2: (-.15, 0, .2), .32: Z3, T: Z3})}}}
    A['draw'] = {'animation_length': .6, 'bones': {'root': {'rotation': keys({0: (44, -12, 24), .2: (18, -7, 13), .38: (-5, 1, -3), .48: (1.2, -.3, .8), .6: Z3}), 'position': keys({0: (-2, -18, 4), .2: (-.6, -5, 1.4), .38: (0, .6, -.2), .6: Z3})}, 'lefthand': hands({0: AWAY, .16: AWAY, .4: LH, .6: LH})}, 'sound_effects': SND({.03: S+'reload_raise'})}
    A['put_away'] = {'animation_length': .45, 'bones': {'root': {'rotation': keys({0: Z3, .1: (-3, 2, -2), .26: (18, -8, 13), .45: (46, -18, 26)}), 'position': keys({0: Z3, .1: (0, .3, 0), .26: (-.7, -5, 1.4), .45: (-2, -20, 4)})}, 'lefthand': hands({0: LH, .12: LH, .32: AWAY, .45: AWAY})}}
    A['reload_tactical'], A['reload_empty'] = {'rifle': lambda: (magreload(0), magreload(1)), 'shotgun': lambda: (shells(0), shells(1)), 'launcher': lambda: (nade(), nade())}[mode]()
    A['inspect'] = A['inspect_empty'] = inspect(LH, mode)
    A['melee_push'] = {'animation_length': .7, 'bones': {'root': {'rotation': keys({0: Z3, .12: (6, 6, 4), .24: (-4, -8, -4), .4: (-1, -3, -1), .7: Z3}), 'position': keys({0: Z3, .12: (0, -.6, 2.8), .24: (0, .6, -6.5), .4: (0, .2, -2.5), .7: Z3})}}}
    return A
def dump(mode, path): json.dump({'format_version': '1.8.0', 'animations': modular(mode)}, open(path, 'w'), separators=(',', ':'))
