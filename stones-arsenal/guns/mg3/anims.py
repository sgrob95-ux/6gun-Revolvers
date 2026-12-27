"""Animations of the MG3. Everything is authored in model space; see poses.hand()."""
import json
from poses import *
from guns import B, HINGE, LATCH, CATCH, KNOB, BASE, SEAT, FOLD, NB, belt_path

Z3 = (0, 0, 0); ROOT = np.array([0, 7.5, 6.]); S8 = (.85, 1.4, .85)
def keys(d, smooth=True):
    f = lambda v: [round(float(x), 3) for x in v]
    return {f'{t:.4f}': ({'post': f(v), 'lerp_mode': 'catmullrom'} if smooth else f(v)) for t, v in sorted(d.items())}
def step(d):                      # hard switch keys for show / hide
    out = {}; prev = None
    for t, v in sorted(d.items()): out[f'{t:.4f}'] = {'pre': [prev if prev is not None else v]*3, 'post': [v]*3}; prev = v
    return out
def hands(seq):
    """seq: {t: hand dict}; keeps euler angles continuous between keys."""
    pos, rot, sc = {}, {}, {}; last = None
    for t, h in sorted(seq.items()):
        r = np.array(h['rotation'], float)
        if last is not None:
            alt = np.array([r[0]+180, 180-r[1], r[2]+180]); r = min((q - 360*np.round((q-last)/360) for q in (r, alt)), key=lambda q: np.abs(q-last).sum())
        last = r; pos[t] = h['position']; rot[t] = r; sc[t] = h['scale']
    return {'position': keys(pos, False), 'rotation': keys(rot, False), 'scale': keys(sc, False)}
SND = lambda d: {f'{t:.4f}': {'effect': 'tacz:' + s} for t, s in sorted(d.items())}
P = lambda n: 'pkm/pkm_'+n; G3 = lambda n: 'hk_g3/hk_g3_'+n; M2 = lambda n: 'm249/m249_'+n
CON = {'rotation': [.12, .1, .12], 'position': [.12, .12, .12]}; STIFF = {'rotation': [0]*3, 'position': [0]*3}
def inv(pose, v, point=True):     # from the space of the camera into the space of the tilted gun
    rot, pos = pose; v = np.array(v, float); v = v - ROOT - np.array(pos) if point else v; v = F*(R(*rot).T @ (F*v)); return v + ROOT if point else v
def near(p, rot=Z3, pos=Z3): return tuple(np.array(p[0])+rot), tuple(np.array(p[1])+pos)

RH = hand('r', (-.66, 4.4, 5.35), (-.14, -.42, 1), 0, S8); LH = hand('l', (1.0, 7.1, -11.6), (.52, -.66, 1), 0, (.85, 2.4, .85)); LB = hand('l', (1.25, 5.3, 15.6), (.8, -.75, .7), 0, S8)
AWAY = hand('l', (8, -5, 7), (.6, -.7, 1), 0, S8)
def legs(a, splay=14): return {'leg_l': {'rotation': [-a, 0, splay*(a > 0)]}, 'leg_r': {'rotation': [-a, 0, -splay*(a > 0)]}}
LOOK = ((-11, -30, -17), (2.6, 1.6, -5.0))          # left side and top turned to the eye
SIDE = ((-9, 34, 17), (2.2, 1.8, -5.5))             # right side
VIEW = ((-13, 47, 21), (6.8, 1.2, .5))                # the same, closer, for the barrel
OPEN = 76                                           # how far the cover goes up

def rack(t0, pose):
    """The right hand pulls the cocking handle back and pushes it forward again; 0.75 s."""
    way, T = glide({t0: Z3, t0+.26: (0, 0, 7.2), t0+.36: (0, 0, 7.2), t0+.56: Z3}); f = inv(pose, (-.62, -.85, .65), False)
    h = {t0-.34: RH, t0-.06: hand('r', KNOB+(-.5, -.1, .3), f, 0, S8), **{t: hand('r', KNOB+(-.5, -.1, .3)+way(t), f, 0, S8) for t in T}, t0+.64: hand('r', KNOB+(-1.6, -.8, 1.2), f, 0, S8), t0+.95: RH}
    return h, {t: way(t) for t in T}

def reload(empty):
    S = 1.35 if empty else 0; L = 4.75+S; n = lambda *o: near(LOOK, o)[0]; q = lambda *o: near(LOOK, pos=o)[1]; b = {}; snd = {}; rh = {0: RH, L: RH}; ch = {0: Z3, L: Z3}
    rot, pos = {0: Z3, L: Z3}, {0: Z3, L: Z3}
    if empty:
        h, way = rack(.52, SIDE); rh.update(h); ch.update(way); s = lambda *o: near(SIDE, o)[0]
        rot.update({.14: (-2, 5, 4), .42: SIDE[0], .52: SIDE[0], .78: s(-2, 1, 2), .88: s(-1, 0, 1), 1.08: s(2, -2, -2), 1.22: s(0, 0, 0)}); pos.update({.42: SIDE[1], .78: near(SIDE, pos=(0, -.1, 1.2))[1], 1.08: near(SIDE, pos=(0, 0, -.8))[1], 1.22: SIDE[1]}); snd.update({.02: P('reload_start'), .5: M2('reload_empty_fast_charge_pull'), .92: M2('reload_empty_fast_charge_push')})
    else: rot[.16] = (-3, -7, -4); pos[.16] = (.4, .4, -1); snd[.02] = P('reload_start')
    t = lambda x: x+S
    rot.update({t(.5): LOOK[0], t(.72): n(1, 0, 0), t(.96): n(-3, -2, -2), t(1.15): LOOK[0], t(1.4): n(1, 3, 4), t(1.62): n(-2, -2, -3), t(2.0): LOOK[0], t(2.66): n(0, 0, 0), t(2.76): n(-2, 3, 5), t(2.95): n(.6, -.5, -1), t(3.2): LOOK[0], t(3.6): n(-1, 0, 0), t(3.78): n(4, 1, 2), t(3.95): n(-1, 0, 0), t(4.3): (-3, -5, -3), t(4.55): (1, .4, .6)})
    pos.update({t(.5): LOOK[1], t(.96): q(0, -.2, 0), t(1.15): LOOK[1], t(1.4): q(.4, 0, 0), t(1.62): q(-.3, .1, 0), t(2.0): LOOK[1], t(2.66): LOOK[1], t(2.76): q(-.5, .1, 0), t(2.95): LOOK[1], t(3.6): LOOK[1], t(3.78): q(0, -.6, 0), t(3.95): LOOK[1], t(4.3): (.5, .3, -.8), t(4.55): (0, -.12, .08)})
    # cover: lifted by the latch, slapped shut
    lift, TL = glide({0: Z3, t(.7): Z3, t(.98): (OPEN+4, 0, 0), t(1.08): (OPEN, 0, 0), t(3.55): (OPEN, 0, 0), t(3.78): Z3, L: Z3}); b['cover'] = {'rotation': keys({k: lift(k) for k in TL}, False)}
    f = inv(LOOK, (.75, -.8, .75), False); top = lambda k: hand('l', carried(LATCH+(.9, .45, .3), HINGE, Z3, lift(k)), f, 0, S8); lid = lambda k: hand('l', carried(LATCH+(.7, .7, -1.6), HINGE, Z3, lift(k)), f, 0, S8)
    # drum and belt: off to the left and down, the full one comes back the same way
    low = inv(LOOK, (12, -17, 0))-BASE
    way, TD = glide({0: Z3, t(1.38): Z3, t(1.52): (1.3, .5, 0), t(1.95): low, t(2.28): low, t(2.6): (1.5, .3, .1), t(2.74): Z3, L: Z3}); tilt, _ = glide({0: Z3, t(1.42): Z3, t(1.95): (15, 0, 30), t(2.28): (15, 0, 30), t(2.62): (0, 0, 5), t(2.74): Z3, L: Z3})
    b['magazine'] = {'position': keys({k: way(k) for k in TD}, False), 'rotation': keys({k: tilt(k) for k in TD}, False)}
    g = inv(LOOK, (.8, -.75, .55), False); hold = lambda k: hand('l', carried(BASE+(2.75, -.3, .4), BASE, way(k), tilt(k)), g, 0, S8)
    chain, TC = glide({0: Z3, t(1.2): Z3, t(1.36): (.5, .7, 0), t(1.52): (1.6, .6, 0), t(1.95): low, t(2.28): low, t(2.6): (2.0, .2, .1), t(2.74): (.9, -.1, 0), t(3.02): (.9, .1, 0), t(3.16): (.5, .75, 0), t(3.34): Z3, L: Z3})
    bend, _ = glide({0: Z3, t(1.2): Z3, t(1.36): (0, 0, -8), t(1.95): (0, 0, 30), t(2.28): (0, 0, 30), t(2.74): (0, 0, 16), t(3.02): (0, 0, 16), t(3.16): (0, 0, -8), t(3.34): Z3, L: Z3})
    b['bullet_chain'] = {'position': keys({k: chain(k) for k in TC}, False), 'rotation': keys({k: bend(k) for k in TC}, False)}
    belt = lambda k: hand('l', carried((2.0, 10.35, -2.0), (1.3, 10, -2.9), chain(k), bend(k)), f, 0, S8)
    lh = {0: LH, t(.12): LH, t(.48): top(t(.48)), **{k: top(k) for k in TL if t(.7) <= k <= t(1.0) and lift(k)[0] < 22}, t(1.16): belt(t(1.2)), t(1.3): hold(t(1.3)), **{k: hold(k) for k in TD if t(1.38) <= k <= t(2.74)}, t(2.8): hold(t(2.8)), t(3.0): belt(t(3.0)), **{k: belt(k) for k in TC if t(3.02) <= k <= t(3.34)}, t(3.56): hand('l', carried(LATCH+(1.5, 1.6, -1.6), HINGE, Z3, (30, 0, 0)), f, 0, S8), **{k: lid(k) for k in TL if t(3.55) <= k <= t(3.78) and lift(k)[0] < 32}, t(3.92): lid(t(3.92)), t(4.4): LH, L: LH}
    b.update(root={'rotation': keys(rot), 'position': keys(pos)}, lefthand=hands(lh), righthand=hands(rh), charge={'position': keys(ch, False)})
    snd.update({t(.68): P('reload_coveropen'), t(1.38): P('reload_ammoboxout'), t(2.6): P('reload_ammoboxin'), t(3.1): P('reload_belton'), t(3.66): P('reload_coverclose'), t(4.3): P('reload_end')})
    return {'animation_length': L, 'bones': b, 'sound_effects': SND(snd)}

CHANGE = 3.9                                        # must be a little longer than over_heat_time, so that the hot barrel does not come back
def barrel_change():
    """Catch open, the hot barrel swings out on the right and is drawn out to the rear, a cold one goes in the same way."""
    L = CHANGE; n = lambda *o: near(VIEW, o)[0]; q = lambda *o: near(VIEW, pos=o)[1]; b = {}; OUT = (0, SWING, 0)
    c, TK = glide({0: Z3, .62: Z3, .82: (0, 118, 0), 3.02: (0, 118, 0), 3.2: Z3, L: Z3}); b['catch'] = {'rotation': keys({k: c(k) for k in TK}, False)}
    out = inv(VIEW, (-9, -13, 14))-(0, B, -8)
    hot, TH = glide({0: Z3, 1.0: Z3, 1.2: (-1.6, .1, 3.5), 1.5: out, L: out}); ha, _ = glide({0: Z3, .8: Z3, 1.0: OUT, 1.5: (-10, SWING+16, 0), L: (-10, SWING+16, 0)})
    new, TN = glide({0: out, 1.9: out, 2.3: (-1.6, .1, 3.5), 2.55: Z3, L: Z3}); na, _ = glide({0: (-10, SWING+16, 0), 1.9: (-10, SWING+16, 0), 2.3: OUT, 2.62: OUT, 2.84: Z3, L: Z3})
    b['barrel'] = {'position': keys({k: hot(k) for k in TH}, False), 'rotation': keys({k: ha(k) for k in TH}, False), 'scale': step({0: 1, 1.55: 0, L: 0})}
    b['barrel_new_mg3'] = {'position': keys({k: new(k) for k in TN}, False), 'rotation': keys({k: na(k) for k in TN}, False), 'scale': step({0: 0, 1.85: 1, L: 1})}
    f = inv(VIEW, (-.72, -.8, .75), False); on = np.array([-.75, B-.2, -7.6]); g = lambda w, a, k: hand('r', carried(on, SEAT, w(k), a(k)), f, 0, S8); K = lambda k: hand('r', carried(CATCH+(-.7, 0, .6), (-1.35, 9.4, -10.6), Z3, c(k)), f, 0, S8)
    b['righthand'] = hands({0: RH, .12: RH, .54: K(.54), **{k: K(k) for k in TK if .62 <= k <= .82}, .9: g(hot, ha, .9), **{k: g(hot, ha, k) for k in TH if .9 < k <= 1.5}, 1.9: g(new, na, 1.9), **{k: g(new, na, k) for k in TN if 1.9 < k <= 2.86}, 3.0: K(3.0), **{k: K(k) for k in TK if 3.02 <= k <= 3.2}, 3.6: RH, L: RH})
    b['root'] = {'rotation': keys({0: Z3, .14: (-2, 5, 4), .48: VIEW[0], .72: n(1, -1, -1), .84: n(-1, 1, 1), 1.0: n(0, 3, 2), 1.25: n(-1, -2, -2), 1.6: VIEW[0], 2.2: n(-1, -1, 0), 2.55: n(1, -2, -1), 2.84: n(0, -4, -4), 3.0: VIEW[0], 3.2: n(1, -3, -2), 3.3: VIEW[0], 3.62: (-2, 6, 4), 3.78: (.8, -.5, -.6), L: Z3}),
                 'position': keys({0: Z3, .48: VIEW[1], 1.0: q(-.3, 0, 0), 1.25: q(0, 0, .5), 1.6: VIEW[1], 2.55: q(0, 0, -.6), 2.84: q(.5, 0, 0), 3.0: VIEW[1], 3.3: VIEW[1], 3.62: (.3, .3, -.8), 3.78: (0, -.1, .05), L: Z3})}
    return {'animation_length': L, 'bones': b, 'sound_effects': SND({.05: G3('reload_raise_up'), .6: M2('inspect_hitcover'), 1.0: G3('reload_smag_magout'), 2.3: G3('reload_smag_magin'), 3.05: M2('reload_empty_tray_cover'), 3.5: M2('reload_empty_down')})}
SWING = -15                                         # degrees; its breech end comes out on the right

def inspect():
    L = 6.6; n = lambda *o: near(LOOK, o)[0]; s = lambda *o: near(SIDE, o)[0]; f = inv(LOOK, (.75, -.8, .75), False); b = {}
    lift, TL = glide({0: Z3, .75: Z3, 1.05: (OPEN+3, 0, 0), 1.15: (OPEN, 0, 0), 2.3: (OPEN, 0, 0), 2.55: Z3, L: Z3}); b['cover'] = {'rotation': keys({k: lift(k) for k in TL}, False)}; top = lambda k: hand('l', carried(LATCH+(.9, .45, .3), HINGE, Z3, lift(k)), f, 0, S8)
    b['lefthand'] = hands({0: LH, .12: LH, .52: top(.52), **{k: top(k) for k in TL if .75 <= k <= 1.1 and lift(k)[0] < 22}, 1.45: LH, 2.05: LH, **{k: top(k) for k in TL if 2.3 < k <= 2.6 and lift(k)[0] < 32}, 2.72: top(2.72), 3.2: LH, L: LH})
    b['root'] = {'rotation': keys({0: Z3, .16: (-3, -7, -4), .54: LOOK[0], 1.05: n(-3, -2, -2), 1.7: n(-1, 3, 3), 2.3: LOOK[0], 2.55: n(4, 1, 2), 2.75: LOOK[0], 3.4: (-8, 10, 4), 3.9: SIDE[0], 4.6: s(-2, 4, 5), 5.4: s(1, 1, -2), 6.0: (-3, 6, 4), 6.3: (1, -.5, -.6), L: Z3}),
                 'position': keys({0: Z3, .54: LOOK[1], 1.7: near(LOOK, pos=(.2, .3, .6))[1], 2.3: LOOK[1], 2.55: near(LOOK, pos=(0, -.6, 0))[1], 2.75: LOOK[1], 3.4: (2.0, 2.0, -5), 3.9: SIDE[1], 5.4: near(SIDE, pos=(.2, .3, .3))[1], 6.0: (.5, .4, -1), 6.3: (0, -.12, .08), L: Z3})}
    return {'animation_length': L, 'bones': b, 'sound_effects': SND({.05: P('inspect_start'), .72: P('reload_coveropen'), 2.42: P('reload_coverclose'), 3.2: P('inspect_rotate'), 5.6: P('inspect_end')})}

def mg3():
    A = {}; c = {'rotation': [0]*3}; still = lambda: {'cover': c, 'catch': c, 'trigger': c, 'charge': {'position': [0]*3}, 'bolt': {'position': [0]*3}, 'barrel': {'position': [0]*3, 'rotation': [0]*3, 'scale': [1]*3}, 'barrel_new_mg3': {'position': [0]*3, 'rotation': [0]*3, 'scale': [0]*3}}
    pose = lambda l, a, rot=Z3, pos=Z3, con=CON: {'loop': True, 'animation_length': .5, 'bones': {'root': {'rotation': list(rot), 'position': list(pos)}, 'righthand': RH, 'lefthand': l, 'constraint': con, **still(), **legs(a)}}
    A['static_idle'] = pose(LH, 0); A['static_bipod'] = pose(LB, FOLD, (0, -.6, 0), (1.6, .5, -1.4), STIFF); A['static_tripod'] = pose(LB, 0, (0, -.6, 0), (1.6, .5, -1.4), STIFF)
    Q = belt_path(NB+1); feed = lambda: {f'rd{i}': {'position': keys({0: (*(Q[i+1]-Q[i]), 0), .045: Z3, .06: Z3}, False)} for i in range(NB)}
    def shoot(k, T):              # the bolt runs back and forth and pulls the next round over; the gun shivers more than it jumps
        v = lambda *a: tuple(np.array(a)*k)
        return {'animation_length': T, 'bones': {'root': {'rotation': keys({0: Z3, .012: v(-1.5, .4, -1.0), .035: v(-1.0, -.3, .7), .07: v(-.4, .12, -.25), T: Z3}), 'position': keys({0: Z3, .012: v(0, .05, 1.0), .04: v(0, .03, .45), .08: v(0, 0, .1), T: Z3})},
            'camera': {'rotation': keys({0: Z3, .016: v(-.18, .1, .5), .045: v(.1, -.06, -.32), .08: v(0, 0, .08), T: Z3})}, 'bolt': {'position': keys({0: Z3, .016: (0, 0, 2.2), .024: (0, 0, 2.2), .045: Z3, .06: Z3}, False)}, 'trigger': {'rotation': [13, 0, 0]},
            'constraint': {'rotation': {'0.0': [.4, .3, .3], '0.12': [0, 0, 0]}, 'position': {'0.0': [.35]*3, '0.12': [0]*3}}, **feed()}}
    A['shoot'] = shoot(1.35, .15); A['shoot_bipod'] = shoot(.42, .12)
    A['draw'] = {'animation_length': 1.1, 'bones': {'root': {'rotation': keys({0: (38, -22, 30), .35: (16, -10, 16), .62: (-6, 3, -4), .82: (1.5, -.6, 1), 1.1: Z3}), 'position': keys({0: (-3, -16, 4), .35: (-.8, -4.4, 1.6), .62: (0, .6, -.2), .82: (0, -.15, .1), 1.1: Z3})},
        'lefthand': hands({0: AWAY, .32: AWAY, .64: LH, 1.1: LH}), 'camera': {'rotation': keys({0: Z3, .54: (.6, -.2, .7), .74: (-.4, .1, -.4), 1.1: Z3})}}, 'sound_effects': SND({0: P('draw')})}
    A['put_away'] = {'animation_length': .7, 'bones': {'root': {'rotation': keys({0: Z3, .14: (-4, 2, -3), .4: (18, -14, 18), .7: (42, -26, 34)}), 'position': keys({0: Z3, .14: (0, .3, 0), .4: (-.9, -5, 1.6), .7: (-3, -18, 4)})}, 'lefthand': hands({0: LH, .2: LH, .45: AWAY, .7: AWAY})}, 'sound_effects': SND({0: P('put_away')})}
    A['reload_tactical'] = reload(False); A['reload_empty'] = reload(True); A['barrel_change'] = barrel_change(); A['inspect'] = inspect(); A['inspect_empty'] = inspect()
    A['melee_stock'] = {'animation_length': .9, 'bones': {'root': {'rotation': keys({0: Z3, .14: (-8, 28, 14), .3: (-4, 66, 10), .48: (-2, 36, 6), .9: Z3}), 'position': keys({0: Z3, .14: (1.5, .6, 2), .3: (-2.5, 1, -6), .48: (-1, .4, -2), .9: Z3})}}}
    return A
def dump(path): json.dump({'format_version': '1.8.0', 'animations': mg3()}, open(path, 'w'), separators=(',', ':'))
