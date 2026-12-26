"""Animations of the M500. Everything is authored in model space; see poses.hand()."""
import json
from poses import *
from guns import B, SH, SL, TRAY, OPEN, TUBE, KNOB

Z3 = (0, 0, 0); ZERO = {'scale': [0, 0, 0]}; S9 = (.95, 1.5, .95); ROOT = np.array([0, 7.5, 8.])
def keys(d, smooth=True):
    f = lambda v: [round(float(x), 3) for x in v]
    return {f'{t:.4f}': ({'post': f(v), 'lerp_mode': 'catmullrom'} if smooth else f(v)) for t, v in sorted(d.items())}
def step(d):                      # hard switch keys for show / hide
    out = {}; prev = None
    for t, v in sorted(d.items()): out[f'{t:.4f}'] = {'pre': [prev if prev is not None else v]*3, 'post': [v]*3}; prev = v
    return out
def hands(seq, smooth=False):
    """seq: {t: hand dict}; keeps euler angles continuous between keys."""
    pos, rot = {}, {}; last = None
    for t, h in sorted(seq.items()):
        r = np.array(h['rotation'], float)
        if last is not None:
            alt = np.array([r[0]+180, 180-r[1], r[2]+180]); r = min((q - 360*np.round((q-last)/360) for q in (r, alt)), key=lambda q: np.abs(q-last).sum())
        last = r; pos[t] = h['position']; rot[t] = r
    return {'position': keys(pos, smooth), 'rotation': keys(rot, smooth), 'scale': seq[min(seq)]['scale']}
SND = lambda d: {f'{t:.4f}': {'effect': 'tacz:m95/m95_' + s} for t, s in sorted(d.items())}
CON = {'rotation': [.15, .1, .15], 'position': [.15, .15, .15]}; STIFF = {'rotation': [0]*3, 'position': [0]*3}

def inv(pose, v, point=True):     # from the space of the camera into the space of the tilted gun
    rot, pos = pose; v = np.array(v, float); v = v - ROOT - np.array(pos) if point else v; v = F*(R(*rot).T @ (F*v)); return v + ROOT if point else v
def near(p, rot=Z3, pos=Z3): return tuple(np.array(p[0])+rot), tuple(np.array(p[1])+pos)

GRIP = (-.7, 2.3, 10.6); RH = hand('r', GRIP, (-.14, -.42, 1), 0, S9); LH = hand('l', (.8, 2.0, -9.6), (.55, -.5, 1), 0, (.95, 2.7, .95)); LB = hand('l', (1.6, 3.6, 21.5), (.75, -.7, .8), 0, S9)
AWAY = hand('l', (9.5, -7, 12), (.6, -.7, 1), 0, S9); LEGS = 84
def legs(a, splay=11): return {'leg_l': {'rotation': [a, 0, splay*(a > 0)]}, 'leg_r': {'rotation': [a, 0, -splay*(a > 0)]}}

LOAD = ((-9, 34, 20), (1.5, -.5, -12))              # tray rolled up and turned to the shooter
LEFT = ((-9, -31, -11), (2.4, 1.4, -8))             # the lettering on the left wall
BELT = np.array([12, -10., 10.])                    # at the shooter's belt, below the picture

def block(way, on, off, pose, L):
    """The breech block and the right hand that works it. way: {t: how far out, 0..1}; on / off: when the hand holds the handle."""
    at, T = glide({0: Z3, **{t: (v*OPEN, 0, 0) for t, v in way.items()}, L: Z3})
    fore = inv(pose, (-.75, -.45, .75), False); h = lambda t: hand('r', KNOB+at(t)+(-.7, 0, .3), fore, 0, S9); seq = {0: RH, L: RH}
    MID = hand('r', (-4.6, 4.6, 7.2), inv(pose, (-.6, -.6, .75), False), 0, S9)      # around the wall of the tray
    for a, z in zip(on, off): seq[max(0, a-.34)] = RH; seq[max(0, a-.16)] = MID; seq.update({t: h(t) for t in [a, *[q for q in T if a < q < z], z]}); seq[z+.17] = MID; seq[z+.36] = RH
    return {'block': {'position': keys({t: at(t) for t in T}, False)}, 'righthand': hands(seq)}

def reload(spent):
    L = 5.4; b = block({.62: 0, .86: 1, 3.7: 1, 3.92: 0}, (.55, 3.62), (1.0, 4.05), LOAD, L); n = lambda *o: near(LOAD, o)[0]; o_ = lambda *o: near(LOAD, pos=o)[1]
    b['root'] = {'rotation': keys({0: Z3, .14: (-2, 3, 6), .46: LOAD[0], .62: n(1, 0, 1), .86: n(-2, 5, 5), 1.02: n(1, -1, -1), 1.2: LOAD[0], 2.3: LOAD[0], 2.46: n(3, 0, -4), 2.66: LOAD[0], 2.8: n(-1, 0, 0), 3.12: n(5, -2, 0), 3.32: LOAD[0], 3.68: n(0, 2, 2), 3.92: n(-1, -6, -6), 4.1: n(0, -1, -1), 4.6: (-5, 5, 9), 4.95: (1.6, -.5, -1.5), L: Z3}),
                 'position': keys({0: Z3, .14: (.4, .4, -1), .46: LOAD[1], .86: o_(-.8, 0, .3), 1.02: LOAD[1], 2.3: LOAD[1], 2.46: o_(-.2, -.9, 0), 2.66: LOAD[1], 3.12: o_(0, .1, -1.5), 3.32: LOAD[1], 3.92: o_(.9, 0, 0), 4.1: LOAD[1], 4.6: (.6, .7, -1.6), 4.95: (0, -.2, .15), L: Z3})}
    # the fired case is thrown back over the tray and off to the right
    out, T = glide({0: Z3, .9: Z3, 1.12: (0, 0, 15.4), 1.3: (-3.5, 6, 21), 1.55: (-12, 6, 27), L: (-12, 6, 27)})
    b['chamber_shell'] = {'position': keys({t: out(t) if t < 3.2 else Z3 for t in sorted({*T, 3.199, 3.2})}, False), 'rotation': keys({0: Z3, 1.12: Z3, 1.3: (-24, 20, 0), 1.55: (-70, 60, 0), 3.199: (-70, 60, 0), 3.2: Z3, L: Z3}, False), 'scale': step({0: 1 if spent else 0, 1.55: 0, 3.2: 1, L: 1})}
    b['chamber_bullet'] = {'scale': step({0: 0, 1.8: 1, L: 1})}
    # the left hand lifts a shell from the belt over the left wall of the tray, lays it down, goes behind it and rams it home
    UP = inv(LOAD, (.25, 1, 0), False); low = inv(LOAD, BELT)-TRAY; home = SH-TRAY
    way, T = glide({0: low, 1.35: low, 1.95: UP*6.4+(2.0, 0, 1.0), 2.2: UP*3.2+(.3, 0, .3), 2.42: Z3, 2.84: Z3, 3.14: home, L: home}); rot, _ = glide({0: (20, -30, 0), 1.35: (20, -30, 0), 1.95: (8, -10, 0), 2.2: (4, -2, 0), 2.42: Z3, L: Z3})
    b['loose_shell'] = {'position': keys({t: way(t) for t in T}, False), 'rotation': keys({t: rot(t) for t in T}, False), 'scale': step({0: 0, 1.35: 1, 3.2: 0, L: 0})}
    side = inv(LOAD, (.8, -.35, .7), False); back = inv(LOAD, (.62, -.12, .9), False); hold = lambda t: hand('l', carried(TRAY+(2.9, .9, 1.5), TRAY, way(t), rot(t)), side, 0, S9); ram = lambda t: hand('l', TRAY+way(t)+(.9, .9, SL/2+1.3), back, 0, S9)
    seq = {0: LH, .8: LH, 1.12: AWAY, 1.34: hold(1.35), **{t: hold(t) for t in T if 1.35 <= t <= 2.42}, 2.5: hold(2.5), 2.68: hand('l', TRAY+(3.6, 3.4, SL/2+2.5), back, 0, S9), 2.82: ram(2.82), **{t: ram(t) for t in T if 2.84 <= t <= 3.14}, 3.18: ram(3.14), 3.42: hand('l', (4.5, B+3.2, 13), back, 0, S9), 3.75: hand('l', (8, 0, 4), (.6, -.6, 1), 0, S9), 4.2: LH, L: LH}
    b['lefthand'] = hands(seq)
    return {'animation_length': L, 'bones': b, 'sound_effects': SND({.02: 'reload_raise', .64: 'boltback_shell' if spent else 'boltback', 1.9: 'reload_arm', 2.36: 'reload_magin', 3.72: 'boltclose', 4.5: 'reload_end'})}

def inspect(loaded):
    L = 6.4; b = block({.72: 0, 1.0: 1, 2.7: 1, 2.94: 0}, (.62, 2.6), (1.15, 3.1), LOAD, L); n = lambda *o: near(LOAD, o)[0]; o_ = lambda *o: near(LOAD, pos=o)[1]; l = lambda *o: near(LEFT, o)[0]
    b['root'] = {'rotation': keys({0: Z3, .16: (-2, 3, 6), .54: LOAD[0], .72: n(1, 0, 1), 1.0: n(-2, 5, 5), 1.2: LOAD[0], 1.7: n(2, 5, 5), 2.2: n(1, 4, 6), 2.55: LOAD[0], 2.94: n(-1, -6, -6), 3.15: LOAD[0], 3.75: (-7, -8, 4), 4.15: LEFT[0], 4.7: l(-2, -3, -3), 5.2: l(1, 2, 2), 5.8: (-4, -5, -4), 6.1: (1.3, .4, 1), L: Z3}),
                 'position': keys({0: Z3, .16: (.4, .3, -1), .54: LOAD[1], 1.0: o_(-.8, 0, .3), 1.2: LOAD[1], 1.7: o_(-.2, .5, .6), 2.55: LOAD[1], 2.94: o_(.9, 0, 0), 3.15: LOAD[1], 3.75: (1.6, 1.8, -7), 4.15: LEFT[1], 5.2: near(LEFT, pos=(.1, .2, .3))[1], 5.8: (.6, .7, -1.6), 6.1: (0, -.15, .1), L: Z3})}
    s = lambda z: (0, 0, z)       # the ejector pushes the shell out a little, closing the breech pushes it back
    b['lefthand'] = LH; b['loose_shell'] = ZERO; b['chamber_shell'] = {'position': keys({0: Z3, .98: Z3, 1.12: s(2.4), 2.62: s(2.4), 2.76: Z3, L: Z3}, False), 'scale': [1]*3 if loaded else [0]*3}; b['chamber_bullet'] = {'scale': [1]*3}
    if loaded:                    # the block must wait until the shell is in again
        b['block'] = {'position': keys({0: Z3, .72: Z3, 1.0: (OPEN, 0, 0), 2.74: (OPEN, 0, 0), 2.94: Z3, L: Z3}, False)}
    return {'animation_length': L, 'bones': b, 'sound_effects': SND({.05: 'inspect_raise', .74: 'boltback', 2.72: 'inspect_boltclose', 3.4: 'inspect_rotate', 5.6: 'inspect_end'})}

def m500():
    A = {}; still = lambda: {'block': {'position': [0]*3}, 'barrel': {'position': [0]*3}, 'trigger': {'rotation': [0]*3}, 'loose_shell': ZERO, 'chamber_shell': {'position': [0]*3, 'rotation': [0]*3, 'scale': [1]*3}, 'chamber_bullet': {'scale': [1]*3}}
    pose = lambda l, a, rot=Z3, pos=Z3, con=CON: {'loop': True, 'animation_length': .5, 'bones': {'root': {'rotation': list(rot), 'position': list(pos)}, 'righthand': RH, 'lefthand': l, 'constraint': con, **still(), **legs(a)}}
    A['static_idle'] = pose(LH, 0); A['static_bipod'] = pose(LB, LEGS, (0, -.6, 0), (1.5, .4, -1.6), STIFF); A['static_tripod'] = pose(LB, 0, (0, -.6, 0), (1.5, .4, -1.6), STIFF)
    def shoot(k, T):              # the barrel slams back into its sleeve, the gun follows, rises, and settles slowly
        q = lambda *v: tuple(np.array(v)*k)
        return {'animation_length': T, 'bones': {'root': {'rotation': keys({0: Z3, .03: q(-7, 1.6, -3), .09: q(-17, 2.4, -6), .22: q(-14, .6, 2.5), .46: q(-5, -1, 2.6), .74: q(2.2, -.5, .5), 1.0: q(-.6, 0, -.2), T: Z3}), 'position': keys({0: Z3, .03: q(0, .1, 4), .09: q(0, .8, 7), .22: q(0, .9, 5), .46: q(0, .2, 1.1), .74: q(0, -.35, -.5), 1.0: q(0, .05, .05), T: Z3})},
            'barrel': {'position': keys({0: Z3, .04: (0, 0, TUBE), .12: (0, 0, TUBE), .62: (0, 0, .25), .75: Z3, T: Z3}, False)},
            'trigger': {'rotation': keys({0: (15, 0, 0), .25: (15, 0, 0), .35: Z3, T: Z3}, False)}, 'constraint': {'rotation': {'0.0': [.4, .3, .3], '0.7': [.1, .1, .1]}, 'position': {'0.0': [.35]*3, '0.7': [.1]*3}},
            'camera': {'rotation': keys({0: Z3, .03: q(-3.2, .8, 3.8), .08: q(2.4, -.5, -3.0), .16: q(-1.5, .4, 1.9), .27: q(.8, -.2, -.9), .4: q(-.3, 0, .3), .55: Z3, T: Z3})}}}
    A['shoot'] = shoot(1, 1.25); A['shoot_bipod'] = shoot(.42, 1.05)
    A['draw'] = {'animation_length': 1.6, 'bones': {'root': {'rotation': keys({0: (40, -20, 28), .55: (16, -10, 16), .92: (-7, 3, -4), 1.2: (1.8, -.6, 1), 1.6: Z3}), 'position': keys({0: (-3, -22, 4), .55: (-.8, -6, 1.8), .92: (0, .8, -.2), 1.2: (0, -.25, .1), 1.6: Z3})}, 'lefthand': hands({0: AWAY, .5: AWAY, .92: LH, 1.6: LH}), 'camera': {'rotation': keys({0: Z3, .8: (.8, -.2, .9), 1.05: (-.6, .1, -.5), 1.6: Z3})}}, 'sound_effects': SND({0: 'raise_arm', .42: 'raise_01', .6: 'raise_end'})}
    A['put_away'] = {'animation_length': 1.0, 'bones': {'root': {'rotation': keys({0: Z3, .2: (-4, 2, -3), .58: (18, -14, 18), 1.0: (42, -26, 34)}), 'position': keys({0: Z3, .2: (0, .3, 0), .58: (-.9, -6, 1.6), 1.0: (-3, -24, 4)})}, 'lefthand': hands({0: LH, .3: LH, .65: AWAY, 1.0: AWAY})}, 'sound_effects': SND({0: 'put_away'})}
    A['reload_empty'] = reload(True); A['reload_dry'] = reload(False); A['inspect'] = inspect(True); A['inspect_empty'] = inspect(False)
    A['melee_stock'] = {'animation_length': 1.2, 'bones': {'root': {'rotation': keys({0: Z3, .22: (-8, 22, 12), .44: (-4, 50, 8), .66: (-2, 28, 5), 1.2: Z3}), 'position': keys({0: Z3, .22: (1.5, .6, 2.4), .44: (-2.5, 1, -6), .66: (-1, .4, -2), 1.2: Z3})}}}
    return A
def dump(path): json.dump({'format_version': '1.8.0', 'animations': m500()}, open(path, 'w'), separators=(',', ':'))
