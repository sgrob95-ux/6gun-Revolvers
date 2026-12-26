"""Animations of the burst grenade launcher. Everything is authored in model space; see poses.hand()."""
import json
from poses import *
from guns import B, FORE, GRIP, MX, MY, MZ, DR, DY, IDLE

Z3 = (0, 0, 0); ROOT = np.array([0, 7, 5.]); S8 = (.85, 1.4, .85); S7 = (.75, 1.5, .75); BACK = 5.2       # travel of the bolt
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
def near(p, rot=Z3, pos=Z3): return tuple(np.array(p[0])+rot), tuple(np.array(p[1])+pos)
def held(p, d, back=1.9, sc=S7): d = np.array(d, float); return hand('l', np.array(p, float)+d/np.linalg.norm(d)*back, d, 0, sc)

RH = hand('r', (-.62, 5.0, GRIP+.75), (-.25, -.5, 1), 0, S8); LH = hand('l', (.7, 5.1, FORE[2]+.2), (.6, -.62, 1), 0, S8); AWAY = hand('l', (10, -6, 6), (.6, -.7, 1), 0, S8)

# ---- reload: the magazine drops out of the well, goes down to the belt, and a full one comes up from there
TILT = ((-10, -24, -16), (1.6, 4.0, -3.8))
WAIST = np.array([8.0, -13., 5.])
def reload(empty, drum):
    L = 4.0 if empty else 3.2; n = lambda *o: near(TILT, o)[0]; q = lambda *o: near(TILT, pos=o)[1]; d = np.array((.8, -.55, .7) if drum else (.7, -.7, .75))
    at = np.array((DR-.3, DY-.6, MZ+.4) if drum else (1.7, MY-6.2, MZ+.3)); k = 1.25 if drum else 1; seat = np.array([MX, MY, MZ]); belt = inv(TILT, WAIST)-seat; SEAT = 2.02
    move, T = glide({0: Z3, .6: Z3, .74: (0, -2.2, .1), .88: (.6, -6.5*k, 1.0), 1.16: belt, 1.36: belt, 1.68: (.5, -6.8*k, 1.2), 1.84: (0, -2.0, .1), 1.94: (0, -1.3, 0), SEAT: Z3, L: Z3})
    turn, _ = glide({0: Z3, .74: Z3, .88: (6, 0, -8), 1.16: (18, 6, -34), 1.36: (18, 6, -34), 1.68: (7, 0, -8), 1.84: Z3, L: Z3})
    grip = lambda t: held(carried(at, seat, move(t), turn(t)), d, 1.5)
    h = {0: LH, .1: LH, .3: hand('l', (4.6, 3.0, -5), (.62, -.62, 1), 0, S7), .46: grip(0), .6: grip(0), **{t: grip(t) for t in T if .6 < t <= SEAT}, 2.12: grip(SEAT)}
    root = {0: Z3, .14: (2, 3, 2), .44: TILT[0], .6: n(-1, 0, 1), .7: n(2.5, -1, -1), .9: n(-1.5, 1, 1), 1.7: n(1, -1, -1), 1.94: n(0, 0, 0), 2.03: n(-3.5, 1, 1), 2.16: n(1, 0, 0), 2.3: n(0, 0, 0)}
    pos = {0: Z3, .14: (0, -.4, .3), .44: TILT[1], .6: q(0, .1, 0), .7: q(0, -.35, 0), .9: q(0, .15, 0), 1.7: q(0, 0, .1), 1.94: q(0, 0, 0), 2.03: q(0, .55, 0), 2.16: q(0, -.1, 0), 2.3: q(0, 0, 0)}
    snd = {.02: 'm249/m249_reload_raise', .56: 'm249/m249_reload_magout', 1.2: 'm249/m249_reload_cloth', 1.86: 'm249/m249_reload_empty_magin'}; b = {}
    if empty:                     # the handle on the left lets the bolt go forward again
        e = (.8, -.45, .75); K = np.array([2.9, 11.1, -2.7]); z = lambda v: held(K+(0, 0, v), e, 1.6, S7)
        h.update({2.36: held(K+(1.4, .5, -.4), e, 1.6), 2.5: z(0), 2.58: z(0), 2.8: z(BACK), 2.86: z(BACK), 2.98: held(K+(1.8, .4, 3.4), e, 1.6), 3.4: LH, L: LH})
        root.update({2.56: n(-1, 1, 1), 2.8: n(2, 3, 2), 2.93: n(-2.5, -2, -2), 3.1: n(0, 1, 1), 3.55: (1.2, .6, 1.2), L: Z3}); pos.update({2.56: q(0, 0, -.1), 2.8: q(0, 0, .9), 2.93: q(0, 0, -.7), 3.1: q(0, 0, 0), 3.55: (0, -.2, .1), L: Z3})
        b['charge'] = b['bolt'] = {'position': keys({0: Z3, 2.58: Z3, 2.8: (0, 0, BACK), 2.86: (0, 0, BACK), 2.92: Z3, L: Z3}, False)}; snd.update({2.54: 'rpk/rpk_reload_empty_charge', 3.4: 'm249/m249_reload_empty_end'})
    else: h.update({2.6: LH, L: LH}); root.update({2.75: (1.2, .6, 1.2), L: Z3}); pos.update({2.75: (0, -.2, .1), L: Z3}); snd[2.5] = 'm249/m249_reload_end'
    b.update({'root': {'rotation': keys(root), 'position': keys(pos)}, 'lefthand': hands(h), 'righthand': RH, 'magazine': {'position': keys({t: move(t) for t in T}, False), 'rotation': keys({t: turn(t) for t in T}, False)},
        'catch': {'rotation': keys({0: Z3, .5: Z3, .58: (-16, 0, 0), .78: (-16, 0, 0), .88: Z3, L: Z3}, False)}, 'top_round': {'scale': step({0: 0 if empty else 1, 1.25: 1, L: 1})}, 'box_rounds': {'scale': step({0: 0 if empty else 1, 1.25: 1, L: 1})}})
    return {'animation_length': L, 'bones': b, 'sound_effects': SND(snd)}

def inspect():
    L = 5.2; P1 = ((-10, -42, -14), (3.6, 3.0, -8)); P2 = ((-8, 40, 16), (1.6, 3.0, -7)); a = lambda *o: near(P1, o)[0]; c = lambda *o: near(P2, o)[0]; L2 = dict(LH, scale=[.85, 2.2, .85]); R2 = dict(RH, scale=[.85, 2.1, .85])
    return {'animation_length': L, 'bones': {'root': {'rotation': keys({0: Z3, .15: (2, 4, 3), .6: P1[0], 1.4: a(2, 3, 3), 2.1: a(-1, -2, -2), 2.7: (-4, 8, 4), 3.2: P2[0], 3.9: c(3, 4, -3), 4.4: c(0, 0, 1), 4.85: (1, -2, -1.4), L: Z3}),
        'position': keys({0: Z3, .15: (0, -.4, .2), .6: P1[1], 2.1: near(P1, pos=(0, .3, .3))[1], 2.7: (2, 2.4, -7), 3.2: P2[1], 4.4: near(P2, pos=(0, .2, .2))[1], 4.85: (0, -.2, .1), L: Z3})}, 'lefthand': hands({0: LH, .4: L2, 4.6: L2, L: LH}), 'righthand': hands({0: RH, .4: R2, 4.6: R2, L: RH}),
        'bolt': {'position': keys({0: Z3, 3.45: Z3, 3.6: (0, 0, 3.4), 3.95: (0, 0, 3.4), 4.02: Z3, L: Z3}, False)}},
        'sound_effects': SND({.05: 'rpk/rpk_inspect_start', 2.4: 'rpk/rpk_inspect_rotate', 3.42: 'rpk/rpk_inspect_chamber_pull', 3.94: 'rpk/rpk_inspect_chamber_release', 4.6: 'rpk/rpk_inspect_end'})}

def launcher():
    A = {}; z3 = [0]*3
    A['static_idle'] = {'loop': True, 'animation_length': .5, 'bones': {'root': {'rotation': z3, 'position': z3}, 'righthand': RH, 'lefthand': LH, 'constraint': CON, **{n: {'position': z3, 'rotation': z3} for n in ('bolt', 'charge', 'magazine', 'trigger', 'catch')}}}
    A['static_bolt_caught'] = {'loop': True, 'animation_length': .5, 'bones': {'top_round': {'scale': z3}, 'box_rounds': {'scale': z3}}}
    T = .42                       # a burst fires every .13 s, so three of these run over each other and climb
    A['shoot'] = {'animation_length': T, 'bones': {'root': {'rotation': keys({0: Z3, .025: (-2.6, .6, -1.8), .08: (-2.9, -.3, .8), .2: (.6, 0, .3), .3: (-.15, 0, 0), T: Z3}), 'position': keys({0: Z3, .025: (0, .08, 1.7), .08: (0, .16, 1.2), .2: (0, -.08, -.3), T: Z3})},
        'trigger': {'rotation': keys({0: (16, 0, 0), .1: (16, 0, 0), .18: Z3, T: Z3}, False)}, 'bolt': {'position': keys({0: Z3, .03: (0, 0, BACK), .055: (0, 0, BACK), .115: Z3, T: Z3}, False)},
        'camera': {'rotation': keys({0: Z3, .03: (-.5, .15, .7), .08: (.35, -.1, -.45), .16: (-.15, 0, .2), .28: Z3, T: Z3})}}}
    A['draw'] = {'animation_length': .9, 'bones': {'root': {'rotation': keys({0: (40, -18, 26), .3: (17, -9, 14), .55: (-5, 2, -3), .72: (1.3, -.5, .8), .9: Z3}), 'position': keys({0: (-2.5, -18, 4), .3: (-.7, -5, 1.6), .55: (0, .6, -.2), .72: (0, -.15, .1), .9: Z3})}, 'lefthand': hands({0: AWAY, .28: AWAY, .55: LH, .9: LH})}, 'sound_effects': SND({0: 'm249/m249_draw'})}
    A['put_away'] = {'animation_length': .65, 'bones': {'root': {'rotation': keys({0: Z3, .13: (-3, 2, -2), .38: (18, -10, 15), .65: (44, -20, 28)}), 'position': keys({0: Z3, .13: (0, .3, 0), .38: (-.7, -6, 1.5), .65: (-2.5, -20, 4)})}, 'lefthand': hands({0: LH, .18: LH, .42: AWAY, .65: AWAY})}, 'sound_effects': SND({0: 'm249/m249_put_away'})}
    for s, drum in (('', False), ('_drum', True)): A['reload_tactical'+s], A['reload_empty'+s] = reload(False, drum), reload(True, drum)
    A['inspect'] = A['inspect_empty'] = inspect()
    A['melee_stock'] = {'animation_length': .8, 'bones': {'root': {'rotation': keys({0: Z3, .12: (-8, 30, 14), .26: (-4, 72, 10), .42: (-2, 40, 6), .78: Z3}), 'position': keys({0: Z3, .12: (1.5, .6, 2), .26: (-2.5, 1, -5), .42: (-1, .4, -2), .78: Z3})}}}
    return A
def dump(path): json.dump({'format_version': '1.8.0', 'animations': launcher()}, open(path, 'w'), separators=(',', ':'))
