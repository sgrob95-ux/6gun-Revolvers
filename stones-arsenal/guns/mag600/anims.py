"""Animations of the .600 Magnum. Everything is authored in model space; see poses.hand()."""
import json, math
from poses import *
from guns import B, C, SHOTS, OUT

Z3 = (0, 0, 0); ZERO = {'scale': [0, 0, 0]}; COCK = -42; TURN = 360/SHOTS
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
def world_dir(w, root): return F * (R(*root).T @ (np.array(w, float) * F))      # forearm direction given in view space -> root space
SND = lambda d: {f'{t:.4f}': {'effect': 'tacz:taurus500/taurus500_' + s} for t, s in sorted(d.items())}
CON = {'rotation': [.12, .1, .12], 'position': [.12, .12, .12]}
CONK = {'rotation': {'0.0': [.5, .3, .3], '0.5': [.12, .1, .12]}, 'position': {'0.0': [.3, .3, .3], '0.5': [.12, .12, .12]}}
RH = hand('r', (-.75, 6.4, 3.5), (-.12, -.32, 1)); LH = hand('l', (1.9, 5.2, 3.3), (.62, -.5, 1)); AWAY = hand('l', (7, -4, 9), (.6, -.7, 1))
FRESH = [f'fresh{i+1}' for i in range(SHOTS)]; CASES = [f'case{i+1}' for i in range(SHOTS)]
swung = lambda w: tuple(F * (R(0, 0, 84).T @ (np.array(w, float) * F)))          # direction in the gun -> space of the swung-out cylinder

def faster(a, k):                 # the same movement in k times the time
    if isinstance(a, dict): return {(f'{float(t)*k:.4f}' if t.replace('.', '', 1).isdigit() else t): (v*k if t == 'animation_length' else faster(v, k)) for t, v in a.items()}
    return a
def reload():
    L = 4.6; UP, DN = (-58, 14, 16), (10, 20, 14); PU, PD = (.6, -2.2, -5.4), (2.4, 1.2, -5.4)
    def lh(off, w=(.55, -1.0, .22), root=DN): d = world_dir(w, root); d = d/np.linalg.norm(d); return hand('l', OUT + np.array(off) + d*.4, d, 0, (.72, 1.6, .72))
    n = lambda p, *o: tuple(np.array(p)+o); T = lambda k: k
    b = {'root': {'rotation': keys({0: Z3, .2: (-9, 5, 8), .5: (-22, 12, 22), .85: UP, 1.06: n(UP, 5, 0, 1), 1.16: n(UP, -2, 0, 0), 1.35: UP, 1.8: DN, 2.55: DN, 2.72: n(DN, 5, 0, -2), 2.9: DN, 3.3: DN, 3.5: (8, 12, 18), 3.68: (5, 1, -10), 3.95: (-3, -1, 2), 4.25: Z3, L: Z3}),
                  'position': keys({0: Z3, .5: (1.2, .2, -1.4), .85: PU, 1.06: n(PU, 0, -.5, 0), 1.35: PU, 1.8: PD, 2.55: PD, 2.72: n(PD, 0, -.2, -.6), 2.9: PD, 3.3: PD, 3.6: (1.1, .8, -2.4), 3.95: (.1, .2, 0), 4.25: Z3, L: Z3})},
         'righthand': RH, 'hammer': {'rotation': keys({0: (COCK, 0, 0), .12: (COCK, 0, 0), .22: Z3, 3.95: Z3, 4.1: (COCK-4, 0, 0), 4.16: (COCK, 0, 0), L: (COCK, 0, 0)}, False)},
         'latch': {'position': keys({0: Z3, .3: Z3, .36: (0, 0, -.25), .55: Z3, L: Z3}, False)},
         'crane': {'rotation': keys({0: Z3, .38: Z3, .6: (0, 0, 88), .68: (0, 0, 82), .76: (0, 0, 84), 3.45: (0, 0, 84), 3.62: Z3, L: Z3}, False)},
         'cylinder': {'rotation': keys({0: Z3, 3.62: Z3, 3.8: (0, 0, -TURN), L: (0, 0, -TURN)}, False)},
         'ejector': {'position': keys({0: Z3, .98: Z3, 1.08: (0, 0, 2.5), 1.22: (0, 0, 2.5), 1.34: Z3, L: Z3}, False)},
         'cases': {'position': keys({0: Z3, .98: Z3, 1.08: (0, 0, 2.7), 1.2: (0, 0, 5.2), 1.6: swung((1.5, -9, 17)), 1.61: Z3, L: Z3}, False), 'scale': step({0: 1, 1.6: 0, 2.75: 1, L: 1})},
         'loader': {'position': keys({0: swung((5, -14, 7)), 1.75: swung((5, -14, 7)), 2.05: swung((1.6, -4.6, 7)), 2.3: (.1, 0, 5.6), 2.46: (0, 0, 4.4), 2.66: (0, 0, .1), 2.74: Z3, 2.84: Z3, 3.0: (.2, .1, 2.6), 3.35: swung((5, -13, 7)), L: swung((5, -13, 7))}, False),
                    'rotation': keys({0: Z3, 2.72: Z3, 2.84: (0, 0, -25), 3.0: (0, 0, -25), 3.35: (50, 20, -25), L: (50, 20, -25)}, False), 'scale': step({0: 0, 1.75: 1, 3.35: 0, L: 0})}}
    # the pieces of the cases fly apart a little once they are out
    for i, c in enumerate(CASES):
        a = math.radians(TURN*i); x, y = 1.8*math.sin(a), 1.8*math.cos(a); b[c] = {'position': keys({0: Z3, 1.2: Z3, 1.6: (x, y, .6*i), 1.61: Z3, L: Z3}, False), 'rotation': keys({0: Z3, 1.2: Z3, 1.6: (40-25*i, 30*(i % 2)-15, 0), 1.61: Z3, L: Z3}, False)}
        b[c+'_head'] = {'scale': step({0: 0, 2.75: 1, L: 1})}
    for f in FRESH: b[f] = {'scale': step({0: 1, 2.75: 0, L: 0})}
    b['lefthand'] = hands({0: LH, .34: lh((2.2, -.6, 1.2), root=(-15, 8, 15)), .6: lh((3.2, -.6, .6), root=(-22, 12, 22)), .7: lh((5, 0, -6), root=(-40, 13, 19)), .86: lh((.9, .6, -10), root=UP), .98: lh((.7, .5, -9.5), root=UP), 1.08: lh((.7, .5, -7.6), root=UP), 1.24: lh((1.8, 0, -7.6), root=UP), 1.4: lh((5, -3, -5), root=UP),
        1.72: lh((6, -15, 9)), 2.05: lh((2.0, -6.5, 8.6)), 2.3: lh((.5, -1.9, 7.4)), 2.46: lh((.4, -1.8, 6.2)), 2.66: lh((.4, -1.7, 1.9)), 2.86: lh((.4, -1.7, 1.9)), 3.0: lh((.7, -2.0, 4.4)), 3.22: lh((4.2, -4.5, 3.0)), 3.42: lh((3.2, -1.6, -1.0)), 3.62: lh((-.4, -1.0, -1.2), root=(5, 1, -10)), 4.15: LH, L: LH})
    return {'animation_length': L, 'bones': b, 'sound_effects': SND({.05: 'inspect_mvt1', .38: 'reload_cylinder_off', 1.0: 'reload_bullet_eject', 1.35: 'reload_shell', 2.5: 'reload_bullet_in', 3.5: 'reload_cylinder_turn', 3.98: 'cocked', 4.1: 'reload_end'})}

def mag600():
    A = {}; A['static_idle'] = {'loop': True, 'animation_length': .5, 'bones': dict(root={'rotation': [0]*3, 'position': [0]*3}, righthand=RH, lefthand=LH, hammer={'rotation': [COCK, 0, 0]}, loader=ZERO, constraint=CON)}
    # the whole gun is thrown up and back, hangs there, and comes down slowly; the thumb then cocks it for the next round
    A['shoot'] = {'animation_length': .85, 'bones': {
        'root': {'rotation': keys({0: Z3, .027: (-17, 2, -4), .08: (-28, 2.5, -6), .16: (-24, 1.8, -5), .28: (-12, .6, -2), .42: (-2, -.4, .8), .54: (1.8, -.5, 1), .68: (-.5, 0, .1), .85: Z3}),
                 'position': keys({0: Z3, .027: (0, .2, 1.7), .08: (0, .6, 2.5), .18: (0, .4, 1.8), .34: (0, .1, .6), .5: (0, -.2, -.1), .85: Z3})},
        'hammer': {'rotation': keys({0: (-COCK, 0, 0), .4: (-COCK, 0, 0), .54: (-5, 0, 0), .6: Z3, .85: Z3}, False)}, 'cylinder': {'rotation': keys({0: Z3, .4: Z3, .54: (0, 0, -TURN), .85: (0, 0, -TURN)}, False)},
        'trigger': {'rotation': keys({0: (24, 0, 0), .2: (24, 0, 0), .3: Z3, .85: Z3}, False)}, 'constraint': CONK,
        'camera': {'rotation': keys({0: Z3, .03: (-2.0, .4, 2.4), .08: (1.0, -.2, -1.7), .16: (-.5, .1, .9), .26: (.2, 0, -.4), .4: Z3})}}, 'sound_effects': SND({.42: 'cocked'})}
    A['draw'] = {'animation_length': .75, 'bones': {'root': {'rotation': keys({0: (52, -12, 24), .2: (26, -9, 17), .4: (-8, -3, 5), .56: (2, .5, -1), .75: Z3}), 'position': keys({0: (-1, -12, 1), .2: (-.5, -5, .6), .42: (0, .5, .1), .58: (0, -.15, 0), .75: Z3})}}}
    A['put_away'] = {'animation_length': .6, 'bones': {'root': {'rotation': keys({0: Z3, .14: (-5, -2, 3), .36: (18, -8, 16), .6: (54, -12, 24)}), 'position': keys({0: Z3, .14: (0, .3, 0), .36: (-.3, -4.2, .6), .6: (-1, -13, 1)})}}}
    # a look at the barrel, then at the other side, then the cylinder is swung out and spun
    I1, I2, I3 = (-6, 46, 20), (-10, -30, -20), (-20, 18, 26); P1, P2, P3 = (1.6, 1.0, -11), (2.6, 1.2, -11), (1.6, -.2, -8); n = lambda p, *o: tuple(np.array(p)+o)
    A['inspect'] = {'animation_length': 5.2, 'bones': {
        'root': {'rotation': keys({0: Z3, .5: I1, 1.4: n(I1, 1, 4, 2), 1.95: I2, 2.9: n(I2, 1, -4, -2), 3.4: I3, 4.4: n(I3, 1, 2, 1), 4.58: n(I3, 5, -8, -16), 4.95: (1.5, .5, 1), 5.2: Z3}), 'position': keys({0: Z3, .5: P1, 1.4: n(P1, 0, .2, 0), 1.95: P2, 2.9: n(P2, 0, .2, 0), 3.4: P3, 4.4: P3, 4.95: (0, -.1, .1), 5.2: Z3})},
        'lefthand': hands({0: LH, .4: AWAY, 4.7: AWAY, 5.2: LH}), 'crane': {'rotation': keys({0: Z3, 3.35: Z3, 3.55: (0, 0, 87), 3.65: (0, 0, 84), 4.42: (0, 0, 84), 4.56: Z3, 5.2: Z3}, False)},
        'hammer': {'rotation': keys({0: (COCK, 0, 0), 3.1: (COCK, 0, 0), 3.2: Z3, 4.68: Z3, 4.8: (COCK, 0, 0), 5.2: (COCK, 0, 0)}, False)}, 'cylinder': {'rotation': keys({0: Z3, 3.6: Z3, 3.8: (0, 0, -250), 4.05: (0, 0, -480), 4.4: (0, 0, -720), 5.2: (0, 0, -720)}, False)}},
        'sound_effects': SND({.05: 'inspect_mvt1', .45: 'inspect_mvt2', 1.7: 'inspect_mvt3', 3.35: 'reload_cylinder_off', 3.6: 'inspect_rotate_1', 4.45: 'reload_cylinder_turn', 4.7: 'cocked', 4.85: 'inspect_end'})}
    A['reload_tactical'] = A['reload_empty'] = faster(reload(), .78); A['shoot'] = faster(A['shoot'], .62); A['inspect'] = faster(A['inspect'], .9); return A
def dump(path): json.dump({'format_version': '1.8.0', 'animations': mag600()}, open(path, 'w'), separators=(',', ':'))
