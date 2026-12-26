"""Animations of the M150. Everything is authored in model space; see poses.hand()."""
import json, math
from poses import *
from guns import B, SH, STROKE, HZ, SHUT, SL, MX, MZ

Z3 = (0, 0, 0); ZERO = {'scale': [0, 0, 0]}; S9 = (.95, 1.4, .95); S7 = (.8, 1.4, .8); ROOT = np.array([0, 7.5, 8.])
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
SND = lambda d: {f'{t:.4f}': {'effect': 'tacz:m95/m95_' + s} for t, s in sorted(d.items())}
CON = {'rotation': [.15, .1, .15], 'position': [.15, .15, .15]}; STIFF = {'rotation': [0]*3, 'position': [0]*3}

def inv(pose, v, point=True):     # from the space of the camera into the space of the tilted gun
    rot, pos = pose; v = np.array(v, float); v = v - ROOT - np.array(pos) if point else v; v = F*(R(*rot).T @ (F*v)); return v + ROOT if point else v
def near(p, rot=Z3, pos=Z3): return tuple(np.array(p[0])+rot), tuple(np.array(p[1])+pos)
def track(k): T = sorted(k); return lambda t: float(np.interp(t, T, [k[q] for q in T]))

GRIP = (-.62, 4.75, 8.65); RH = hand('r', GRIP, (-.14, -.42, 1), 0, S9); LH = hand('l', (1.2, 7.45, -7.4), (.62, -.62, 1), 0, S9); LB = hand('l', (1.15, 3.4, 8.2), (.75, -.62, .8), 0, S9)
LONG = hand('l', (1.2, 7.45, -7.4), (.62, -.62, 1), 0, (.95, 2.0, .95))      # for poses that would show where the arm ends
AWAY = hand('l', (7.5, -4, 9), (.6, -.7, 1), 0, S9); LEGS = 84
def legs(a, splay=11): return {'leg_l': {'rotation': [a, 0, splay*(a > 0)]}, 'leg_r': {'rotation': [a, 0, -splay*(a > 0)]}}
def knob(turn, pull):             # middle of the bolt knob, a little behind it
    v = F*(R(0, 0, turn) @ (F*np.array([-4.35, 0, 0]))); return v+np.array([0, B, HZ+.46+pull])

SIDE = ((-20, 60, 40), (0, 2.0, -9))             # loading port rolled up towards the shooter
LEFT = ((-9, -31, -13), (2.4, 2.2, -5.2))           # the lettering on the left wall
TRAY = np.array([0, B, -.35])                       # a round lying in the open action
FORER = (-.62, -.75, .8); FOREL = (.62, -.8, .9); POUCHW = np.array([7.5, -3.5, 4.])

def action(L, pull, turn, pose, away=None, h0=.18, h1=None):
    """The bolt, the flap it pushes open and the right hand that works it. pull / turn: {t: value}.
    The hand is on the knob from the first to the last key of turn, except for the time in away, when it holds the grip."""
    f, g = track(pull), track(turn); T = sorted({0, L, *pull, *turn, *[t for t in np.arange(0, L, 1/30)]}); a, z = h0, h1; k0, k1 = min(turn), max(turn)
    on = lambda t: hand('r', knob(g(t), f(t)) + inv(pose, (-.25, -.35, .55), False), inv(pose, FORER, False), 0, S9)
    hold = [t for t in T if k0 <= t <= k1 and not (away and away[0] < t < away[1])]; G = hand('r', GRIP, inv(pose, (-.45, -.8, .7), False), 0, S9)
    rest = {away[0]+.32: G, away[1]-.32: G} if away else {}
    b = {'bolt': {'position': keys({t: (0, 0, f(t)) for t in T}, False)}, 'bolt_body': {'rotation': keys({t: (0, 0, g(t)) for t in T}, False)}, 'righthand': hands({0: RH, a: RH, **{t: on(t) for t in hold}, **rest, z: RH, L: RH}, False)}
    b['flap'] = {'rotation': keys({t: (np.interp(f(t), (3.4, 5.0), (0, 91)), 0, 0) for t in T}, False)}
    return b

def reload(spent):
    L = 4.5; pull = {0: 0, .74: 0, 1.0: STROKE, 3.0: STROKE, 3.26: 0, L: 0}; turn = {.5: SHUT, .56: SHUT, .72: 4, .78: 0, 3.28: 0, 3.44: SHUT-4, 3.5: SHUT}; f = track(pull)
    b = action(L, pull, turn, SIDE, (1.2, 2.96), h1=3.95); n = lambda *o: near(SIDE, o)[0]; o_ = lambda *o: near(SIDE, pos=o)[1]
    b['root'] = {'rotation': keys({0: Z3, .14: (-2, 4, 9), .42: SIDE[0], .55: n(1, 0, -1), .72: n(-3, 1, 5), .8: SIDE[0], 1.0: n(-6, 2, 3), 1.16: n(1, 0, 0), 1.35: SIDE[0], 2.12: SIDE[0], 2.26: n(2, 0, 3), 2.4: n(-.5, 0, 0), 2.62: n(1, -1, 1), 2.9: SIDE[0], 3.0: n(-1, 1, 1), 3.24: n(5, -2, -2), 3.44: n(3, -3, -7), 3.56: n(0, -2, -3), 3.95: (-5, 6, 12), 4.2: (1.4, -.5, -1.5), L: Z3}),
                 'position': keys({0: Z3, .14: (.4, .3, -1), .42: SIDE[1], .72: o_(0, .3, 0), 1.0: o_(0, .1, 1.3), 1.16: o_(0, -.1, .1), 1.35: SIDE[1], 2.12: SIDE[1], 2.26: o_(0, -.4, 0), 2.4: o_(0, 0, 0), 2.62: o_(0, 0, -.4), 2.9: SIDE[1], 3.24: o_(0, 0, -1.1), 3.44: o_(0, -.3, -.2), 3.56: SIDE[1], 3.95: (.6, .6, -1.4), 4.2: (0, -.15, .15), L: Z3})}
    # the left hand fetches a round, lowers it into the tray and nudges it forward
    q = lambda *o: TRAY+np.array(o, float); UP = inv(SIDE, (-.35, 1, .1), False); P = inv(SIDE, POUCHW); ahead = 1.0
    way = {0: P, 1.4: P, 1.78: TRAY+UP*5.2+(0, 0, 1.4), 1.98: TRAY+UP*2.6+(0, 0, .3), 2.2: q(0, .02, 0), 2.36: q(0, 0, 0), 2.62: q(0, 0, -ahead)}
    for t in np.linspace(3.0, 3.26, 9): z = min(TRAY[2]-ahead, SH[2]+f(t)); way[t] = np.array([0, B, z])
    way[L] = SH
    DO = inv(SIDE, (.7, -.75, .9), False); DO = DO/np.linalg.norm(DO); off = UP*.75
    G = lambda c: hand('l', np.array(c)+off+DO*1.0+(0, 0, 3.1), DO, 0, S7)
    b['loose_shell'] = {'position': keys({t: p-SH for t, p in way.items()}, False), 'rotation': keys({0: (14, 0, 0), 1.4: (14, -8, 0), 1.78: (9, -6, 0), 1.98: (4, 0, 0), 2.2: Z3, L: Z3}, False), 'scale': step({0: 0, 1.4: 1, 3.3: 0, L: 0})}
    b['chamber_shell'] = {'position': b['bolt']['position'], 'scale': step({0: 1 if spent else 0, 1.0: 0, 3.3: 1, L: 1})}; b['chamber_bullet'] = {'scale': step({0: 0, 1.0: 1, L: 1})}
    OUT = hand('l', inv(SIDE, POUCHW), inv(SIDE, FOREL, False), 0, S7)
    b['lefthand'] = hands({0: dict(LH, scale=[.85, 2.1, .85]), .95: LH, 1.12: hand('l', (4.5, 6, -5), inv(SIDE, FOREL, False), 0, S7), 1.4: G(way[1.4]), 1.78: G(way[1.78]), 1.98: G(way[1.98]), 2.2: G(way[2.2]), 2.36: G(way[2.36]), 2.62: G(way[2.62]), 2.8: G(way[2.62]+UP*2.6+(0, 0, 1)), 3.1: hand('l', (4.5, 6, -5), inv(SIDE, FOREL, False), 0, S7), 3.35: LH, L: LH})
    return {'animation_length': L, 'bones': b, 'sound_effects': SND({.02: 'reload_raise', .56: 'boltback_shell' if spent else 'boltback', 1.35: 'reload_arm', 2.16: 'reload_magin', 3.0: 'boltclose', 3.75: 'reload_end'})}

MAGP = ((-3, -20, -9), (-1.4, .9, -5.0))            # the magazine side turned to the shooter
WAIST = np.array([8.5, -8., 9.])                    # at the shooter's belt, below the picture
def swap(b, t0, pose, dry):
    """The left hand pulls the magazine out sideways, takes it down to the belt, brings a full one up from there and slaps it home. t0: hand on it."""
    hit = t0+1.34; pivot = np.array([MX, B, MZ]); belt = inv(pose, WAIST)-pivot-(2.5, 0, 0)
    move, T = glide({0: Z3, t0+.04: Z3, t0+.2: (4.4, .1, .2), t0+.32: (6.6, -2.0, 1.6), t0+.62: belt, t0+.75: belt, t0+1.06: (6.4, -1.6, 1.2), t0+1.2: (3.6, .1, .1), hit: Z3})
    turn, _ = glide({0: Z3, t0+.18: Z3, t0+.32: (4, 4, -14), t0+.62: (12, 14, -52), t0+.75: (12, 14, -52), t0+1.04: (4, 4, -12), t0+1.18: Z3, hit: Z3})
    fore = inv(pose, (.75, -.7, .75), False); at = lambda t, o=Z3: hand('l', carried((MX+1.0, B-1.2, MZ+.6), pivot, move(t), turn(t))+o, fore, 0, S9)
    b['mag_body'] = {'position': keys({t: move(t) for t in T}, False), 'rotation': keys({t: turn(t) for t in T}, False)}
    b['mag_rounds'] = {'scale': step({0: 0 if dry else 1, t0+.68: 1})}
    b['lefthand'] = hands({0: LONG, t0-.35: LONG, **{t: at(t) for t in T if t0 <= t <= hit}, hit+.12: at(hit, (.5, 0, 0)), hit+.55: LONG, hit+.9: LONG}, False)

def reload_mag(dry):
    if not dry:                   # a round is still in the chamber: the bolt stays shut
        L = 3.6; n = lambda *o: near(MAGP, o)[0]; o_ = lambda *o: near(MAGP, pos=o)[1]; b = {}; swap(b, .72, MAGP, False)
        b['root'] = {'rotation': keys({0: Z3, .16: (-2, 3, 3), .5: MAGP[0], .78: n(-1, 0, 1), .96: n(1, -2, -4), 1.3: MAGP[0], 1.85: n(0, 1, 2), 2.06: n(1, 3, 5), 2.3: MAGP[0], 2.8: (-3, 4, 4), 3.2: (1.2, -.4, -1), L: Z3}),
                     'position': keys({0: Z3, .16: (.3, .3, -.8), .5: MAGP[1], .96: o_(.5, 0, 0), 1.3: MAGP[1], 1.9: MAGP[1], 2.08: o_(-.8, .1, 0), 2.3: MAGP[1], 2.8: (.3, .4, -1), 3.2: (0, -.12, .1), L: Z3})}
        return {'animation_length': L, 'bones': b, 'sound_effects': SND({.02: 'reload_raise', .74: 'reload_magout', 2.0: 'reload_magin', 2.9: 'reload_end'})}
    # empty: open the bolt, change the magazine, let the bolt take its first round
    L = 4.5; pull = {0: 0, .6: 0, .82: STROKE, 3.0: STROKE, 3.24: 0, L: 0}; turn = {.38: SHUT, .44: SHUT, .58: 4, .64: 0, 3.28: 0, 3.44: SHUT-4, 3.5: SHUT}
    b = action(L, pull, turn, SIDE, (.98, 2.96), h1=3.95); swap(b, 1.38, MAGP, True); n = lambda *o: near(SIDE, o)[0]; m = lambda *o: near(MAGP, o)[0]; o_ = lambda *o: near(SIDE, pos=o)[1]; p_ = lambda *o: near(MAGP, pos=o)[1]
    b['root'] = {'rotation': keys({0: Z3, .12: (-2, 4, 9), .34: SIDE[0], .58: n(-3, 1, 5), .82: n(-6, 2, 3), .96: SIDE[0], 1.32: MAGP[0], 1.6: m(1, -2, -4), 1.95: MAGP[0], 2.5: m(0, 1, 2), 2.72: m(1, 3, 5), 2.98: SIDE[0], 3.24: n(5, -2, -2), 3.44: n(3, -3, -7), 3.56: n(0, -2, -3), 3.95: (-5, 6, 12), 4.2: (1.4, -.5, -1.5), L: Z3}),
                 'position': keys({0: Z3, .12: (.4, .3, -1), .34: SIDE[1], .82: o_(0, .1, 1.3), .96: SIDE[1], 1.32: MAGP[1], 1.6: p_(.5, 0, 0), 1.95: MAGP[1], 2.55: MAGP[1], 2.74: p_(-.8, .1, 0), 2.98: SIDE[1], 3.24: o_(0, 0, -1.1), 3.44: o_(0, -.3, -.2), 3.56: SIDE[1], 3.95: (.6, .6, -1.4), 4.2: (0, -.15, .15), L: Z3})}
    b.update(feed(pull, .82, 2.9, 3.0, 3.24, L))
    return {'animation_length': L, 'bones': b, 'sound_effects': SND({.02: 'reload_raise', .44: 'boltback_shell', 1.4: 'reload_magout', 2.66: 'reload_magin', 3.0: 'boltclose', 3.75: 'reload_end'})}

def feed(pull, gone, come, go, home, L):
    """The fired case rides back with the bolt and is gone at its end; the next round slips in from the magazine and is pushed home."""
    f = track(pull); way = {0: (2.2, B, TRAY[2]), come-.001: (2.2, B, TRAY[2]), go: TRAY}
    for t in np.linspace(go, home, 9)[1:]: way[t] = np.array([0, B, min(TRAY[2], SH[2]+f(t))])
    way[L] = SH
    return {'loose_shell': {'position': keys({t: np.array(p)-SH for t, p in way.items()}, False), 'rotation': [0, 0, 0], 'scale': step({0: 0, come: 1, home+.04: 0, L: 0})},
            'chamber_shell': {'position': keys({t: (0, 0, f(t)) for t in sorted({0, L, *pull})}, False), 'scale': step({0: 1, gone: 0, home+.04: 1, L: 1})}, 'chamber_bullet': {'scale': step({0: 0, gone: 1, L: 1})}}

def cycle(aimed):
    """Working the bolt between shots, only with the magazine. While aiming the sights hardly move."""
    L = 1.12; pull = {0: 0, .26: 0, .44: STROKE, .56: STROKE, .76: 0, L: 0}; turn = {.12: SHUT, .16: SHUT, .26: 4, .3: 0, .78: 0, .88: SHUT-4, .92: SHUT}; P = ((-.5, .3, .8), (0, -.05, .1)) if aimed else ((-6, 20, 24), (-.3, .9, -3.2))
    b = action(L, pull, turn, P, h0=.01, h1=1.09); k = .3 if aimed else 1; n = lambda *o: near(P, np.array(o)*k)[0]; o_ = lambda *o: near(P, pos=np.array(o)*k)[1]
    b['root'] = {'rotation': keys({0: Z3, .16: P[0], .28: n(-1, 0, 3), .44: n(-3, 1, 2), .56: P[0], .76: n(3, -1, -1), .9: n(1, -1, -4), L: Z3}), 'position': keys({0: Z3, .16: P[1], .44: o_(0, 0, .8), .56: P[1], .76: o_(0, 0, -.7), .9: P[1], L: Z3})}
    b.update(feed(pull, .44, .47, .56, .76, L))
    return {'animation_length': L, 'bones': b, 'sound_effects': SND({.1: 'boltback', .56: 'boltclose'})}

def inspect(loaded):
    L = 6.4; pull = {0: 0, .82: 0, 1.15: STROKE, 2.45: STROKE, 2.75: 0, L: 0}; turn = {.56: SHUT, .62: SHUT, .8: 4, .86: 0, 2.78: 0, 2.96: SHUT-4, 3.02: SHUT}
    b = action(L, pull, turn, SIDE, (1.25, 2.42), h1=3.5); n = lambda *o: near(SIDE, o)[0]; o_ = lambda *o: near(SIDE, pos=o)[1]; l = lambda *o: near(LEFT, o)[0]
    b['root'] = {'rotation': keys({0: Z3, .16: (-2, 4, 9), .5: SIDE[0], .8: n(-3, 1, 5), 1.15: n(-5, 2, 3), 1.35: SIDE[0], 1.8: n(4, 5, 8), 2.2: n(3, 4, 7), 2.45: SIDE[0], 2.75: n(4, -2, -2), 2.96: n(2, -3, -6), 3.15: SIDE[0], 3.7: (-7, -8, 4), 4.1: LEFT[0], 4.7: l(-2, -3, -3), 5.2: l(1, 2, 2), 5.8: (-4, -5, -4), 6.1: (1.3, .4, 1), L: Z3}),
                 'position': keys({0: Z3, .16: (.4, .3, -1), .5: SIDE[1], 1.15: o_(0, .1, 1.1), 1.35: SIDE[1], 1.8: o_(-.2, .6, .8), 2.45: SIDE[1], 2.75: o_(0, 0, -.9), 3.15: SIDE[1], 3.7: (1.6, 2.2, -4.4), 4.1: LEFT[1], 5.2: near(LEFT, pos=(.1, .2, .3))[1], 5.8: (.6, .7, -1.4), 6.1: (0, -.15, .1), L: Z3})}
    b['lefthand'] = LONG; b['loose_shell'] = ZERO; b['chamber_shell'] = {'position': b['bolt']['position'], 'scale': [1]*3 if loaded else [0]*3}; b['chamber_bullet'] = {'scale': [1]*3}
    return {'animation_length': L, 'bones': b, 'sound_effects': SND({.05: 'inspect_raise', .64: 'boltback', 2.45: 'inspect_boltclose', 3.4: 'inspect_rotate', 5.6: 'inspect_end'})}

def m150():
    A = {}; still = lambda: {'bolt': {'position': [0]*3}, 'bolt_body': {'rotation': [0, 0, SHUT]}, 'trigger': {'rotation': [0]*3}, 'flap': {'rotation': [0]*3}, 'loose_shell': ZERO, 'mag_body': {'position': [0]*3, 'rotation': [0]*3}, 'mag_rounds': {'scale': [1]*3}, 'chamber_shell': {'position': [0]*3, 'scale': [1]*3}, 'chamber_bullet': {'scale': [1]*3}}
    pose = lambda l, a, rot=Z3, pos=Z3, con=CON: {'loop': True, 'animation_length': .5, 'bones': {'root': {'rotation': list(rot), 'position': list(pos)}, 'righthand': RH, 'lefthand': l, 'constraint': con, **still(), **legs(a)}}
    A['static_idle'] = pose(LH, 0); A['static_bipod'] = pose(LB, LEGS, (0, -.6, 0), (1.5, .5, -1.4), STIFF)
    def shoot(k, T):              # the whole gun slams back into the springs, rises, and settles slowly
        q = lambda *v: tuple(np.array(v)*k)
        return {'animation_length': T, 'bones': {'root': {'rotation': keys({0: Z3, .02: q(-6, 1.4, -3), .07: q(-13, 1.8, -4.5), .17: q(-10, .5, 2), .36: q(-3.4, -.8, 2.2), .56: q(1.6, -.4, .4), .76: q(-.4, 0, -.2), T: Z3}), 'position': keys({0: Z3, .02: q(0, .1, 3.2), .07: q(0, .5, 5.0), .17: q(0, .5, 3.4), .36: q(0, .1, .6), .56: q(0, -.25, -.3), T: Z3})},
            'trigger': {'rotation': keys({0: (15, 0, 0), .2: (15, 0, 0), .28: Z3, T: Z3}, False)}, 'constraint': {'rotation': {'0.0': [.4, .3, .3], '0.6': [.1, .1, .1]}, 'position': {'0.0': [.35]*3, '0.6': [.1]*3}},
            'camera': {'rotation': keys({0: Z3, .03: q(-2.2, .5, 2.6), .08: q(1.6, -.3, -2.0), .15: q(-.9, .2, 1.1), .25: q(.4, -.1, -.5), .4: Z3, T: Z3})}}}
    A['shoot'] = shoot(1, .95); A['shoot_bipod'] = shoot(.42, .8)
    A['draw'] = {'animation_length': 1.2, 'bones': {'root': {'rotation': keys({0: (40, -20, 28), .4: (16, -10, 16), .68: (-7, 3, -4), .9: (1.6, -.6, 1), 1.2: Z3}), 'position': keys({0: (-3, -16, 4), .4: (-.8, -4.4, 1.8), .68: (0, .6, -.2), .9: (0, -.15, .1), 1.2: Z3})}, 'lefthand': hands({0: AWAY, .38: AWAY, .7: LH, 1.2: LH}), 'camera': {'rotation': keys({0: Z3, .6: (.6, -.2, .7), .8: (-.5, .1, -.4), 1.2: Z3})}}, 'sound_effects': SND({0: 'raise_arm', .3: 'raise_01', .4: 'raise_end'})}
    A['put_away'] = {'animation_length': .85, 'bones': {'root': {'rotation': keys({0: Z3, .16: (-4, 2, -3), .48: (18, -14, 18), .85: (42, -26, 34)}), 'position': keys({0: Z3, .16: (0, .3, 0), .48: (-.9, -5, 1.6), .85: (-3, -17, 4)})}, 'lefthand': hands({0: LH, .25: LH, .55: AWAY, .85: AWAY})}, 'sound_effects': SND({0: 'put_away'})}
    A['reload_empty'] = reload(True); A['reload_dry'] = reload(False); A['inspect'] = inspect(True); A['inspect_empty'] = inspect(False); A['reload_mag_empty'] = reload_mag(True); A['reload_mag_tactical'] = reload_mag(False); A['cycle'] = cycle(False); A['cycle_aim'] = cycle(True)
    A['melee_stock'] = {'animation_length': 1.0, 'bones': {'root': {'rotation': keys({0: Z3, .18: (-8, 26, 14), .36: (-4, 64, 10), .55: (-2, 36, 6), 1.0: Z3}), 'position': keys({0: Z3, .18: (1.5, .6, 2.4), .36: (-2.5, 1, -5), .55: (-1, .4, -2), 1.0: Z3})}}}
    return A
def dump(path): json.dump({'format_version': '1.8.0', 'animations': m150()}, open(path, 'w'), separators=(',', ':'))
