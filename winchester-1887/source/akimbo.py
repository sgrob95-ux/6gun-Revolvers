"""One-slot akimbo version: both guns live in one model, each under its own arm (right_a / left_a)."""
import copy, json, sys
import numpy as np
import guns, anims
from anims import keys, step, hands, spin, onroot, flight, toss, port, up, shell_in, hold, ZERO, CON, SND, OPEN, S8, RR, RP, TOP, POUCH
from guns import SH
from poses import hand
from view import F, R, Scene, sample

X = 3.7                                 # half the distance between the guns
LEFT_3P = 12.5                          # where the left gun rests in third person (first person overrides it)
SHOT, PARK, FLASH = 60/130, .2, .075    # seconds between shots; how long the muzzle marker waits on the gun that fired; how long it follows the recoil
Z3 = (0, 0, 0)

def model():
    src = guns.winchester(); m = copy.copy(src); m.name = 'm1887_akimbo'; m.bones = {}; m.order = []
    kids = lambda n: [n] + [k for c in src.order if src.bones[c].get('parent') == n for k in kids(c)]
    rp = src.bones['root']['pivot']; m.bone('root', None, rp)
    for s, dx in (('right', -X), ('left', LEFT_3P - X)):
        m.bone(s, 'root', (rp[0]+dx, *rp[1:])); m.bone(s+'_a', s, (rp[0]+dx, *rp[1:]))
        for n in kids('gun') + ['loose_shell'] + kids(s+'hand'):
            b = copy.deepcopy(src.bones[n]); own = 'hand' in n; p = b['parent']
            name = n if own else {'r': 'shell', 'l': 'shell_1'}[s[0]] if n == 'shell' else ('muzzle' if n == 'muzzle_flash' else n)+'_'+s[0]     # TaCZ throws spent shells from shell and shell_1
            b['name'] = name; b['parent'] = s+'_a' if p == 'root' else p if own else p+'_'+s[0]; b['pivot'] = [round(b['pivot'][0]+dx, 5), *b['pivot'][1:]]
            for c in b['cubes']:
                c['origin'][0] = round(c['origin'][0]+dx, 5)
                if 'pivot' in c: c['pivot'][0] = round(c['pivot'][0]+dx, 5)
            m.bones[name] = b; m.order.append(name)
    mz = src.bones['muzzle_flash']['pivot']; m.bone('muzzle_flash', 'root', (mz[0]-X, *mz[1:])); m.bone('constraint', 'root', src.bones['constraint']['pivot'])
    for n in src.order:
        if n in m.bones or n in kids('root'): continue
        b = copy.deepcopy(src.bones[n]); m.bones[n] = b; m.order.append(n)
        if n == 'thirdperson_hand': b['pivot'][0] -= X
        if n in ('idle_view', 'camera'): b['pivot'] = [0, 13.6, 14.4]
        if n == 'iron_view': b['pivot'] = [0, 12.9, 13.4]
    return m

# hands, authored around their own gun: on the stock, and with the fingers through the lever loop
GRIP = {s: hand(s, (-k*.5, 7.9, 5.4), (-k*.2, -.5, 1), 0, S8) for s, k in (('r', 1), ('l', -1))}
LOOP = {s: hand(s, (-k*2.2, 6.75, 4.3), (-k, -.42, .55), 0, S8) for s, k in (('r', 1), ('l', -1))}
ARM, HAND = {'r': 'right_a', 'l': 'left_a'}, {'r': 'righthand', 'l': 'lefthand'}
def sides(f): return {n: v for s, k in (('r', 1), ('l', -1)) for n, v in f(s, k).items()}
def move(s, k, rot, pos):
    """Right-hand numbers; k = -1 turns yaw, roll and x round for the left hand."""
    f = lambda q, g: keys({t: tuple(a*b for a, b in zip(v, g)) for t, v in q.items()})
    return {ARM[s]: {'rotation': f(rot, (1, k, k)), 'position': f(pos, (k, 1, 1))}}
def track(s, L, phi, th): return {n+'_'+s: v for n, v in spin(L, phi, th).items()}
def grab(s, seq): return {HAND[s]: hands(s, seq)}
def late(q, d): return {(t+d if t else 0): v for t, v in q.items()}

# Upright guns, but one hand sits further forward and they sway apart: a pair of identical guns, not a mirror image.
HOLD = {'r': ((0, -1, 0), (0, .1, -1.4)), 'l': ((1, -3, 0), (-.2, -.4, 1.0))}
def idle():
    T = 6.0; w = 2*np.pi/T; ts = np.linspace(0, T, 13)
    def sway(rot, pos, n, ph, off=0.):
        return {'rotation': keys({float(t): np.add(rot, (.35*np.sin(n*w*t+ph), .25*np.sin(w*t+ph*2), .4*np.sin(n*w*t+1.3*ph))) for t in ts}),
                'position': keys({float(t): (pos[0]+off, pos[1]+.05*np.sin(n*w*t+ph+.8), pos[2]) for t in ts})}
    z = {'rotation': [0]*3, 'position': [0]*3}; b = {'root': z, 'right': sway(*HOLD['r'], 2, 0.), 'left': sway(*HOLD['l'], 1, 2.1, 2*X-LEFT_3P), 'constraint': CON}
    for s in 'rl': b.update({ARM[s]: z, HAND[s]: GRIP[s], 'gun_'+s: {**z, 'scale': [1]*3}, 'lever_'+s: {'rotation': [0]*3}, 'loose_shell_'+s: ZERO, 'chamber_shell_'+s: ZERO})
    return {'loop': True, 'animation_length': T, 'bones': b}

def animations():
    P = anims.m1887(); A = {'static_idle': idle()}
    for s, k in (('r', 1), ('l', -1)):
        # recoil, blended on top of whatever that hand is doing
        src = P['shoot']['bones']; f = lambda ch, g: {t: {'post': [round(q*w, 3) for q, w in zip(p['post'], g)], 'lerp_mode': 'catmullrom'} for t, p in ch.items()}
        A['shoot_'+s] = {'animation_length': P['shoot']['animation_length'], 'bones': {ARM[s]: src['root'] if s == 'r' else {'rotation': f(src['root']['rotation'], (1.12, -.6, -1.5)), 'position': f(src['root']['position'], (1, 1.2, 1.1))},
            'hammer_'+s: src['hammer'], 'trigger_'+s: src['trigger'], 'constraint': src['constraint'], 'camera': {'rotation': f({t: v if isinstance(v, dict) else {'post': v} for t, v in src['camera']['rotation'].items()}, (.8, .8*k, .8*k))}}}
        # spin-cock of the hand that fired, while the other one gets its shot
        L = .64; q = 1 if s == 'r' else 1.12
        A['spin_'+s] = {'animation_length': L, 'bones': {**track(s, L, {0:0, .09:0, .13:-6, .2:28, .475:345, .53:367, .585:358, L:360}, {0:0, .1:0, .19:OPEN, .44:OPEN, .515:0, L:0}),
            **move(s, k, {0:Z3, .09:Z3, .17:(2,-4*q,-6), .3:(3,-6*q,-8), .46:(-3,-4*q,-5), .53:(3,0,-1), .59:(-1,0,.5), L:Z3}, {0:Z3, .09:Z3, .17:(-.9,.6,-1.4), .3:(-1.9*q,1.8,-3.6), .46:(-1.3,1.1*q,-2.2), .53:(0,-.3,.4), .59:(0,.05,.1), L:Z3}),
            **grab(s, {0:GRIP[s], .05:GRIP[s], .13:LOOP[s], .51:LOOP[s], .62:GRIP[s], L:GRIP[s]}), 'chamber_shell_'+s: {'scale': step({0:1, .18:0, L:0})}},
            'sound_effects': SND({.08:'m1866/m1866_leverout', .16:'rhino357/rhino_inspect_rotate_1', .43:'m1897/m1897_bolt_in'})}
    A['draw'] = {'animation_length': .6, 'bones': sides(lambda s, k: move(s, k, *(late(q, 0 if s == 'r' else .1) for q in ({0:(46,-8,12), .16:(18,-6,8), .3:(-6,-1,2), .4:(1.2,.4,-.6), .5:Z3}, {0:(-1,-11,3), .16:(-.4,-3.2,1.2), .3:(0,.4,.1), .5:Z3}))))}
    A['put_away'] = {'animation_length': .42, 'bones': sides(lambda s, k: move(s, k, {0:Z3, .1:(-4,-2,2), .25:(18,-6,8), .42:(48,-9,14)}, {0:Z3, .1:(0,.3,0), .26:(-.3,-3,1), .42:(-1,-11.5,3)}))}

    A.update(reload()); A['inspect'] = inspect(True); A['inspect_empty'] = inspect(False)
    return A

# ---- one gun put away for a moment, its hand free to work on the other gun
DN, DNP = (34, -6, 8), (-.8, -12.5, 2.5)                        # an arm lowered out of sight, gun in hand
SGN = {'r': 1, 'l': -1}; OTHER = {'r': 'l', 'l': 'r'}
def euler(M): return np.degrees([np.arctan2(M[2,1], M[2,2]), -np.arcsin(np.clip(M[2,0], -1, 1)), np.arctan2(M[1,0], M[0,0])])
def follow(o, rot, pos):
    """Arm pose for the hand o that puts it in the other gun's space, so that hand can be posed as if both held one gun."""
    s = OTHER[o]; base = {n: (R(*HOLD[n][0]), np.array(HOLD[n][1], float) + (-X*SGN[n], 0, 0)) for n in 'rl'}
    Mo, To = base[o][0], base[o][1]*F; Ms, Ts = base[s][0], base[s][1]*F; T = Ts + Ms @ (np.array(pos)*F)
    return euler(Mo.T @ Ms @ R(*rot)), (Mo.T @ (T - To))*F
class Mix:
    """Puts an animation together from pieces of others and bakes it. A piece runs from t0 to t1; where two pieces meet the pose may
    jump, which is only done while that part is out of sight."""
    def __init__(m, L): m.L = L; m.p = {}
    def add(m, bones, t0=0, t1=None, off=0.):
        for b, chs in bones.items():
            for c, v in chs.items(): m.fn(b, c, (lambda t, v=v: sample(v, t-off)), t0, t1)
    def fn(m, b, c, f, t0=0, t1=None): m.p.setdefault(b, {}).setdefault(c, []).append((t0, m.L if t1 is None else t1, f))
    def at(m, b, c, t): return next(f for a, z, f in m.p[b][c] if a <= t <= z)(t)
    def bake(m, fps=60):
        out = {}
        for b, chs in m.p.items():
            for c, ps in chs.items():
                ps = sorted(ps, key=lambda q: q[0]); d = {}
                for a, z, f in ps:
                    T = [a] + [i/fps for i in range(int(a*fps)+1, int(np.ceil(z*fps-1e-6))) if i/fps > a+1e-4] + [z]; last = None
                    for t in T:
                        v = np.array(f(min(t, z-1e-6) if c == 'scale' else t), float)
                        if c == 'rotation' and last is not None and 'arm' in b: v = v - 360*np.round((v-last)/360)
                        last = v; d.setdefault(round(t, 4), []).append([round(float(x), 3) for x in v])
                vs = [v for q in d.values() for v in q]
                if all(v == vs[0] for v in vs): out.setdefault(b, {})[c] = vs[0]; continue
                k = {}; ts = sorted(d)
                for n, t in enumerate(ts):                      # leave out keys that sit on the line between their neighbours
                    q = d[t]
                    if 0 < n < len(ts)-1 and len(q) == 1:
                        a, z = d[ts[n-1]][-1], d[ts[n+1]][0]; u = (t-ts[n-1])/(ts[n+1]-ts[n-1])
                        if a == q[0] == z: continue
                    k[f'{t:.4f}'] = q[0] if len(q) == 1 else {'pre': q[0], 'post': q[-1]}
                out.setdefault(b, {})[c] = k
        return out
def flip(ch, g): 
    if isinstance(ch, list): return [a*b for a, b in zip(ch, g)]
    return {t: ({**v, **{p: [a*b for a, b in zip(v[p], g)] for p in ('pre', 'post') if p in v}} if isinstance(v, dict) else [a*b for a, b in zip(v, g)]) for t, v in ch.items()}
def side(s, bones, free=True):
    """Bones of a single-gun animation as played by the gun in hand s, mirrored for the left one. The other hand plays the free hand."""
    k = SGN[s]; o = OTHER[s]; G = {'rotation': (1, k, k), 'position': (k, 1, 1), 'scale': (1, 1, 1)}
    N = {'root': ARM[s], 'gun': 'gun_'+s, 'lever': 'lever_'+s, 'righthand': HAND[s], 'chamber_shell': 'chamber_shell_'+s, 'loose_shell': 'loose_shell_'+s, **({'lefthand': HAND[o]} if free else {})}
    return {N[b]: {c: flip(v, G[c]) for c, v in ch.items()} for b, ch in bones.items() if b in N}
def lend(m, s, t0, t1=None):
    """From t0 to t1 the other hand works on gun s: its arm follows that gun and its own gun is out of sight."""
    o = OTHER[s]
    for c, i in (('rotation', 0), ('position', 1)): m.fn(ARM[o], c, lambda t, i=i: follow(o, m.at(ARM[s], 'rotation', t), m.at(ARM[s], 'position', t))[i], t0, t1)
    m.add({'gun_'+o: {'scale': [0, 0, 0]}}, t0, t1)
def dip(o, a=0., d=.28): return move(o, SGN[o], {a:Z3, a+.08:(-3,-1,1), a+d:DN}, {a:Z3, a+.08:(0,.2,0), a+d:DNP})
def still(s, th=0): return {'gun_'+s: {'position': [0]*3, 'rotation': [0]*3}, 'lever_'+s: {'rotation': [th, 0, 0]}, 'chamber_shell_'+s: ZERO, 'loose_shell_'+s: ZERO}

SWAP = .36                                                      # the second gun starts its own intro this long after the first one starts to spin
def reload():
    """A gun can't be fed by the hand that holds it. So one gun goes down, that hand loads the other through the open breech, a spin
    shuts it, and the hands trade places. Shells per gun are worked out by the state machine and the gun script in the same way."""
    P = anims.reload(); A = {}; END = P['reload_end']; CUT = .28
    def intro(m, s, live, off):                                 # gun s opens; the free hand turns up in time to catch a live shell
        a = P['reload_intro_'+('loaded' if live else 'empty')]; b = dict(a['bones']); C = up(1.0, 4.7, .6); h = b.pop('lefthand'); cut = CUT+off if off == 0 else .76
        m.add(side(s, b), off + (.26 if off else 0), None, off)
        if live:
            e = {0:POUCH, cut-off:POUCH, .49:shell_in(C+(2.8,-2.2,.6)), .58:shell_in(C)}; g = hands('l', e); j = side(s, {'lefthand': g}); m.add(j, cut, off+.58, off); m.add(side(s, {'lefthand': h}), off+.58, None, off)
        else: m.add(side(s, {'lefthand': POUCH}), cut)
        lend(m, s, cut); return cut
    for s, o in (('r', 'l'), ('l', 'r')):
        k, q = SGN[s], SGN[o]
        for v, live in (('loaded', True), ('empty', False)):
            a = P['reload_intro_'+v]; L = a['animation_length']; m = Mix(L); cut = intro(m, s, live, 0.)
            m.add({**dip(o), 'gun_'+o: {'scale': [1]*3}}, 0, cut); m.add({HAND[o]: GRIP[o]}, 0, cut); m.add(still(o)); m.p['gun_'+o]['scale'].sort(key=lambda z: z[0])
            A[f'reload_intro_{v}_{s}'] = {'animation_length': L, 'bones': m.bake(), 'sound_effects': a['sound_effects']}
        a = P['reload_loop']; L = a['animation_length']; m = Mix(L); m.add(side(s, a['bones'])); lend(m, s, 0); m.add(still(o))
        A['reload_loop_'+s] = {'animation_length': L, 'bones': m.bake(), 'sound_effects': a['sound_effects']}
        # the last gun spins shut while the other one comes back up
        E = END['animation_length']; m = Mix(E); m.add(side(s, END['bones'], False)); lend(m, s, 0, .16); m.add({HAND[o]: side(s, {'lefthand': POUCH})[HAND[o]]}, 0, .16)
        m.add({**move(o, q, {.16:DN, .42:(-5,-3,2), .58:(1.4,0,0), .72:Z3, E:Z3}, {.16:DNP, .42:(-.2,-.6,0), .56:(0,.3,.1), .72:Z3, E:Z3}), HAND[o]: GRIP[o], 'gun_'+o: {'scale': [1]*3}}, .16); m.add(still(o))
        A['reload_end_'+s] = {'animation_length': E, 'bones': m.bake(), 'sound_effects': END['sound_effects']}
        # trading places: s spins shut and goes down, o comes up and opens
        for v, live in (('loaded', True), ('empty', False)):
            a = P['reload_intro_'+v]; L = round(SWAP + a['animation_length'] + (0 if live else .1), 4); m = Mix(L); e = side(s, END['bones'], False); arm = e.pop(ARM[s]); hs = e.pop(HAND[s]); cut = .76
            m.add(e, 0, None); m.add({'gun_'+s: {'scale': [1]*3}}, 0, cut); m.add({HAND[s]: LOOP[s]}, 0, cut)
            f, g = (lambda t: sample(arm['rotation'], t)), (lambda t: sample(arm['position'], t)); r0, p0 = f(.47), g(.47)
            m.fn(ARM[s], 'rotation', f, 0, .47); m.fn(ARM[s], 'position', g, 0, .47)
            m.add(move(s, 1, {.47:r0, .56:r0+(-2,0,0), .75:np.array(DN)*(1,k,k), cut:np.array(DN)*(1,k,k)}, {.47:p0, .56:p0+(0,-.6,.3), .75:np.array(DNP)*(k,1,1), cut:np.array(DNP)*(k,1,1)}), .47, cut)
            intro(m, o, live, SWAP); t1 = SWAP+.26; b = side(o, a['bones']); r1, p1 = sample(b[ARM[o]]['rotation'], .26), sample(b[ARM[o]]['position'], .26); d0, d1 = np.array(DN)*(1,q,q), np.array(DNP)*(q,1,1)
            lend(m, s, 0, .16); m.add({HAND[o]: side(s, {'lefthand': POUCH})[HAND[o]]}, 0, .16)
            m.add({**move(o, 1, {.16:d0, .3:d0*.45+r1*.55, t1:r1, t1+.12:sample(b[ARM[o]]['rotation'], .38)}, {.16:d1, .3:d1*.4+p1*.6, t1:p1, t1+.12:sample(b[ARM[o]]['position'], .38)}), HAND[o]: LOOP[o], 'gun_'+o: {'scale': [1]*3, 'position': [0]*3, 'rotation': [0]*3}, 'lever_'+o: {'rotation': [0]*3}, 'loose_shell_'+o: ZERO, 'chamber_shell_'+o: {'scale': [float(live)]*3}}, .16, t1)
            m.add({'gun_'+o: {'scale': [1]*3}}, t1)
            snd = {float(t): x['effect'][5:] for t, x in END['sound_effects'].items() if float(t) < .45}; snd.update({float(t)+SWAP: x['effect'][5:] for t, x in a['sound_effects'].items() if float(t) > .1})
            A[f'reload_swap_{v}_{s}'] = {'animation_length': L, 'bones': m.bake(), 'sound_effects': SND(snd)}
    return A

def inspect(full):
    """The left gun goes down, the right one throws its shell, the free left hand catches it, looks at it and feeds it back, then both guns
    twirl. The shell is in free fall between breech and palm: one parabola under real gravity, turning at a steady rate."""
    L = 4.6; m = Mix(L); cut, back = .3, 2.62; t0 = .62; C = up(4.4, .6, 1.4); T = .4; c = t0+T
    HI, HIP = (-7, 4, 22), (-1.4, .4, -3.0); LK, LKP = (-5, 6, 18), (-1.7, -.5, -2.9); SP, SPP = (-4, -5, -4), (-1.4, 1.2, -4.0); D = 2.86; W = .8
    twirl = lambda d: ({D+d-.02:0, D+d+.08:-10, D+d+.2:24, D+d+W-.05:720-16, D+d+W+.04:728, D+d+W+.12:720, L:720})
    s = spin(L, {0:0, .5:0, .63:5, .74:0, **twirl(0)}, {0:0, .5:0, t0:OPEN, 2.28:OPEN, 2.42:0, D+.1:0, D+.22:-9, D+W-.08:-9, D+W+.02:0, L:0})
    r = {'rotation': keys({0:Z3, .34:HI, .5:HI, t0:(-10,4,23), .76:HI, 1.05:HI, 1.3:LK, 1.7:LK, 1.95:HI, 2.28:HI, 2.42:(-10,3,20), 2.6:(-6,0,4), D:(-4,-1,0), D+.2:SP, D+W-.1:SP, D+W+.05:(-7,-3,-2), 4.2:(1.2,.3,-.3), L:Z3}),
         'position': keys({0:Z3, .34:HIP, .5:HIP, t0:(-1.4,.7,-3.0), .76:HIP, 1.05:HIP, 1.3:LKP, 1.7:LKP, 1.95:HIP, 2.28:HIP, 2.42:(-1.3,.8,-2.8), 2.6:(-.6,.5,-1.8), D:(-.5,.5,-1.8), D+.2:SPP, D+W-.1:SPP, D+W+.05:(-.7,.7,-2.8), 4.2:(0,-.12,.1), L:Z3})}
    b = {**s, 'root': r, 'righthand': hands('r', {0:GRIP['r'], .25:GRIP['r'], .42:LOOP['r'], 3.85:LOOP['r'], 4.12:GRIP['r'], L:GRIP['r']}), 'chamber_shell': ZERO, 'loose_shell': ZERO}
    snd = {0:'m1866/m1866_inspect_start', t0-.1:'m1866/m1866_leverout', 2.26:'m1866/m1866_leverin', D+.08:'rhino357/rhino_inspect_rotate_1', D+.42:'rhino357/rhino_inspect_rotate_2', D+W-.02:'m1897/m1897_bolt_in', 4.0:'m1866/m1866_inspect_end'}
    if full:
        f = {t0+t: p for t, p in flight(port, toss(port, C, T), T, 16).items()}; G = C-(0,1.5,0); K = C+(-.6,1.4,2.0)      # the hand gives as it catches
        f.update({c+.06:G, c+.16:C-(0,.9,0), c+.34:K, c+.66:K, c+.82:up(1.2,3.2,2), c+.92:up(.1,TOP,.9), c+1.0:up(.05,1.2,.5), c+1.08:up(0,.02,0), L:up(0,.02,0)})
        h = hands('l', {0:hold(C+(3,-13,3)), .42:hold(C+(3,-13,3)), .7:hold(C+(1.2,-5.5,1)), .9:hold(C+(.2,-1.2,.2)), c:hold(C), c+.06:hold(G), c+.16:hold(C-(0,.9,0)), c+.34:hold(K), c+.66:hold(K), c+.82:shell_in(up(1.3,3.5,2)), c+.92:shell_in(up(.5,TOP+.5,.9)), c+1.0:shell_in(up(.25,TOP+.5,.7)),
            c+1.08:shell_in(up(.7,TOP+.6,.5)), c+1.18:shell_in(up(5,3,1.5)), c+1.32:shell_in(up(6,-8,5)), back:POUCH, L:POUCH})
        b['loose_shell'] = {'position': keys({0:port-SH, **{t: p-SH for t, p in f.items()}}, False), 'scale': step({0:0, t0:1, c+1.1:0, L:0}),
            'rotation': keys({0:Z3, t0:Z3, c:(-360,20,0), c+.06:(-364,34,0), c+.16:(-360,50,0), c+.34:(-360,35,0), c+.66:(-360,95,0), c+.82:(-346,18,0), c+.92:(-342,0,0), c+1.08:(-360,0,0), L:(-360,0,0)}, False)}
        b['chamber_shell'] = {'scale': step({0:1, t0:0, c+1.1:1, 2.45:0, L:0})}; b['lefthand'] = h
        snd.update({t0-.02:'m870/m870_inspect_shelleject', c-.03:'m870/m870_inspect_shellcatch', c+.86:'m1897/m1897_reload_shellinsert'})
    else: b['lefthand'] = POUCH
    e = side('r', b); g = {HAND['l']: e.pop(HAND['l'])}; m.add(e); m.add(g, cut, back); lend(m, 'r', cut, back)
    # left gun: down, back up, and the same twirl a beat later
    m.add({**dip('l', 0, .28), 'gun_l': {'scale': [1]*3}, HAND['l']: GRIP['l']}, 0, cut); d = .1; q = track('l', L, twirl(d), {0:0, D+d+.1:0, D+d+.22:-9, D+d+W-.08:-9, D+d+W+.02:0, L:0}); m.add(q)
    m.add({**move('l', -1, {back:DN, D:(0,-3,2), D+.1:(-3,-3,0), D+d+.2:SP, D+d+W-.1:SP, D+d+W+.05:(-7,-3,-2), 4.3:(1.2,.3,-.3), L:Z3}, {back:DNP, D:(-.6,-.8,-1), D+.1:(-.7,.3,-1.8), D+d+.2:(-1.6,1.0,-3.7), D+d+W-.1:(-1.6,1.0,-3.7), D+d+W+.05:(-.8,.5,-2.6), 4.3:(0,-.12,.1), L:Z3}),
           'gun_l': {'scale': [1]*3}, HAND['l']: hands('l', {back:LOOP['l'], 3.95:LOOP['l'], 4.22:GRIP['l'], L:GRIP['l']})}, back)
    m.add({'chamber_shell_l': ZERO, 'loose_shell_l': ZERO})
    return {'animation_length': L, 'bones': m.bake(), 'sound_effects': SND(snd)}

def finish(A, geo, tex):
    """TaCZ starts the flash and the bullet trail at one muzzle marker. side_r / side_l keep it on the gun that fired for PARK
    seconds, then ready it on the other gun, which fires next; the shots move it along with the recoil."""
    sc = Scene(geo, tex); base = (A['static_idle'], 0, False); at = lambda L, n: sc.mats(L)[n][1]; home = at([], 'muzzle_flash')
    for s, o in ('rl', 'lr'):
        rest = at([base], 'muzzle_'+s); here, there = (rest-home)*F, (at([base], 'muzzle_'+o)-home)*F; a = A['shoot_'+s]
        A['side_'+s] = {'animation_length': PARK+.05, 'bones': {'muzzle_flash': {'position': keys({0:here, PARK:here, PARK+.001:there, PARK+.05:there}, False)}}}
        q = {t: (at([base, (a, t, True)], 'muzzle_'+s) - rest)*F for t in (0., .012, .025, .037, .05, FLASH-.001)}; q[FLASH] = Z3; q[a['animation_length']] = Z3; a['bones']['muzzle_flash'] = {'position': keys(q, False)}
    return A
def dump(A, path): json.dump({'format_version': '1.8.0', 'animations': A}, open(path, 'w'), separators=(',', ':'))

def player_pose(path):
    """Third person: both arms level and side by side (used when the Player Animator mod is installed)."""
    def arms(rot, L=.5, loop=True):
        f = lambda sx: {'rotation': keys({t: (v, 0, 0) for t, v in rot.items()}), 'position': {'0.0': [2.25*sx, -1.5, 0]}}
        a = {'animation_length': L, 'bones': {'right_arm': f(1), 'left_arm': f(-1)}}
        if loop: a['loop'] = True
        return a
    fire = {0:-90, .05:-102, .15:-96, .3:-90}; P = {}
    for n in ('hold', 'walk', 'aim', 'crouch_walk'): P[n+'_upper'] = arms({0:-90, 1:-88.5, 2:-90}, 2)
    P['run_upper'] = arms({0:-62, .3:-70, .6:-62}, .6); P['reload_upper'] = arms({0:-90, .4:-60, .8:-85, 1.2:-60, 1.6:-85, 2.0:-90}, 2.0, False)
    P['normal_fire_upper'] = P['aim_fire_upper'] = arms(fire, .3, False)
    for n in ('lie', 'lie_aim', 'lie_move'): P[n] = arms({0:-175}, .5)
    for n in ('lie_normal_fire', 'lie_aim_fire', 'lie_reload'): P[n] = arms({0:-175, .15:-180, .3:-175}, .3, False)
    json.dump({'format_version': '1.8.0', 'animations': P}, open(path, 'w'), separators=(',', ':'))

if __name__ == '__main__':
    m = model(); json.dump(m.json(), open('out/m1887_akimbo.geo.json', 'w')); A = finish(animations(), 'out/m1887_akimbo.geo.json', 'out/m1887.png'); dump(A, 'out/m1887_akimbo.animation.json')
    for n, a in A.items():
        assert not set(a['bones']) - set(m.bones), (n, set(a['bones']) - set(m.bones))
        for b, ch in a['bones'].items():
            for c, v in ch.items(): assert not isinstance(v, dict) or max(map(float, v)) <= a['animation_length']+1e-3, (n, b, c)
