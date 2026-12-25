"""Animations of the M202. Everything is authored in model space; see poses.hand()."""
import json, math
from poses import *
from guns import B, HW, Z0, Z1, TUBES, FOREZ, IDLE

Z3 = (0, 0, 0); S9 = (.95, 1.4, .95); S7 = (.85, 1.6, .85); ROOT = np.array([0, 7.5, 6.]); U = B-HW
def keys(d, smooth=True):
    f = lambda v: [round(float(x), 3) for x in v]
    return {f'{t:.4f}': ({'post': f(v), 'lerp_mode': 'catmullrom'} if smooth else f(v)) for t, v in sorted(d.items())}
def hands(seq, smooth=True):
    """seq: {t: hand dict}; keeps euler angles continuous between keys."""
    pos, rot = {}, {}; last = None
    for t, h in sorted(seq.items()):
        r = np.array(h['rotation'], float)
        if last is not None:
            alt = np.array([r[0]+180, 180-r[1], r[2]+180]); r = min((q - 360*np.round((q-last)/360) for q in (r, alt)), key=lambda q: np.abs(q-last).sum())
        last = r; pos[t] = h['position']; rot[t] = r
    return {'position': keys(pos, smooth), 'rotation': keys(rot, smooth), 'scale': seq[min(seq)]['scale']}
SND = lambda d: {f'{t:.4f}': {'effect': 'tacz:' + s} for t, s in sorted(d.items())}
CON = {'rotation': [.15, .1, .15], 'position': [.15, .15, .15]}
def inv(pose, v, point=True):     # from the space of the camera into the space of the tilted gun
    rot, pos = pose; v = np.array(v, float); v = v - ROOT - np.array(pos) if point else v; v = F*(R(*rot).T @ (F*v)); return v + ROOT if point else v
def near(p, rot=Z3, pos=Z3): return tuple(np.array(p[0])+rot), tuple(np.array(p[1])+pos)
def track(k): T = sorted(k); return lambda t: np.array([np.interp(t, T, [k[q][i] for q in T]) for i in range(3)])

RH = hand('r', (-.62, U-3.3, 4.0), (-.3, -.55, 1), 0, S9); LH = hand('l', (.6, U-2.9, FOREZ+.2), (.62, -.62, 1), 0, S9); AWAY = hand('l', (9, -5, 6), (.6, -.7, 1), 0, S9)
TIP = ((-14, -52, -6), (3.4, 1.2, -13.0))          # rear end swung out to the left, where the left hand reaches it
OUT = 62.0                                          # far enough to leave the view
FORE = (.75, -.55, .6)

def pull(t0, t1, t2, t3):         # the pack leaves between t0 and t1 and comes back between t2 and t3
    return {0: Z3, t0: Z3, t0+.12: (0, 0, .9), t0+.3: (0, 0, 7), t1: (0, 0, OUT), t2: (0, 0, OUT), t2+.36: (0, 0, 13), t2+.48: (0, 0, 9.5), t3-.1: (0, 0, 1.6), t3: Z3}
def reload():
    L = 4.6; t0, t1, t2, t3 = .95, 1.5, 2.05, 3.05; way = pull(t0, t1, t2, t3); f = track(way); n = lambda *o: near(TIP, o)[0]; o_ = lambda *o: near(TIP, pos=o)[1]; b = {}
    b['root'] = {'rotation': keys({0: Z3, .14: (3, 4, 3), .5: TIP[0], .72: n(1, 0, 2), .95: n(2, -1, -1), 1.2: n(-4, 3, 2), 1.6: n(1, 1, 0), 2.0: TIP[0], 2.5: n(1, -1, -1), 2.95: n(1, -1, 0), 3.08: n(6, -4, -4), 3.3: n(-1, 1, 1), 3.55: n(0, 0, 0), 4.0: (-6, -12, 4), 4.3: (1.6, 1.4, -1), L: Z3}),
                 'position': keys({0: Z3, .14: (0, -.6, .4), .5: TIP[1], .95: o_(0, 0, -.2), 1.2: o_(-.4, 0, 1.2), 1.6: o_(0, .5, .2), 2.0: TIP[1], 2.95: o_(0, 0, -.2), 3.08: o_(.5, 0, -1.6), 3.3: o_(0, 0, .2), 3.55: TIP[1], 4.0: (.6, .8, -3), 4.3: (0, -.3, .2), L: Z3})}
    d = inv(TIP, FORE, False); G = lambda z: hand('l', np.array([.9, B, Z1+2.0+z]), d, 0, S7); LT = hand('l', (HW+1.2, B+2.3, 11.4), d, 0, S7)
    q = {0: dict(LH, scale=[.9, 2.2, .9]), .12: LH, .24: hand('l', (HW+4.5, U-2.5, -4), (.62, -.62, 1), 0, S7), .4: hand('l', (HW+5, B-1, 8), d, 0, S7), .58: LT, .74: hand('l', (HW+2.0, B+2.3, 12.4), d, 0, S7), .9: G(.1), t0: G(0)}
    for t in np.arange(t0+.05, t1, .05): q[t] = G(f(t)[2])
    q[t1] = G(OUT); q[t2] = G(OUT)
    for t in np.arange(t2+.05, t3, .05): q[t] = G(f(t)[2])
    q[t3] = G(0); q[t3+.12] = G(.1); q[t3+.3] = hand('l', (HW+2.0, B+2.3, 12.4), d, 0, S7); q[t3+.45] = LT; q[t3+.62] = hand('l', (HW+4, B-1, 8), d, 0, S7); q[3.92] = hand('l', (HW+4.5, U-2.5, -4), (.62, -.62, 1), 0, S7); q[4.15] = LH; q[L] = LH
    b['lefthand'] = hands(q, False); b['righthand'] = RH; b['pack'] = {'position': keys(way, False)}
    b['latch'] = {'rotation': keys({0: Z3, .58: Z3, .76: (0, 62, 0), t3+.28: (0, 62, 0), t3+.45: Z3, L: Z3}, False)}
    return {'animation_length': L, 'bones': b, 'sound_effects': SND({.02: 'm95/m95_reload_raise', .6: 'm249/m249_reload_empty_cover_open', 1.0: 'm249/m249_reload_empty_magout', 2.2: 'm249/m249_reload_cloth', 2.95: 'm249/m249_reload_empty_magin', 3.42: 'm249/m249_reload_empty_cover_close', 4.0: 'm95/m95_reload_end'})}

REAR = ((-10, 48, 10), (3.0, 3.6, -7))             # the open rear end with the nozzles
SIDE = ((-12, -40, -14), (3.2, 2.0, -9))             # the lettering on the left wall
def inspect():
    L = 5.6; n = lambda *o: near(REAR, o)[0]; l = lambda *o: near(SIDE, o)[0]
    return {'animation_length': L, 'bones': {'root': {'rotation': keys({0: Z3, .16: (3, -5, -4), .7: SIDE[0], 1.4: l(2, 3, 3), 2.1: l(-1, -2, -2), 2.8: (-4, 12, 6), 3.3: REAR[0], 3.9: n(3, 5, -4), 4.5: n(-1, 1, 2), 5.1: (1, -3, -1.5), L: Z3}), 'position': keys({0: Z3, .16: (0, -.5, .3), .7: SIDE[1], 2.1: near(SIDE, pos=(-.2, .3, .3))[1], 2.8: (2, 2, -8), 3.3: REAR[1], 4.5: near(REAR, pos=(.2, -.2, .2))[1], 5.1: (0, -.3, .1), L: Z3})}, 'lefthand': dict(LH, scale=[.95, 2.4, .95]), 'righthand': dict(RH, scale=[.95, 2.0, .95])},
        'sound_effects': SND({.05: 'm95/m95_inspect_raise', 2.3: 'm95/m95_inspect_rotate', 4.8: 'm95/m95_inspect_end'})}

def m202():
    A = {}; A['static_idle'] = {'loop': True, 'animation_length': .5, 'bones': {'root': {'rotation': [0]*3, 'position': [0]*3}, 'righthand': RH, 'lefthand': LH, 'constraint': CON, 'pack': {'position': [0]*3}, 'latch': {'rotation': [0]*3}, 'trigger': {'rotation': [0]*3}}}
    for k in range(9): A[f'load_{k}'] = {'loop': True, 'animation_length': .5, 'bones': {f'rocket_{i}': {'scale': [float(i > 8-k)]*3} for i in range(1, 9)}}     # k rockets left
    for i, (x, y) in enumerate(TUBES):                # a rocket hardly kicks, but the box is nudged to the side of the tube that fires
        s, v = math.copysign(1, x), math.copysign(1, y-B); T = .5
        A[f'shoot_{i+1}'] = {'animation_length': T, 'bones': {'root': {'rotation': keys({0: Z3, .03: (-1.8-v*.7, s*1.5, -s*2.2), .1: (-2.6-v*.5, s*1.0, s*1.2), .22: (.8, -s*.4, .3), .36: (-.2, 0, -.1), T: Z3}), 'position': keys({0: Z3, .03: (0, .1, 1.7), .1: (0, .3, 1.1), .22: (0, -.1, -.4), T: Z3})},
            'trigger': {'rotation': keys({0: (18, 0, 0), .1: (18, 0, 0), .18: Z3, T: Z3}, False)}, 'muzzle_flash': {'position': [round(x, 3), round(y-B, 3), 0]}, 'camera': {'rotation': keys({0: Z3, .03: (-.7, s*.3, s*.9), .09: (.5, -s*.2, -s*.7), .18: (-.25, 0, s*.3), .3: Z3, T: Z3})}}}
    A['draw'] = {'animation_length': 1.1, 'bones': {'root': {'rotation': keys({0: (42, -14, 24), .4: (18, -8, 12), .7: (-5, 2, -3), .88: (1.4, -.5, .8), 1.1: Z3}), 'position': keys({0: (-2, -22, 4), .4: (-.6, -6, 1.6), .7: (0, .8, -.3), .88: (0, -.2, .1), 1.1: Z3})}, 'lefthand': hands({0: AWAY, .35: AWAY, .66: LH, 1.1: LH}), 'camera': {'rotation': keys({0: Z3, .6: (.6, -.2, .7), .8: (-.5, .1, -.4), 1.1: Z3})}}, 'sound_effects': SND({0: 'rpg7/rpg7_draw'})}
    A['put_away'] = {'animation_length': .8, 'bones': {'root': {'rotation': keys({0: Z3, .16: (-3, 2, -2), .46: (18, -10, 14), .8: (44, -20, 28)}), 'position': keys({0: Z3, .16: (0, .3, 0), .46: (-.7, -7, 1.6), .8: (-2, -24, 4)})}, 'lefthand': hands({0: LH, .22: LH, .5: AWAY, .8: AWAY})}, 'sound_effects': SND({0: 'rpg7/rpg7_put_away'})}
    A['reload_empty'] = A['reload_tactical'] = reload(); A['inspect'] = A['inspect_empty'] = inspect()
    A['melee_push'] = {'animation_length': .9, 'bones': {'root': {'rotation': keys({0: Z3, .16: (6, 6, 4), .3: (-4, -8, -4), .5: (-1, -3, -1), .9: Z3}), 'position': keys({0: Z3, .16: (0, -.6, 3.2), .3: (0, .6, -7), .5: (0, .2, -2.5), .9: Z3})}}}
    return A
def dump(path): json.dump({'format_version': '1.8.0', 'animations': m202()}, open(path, 'w'), separators=(',', ':'))
