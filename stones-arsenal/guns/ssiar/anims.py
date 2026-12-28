"""Animations of the SSIAR. Everything is authored in model space; see poses.hand()."""
import json, math
from poses import *
from guns import SHADES, B, CELL, LEAN, ORB, NEST, SPECK, DOT, STEP, FOLD, ssiar as model
WARN = model().alarm

Z3 = (0, 0, 0); ZERO = {'scale': [0, 0, 0]}; ROOT = np.array([0, 7, 1.]); S8 = (.8, 1.4, .8); S7 = (.7, 1.5, .7); LONG = (.75, 2.2, .75)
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
SND = lambda d: {f'{t:.4f}': {'effect': 'ssiar:' + s} for t, s in sorted(d.items())}
CON = {'rotation': [.15, .1, .15], 'position': [.15, .15, .15]}
def inv(pose, v, point=True):     # from the space of the camera into the space of the tilted gun
    rot, pos = pose; v = np.array(v, float); v = v - ROOT - np.array(pos) if point else v; v = F*(R(*rot).T @ (F*v)); return v + ROOT if point else v
def near(p, rot=Z3, pos=Z3): return tuple(np.array(p[0])+rot), tuple(np.array(p[1])+pos)
spin = lambda t0, t1, turns, n: {t0+(t1-t0)*i/n: (0, 0, 360*turns*(i/n)) for i in range(n+1)}

RH = hand('r', (-.55, 3.5, 3.5), (-.35, -.6, 1), 0, S8); LH = hand('l', (1.0, 4.5, -8.2), (.36, -.55, 1), 0, LONG)
AWAY = hand('l', (10, -6, 6), (.6, -.7, 1), 0, S8)
def rh(pose): return hand('r', (-.55, 3.5, 3.5), inv(pose, (-.35, -.8, .7), False), 0, S8)

# ---- the cell: down and out of the stock, a full one comes up from the belt
UP = ((-24, 40, 34), (3.0, 11.0, -13.0))             # muzzle up and to the right, the well turned towards the eye
AX = np.array([0, -math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))])                                          # way out of the well
FORE = (.55, -.9, .45); BELT = np.array([6.5, -9.0, 1.0])
def reload(empty):
    L = 2.75 if empty else 2.3; SEAT = 1.42; q = lambda *o: near(UP, pos=o)[1]; n = lambda *o: near(UP, o)[0]; d = inv(UP, FORE, False); d = d/np.linalg.norm(d); belt = inv(UP, BELT)-CELL
    move, T = glide({0: Z3, .42: Z3, .54: AX*3.2, .64: AX*7+np.array([.4, 0, 0]), .86: belt, .98: belt, 1.2: AX*7.5+np.array([.6, 0, 0]), 1.32: AX*3, SEAT: Z3, L: Z3})
    grip = lambda t: hand('l', CELL+AX*5.4+move(t)+d*1.3, d, 0, S7)
    h = {0: LH, .08: LH, .34: grip(0), .42: grip(0), **{t: grip(t) for t in T if .42 < t <= SEAT}, 1.5: grip(SEAT)}
    root = {0: Z3, .1: (3, 3, 4), .34: UP[0], .5: n(2, 2, 3), .64: n(-1, -1, -2), 1.18: n(-.6, .4, 0), 1.4: n(0, 0, 0), 1.46: n(-4, -2, -3), 1.58: n(1, .5, 1)}
    pos = {0: Z3, .1: (0, -.4, .2), .34: UP[1], .5: q(0, -.4, 0), .64: q(0, .2, 0), 1.18: q(0, 0, 0), 1.4: q(0, 0, 0), 1.46: q(0, .8, 0), 1.58: q(0, -.1, 0)}
    snd = {.02: 'handle', .4: 'cell_out', 1.36: 'cell_in', SEAT+.12: 'power_up'}; b = {}
    if empty:                     # the rotor stood still; a slap on the housing starts it again
        P = lambda o: hand('l', np.array([2.6, 9.4, -1.0])+np.array(o, float), (.8, -.45, .7), 0, S8); MID = ((-2, 14, 10), (.4, .8, -5))
        h.update({1.78: P((2.6, .2, 1)), 1.92: P((0, 0, 0)), 1.98: P((-.2, 0, -.3)), 2.12: P((2.0, -.6, 0)), 2.5: LH, L: LH}); root.update({1.82: MID[0], 1.92: MID[0], 1.97: near(MID, (1, -4, -4))[0], 2.12: MID[0], 2.52: (1, .5, 1.5), L: Z3}); pos.update({1.82: MID[1], 1.92: MID[1], 1.97: near(MID, pos=(-.6, 0, 0))[1], 2.12: MID[1], 2.52: (0, -.15, .1), L: Z3}); snd[1.9] = 'slap'
    else: h.update({2.0: LH, L: LH}); root.update({1.98: (1, .5, 1.5), L: Z3}); pos.update({1.98: (0, -.15, .1), L: Z3})
    t0 = 1.93 if empty else SEAT
    b['rotor'] = {'rotation': keys({**({0: Z3} if empty else {**spin(0, .4, .5, 4), .7: (0, 0, 215)}), t0: Z3 if empty else (0, 0, 220), **{t: np.array(v)+(0, 0, 0 if empty else 220) for t, v in spin(t0+.04, L, 1.5 if empty else 2-220/360+1, 12).items()}}, False)}
    b.update({'root': {'rotation': keys(root), 'position': keys(pos)}, 'lefthand': hands(h), 'righthand': hands({0: RH, .1: RH, .34: rh(UP), 1.58: rh(UP), (1.82 if empty else 1.98): RH, L: RH}), 'cell': {'position': keys({t: move(t) for t in T}, False)},
        'cell_illuminated': {'scale': step({0: 0 if empty else 1, .92: 1, L: 1})}})
    return {'animation_length': L, 'bones': b, 'sound_effects': SND(snd)}

# ---- the charged shot: the orb is ready after RELEASE seconds and grows for another FULL while the key is held, see CHARGE_TICKS and FULL_TICKS in Ssiar
RELEASE, FULL = .8, 3.0
MUZZLE = 2                                      # times as fast with the silencer, see SILENCER_SPEED in Ssiar
FAST = 5.6                                      # times as fast with the surge grip, see GRIP_SPEED in Ssiar
HELD = ((-3, 13, 64), (2, 3.2, -5))            # rolled over, so that the orb shows past the side of the gun
READY, GROWN = 1.8, 5.6                         # size of the orb after RELEASE and at the end
SPIN = 360*8                                    # of the rotor once the orb is ready, degrees a second
def shake(k, sg): return np.array((sg*.35*k, sg*.3*k, sg*.5*k)), np.array((sg*.05*k, 0, sg*.05*k)), (sg*.08*k, -sg*.06*k, sg*.12*k)
ASIDE = np.array([-7.5, -10, 0])                  # the rifle sinks while the orb grows, or it would hide what the shooter aims at
def held(k=1): return np.array(HELD[0], float), np.array((2.0, 3.2, -4.1))+ASIDE*k
def orb(scale, L): return {'position': (ORB-NEST).tolist(), 'scale': keys({t: np.array(v)/SPECK for t, v in scale.items()}, False), 'rotation': keys({t: (0, 360*t, 720*t) for t in np.linspace(0, L, round(L*16)+1)}, False)}
def charge(fast=1):                 # times as fast
    RELEASE, FULL, q = .8/fast, 3/fast, 1/fast
    L = RELEASE+FULL; r, p, cam = {0: Z3}, {0: Z3}, {0: Z3}; sg = 1
    for i in range(1, round(RELEASE/.05)):
        t = i*.05; k = t/RELEASE; sg = -sg; e = min(1, t/(.3*q)); e = e*e*(3-2*e); a, b, c = shake(k, sg); r[t] = np.array((-3*e, 13*e, 64*e))+a; p[t] = np.array((2.0*e, 3.2*e, -5*e+.9*k))+b; cam[t] = c
    for i in range(round(RELEASE/.05), round(L/.05)):
        t = i*.05; sg = -sg; a, b, c = shake(1+.8*(t-RELEASE)/FULL, sg); r[t] = held()[0]+a; p[t] = held(min(1, 1.6*(t-RELEASE)/FULL))[1]+b; cam[t] = c
    r[L], p[L] = held(); cam[L] = Z3
    fork = lambda s: {'rotation': keys({0: Z3, .3*q: (s*-3.0, 0, 0), RELEASE: (s*-5.5, 0, 0), L: (s*-9, 0, 0)}, False)}
    grow = {0: Z3, .08*q: (.2,)*3, .3*q: (.6,)*3, .55*q: (1.1,)*3, .7*q: (1.55,)*3, RELEASE: (READY,)*3}
    for i in range(1, 13): k = i/12; grow[RELEASE+FULL*k] = (READY+(GROWN-READY)*k+(.12*(-1)**i if i < 12 else 0),)*3   # it throbs as it grows
    acc = {t: (0, 0, SPIN*RELEASE/2*(t/RELEASE)**2) for t in np.linspace(0, RELEASE, 25)}; acc.update({t: (0, 0, SPIN*(RELEASE/2+t-RELEASE)) for t in np.linspace(RELEASE, L, 101)[1:]})
    return {'animation_length': L, 'bones': {'root': {'rotation': keys(r), 'position': keys(p)}, 'camera': {'rotation': keys(cam)}, 'tine_top': fork(1), 'tine_low': fork(-1), 'rotor': {'rotation': keys(acc, False)}, 'righthand': hands({0: RH, .3*q: rh(HELD), L: rh(HELD)}), 'lefthand': LH, 'orb_illuminated': orb(grow, L)}}
def charge_full():                 # goes round for as long as the key is held
    L = .5; r, p, cam = {}, {}, {}; sg = 1
    for i in range(11): t = i*.05; sg = -sg; a, b, c = shake(0 if i in (0, 10) else 1.8, sg); r[t] = held()[0]+a; p[t] = held()[1]+b; cam[t] = c
    a0 = SPIN*(RELEASE/2+FULL) % 360
    return {'loop': True, 'animation_length': L, 'bones': {'root': {'rotation': keys(r), 'position': keys(p)}, 'camera': {'rotation': keys(cam)}, 'tine_top': {'rotation': [-9, 0, 0]}, 'tine_low': {'rotation': [9, 0, 0]}, 'rotor': {'rotation': keys({t: (0, 0, a0+SPIN*t) for t in np.linspace(0, L, 21)}, False)}, 'righthand': rh(HELD), 'lefthand': LH,
        'orb_illuminated': orb({0: (GROWN,)*3, .12: (GROWN*1.06,)*3, .25: (GROWN,)*3, .37: (GROWN*.95,)*3, L: (GROWN,)*3}, L)}}
WHITE = 13.3                                    # and white, as large as it can get, see STEP in guns.py
RED = 2*GROWN                                   # overcharged: twice the size, all of a sudden
RAISED = ((-50, 0, 0), (-13.2, 0, -9))          # and the rifle goes up and to the side with it, or the orb would hide both the target and the warning
REACH_L = dict(LH, scale=[LONG[0], 5, LONG[2]])
def warn(high, low, L):            # high, low: (from, to) in seconds, when the plates are bright and dark red. The glowing parts are red all the time
    on = lambda spans: {'scale': step({0: (1/DOT if any(a <= 0 < b for a, b in spans) else 0), **{t: v for a, b in spans for t, v in ((a, 1/DOT), (b, 0)) if 0 < t < L}})}
    return {**{n: {'scale': [1/DOT]*3} for n in WARN['lit']}, **{n: on(high) for n in WARN['high']}, **{n: on(low) for n in WARN['low']}}
def white(high, L): return {**{n: {'scale': [1/DOT]*3} for n in WARN['wlit']}, **{n: {'scale': step({0: (1/DOT if any(a <= 0 < b for a, b in high) else 0), **{t: v for a, b in high for t, v in ((a, 1/DOT), (b, 0)) if 0 < t < L}})} for n in WARN['whigh']}}
def crackle(L, seed, kind='arc', every=.3):              # every arc shows for a moment now and then, two or three of them at a time
    r = np.random.default_rng(seed); out = {}
    for n in WARN[kind]:
        k = {0: 0}
        for a in np.arange(r.uniform(.02, every), L-.1, every): t = a+r.uniform(0, every*.45); k[t] = 1/DOT; k[t+r.uniform(.07, .12)] = 0
        k = {t: v for t, v in k.items() if t < L-.02}; k[L] = 0; out[n] = {'scale': step(k)}
    return out
def surge():                       # the moment it turns red
    L = .5; r, p, cam = {0: held()[0]}, {0: held()[1]}, {0: Z3}; sg = 1
    for i in range(1, 10): t = i*.05; sg = -sg; e = min(1, t/.2); a, b, c = shake(6*(1-t/L)+2.5, sg); e = e*e*(3-2*e); r[t] = held()[0]*(1-e)+np.array(RAISED[0])*e+a; p[t] = held()[1]*(1-e)+np.array(RAISED[1])*e+b; cam[t] = np.array(c)*1.6
    (r[L], p[L]), cam[L] = RAISED, Z3
    return {'animation_length': L, 'bones': {'root': {'rotation': keys(r), 'position': keys(p)}, 'camera': {'rotation': keys(cam)}, 'tine_top': {'rotation': keys({0: (-9, 0, 0), .1: (-20, 0, 0), L: (-15, 0, 0)})}, 'tine_low': {'rotation': keys({0: (9, 0, 0), .1: (20, 0, 0), L: (15, 0, 0)})}, 'rotor': {'rotation': keys({t: (0, 0, SPIN*t) for t in np.linspace(0, L, 21)}, False)}, 'righthand': hands({0: rh(HELD), .2: rh(RAISED), L: rh(RAISED)}), 'lefthand': hands({0: LH, .2: REACH_L, L: REACH_L}),
        'orb_illuminated': orb({0: (GROWN,)*3, .06: (GROWN*.7,)*3, .08: Z3, L: Z3}, L), 'orb_red_illuminated': orb({0: Z3, .06: (GROWN*.7,)*3, .16: (RED*1.15,)*3, .26: (RED*.95,)*3, .36: (RED,)*3, L: (RED,)*3}, L), **warn([(0, .3)], [(.3, L)], L), **crackle(L, 1)}}
SHADED = [f'orb_shade_{i}_illuminated' for i in range(SHADES)]
def shaded(L, size):                # one shade of the red orb after the other: red, dark red, red, light red
    at = lambda t: round((SHADES-1)/2*(1-math.sin(2*math.pi*t/L))); T = [round(i*.05, 2) for i in range(round(L/.05)+1)]; v = lambda x: [round(x/SPECK, 3)]*3; out = {}
    for i, n in enumerate(SHADED):
        k = {}
        for t in T:
            now, was = at(t) == i, at(t-.05) == i if t else at(t) == i
            if now and not was: k[f'{t:.4f}'] = {'pre': v(0), 'post': v(size(t))}
            elif was and not now: k[f'{t:.4f}'] = {'pre': v(size(t)), 'post': v(0)}
            else: k[f'{t:.4f}'] = v(size(t) if now else 0)
        out[n] = {**orb({0: Z3}, L), 'scale': k}
    return out
def charge_red(grip=False):         # with the surge grip it is the same four times over, while the orb goes through its shades
    if grip:
        L = 4.0; b = charge_red()['bones']; again = lambda c: {f'{float(t)+i:.4f}': v for i in range(4) for t, v in c.items() if float(t) < 1 or i == 3}
        for n, c in b.items(): b[n] = {k: again(v) if isinstance(v, dict) else v for k, v in c.items()}
        return {'loop': True, 'animation_length': L, 'bones': {**b, 'rotor': {'rotation': keys({t: (0, 0, SPIN*t) for t in np.linspace(0, L, 161)}, False)}, 'orb_red_illuminated': ZERO, **shaded(L, lambda t: RED*(1+.07*math.sin(4*math.pi*t)))}}
    L = 1.0; r, p, cam = {}, {}, {}; sg = 1
    for i in range(21): t = i*.05; sg = -sg; a, b, c = shake(0 if i in (0, 20) else 3, sg); r[t] = np.array(RAISED[0])+a; p[t] = np.array(RAISED[1])+b; cam[t] = c
    return {'loop': True, 'animation_length': L, 'bones': {'root': {'rotation': keys(r), 'position': keys(p)}, 'camera': {'rotation': keys(cam)}, 'tine_top': {'rotation': [-15, 0, 0]}, 'tine_low': {'rotation': [15, 0, 0]}, 'rotor': {'rotation': keys({t: (0, 0, SPIN*t) for t in np.linspace(0, L, 41)}, False)}, 'righthand': rh(RAISED), 'lefthand': REACH_L,
        'orb_illuminated': ZERO, 'orb_red_illuminated': orb({s+t: (RED*k,)*3 for s in (0, .5) for t, k in ((0, 1), (.1, 1.08), (.25, 1), (.4, .94))} | {L: (RED,)*3}, L), **warn([(0, .17), (.5, .67)], [(.17, .25), (.42, .5), (.67, .75), (.92, L)], L), **crackle(L, 2)}}
def surge_white():                 # red draws together, and bursts out white
    L = .5; r, p, cam = {0: RAISED[0]}, {0: RAISED[1]}, {0: Z3}; sg = 1
    for i in range(1, 10): t = i*.05; sg = -sg; a, b, c = shake(9*(1-t/L)+4, sg); r[t] = np.array(RAISED[0])+a; p[t] = np.array(RAISED[1])+b; cam[t] = np.array(c)*1.8
    (r[L], p[L]), cam[L] = RAISED, Z3; f = lambda s: {'rotation': keys({0: (s*-15, 0, 0), .1: (s*-27, 0, 0), L: (s*-20, 0, 0)})}
    return {'animation_length': L, 'bones': {'root': {'rotation': keys(r), 'position': keys(p)}, 'camera': {'rotation': keys(cam)}, 'tine_top': f(1), 'tine_low': f(-1), 'rotor': {'rotation': keys({t: (0, 0, SPIN*t) for t in np.linspace(0, L, 21)}, False)}, 'righthand': rh(RAISED), 'lefthand': REACH_L,
        'orb_illuminated': ZERO, 'orb_red_illuminated': orb({0: (RED,)*3, .1: (RED*.35,)*3, .12: Z3, L: Z3}, L), 'orb_white_illuminated': orb({0: Z3, .1: (RED*.35,)*3, .18: (WHITE*1.1,)*3, .28: (WHITE*.95,)*3, .38: (WHITE,)*3, L: (WHITE,)*3}, L), **white([(.1, L)], L), **crackle(L, 3, 'warc', .2)}}
def charge_white():                # the plates flash four times a second, and arcs go everywhere
    L = 1.0; r, p, cam = {}, {}, {}; sg = 1
    for i in range(21): t = i*.05; sg = -sg; a, b, c = shake(0 if i in (0, 20) else 5, sg); r[t] = np.array(RAISED[0])+a; p[t] = np.array(RAISED[1])+b; cam[t] = c
    return {'loop': True, 'animation_length': L, 'bones': {'root': {'rotation': keys(r), 'position': keys(p)}, 'camera': {'rotation': keys(cam)}, 'tine_top': {'rotation': [-20, 0, 0]}, 'tine_low': {'rotation': [20, 0, 0]}, 'rotor': {'rotation': keys({t: (0, 0, SPIN*t) for t in np.linspace(0, L, 41)}, False)}, 'righthand': rh(RAISED), 'lefthand': REACH_L,
        'orb_illuminated': ZERO, 'orb_red_illuminated': ZERO, 'orb_white_illuminated': orb({s+t: (WHITE*k,)*3 for s in (0, .25, .5, .75) for t, k in ((0, 1), (.06, 1.1), (.16, .93))} | {L: (WHITE,)*3}, L), **white([(0, .1), (.25, .35), (.5, .6), (.75, .85)], L), **crackle(L, 4, 'warc', .2)}}
def launch_white():
    A = launch_red(); L = A['animation_length']; b = A['bones']
    for k in ('lit', 'high', 'low'):
        for n in WARN[k]: b.pop(n, None)
    b['orb_white_illuminated'] = ZERO; b.update(white([(0, .3)], L))
    for n in WARN['wlit']: b[n] = {'scale': step({0: 1/DOT, .8: 0, L: 0})}
    return A
def launch_red():                  # the rifle swings down and is thrown back
    A = launch(); L = 1.1; b = A['bones']; A['animation_length'] = L
    r = {0: RAISED[0], .06: (-2, 2, 4), .12: (-34, 8, 14), .24: (-30, 7, 12), .42: (-12, 3, 7), .68: (3, -.6, 1.5), .88: (-.6, .2, -.3), L: Z3}; p = {0: RAISED[1], .06: (-1, 1, -2), .12: (0, 4.5, 8), .24: (0, 4, 7), .42: (0, 1.8, 3), .68: (0, -.4, -.6), L: Z3}
    b['root'] = {'rotation': keys(r), 'position': keys(p)}; b['camera'] = {'rotation': keys({0: Z3, .06: Z3, .12: (-4.5, .9, 4), .22: (2.4, -.4, -2.6), .36: (-1.2, .2, 1.2), .55: (.4, 0, -.4), .75: Z3, L: Z3})}; b['orb_red_illuminated'] = ZERO; b['righthand'] = hands({0: rh(RAISED), .06: RH, L: RH}); b['lefthand'] = hands({0: REACH_L, .06: LH, L: LH}); b.update(warn([(0, .16)], [(.16, .34)], L))
    for n in WARN['lit']: b[n] = {'scale': step({0: 1/DOT, .6: 0, L: 0})}
    return A
def launch():
    L = .7; fork = lambda s: {'rotation': keys({0: (s*-6, 0, 0), .05: (s*-9, 0, 0), .25: (s*-4, 0, 0), .55: Z3, L: Z3})}; h = held(0)
    r = {0: h[0], .04: (-11, 13, 57), .12: (-12, 11, 50), .25: (-5, 5, 26), .4: (1.0, -.2, .5), L: Z3}; p = {0: h[1], .04: (2, 3.5, -.4), .12: (1.9, 3.5, -.2), .25: (1, 1.7, 0), .4: (0, -.1, -.3), L: Z3}; cam = {0: Z3, .04: (-1.3, .3, 1.4), .12: (.8, 0, -.9), .25: (-.3, 0, .3), .45: Z3, L: Z3}
    return {'animation_length': L, 'bones': {'root': {'rotation': keys(r), 'position': keys(p)}, 'camera': {'rotation': keys(cam)}, 'tine_top': fork(1), 'tine_low': fork(-1), 'rotor': {'rotation': keys({t: (0, 0, 288*(1-((L-t)/L)**2)) for t in np.linspace(0, L, 15)}, False)}, 'righthand': hands({0: rh(HELD), .5: RH, L: RH}), 'lefthand': LH,
        'orb_illuminated': ZERO, 'trigger': {'rotation': keys({0: (16, 0, 0), .15: (16, 0, 0), .25: Z3, L: Z3}, False)}}}

def launch_tap():                  # from the hip, with no charge before it
    A = launch(); L = A['animation_length']; b = A['bones']
    b['root'] = {'rotation': keys({0: Z3, .03: (-6, 1.5, -4), .1: (-4.5, -.8, 2.5), .22: (1.2, .2, -.6), .4: (-.3, 0, .2), L: Z3}), 'position': keys({0: Z3, .03: (0, .4, 3.6), .1: (0, .5, 2.6), .22: (0, -.1, -.4), .4: Z3, L: Z3})}
    b['righthand'] = RH; return A

def inspect():
    L = 4.6; A1, P1 = (-8, -36, -14), (5.5, 1.6, -9); A2, P2 = (-6, 46, 16), (0, 2.4, -9); L2 = dict(LH, scale=[LONG[0], 3.4, LONG[2]]); R2 = dict(RH, scale=[.8, 2.4, .8])
    return {'animation_length': L, 'bones': {'root': {'rotation': keys({0: Z3, .14: (2, 4, 3), .55: A1, 1.3: np.array(A1)+(2, 3, 3), 1.9: np.array(A1)+(-1, -2, -2), 2.4: (-3, 10, 4), 2.9: A2, 3.4: np.array(A2)+(3, 4, -3), 3.8: np.array(A2)+(0, 0, 1), 4.3: (1, -2, -1.5), L: Z3}),
        'position': keys({0: Z3, .14: (0, -.4, .2), .55: P1, 1.9: np.array(P1)+(0, .3, .3), 2.4: (2.5, 1.5, -6), 2.9: P2, 3.8: np.array(P2)+(0, .2, .2), 4.3: (0, -.2, .1), L: Z3})}, 'lefthand': hands({0: LH, .4: L2, 4.1: L2, L: LH}), 'righthand': hands({0: RH, .4: R2, 4.1: R2, L: RH})},
        'sound_effects': SND({.05: 'handle', 2.15: 'handle', 4.05: 'handle'})}

def ssiar():
    A = {}; z3 = [0]*3; I = 2.0
    A['static_idle'] = {'loop': True, 'animation_length': I, 'bones': {'root': {'rotation': z3, 'position': z3}, 'righthand': RH, 'lefthand': LH, 'constraint': CON, 'orb_illuminated': ZERO, 'orb_red_illuminated': ZERO, 'orb_white_illuminated': ZERO, **{n: ZERO for n in SHADED}, **{n: ZERO for k in WARN.values() for n in k}, 'rotor': {'rotation': keys(spin(0, I, 1, 8), False)}, **{n: {'position': z3, 'rotation': z3} for n in ('trigger', 'tine_top', 'tine_low', 'cell')}}}
    legs = lambda a: {f'leg_{n}': {'rotation': [a, 0, s*13*(a > 0)]} for n, s in (('l', 1), ('r', -1))}; A['static_idle']['bones'].update(legs(0))
    A['bipod_up'], A['bipod_down'] = ({'loop': True, 'animation_length': .5, 'bones': legs(a)} for a in (0, FOLD))     # above the idle pose, on a track of their own
    A['static_bolt_caught'] = {'loop': True, 'animation_length': .5, 'bones': {'cell_illuminated': ZERO, 'body_illuminated': ZERO, 'rotor': {'rotation': z3}}}
    T = .22; tw = lambda s: {'rotation': keys({0: Z3, .015: (s*-2.2, 0, 0), .09: (s*.4, 0, 0), T: Z3})}
    A['shoot'] = {'animation_length': T, 'bones': {'root': {'rotation': keys({0: Z3, .015: (-.9, .35, -.9), .05: (-.7, -.15, .5), .11: (.25, 0, -.15), T: Z3}), 'position': keys({0: Z3, .015: (0, .03, 1.0), .05: (0, .06, .55), .11: (0, -.03, -.1), T: Z3})}, 'tine_top': tw(1), 'tine_low': tw(-1), 'trigger': {'rotation': keys({0: (16, 0, 0), .06: (16, 0, 0), .12: Z3, T: Z3}, False)},
        'camera': {'rotation': keys({0: Z3, .015: (-.2, .06, .3), .05: (.14, 0, -.2), .1: (-.05, 0, .08), T: Z3})}}}
    calm = lambda v: {k: calm(x) for k, x in v.items()} if isinstance(v, dict) else [x*.4 for x in v] if isinstance(v, list) else v
    A['shoot_bipod'] = {**A['shoot'], 'bones': {n: calm(b) if n in ('root', 'camera') else b for n, b in A['shoot']['bones'].items()}}
    A['launch_tap'] = launch_tap(); A['charge_silencer'], A['charge_fast'], A['charge_fastest'] = charge(MUZZLE), charge(FAST), charge(FAST*MUZZLE); A['surge_white'], A['charge_white'], A['launch_white'] = surge_white(), charge_white(), launch_white(); A['charge_red_grip'] = charge_red(True); A['charge'], A['charge_full'], A['launch'], A['surge'], A['charge_red'], A['launch_red'] = charge(), charge_full(), launch(), surge(), charge_red(), launch_red()
    A['draw'] = {'animation_length': .6, 'bones': {'root': {'rotation': keys({0: (44, -12, 24), .2: (18, -7, 13), .38: (-5, 1, -3), .48: (1.2, -.3, .8), .6: Z3}), 'position': keys({0: (-2, -18, 4), .2: (-.6, -5, 1.4), .38: (0, .6, -.2), .6: Z3})}, 'lefthand': hands({0: AWAY, .16: AWAY, .4: LH, .6: LH}), 'rotor': {'rotation': keys(spin(0, .6, 1, 8), False)}}, 'sound_effects': SND({.02: 'handle', .2: 'power_up'})}
    A['put_away'] = {'animation_length': .45, 'bones': {'root': {'rotation': keys({0: Z3, .1: (-3, 2, -2), .26: (18, -8, 13), .45: (46, -18, 26)}), 'position': keys({0: Z3, .1: (0, .3, 0), .26: (-.7, -5, 1.4), .45: (-2, -20, 4)})}, 'lefthand': hands({0: LH, .12: LH, .32: AWAY, .45: AWAY})}}
    A['reload_tactical'], A['reload_empty'] = reload(0), reload(1); A['inspect'] = A['inspect_empty'] = inspect()
    A['melee_push'] = {'animation_length': .7, 'bones': {'root': {'rotation': keys({0: Z3, .12: (6, 6, 4), .24: (-4, -8, -4), .4: (-1, -3, -1), .7: Z3}), 'position': keys({0: Z3, .12: (0, -.6, 2.8), .24: (0, .6, -6.5), .4: (0, .2, -2.5), .7: Z3})}}}
    return cells(stepped(A))
def stepped(A):                    # see STEP in guns.py: the bone that carries a hidden part takes its position and a fixed share of its size
    H = ['orb_illuminated', 'orb_red_illuminated', 'orb_white_illuminated', *SHADED, *(n for k in WARN.values() for n in k)]
    less = lambda v: {k: less(x) for k, x in v.items()} if isinstance(v, dict) else [x/STEP for x in v] if isinstance(v, list) else v
    for a in A.values():
        for n in H:
            c = a['bones'].get(n)
            if not c: continue
            a['bones'][n] = {**{k: v for k, v in c.items() if k != 'position'}, 'scale': less(c['scale'])}
            if 'position' in c: a['bones'][f'grow_{n}'] = {'position': c['position'], 'scale': [STEP]*3}
    A['static_idle']['bones'].update({f'grow_{n}': {'position': [0]*3, 'scale': [STEP]*3} for n in H})
    return A
def cells(A):                      # the glow of every cell goes out like that of the rifle's own
    for a in A.values():
        if 'cell_illuminated' in a['bones']: a['bones'].update({n: a['bones']['cell_illuminated'] for n in ('cell_scatter_illuminated', 'cell_lance_illuminated', 'cell_thrower_illuminated', 'cell_drum_illuminated')})
    return A
def dump(path): json.dump({'format_version': '1.8.0', 'animations': ssiar()}, open(path, 'w'), separators=(',', ':'))
