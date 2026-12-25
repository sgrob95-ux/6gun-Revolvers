"""Animations for the 590. Everything is authored in model space; see poses.hand()."""
import json, math
from poses import *
from guns import B, M, SH, PUMP

R0 = (0, 0, 0); ZERO = {'scale': [0, 0, 0]}; S8 = (.8, 1.4, .8); S6 = (.62, 1.4, .62); ROOT = np.array([0, 8, 3.])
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
SND = lambda d: {f'{t:.4f}': {'effect': 'tacz:m870/m870_' + s} for t, s in sorted(d.items())}
CON = {'rotation': [.15, .1, .15], 'position': [.15, .15, .15]}
CONK = {'rotation': {'0.0': [.5, .3, .3], '0.3': [.15, .1, .15]}, 'position': {'0.0': [.3, .3, .3], '0.3': [.15, .15, .15]}}

def track(k):                     # straight line through {t: value}
    T = sorted(k); return lambda t: float(np.interp(t, T, [k[q] for q in T]))
LAG = .15                         # the forend moves this far before the bolt unlocks
def behind(p): return max(0., p-LAG)*PUMP/(PUMP-LAG)
def action(L, pump, eject=None, feed=None):
    """Forend, bolt, lifter and the shells they carry. pump: {t: travel}. The hand has to follow the same track.
    eject: when the chambered shell leaves the port. feed: (t0, t1) the next shell is lifted from the tube and pushed home by t1."""
    f = track(pump); T = sorted({0, L, *pump, *[t for t in np.arange(0, L, 1/60)]}); T = [t for t in T if t <= L]
    b = {'pump': {'position': keys({t: (0, 0, f(t)) for t in T}, False)}, 'bolt': {'position': keys({t: (0, 0, behind(f(t))) for t in T}, False)}, 'next_shell': ZERO}
    b['chamber_shell'] = {'position': b['bolt']['position'], 'scale': step({0: 1, L: 1} if eject is None else {0: 1, eject: 0, **({feed[1]: 1} if feed else {}), L: 1 if feed else 0})}
    if feed:
        a, z = feed; low = np.array([0, M, -.55])-SH; up = np.array([0, B-.04, -.55])-SH
        def at(t):
            u = min(1, (t-a)/.07); g = up + (low-up)*(1-u); g[2] = min(g[2], behind(f(t))) if u >= 1 else g[2]; g[1] *= min(1, max(0, g[2])/1.2); return g
        Q = [a+(z-a)*i/12 for i in range(13)]
        b['next_shell'] = {'position': keys({0: low, **{t: at(t) for t in Q}, L: R0}, False), 'scale': step({0: 0, a: 1, z: 0, L: 0})}
        b['lifter'] = {'position': keys({0: R0, a-.05: R0, a: (0, -1.05, 0), a+.07: (0, -.02, 0), L: R0}, False)}
    return b

GRIP = (-1.05, 6.55, 7.4); RH = hand('r', GRIP, (-.35, -.6, 1), 0, S8)
def LHP(p): return hand('l', (.75, 6.95, -9.3+p), (.55, -.5, 1), 0, S8)
LH = LHP(0)
def follow(pump, extra={}):       # left hand rides the forend
    return hands({**{t: LHP(p) for t, p in pump.items()}, **extra}, False)

# ---- poses in which the hands do something: hands are placed in camera space, then carried into the space of the tilted gun
def inv(pose, v, point=True):
    rot, pos = pose; v = np.array(v, float); v = v - ROOT - np.array(pos) if point else v; v = F*(R(*rot).T @ (F*v)); return v + ROOT if point else v
def handw(pose, palm, fore, sc=S8): return hand('l', inv(pose, palm), inv(pose, fore, False), 0, sc)
def grip(c, d, back=1.88, off=(0, 0, .2)): d = np.array(d, float); return hand('l', np.array(c, float)+d/np.linalg.norm(d)*back+np.array(off), d, 0, S6)

LOAD = ((-14, -23, -86), (-1.0, 2.3, -4.0))          # loading gate rolled up towards the free hand
SIDE = ((-5, 28, 52), (1.4, 1.0, -4.0))             # ejection port rolled up
POUCHW = np.array([7.5, 1.0, -1.]); FOREW = (.45, -.8, 1)
GATE = np.array([0, M, .1]); DL = inv(LOAD, (.85, -.42, .6), False)      # DL: from the shell to the wrist while loading
POUCH = inv(LOAD, POUCHW); POUCHS = inv(SIDE, POUCHW)
def rhw(pose): return hand('r', GRIP, inv(pose, (-.45, -.8, .7), False), 0, S8)      # the gun rolls inside the right hand, the elbow stays low
RL, RS = rhw(LOAD), rhw(SIDE)
def near(p, rot=R0, pos=R0): return tuple(np.array(p[0])+rot), tuple(np.array(p[1])+pos)
def pouch(pose): return hand('l', inv(pose, POUCHW), inv(pose, FOREW, False), 0, S6)

def reload():
    A = {}; I = .46; P = pouch(LOAD); still = {n: {'position': [0]*3} for n in ('pump', 'bolt', 'lifter', 'chamber_shell')}
    A['reload_intro'] = {'animation_length': I, 'bones': {**still, 'root': {'rotation': keys({0: R0, .1: (-3, -2, -12), .3: (-17, -21, -80), .39: LOAD[0], I: LOAD[0]}), 'position': keys({0: R0, .1: (0, .2, -.5), .3: (-1.0, 2.2, -3.6), .39: LOAD[1], I: LOAD[1]})},
        'righthand': hands({0: RH, .08: RH, .32: RL, I: RL}), 'lefthand': hands({0: LH, .07: LH, .26: handw(LOAD, (6, 3, -3), FOREW, S6), I: P}), 'loose_shell': ZERO, 'next_shell': ZERO}, 'sound_effects': SND({0: 'reload_start_twist'})}
    # one shell: up through the gate, thumbed forward into the tube
    L = .56; g = lambda *o: GATE+np.array(o, float)
    path = {0: POUCH, .15: g(.5, -2.3, 1.3), .21: g(.05, -1.0, .7), .27: g(0, -.05, .2), .35: g(0, 0, -3.3), L: g(0, 0, -3.3)}
    A['reload_loop'] = {'animation_length': L, 'bones': {**still,
        'root': {'rotation': keys({0: LOAD[0], .15: LOAD[0], .27: near(LOAD, (2, 0, -2))[0], .35: near(LOAD, (-2, -1, 2))[0], .46: LOAD[0], L: LOAD[0]}), 'position': keys({0: LOAD[1], .15: LOAD[1], .27: near(LOAD, pos=(-.08, .15, .1))[1], .35: near(LOAD, pos=(0, .05, -.35))[1], .46: LOAD[1], L: LOAD[1]})}, 'righthand': RL,
        'lefthand': hands({0: P, .15: grip(g(.5, -2.3, 1.3), DL), .21: grip(g(.15, -1.75, .6), DL), .27: grip(g(.2, -1.7, -.1), DL), .345: grip(g(.2, -1.7, -1.4), DL), .42: grip(g(1.2, -2, .3), DL), L: P}),
        'loose_shell': {'position': keys({t: p-SH for t, p in path.items()}, False), 'rotation': keys({0: (0, 0, 0), .15: (-26, 0, 0), .21: (-16, 0, 0), .27: R0, L: R0}, False), 'scale': step({0: 1, .35: 0, L: 0})}, 'next_shell': ZERO},
        'sound_effects': SND({.17: 'reload_loop_shellin_01'})}
    E = .5
    A['reload_end'] = {'animation_length': E, 'bones': {**still, 'root': {'rotation': keys({0: LOAD[0], .1: (-13, -18, -66), .26: (-2, -2, -10), .36: (1.5, .6, 3), E: R0}), 'position': keys({0: LOAD[1], .1: (-.8, 2.0, -3.3), .26: (-.3, .4, -.6), .36: (0, -.15, .15), E: R0})},
        'righthand': hands({0: RL, .05: RL, .28: RH, E: RH}), 'lefthand': hands({0: P, .12: handw(LOAD, (5.5, 3, -5), FOREW, S8), .3: LH, E: LH}), 'loose_shell': ZERO, 'next_shell': ZERO}, 'sound_effects': SND({0: 'reload_end_turnover'})}
    # empty gun: rack it open (the spent shell flies out), drop one shell in through the port, shut it, then turn it over to fill the tube
    I = 2.1; pump = {0: 0, .24: 0, .36: PUMP, 1.52: PUMP, 1.66: 0, I: 0}; act = action(I, pump, eject=.35); c = np.array([0, B, -.45])
    DO = inv(SIDE, (.72, -.3, .85), False); f = track(pump); q = lambda *o: c+np.array(o, float)
    act['chamber_shell']['scale'] = step({0: 1, .35: 0, 1.66: 1, I: 1})
    way = {0: inv(SIDE, POUCHW),   .8: inv(SIDE, POUCHW), .93: q(-2.9, 2.6, 1.6), 1.02: q(-2.2, 1.3, .5), 1.1: q(-1.2, .35, .1), 1.17: q(-.1, -.02, 0), 1.52: q(0, 0, 0), **{t: SH+(0, 0, min(c[2]-SH[2], behind(f(t)))) for t in np.linspace(1.53, 1.66, 9)}, I: SH}
    top = lambda p, off=(0, 0, .2): grip(p, DO, 1.95, off)
    n = lambda *o: near(SIDE, o)[0]; o_ = lambda *o: near(SIDE, pos=o)[1]
    act.update({'root': {'rotation': keys({0: R0, .1: (-2, 5, 12), .24: SIDE[0], .36: n(-5, 1, 4), .46: SIDE[0], 1.1: SIDE[0], 1.18: n(1.5, 0, 2), 1.28: SIDE[0], 1.5: n(-1, -1, -2), 1.62: n(5, -3, -8), 1.7: (-6, 14, 26), 1.98: near(LOAD, (-2, 0, 4))[0], I: LOAD[0]}),
                         'position': keys({0: R0, .1: (.2, .2, -.8), .24: SIDE[1], .36: o_(0, .3, .7), .46: SIDE[1], 1.1: SIDE[1], 1.18: o_(0, -.15, 0), 1.28: SIDE[1], 1.5: SIDE[1], 1.62: o_(0, -.1, -.6), 1.7: (.8, 1.2, -4), 1.98: near(LOAD, pos=(0, .1, .1))[1], I: LOAD[1]})},
        'righthand': hands({0: RH, .06: RH, .24: RS, 1.62: RS, 1.8: RH, 1.98: RL, I: RL}), 'next_shell': ZERO,
        'lefthand': hands({0: LH, .24: LH, .3: LHP(f(.3)), .36: LHP(PUMP), .46: LHP(PUMP), .62: handw(SIDE, (6.5, 2, -4), FOREW), .8: pouch(SIDE), .93: top(q(-2.9, 2.6, 1.6)), 1.02: top(q(-2.2, 1.3, .5)), 1.1: top(q(-2.5, .9, .1)), 1.17: top(q(-2.35, .75, 0)), 1.25: top(q(-2.2, 1.6, .8)), 1.35: handw(SIDE, (6, 4, -5), FOREW), 1.46: LHP(PUMP), 1.52: LHP(PUMP), 1.59: LHP(f(1.59)), 1.66: LH, 1.74: LH, 1.9: handw(LOAD, (6, 3, -3), FOREW), I: P}, True),
        'loose_shell': {'position': keys({t: p-SH for t, p in way.items()}), 'rotation': keys({0: R0, .8: R0, 1.02: (0, 26, 18), 1.1: (0, 12, 8), 1.17: R0, I: R0}, False), 'scale': step({0: 0, .8: 1, 1.66: 0, I: 0})}})
    A['reload_intro_empty'] = {'animation_length': I, 'bones': act, 'sound_effects': SND({.2: 'reload_empty_start_open', 1.0: 'reload_empty_start_sideload', 1.48: 'reload_empty_start_close', 1.7: 'reload_start_twist'})}
    return A

def mb590():
    A = {}; z3 = [0]*3; rest = {n: {'position': z3} for n in ('pump', 'bolt', 'lifter')}
    A['static_idle'] = {'loop': True, 'animation_length': .5, 'bones': dict(root={'rotation': z3, 'position': z3}, righthand=RH, lefthand=LH, constraint=CON, loose_shell=ZERO, next_shell=ZERO, chamber_shell={'position': z3, 'scale': [1]*3}, **rest)}
    A['shoot'] = {'animation_length': .5, 'bones': {
        'root': {'rotation': keys({0: R0, .017: (-7, 1.4, -4), .05: (-10, 1.2, -3.5), .11: (-6.5, .5, -1), .2: (-2, -.3, 1), .32: (.8, -.3, .5), .5: R0}), 'position': keys({0: R0, .017: (0, .1, 1.7), .05: (0, .3, 2.3), .13: (0, .15, 1.1), .27: (0, -.1, -.1), .5: R0})},
        'trigger': {'rotation': keys({0: (16, 0, 0), .12: (16, 0, 0), .18: R0, .5: R0}, False)}, 'constraint': CONK,
        'camera': {'rotation': keys({0: R0, .03: (-1.1, .25, 1.4), .08: (.6, 0, -.9), .15: (-.25, 0, .4), .28: R0})}}}
    # a blank: the trigger is pulled, the hammer falls on nothing much, and the gun only twitches
    A['click'] = {'animation_length': .3, 'bones': {'trigger': {'rotation': keys({0: (16, 0, 0), .12: (16, 0, 0), .18: R0, .3: R0}, False)},
        'root': {'rotation': keys({0: R0, .02: (.5, 0, -.3), .07: (-.25, 0, .1), .14: R0, .3: R0}), 'position': keys({0: R0, .02: (0, -.03, .05), .07: (0, .01, 0), .14: R0, .3: R0})}}}
    L = .6; pump = {0: 0, .07: 0, .18: PUMP, .23: PUMP, .37: 0, L: 0}
    def bolt(rot, pos): return {'animation_length': L, 'bones': {**action(L, pump, eject=.17, feed=(.2, .37)), 'root': {'rotation': keys(rot), 'position': keys(pos)}, 'righthand': RH, 'lefthand': follow(pump), 'loose_shell': ZERO,
        'camera': {'rotation': keys({0: R0, .16: (.3, .1, -.4), .25: (0, 0, 0), .37: (-.45, 0, .3), .48: R0, L: R0})}}, 'sound_effects': SND({.05: 'bolt_out', .23: 'bolt_in'})}
    A['bolt'] = bolt({0: R0, .09: (-2, 10, 16), .19: (-7, 20, 33), .27: (-4, 18, 30), .38: (2.5, 3, 8), .47: (-.5, 0, -1), L: R0}, {0: R0, .09: (.2, .2, -.6), .19: (.9, .7, -.9), .27: (.9, .6, -1.5), .38: (.1, -.1, -1.1), .47: (0, .05, .1), L: R0})
    A['bolt_aim'] = bolt({0: R0, .19: (-1.8, 0, 3), .27: (-1, 0, 2.5), .38: (1, 0, .6), L: R0}, {0: R0, .19: (0, -.3, .45), .27: (0, -.25, .2), .38: (0, -.1, -.35), L: R0})
    AWAY = hand('l', (6.5, 1.5, -1), (.5, -.8, 1), 0, S8)
    A['draw'] = {'animation_length': .5, 'bones': {'root': {'rotation': keys({0: (46, -12, 24), .16: (18, -8, 15), .3: (-6, -1, 3), .4: (1.2, .4, -.8), .5: R0}), 'position': keys({0: (-1.5, -11, 3), .16: (-.5, -3.2, 1.2), .3: (0, .4, .1), .5: R0})}, 'lefthand': hands({0: AWAY, .14: AWAY, .34: LH, .5: LH})}}
    A['put_away'] = {'animation_length': .42, 'bones': {'root': {'rotation': keys({0: R0, .1: (-4, -2, 3), .25: (18, -8, 14), .42: (48, -12, 24)}), 'position': keys({0: R0, .1: (0, .3, 0), .26: (-.4, -3.2, 1), .42: (-1.5, -11.5, 3)})}, 'lefthand': hands({0: LH, .12: LH, .3: AWAY, .42: AWAY})}}
    A.update(reload())
    # ---- inspect: crack the action open for a look at the shell (which tells you nothing), shut it, turn the gun over
    def inspect(full):
        L = 4.4; p = 1.35 if full else PUMP; pump = {0: 0, .6: 0, .78 if full else .74: p, 1.75: p, 1.9: 0, L: 0}
        (I1, J1), (I2, J2) = SIDE, near(LOAD, (0, 0, 8)); i = lambda *o: near(SIDE, o)[0]; j = lambda *o: near(SIDE, pos=o)[1]; a = action(L, pump)
        if not full: a['chamber_shell'] = ZERO
        a.update({'root': {'rotation': keys({0: R0, .15: (-3, 9, 18), .4: I1, .6: I1, .78: i(-4, 0, 3), .95: I1, 1.6: i(3, 5, 5), 1.75: i(2, 4, 4), 1.9: i(5, -1, -3), 2.02: i(0, -2, -4), 2.25: (-7, 3, 4), 2.6: I2, 3.35: near(LOAD, (4, -5, 2))[0], 3.75: (-5, -5, -22), 4.05: (1.2, -.4, 1.5), L: R0}),
                           'position': keys({0: R0, .15: (.4, .3, -1.4), .4: J1, .6: J1, .78: j(0, .2, .5), .95: J1, 1.6: j(-.1, .4, .8), 1.75: j(-.1, .3, .6), 1.9: j(0, -.1, -.6), 2.02: J1, 2.25: (.4, 1.6, -4), 2.6: J2, 3.35: near(LOAD, pos=(.2, .3, .3))[1], 3.75: (-.3, .8, -1.4), 4.05: (0, -.15, .1), L: R0})},
                  'righthand': hands({0: RH, .12: RH, .4: RS, 2.0: RS, 2.25: RH, 2.6: RL, 3.35: RL, 3.8: RH, L: RH}), 'lefthand': follow(pump, {2.05: LH, 2.2: handw(near(SIDE, (0, -20, -40)), (6.5, 2, -6), FOREW), 2.4: pouch(LOAD), 3.35: pouch(LOAD), 3.7: handw(((-5, -5, -22), (-.3, .8, -1.4)), (6, 3, -5), FOREW), 3.95: LH}), 'loose_shell': ZERO})
        return {'animation_length': L, 'bones': a, 'sound_effects': SND({0: 'inspect_raise', .56: 'bolt_out', 1.72: 'bolt_in', 2.05: 'inspect_rotate', 3.4: 'inspect_end'})}
    A['inspect'] = inspect(True); A['inspect_empty'] = inspect(False)
    return A

ALL = {'mb590': mb590}
def dump(g, path): json.dump({'format_version': '1.8.0', 'animations': ALL[g]()}, open(path, 'w'), separators=(',', ':'))
