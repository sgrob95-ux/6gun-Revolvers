"""One-slot pair of .600 Magnums: both guns live in one model, each under its own arm (right_a / left_a).
Each hand works its own gun: the thumb cocks it, the wrist throws the cylinder open and shut."""
import copy, json, math
import numpy as np
import guns, anims
from anims import keys, step, knock, times, smooth, hands, n, n_hand, swung, SND, CON, CONK, ZERO, Z3, COCK, TURN, CASES, FRESH, RH, THUMB
from guns import SHOTS, SIGHT
from poses import hand
from view import F, Scene, sample

X = 3.7                                 # half the distance between the guns
LEFT_3P = 12.5                          # where the left gun rests in third person (first person overrides it)
PARK = .2
FLASH = .075                            # TaCZ shows the flash for 50 ms; it follows the rising muzzle a frame longer
LAG = .4                                # the left gun reloads this much later
SIDES = (('r', 1), ('l', -1))
arm = lambda s: {'r': 'right_a', 'l': 'left_a'}[s]
hb = lambda s: {'r': 'righthand', 'l': 'lefthand'}[s]

def model():
    src = guns.mag600(); m = copy.copy(src); m.name = src.name+'_akimbo'; m.bones = {}; m.order = []
    kids = lambda q: [q] + [k for c in src.order if src.bones[c].get('parent') == q for k in kids(c)]
    rp = src.bones['root']['pivot']; m.bone('root', None, rp)
    for s, dx in (('right', -X), ('left', LEFT_3P-X)):
        m.bone(s, 'root', (rp[0]+dx, *rp[1:])); m.bone(s+'_a', s, (rp[0]+dx, *rp[1:]))
        for q in kids('gun') + kids(s+'hand'):
            b = copy.deepcopy(src.bones[q]); own = 'hand' in q
            if q == 'muzzle_flash': b['name'] = 'muzzle'
            name = q if own else b['name']+'_'+s[0]; b['name'] = name; p = b.get('parent')
            b['parent'] = s+'_a' if p == 'root' else p if own else p+'_'+s[0]; b['pivot'] = [round(b['pivot'][0]+dx, 5), *b['pivot'][1:]]
            for c in b['cubes']:
                c['origin'][0] = round(c['origin'][0]+dx, 5)
                if 'pivot' in c: c['pivot'][0] = round(c['pivot'][0]+dx, 5)
            m.bones[name] = b; m.order.append(name)
    mz = src.bones['muzzle_flash']['pivot']; m.bone('muzzle_flash', 'root', (mz[0]-X, *mz[1:])); m.bone('constraint', 'root', src.bones['constraint']['pivot'])
    for q in src.order:
        if q in m.bones or q in kids('root'): continue
        b = copy.deepcopy(src.bones[q]); m.bones[q] = b; m.order.append(q)
        if q == 'thirdperson_hand': b['pivot'][0] -= X
        if q in ('idle_view', 'camera'): b['pivot'] = [0, 16.2, 16.2]
        if q == 'iron_view': b['pivot'] = [0, SIGHT+.75, 15.0]
    return m

HAND = {'r': RH, 'l': hand('l', (.75, 6.4, 3.5), (.12, -.32, 1))}; TH = {'r': THUMB, 'l': hand('l', (.75, 8.3, 4.5), (.2, -.2, 1))}
FINGER = {'r': hand('r', (-1.0, 5.2, 1.4), (-.25, -.75, 1)), 'l': hand('l', (1.0, 5.2, 1.4), (.25, -.75, 1))}

def gun_way(s, k, rot, pos, L, hits, d=0.):
    """The way of one gun with its knocks laid over it. Written for the right gun; the left one is its mirror image, d later."""
    sh = lambda q: {(t+d if t > 0 else 0): v for t, v in q.items()}; r, p = keys(sh(rot), True), keys(sh(pos), True); h = {t+d: a for t, a in hits.items()}; fade = lambda t: min(1, max(0, L-t)/.12); g = np.array((1, k, k))
    return {arm(s): {'rotation': keys({t: (sample(r, t)+knock(h, t)*fade(t))*g for t in times(L)}), 'position': keys({t: (sample(p, t)+np.array([.03, .05, .04])*knock(h, t)[[2, 0, 1]]*fade(t))*(k, 1, 1) for t in times(L)})}}
def camera(L, hits, cam=.26):
    """hits: [(knocks, side, delay)]. The camera feels both guns."""
    fade = lambda t: min(1, (L-t)/.12)
    return {'camera': {'rotation': keys({t: sum(knock({h+d: a for h, a in q.items()}, t-.012)*cam*(1, k, -k) for q, k, d in hits)*fade(t) for t in times(L)})}}
def both(f): return {q: v for s, k in SIDES for q, v in f(s, k).items()}
def lin(q, d, L): v = {(t+d if t > 0 else 0): x for t, x in q.items()}; v[L] = v[max(v)]; return keys(v)
def stp(q, d, L): v = {(t+d if t > 0 else 0): x for t, x in q.items()}; v[L] = v[max(v)]; return step(v)
def grip(s, seq, d, L): v = {(t+d if t > 0 else 0): x for t, x in seq.items()}; v[L] = v[max(v)]; return {hb(s): hands(v)}

# Both guns are upright, but the hands breathe differently: a pair of identical guns, not a mirror image.
HOLD = {'r': ((0, -1, 0), (0, .1, -1.6)), 'l': ((1, -2.5, 0), (-.2, -.4, -.6))}
def idle():
    T = 6.0; w = 2*np.pi/T; ts = np.linspace(0, T, 13)
    def sway(rot, pos, m, ph, off=0.):
        return {'rotation': keys({float(t): np.add(rot, (.35*np.sin(m*w*t+ph), .25*np.sin(w*t+ph*2), .4*np.sin(m*w*t+1.3*ph))) for t in ts}, True), 'position': keys({float(t): (pos[0]+off, pos[1]+.05*np.sin(m*w*t+ph+.8), pos[2]) for t in ts}, True)}
    b = {'root': {'rotation': [0]*3, 'position': [0]*3}, 'right': sway(*HOLD['r'], 2, 0.), 'left': sway(*HOLD['l'], 1, 2.1, 2*X-LEFT_3P), 'righthand': HAND['r'], 'lefthand': HAND['l'], 'constraint': CON}
    for s, _ in SIDES: b[arm(s)] = {'rotation': [0]*3, 'position': [0]*3}; b['hammer_'+s] = {'rotation': [COCK, 0, 0]}; b['loader_'+s] = ZERO
    return {'loop': True, 'animation_length': T, 'bones': b}

def shoot(s, k):
    """The one-gun shot on one side: the other hand's gun kicks a little higher and the camera feels a bit less of each."""
    src = anims.shoot(False); B = src['bones']; m = (1, 1, 1) if s == 'r' else (1.06, -.85, -1.1); out = {}
    f = lambda ch, g: {t: [round(q*w, 3) for q, w in zip(v, g)] for t, v in ch.items()}; g = lambda ch, w: {t: ({**v, 'post': [round(q*x, 3) for q, x in zip(v['post'], w)]} if isinstance(v, dict) else [round(q*x, 3) for q, x in zip(v, w)]) for t, v in ch.items()}
    out[arm(s)] = {'rotation': f(B['root']['rotation'], m), 'position': f(B['root']['position'], (k, 1, 1))}
    out['camera'] = {'rotation': f(B['camera']['rotation'], (.75, .75*k, .75*k))}; out['constraint'] = B['constraint']; out[hb(s)] = {'position': g(B['righthand']['position'], (k, 1, 1))}
    for q in ('trigger', 'hammer', 'cylinder'): out[q+'_'+s] = B[q]
    return {'animation_length': src['animation_length'], 'bones': out, 'sound_effects': src['sound_effects']}

def draw():
    """Both come up leaning outward and are snapped upright one after the other, cocked on the way."""
    L = 1.2; D = .1; hits = {.2: (1.5, 1, 2), .42: (3, 1.2, 3.5)}
    rot = {0: (30, 16, -46), .1: (8, 14, -50), .22: (-28, 8, -30), .34: (-25, 3, -12), .44: (4, -2, 6), .55: (2.5, 1, -4), .68: (-1.4, -.4, 1.6), .85: (.4, 0, -.4), 1.05: Z3}
    pos = {0: (-1, -21, -4), .1: (-2, -14, -3), .17: (-2.2, -6, -1.2), .24: (-1.8, -1, .3), .34: (-.7, 1, .5), .44: (0, -.6, 0), .55: (0, -.45, 0), .7: (0, .1, 0), 1.05: Z3}
    f = lambda s, k: {**gun_way(s, k, rot, pos, L, hits, D*(s == 'l')), **grip(s, {0: TH[s], .16: TH[s], .3: HAND[s]}, D*(s == 'l'), L), 'hammer_'+s: {'rotation': lin({0: Z3, .14: Z3, .24: (COCK, 0, 0)}, D*(s == 'l'), L)}, 'loader_'+s: ZERO}
    return {'animation_length': L, 'bones': {**both(f), **camera(L, [(hits, 1, 0), (hits, -1, D)])}, 'sound_effects': SND({.02: 'draw', .16: 'cocked', .27: 'cocked', .5: 'inspect_end'})}
def put_away():
    L = .62; hits = {.05: (1.2, .5, 1.5)}
    rot = {0: Z3, .1: (4, -1, 3), .24: (-12, 4, -12), .42: (10, 12, -34), .55: (30, 16, -46)}; pos = {0: Z3, .1: (0, -.4, 0), .24: (-1, .5, .3), .42: (-2.4, -7, .5), .55: (-2.4, -20, 1)}
    return {'animation_length': L, 'bones': {**both(lambda s, k: gun_way(s, k, rot, pos, L, hits, .05*(s == 'l'))), **camera(L, [(hits, 1, 0), (hits, -1, .05)])}}

OPEN = {.0: 0, .24: 0, .36: 96, .43: 78, .5: 87, .57: 84}
def reload(left):
    """Both cylinders are flicked open, the shells shaken out over the shoulders; the guns drop out of sight and come back with the loaders
    still in them, which fly off as the wrists snap the cylinders shut. Then both thumbs cock. left: rounds that were left in the pair."""
    fired = 2*SHOTS-left; live = {'r': SHOTS-(fired+1)//2, 'l': SHOTS-fired//2}; D = LAG; S = 3.55; L = S+D
    hits = {.3: (1, 1, 3), .42: (1.4, .8, 3), .74: (4.5, 1.2, 3), .92: (3.2, .8, 2), 2.44: (2.4, 1.6, 4), 2.72: (3, 2.6, 6), 3.02: (2, .7, 2.4)}
    def f(s, k):
        d = D*(s == 'l'); q = 1 if s == 'r' else -1                         # the cylinders open to the same side on both guns
        UP = (-60, 4, 10*q)
        rot = {0: Z3, .1: (-10, 2, -7*q), .2: (-15, 4, -11*q), .3: (-13, 5, 16*q), .42: (-18, 6, 24*q), .6: n(UP, 5, 0, 0), .7: UP, .76: n(UP, 12, 0, 3), .85: n(UP, -5, 0, -3), .94: n(UP, 9, 0, 2), 1.04: UP,
               1.24: (-20, 0, 2), 1.42: (20, -4, -8), 2.1: (30, -5, -10), 2.3: (6, -3, 14*q), 2.44: (-8, -2, 20*q), 2.56: (-10, -1, 24*q), 2.64: (-4, 0, 26*q), 2.72: (3, 0, -14*q), 2.82: (-3, 0, 4*q), 2.92: (3, -2, 12), 3.0: (5, -3, 15), 3.08: (6, -2, 8), 3.2: (-1, 0, -2), 3.35: (.6, 0, .6), 3.5: Z3}
        pos = {0: Z3, .15: (0, .2, -.4), .32: (-.2, .1, -1.6), .6: (-.4, -1.6, -4), .7: (-.4, -1.8, -4), .76: (-.4, -2.7, -3.8), .85: (-.4, -1.6, -4), .94: (-.4, -2.4, -4), 1.04: (-.4, -1.8, -4), 1.24: (-.6, -8, -2), 1.42: (-.8, -16, 0), 2.1: (-.8, -16, 0), 2.28: (-.4, -4, -1.6), 2.44: (0, .8, -2.6), 2.6: (0, .9, -2.6), 2.72: (0, .1, -1.6), 2.85: (0, .1, -.4), 3.0: (0, -.9, 0), 3.1: (0, -.7, .1), 3.25: (0, .1, 0), 3.5: Z3}
        if s == 'r': pos = {t: (v[0]-(1.3 if .25 < t < 2.9 else 0), *v[1:]) for t, v in pos.items()}      # room for its cylinder between the guns
        b = gun_way(s, k, rot, pos, L, hits, d); I = lambda v: lin(v, d, L)
        b.update(grip(s, {0: HAND[s], .02: HAND[s], .1: TH[s], .17: n_hand(TH[s], 0, .3, -.3), .27: HAND[s], 2.82: HAND[s], 2.92: TH[s], 3.0: n_hand(TH[s], 0, -.5, .5), 3.12: HAND[s]}, d, L))
        b['hammer_'+s] = {'rotation': I({0: (COCK, 0, 0), .1: (COCK, 0, 0), .19: Z3, 2.92: Z3, 3.01: (COCK-4, 0, 0), 3.05: (COCK, 0, 0)})}
        b['latch_'+s] = {'position': I({0: Z3, .17: Z3, .22: (0, 0, -.25), .4: Z3})}
        b['crane_'+s] = {'rotation': I({**{t: (0, 0, a) for t, a in OPEN.items()}, 2.65: (0, 0, 84), 2.67: (0, 0, 86), 2.72: Z3})}
        b['cylinder_'+s] = {'rotation': I({0: Z3, .26: Z3, .5: (0, 0, 40), .72: (0, 0, TURN), 2.7: (0, 0, TURN), 2.8: (0, 0, 1.5*TURN), 2.95: (0, 0, 2*TURN)})}
        b['ejector_'+s] = {'position': I({0: Z3, .72: Z3, .76: (0, 0, 2.5), .87: (0, 0, 2.5), .95: Z3})}
        b['cases_'+s] = {'position': I({0: Z3, .72: Z3, .76: (0, 0, 2.7), .86: (0, 0, 5.4), .98: swung((-.6*k, -2, 9)), 1.16: swung((-1.6*k, -9, 17)), 1.17: Z3}), 'scale': stp({0: 1, 1.16: 0, 1.6: 1}, d, L)}
        for i, c in enumerate(CASES):
            a = math.radians(TURN*i); x, y = math.sin(a), math.cos(a)
            b[f'{c}_{s}'] = {'position': I({0: Z3, .84: Z3, .98: (.9*x, .9*y, .5*i), 1.16: (3*x, 3*y, 1.1*i), 1.17: Z3}), 'rotation': I({0: Z3, .84: Z3, .98: (30-22*i, 24*(i % 2)-12, 0), 1.16: (110-75*i, 70*(i % 2)-35, 0), 1.17: Z3})}
            b[f'{c}_head_{s}'] = {'scale': stp({0: 1 if i < live[s] else 0, 1.6: 1}, d, L)}
        fly = lambda x, y, z: swung((-x*k, y, z))
        b['loader_'+s] = {'position': I({0: Z3, 2.44: Z3, 2.5: (0, 0, .5), 2.57: (0, 0, 2.2), 2.65: fly(1.2, 2.6, 4), 2.74: fly(4, 5, 5), 2.86: fly(9, 5.5, 5), 3.0: fly(15, 1, 4)}), 'rotation': I({0: Z3, 2.44: Z3, 2.5: (0, 0, -20), 2.57: (12, 0, -30), 2.65: (70, 30, -30), 2.86: (220, 70, -30), 3.0: (320, 90, -30)}), 'scale': stp({0: 0, 1.6: 1, 3.0: 0}, d, L)}
        for c in FRESH: b[f'{c}_{s}'] = ZERO
        return b
    snd = {.03: 'cocked', .3: 'reload_cylinder_off', .74: 'reload_eject', 1.6: 'reload_bulletin', 1.95: 'reload_bulletin', 2.72: 'reload_cylinder_turn', 3.0: 'cocked'}
    return {'animation_length': L, 'bones': {**both(f), **camera(L, [(hits, 1, 0), (hits, -1, D)])}, 'sound_effects': SND({t+d: v for d in (0, D) for t, v in snd.items()})}

def twirl(s, t0, turns, fwd, L, dur=1.0):
    """The gun around the trigger finger, slowly caught; and the hand that lets it."""
    g = -1 if fwd else 1; T = {0: Z3, t0: Z3, t0+.14: (-12*g, 0, 0), t0+.3*dur: (150*g, 0, 0), t0+.62*dur: ((360*turns-190)*g, 0, 0), t0+.86*dur: ((360*turns-25)*g, 0, 0), t0+dur: (360*turns*g, 0, 0), L: (360*turns*g, 0, 0)}
    return {'gun_'+s: {'rotation': smooth(T, L)}}, {t0+.1: HAND[s], t0+.24: FINGER[s], t0+dur-.12: FINGER[s], t0+dur+.02: HAND[s]}
def inspect():
    """Right: cylinder thrown open, spun and flicked shut. Left: turned to show its side. Then both are twirled and caught."""
    L = 6.6; LOW = ((10, 7, -8), (-1.6, -4.6, 0)); T0 = 5.1
    hr = {.55: (1.4, 1, 3), 2.42: (2.4, 1.6, 5), T0+1: (3, 1, 2.6)}; hl = {2.75: (.8, .8, 1), T0+1.1: (3, 1, 2.6)}
    def f(s, k):
        g, h = twirl(s, T0+.1*(s == 'l'), 3, s == 'r', L); end = {T0-.1: (-4, 1, 0), T0+.14: (7, -1, 2), T0+.35: (-9, 0, 2), T0+.9: (-7, 0, 0), T0+1.05: (7, 0, 2), T0+1.2: (-2, 0, -.6), L: Z3}; ep = {T0-.1: (0, .1, -.4), T0+.14: (0, -.8, 0), T0+.35: (-.3, .7, -4), T0+.9: (-.3, .9, -4), T0+1.05: (0, -.8, -.4), T0+1.2: (0, .15, 0), L: Z3}
        if s == 'r':
            rot = {0: Z3, .2: (-6, 2, -6), .42: (-14, 5, -10), .56: (-18, 6, 22), .75: (-20, 7, 20), 1.4: (-24, 9, 24), 2.25: (-22, 6, 20), 2.34: (-16, 5, 26), 2.44: (-6, 2, -12), 2.6: (-3, 0, 3), 2.95: LOW[0], 4.5: LOW[0], **end}
            pos = {0: Z3, .42: (.3, .5, -2.4), .75: (.8, .9, -4), 2.25: (.8, 1.1, -4), 2.44: (.3, .4, -3), 2.95: LOW[1], 4.5: LOW[1], **ep}
            b = gun_way(s, k, rot, pos, L, hr)
            b['latch_r'] = {'position': lin({0: Z3, .36: Z3, .42: (0, 0, -.25), .6: Z3}, 0, L)}
            b['crane_r'] = {'rotation': lin({0: Z3, .46: Z3, .58: (0, 0, 96), .66: (0, 0, 78), .73: (0, 0, 87), .8: (0, 0, 84), 2.34: (0, 0, 84), 2.43: Z3}, 0, L)}
            b['cylinder_r'] = {'rotation': smooth({0: Z3, .9: Z3, 1.1: (0, 0, -300), 1.45: (0, 0, -680), 1.9: (0, 0, -930), 2.3: (0, 0, -1000), 2.5: (0, 0, -1080), L: (0, 0, -1080)}, L)}
        else:                                 # mirrored: positive yaw here turns the left gun's outer side to the eye
            rot = {0: Z3, .3: LOW[0], 2.2: LOW[0], 2.7: (-13, 38, 16), 3.4: (-16, 43, 20), 3.75: (-12, -28, -18), 4.5: (-15, -32, -22), **end}
            pos = {0: Z3, .3: LOW[1], 2.2: LOW[1], 2.5: (-1.2, -.6, -3), 2.7: (-.8, 1.3, -5), 3.4: (-.8, 1.6, -5), 3.75: (-.2, 1.2, -5.4), 4.5: (-.2, 1.4, -5.4), **ep}
            b = gun_way(s, k, rot, pos, L, hl)
        b.update(g); b.update(grip(s, {0: HAND[s], **h}, 0, L)); b['loader_'+s] = ZERO; return b
    return {'animation_length': L, 'bones': {**both(f), **camera(L, [(hr, 1, 0), (hl, -1, 0)])}, 'sound_effects': SND({.05: 'inspect_mvt1', .48: 'reload_cylinder_off', .9: 'inspect_rotate_1', 2.36: 'reload_cylinder_turn', 2.6: 'inspect_mvt2', 3.6: 'inspect_mvt3', T0+.1: 'inspect_rotate_2', T0+1: 'inspect_end'})}
def inspect_empty():
    """Nothing in them: both are twirled at once, against each other, then again the other way around."""
    L = 3.3; hits = {.12: (1, .5, 1), 1.12: (3, 1, 2), 2.55: (4, 1.2, 3.5)}
    rot = {0: Z3, .14: (9, 1, -3), .3: (-9, -1, -4), .9: (-6, -1, -5), 1.12: (5, 0, 5), 1.3: (-8, 2, -10), 2.3: (-6, 2, -9), 2.56: (9, 0, 6), 2.72: (-3, 0, -2), 2.92: (1, 0, .6), L: Z3}
    pos = {0: Z3, .14: (0, -.9, .2), .3: (-.3, .9, -4.6), .9: (-.4, 1.2, -5), 1.12: (-.3, .2, -4), 1.4: (-.5, 1.6, -5.5), 2.3: (-.4, 1.2, -5), 2.56: (0, -.8, 0), 2.75: (0, .2, 0), L: Z3}
    def f(s, k):
        d = .07*(s == 'l'); fw = s == 'r'; g1, h1 = twirl(s, .05+d, 2, fw, L); g2, h2 = twirl(s, 1.3+d, 3, not fw, L, 1.2); a, c = g1['gun_'+s]['rotation'], g2['gun_'+s]['rotation']
        b = gun_way(s, k, rot, pos, L, hits, d); b['gun_'+s] = {'rotation': keys({t: sample(a, t)+sample(c, t) for t in times(L)})}
        b.update(grip(s, {0: HAND[s], **{t-d: v for t, v in {**h1, **h2}.items()}}, d, L)); b['loader_'+s] = ZERO; return b
    return {'animation_length': L, 'bones': {**both(f), **camera(L, [(hits, 1, 0), (hits, -1, .07)])}, 'sound_effects': SND({.05: 'inspect_mvt1', .2: 'inspect_rotate_1', 1.35: 'inspect_rotate_2', 1.8: 'inspect_rotate_1', 2.56: 'inspect_end'})}

def running():
    out = {}
    for name, a in anims.running().items():
        b = {q: v for q, v in a['bones'].items() if q != 'root'}
        for s, k in SIDES:
            g = lambda ch, w: {t: ({**v, 'post': [round(q*x, 3) for q, x in zip(v['post'], w)]} if isinstance(v, dict) else [round(q*x, 3) for q, x in zip(v, w)]) for t, v in ch.items()}; r = a['bones']['root']
            b[arm(s)] = {'rotation': g(r['rotation'], (1 if s == 'r' else .94, k, k)), 'position': g(r['position'], (k, 1, 1))}
        out[name] = {**a, 'bones': b}
    return out

def animations():
    A = {'static_idle': idle(), 'draw': draw(), 'put_away': put_away(), 'inspect': inspect(), 'inspect_empty': inspect_empty(), 'reload_empty': reload(0), **running()}
    for i in range(1, 2*SHOTS): A[f'reload_tactical_{i}'] = reload(i)
    A['reload_tactical'] = A['reload_tactical_5']
    for s, k in SIDES: A['shoot_'+s] = shoot(s, k)
    return A
def finish(A, geo, tex):
    """TaCZ starts the flash and the bullet trail at one muzzle marker, and reads it again when the server's bullet arrives. side_r / side_l
    therefore keep the marker on the gun that fired for PARK seconds, then move it to the other gun, which fires next. ready puts it back on the right gun."""
    sc = Scene(geo, tex); base = (A['static_idle'], 0, False); at = lambda Q, q: sc.mats(Q)[q][1]; home = at([], 'muzzle_flash'); mk = {s: (at([base], 'muzzle_'+s)-home)*F for s in 'rl'}
    A['ready'] = {'animation_length': .1, 'bones': {'muzzle_flash': {'position': keys({0: mk['r'], .1: mk['r']})}}}
    for s, o in ('rl', 'lr'):
        A['side_'+s] = {'animation_length': PARK+.05, 'bones': {'muzzle_flash': {'position': keys({0: mk[s], PARK: mk[s], PARK+.001: mk[o], PARK+.05: mk[o]})}}}
        a = A['shoot_'+s]; rest = at([base], 'muzzle_'+s); q = {t: (at([base, (a, t, True)], 'muzzle_'+s)-rest)*F for t in (0., .012, .025, .037, .05, .062, FLASH-.001)}
        q[FLASH] = Z3; q[a['animation_length']] = Z3; a['bones']['muzzle_flash'] = {'position': keys(q)}
    for name, a in A.items():
        for b in a['bones']: assert b in sc.b, (name, b)
    return A
def dump(A, path): json.dump({'format_version': '1.8.0', 'animations': A}, open(path, 'w'), separators=(',', ':'))

def player_pose(path):
    """Third person: both arms level and side by side (used when the Player Animator mod is installed)."""
    def arms(rot, L=.5, loop=True):
        f = lambda sx: {'rotation': keys({t: (v, 0, 0) for t, v in rot.items()}, True), 'position': {'0.0': [2.25*sx, -1.5, 0]}}; a = {'animation_length': L, 'bones': {'right_arm': f(1), 'left_arm': f(-1)}}
        return {'loop': True, **a} if loop else a
    P = {q+'_upper': arms({0: -90, 1: -88.5, 2: -90}, 2) for q in ('hold', 'walk', 'aim', 'crouch_walk')}
    P['run_upper'] = arms({0: -62, .3: -70, .6: -62}, .6); P['reload_upper'] = arms({0: -90, .4: -118, .9: -115, 1.4: -45, 2.1: -45, 2.6: -94, 3.8: -90}, 3.9, False); P['normal_fire_upper'] = P['aim_fire_upper'] = arms({0: -90, .06: -122, .16: -118, .38: -88, .5: -90}, .5, False)
    for q in ('lie', 'lie_aim', 'lie_move'): P[q] = arms({0: -175}, .5)
    for q in ('lie_normal_fire', 'lie_aim_fire', 'lie_reload'): P[q] = arms({0: -175, .15: -180, .3: -175}, .3, False)
    dump(P, path)

def make(out='out'):
    m = model(); g, t = f'{out}/mag600_akimbo.geo.json', f'{out}/mag600_akimbo.png'; m.save(g, t); return finish(animations(), g, t), g, t
