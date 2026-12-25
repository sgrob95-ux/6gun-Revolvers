"""Animations for the 1887. Everything is authored in model space; see poses.hand()."""
import json, math
from poses import *
from guns import P, H, SH

ZERO = {'scale': [0, 0, 0]}; OPEN = -52; FPS = 60
def keys(d, smooth=True):
    f = lambda v: [round(float(x), 3) for x in v]
    return {f'{t:.4f}': ({'post': f(v), 'lerp_mode': 'catmullrom'} if smooth else f(v)) for t, v in sorted(d.items())}
def step(d):                      # hard switch keys for show / hide
    out = {}; prev = None
    for t, v in sorted(d.items()): out[f'{t:.4f}'] = {'pre': [prev if prev is not None else v]*3, 'post': [v]*3}; prev = v
    return out
def hands(side, seq, smooth=True):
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
CONK = {'rotation': {'0.0': [.5, .3, .3], '0.3': [.15, .1, .15]}, 'position': {'0.0': [.3, .3, .3], '0.3': [.15, .15, .15]}}

# ---- lever maths: the hand stays put, so the gun has to move around the lever it holds
def rx(a, v):                     # pitch in model space, positive = muzzle down
    a = math.radians(a); x, y, z = v; return np.array([x, math.cos(a)*y + math.sin(a)*z, -math.sin(a)*y + math.cos(a)*z])
def gunpos(phi, th): return -rx(phi, (P-H) + rx(th, H-P))
def onroot(p, phi=0, th=0): return H + gunpos(phi, th) + rx(phi, np.array(p, float)-H)
def curve(k):                     # eased curve through {t: value}
    T = sorted(k); V = [k[t] for t in T]
    def f(t):
        if t <= T[0]: return V[0]
        if t >= T[-1]: return V[-1]
        i = next(i for i in range(len(T)-1) if t <= T[i+1]); u = (t-T[i])/(T[i+1]-T[i]); m = lambda j: 0 if j in (0, len(T)-1) or (V[j]-V[j-1])*(V[j+1]-V[j]) <= 0 else (V[j+1]-V[j-1])/(T[j+1]-T[j-1])
        h = T[i+1]-T[i]; return (2*u**3-3*u*u+1)*V[i] + (u**3-2*u*u+u)*h*m(i) + (3*u*u-2*u**3)*V[i+1] + (u**3-u*u)*h*m(i+1)
    return f
def spin(L, phi, th, fps=FPS):
    """gun + lever tracks for a held lever, baked because the path is an arc."""
    f, g = curve(phi), curve(th); T = [i/fps for i in range(int(L*fps)+1)]; T = T if L-T[-1] < 1e-6 else T+[L]
    return {'gun': {'position': keys({t: gunpos(f(t), g(t)) for t in T}, False), 'rotation': keys({t: (f(t), 0, 0) for t in T}, False)}, 'lever': {'rotation': keys({t: (g(t), 0, 0) for t in T}, False)}}

RH = hand('r', (-.5, 7.9, 5.4), (-.2, -.5, 1), 0, (.8, 1.4, .8)); LH = hand('l', (.95, 8.7, -6.4), (.6, -.55, 1), 0, (.8, 1.4, .8))
RL = hand('r', (-2.2, 6.75, 4.3), (-1, -.42, .55), 0, (.8, 1.4, .8))      # fingers through the loop, wrist clear of the spinning gun
AWAY = hand('l', (6.5, 1.5, -1), (.5, -.8, 1), 0, (.8, 1.4, .8)); S8 = (.8, 1.4, .8)
R0 = (0, 0, 0)

# ---- loading through the open breech. The muzzle is tipped up a little and the port rolled towards the free hand.
G_ = 9.81/.026                    # gravity in model units per second squared (one unit is 26 mm)
RR, RP = (-10, -6, 24), (-1.2, .9, -2.6); TOP = 3.0       # the hand never goes lower than TOP over the open breech
port = onroot(SH, 0, OPEN); up = lambda *o: port + np.array(o, float)
shell_in = lambda c, d=(1, -.16, .4): hand('l', np.array(c)+np.array(d)/np.linalg.norm(d)*1.88+(0,-.5,-1.1), d, 0, (.62, 1.4, .62))     # fingertips beside the shell, so the shell stays in sight
hold = lambda c, d=(.5, -1, .1), r=0: hand('l', np.array(c) + np.array(d)/np.linalg.norm(d)*1.8, d, r, (.62, 1.4, .62))                  # shell lying in the open palm
POUCH = shell_in(up(4.5, -11, 6))
def flight(a, vel, T, n=12):      # free fall from a with speed vel: {time: point}
    return {T*i/n: np.array(a) + np.array(vel, float)*(T*i/n) - np.array([0, G_/2*(T*i/n)**2, 0]) for i in range(n+1)}
def toss(a, b, T): return (np.array(b)-np.array(a))/T + np.array([0, G_*T/2, 0])      # speed that lands on b after T seconds

def reload():
    """The lever opens once and stays open. If a live shell was chambered the ejector flips it out, the free hand catches it and
    feeds it back first. Then one shell after another, and a single spin shuts the action and chambers a round.
    Nothing can be thrown out on the way, because the lever only ever goes from open to shut."""
    A = {}; I0, I1 = .5, 1.08
    def intro(L, live):
        s = spin(L, {0:0, L:0}, {0:0, .25:0, .37:OPEN, L:OPEN})
        b = {**s, 'root': {'rotation': keys({0:R0, .1:(-4,1,6), .26:(-9,-6,24), .38:(-12,-6,26), .48:RR, L:RR}), 'position': keys({0:R0, .1:(0,-.1,-.4), .26:(-1.2,.8,-2.6), .38:(-1.2,1.1,-2.6), .48:RP, L:RP})},
             'righthand': hands('r', {0:RH, .1:RH, .24:RL, L:RL}), 'lefthand': hands('l', {0:LH, .1:LH, .28:AWAY, L:POUCH}), 'chamber_shell': {'scale': step({0:1, .38:0, L:0})}, 'loose_shell': ZERO}
        snd = {0:'m1866/m1866_reload_start', .24:'m1866/m1866_leverout'}
        if live:
            T = .2; C = up(1.0, 4.7, .6); f = {.38+t: p for t, p in flight(port, toss(port, C, T), T).items()}
            b['loose_shell'] = {'position': keys({0:port-SH, **{t: p-SH for t, p in f.items()}, .70:up(.1,TOP,.9)-SH, .74:up(.05,1.5,.75)-SH, .79:up(0,.1,-.1)-SH, .85:up(0,0,-2.6)-SH, L:up(0,0,-2.6)-SH}, False),
                'rotation': keys({0:R0, .38:R0, .58:(-55,14,0), .70:(14,0,0), .79:(4,0,0), L:R0}, False), 'scale': step({0:0, .38:1, .86:0, L:0})}
            b['lefthand'] = hands('l', {0:LH, .08:LH, .24:shell_in(C+(6,-3,1)), .42:shell_in(C+(2.6,-.6,.4)), .58:shell_in(C), .70:shell_in(up(.1,TOP+.5,.9)), .74:shell_in(up(.1,TOP+.2,.5)), .80:shell_in(up(.1,TOP+.3,-.4)), .88:shell_in(up(5,3,1)), .97:shell_in(up(6,-8,5)), L:POUCH})
            snd.update({.37:'m870/m870_inspect_shelleject', .56:'m870/m870_inspect_shellcatch', .72:'m870/m870_reload_loop_shellin_01'})
        return {'animation_length': L, 'bones': b, 'sound_effects': SND(snd)}
    A['reload_intro_empty'] = intro(I0, False); A['reload_intro_loaded'] = intro(I1, True)
    L = .56; held = spin(L, {0:0, L:0}, {0:OPEN, L:OPEN})
    A['reload_loop'] = {'animation_length': L, 'bones': {**held,
        'root': {'rotation': keys({0:RR, .16:(-9,-6.5,25), .28:(-7,-6,25.5), .4:(-10.5,-6,24), L:RR}), 'position': keys({0:RP, .16:(-1.2,.8,-2.6), .28:(-1.25,.6,-2.6), .4:(-1.2,.95,-2.6), L:RP})}, 'righthand': RL, 'chamber_shell': ZERO,
        'lefthand': hands('l', {0:POUCH, .13:shell_in(up(1.2,3.0,2.0)), .19:shell_in(up(.1,TOP,.9)), .23:shell_in(up(.1,TOP-.1,.5)), .29:shell_in(up(.1,TOP,-.4)), .36:shell_in(up(5,3,1)), .45:shell_in(up(6,-8,5)), L:POUCH}),
        'loose_shell': {'position': keys({0:up(4.5,-11,6)-SH, .13:up(1.2,3,2)-SH, .19:up(.1,TOP,.9)-SH, .23:up(.05,1.5,.75)-SH, .27:up(0,.1,-.1)-SH, .32:up(0,0,-2.6)-SH, L:up(0,0,-2.6)-SH}), 'rotation': keys({0:(-30,30,0), .13:(14,16,0), .19:(20,0,0), .27:(4,0,0), L:R0}), 'scale': step({0:1, .33:0, L:0})}},
        'sound_effects': SND({.08:'m870/m870_reload_loop_shellin_01'})}
    E = .84
    A['reload_end'] = {'animation_length': E, 'bones': {**spin(E, {0:0, .06:-6, .15:28, .38:342, .44:366, .5:360, E:360}, {0:OPEN, .35:OPEN, .43:0, E:0}),
        'root': {'rotation': keys({0:RR, .1:(-8,-8,14), .22:(-6,-10,6), .36:(-8,-8,8), .44:(-5,-5,16), .52:(-9,-5,14), .7:(1.5,.4,-1), E:R0}), 'position': keys({0:RP, .1:(-2.2,1.1,-3.6), .22:(-3.4,1.5,-4.8), .36:(-2.6,1.2,-3.6), .44:(-1.4,.5,-2.2), .54:(-.9,.7,-1.6), .7:(0,-.15,.15), E:R0})},
        'righthand': hands('r', {0:RL, .5:RL, .68:RH, E:RH}), 'lefthand': hands('l', {0:POUCH, .15:AWAY, .5:AWAY, .72:LH, E:LH}), 'loose_shell': ZERO, 'chamber_shell': {'scale': step({0:1, .44:0, E:0})}},
        'sound_effects': SND({.04:'rhino357/rhino_inspect_rotate_1', .33:'m1897/m1897_bolt_in', .5:'m1866/m1866_reload_end'})}
    return A

def m1887():
    A = {}; hide = {'loose_shell': ZERO, 'chamber_shell': ZERO}
    A['static_idle'] = {'loop': True, 'animation_length': .5, 'bones': dict(root={'rotation': [0]*3, 'position': [0]*3}, gun={'rotation': [0]*3, 'position': [0]*3}, lever={'rotation': [0]*3}, righthand=RH, lefthand=LH, constraint=CON, **hide)}
    A['shoot'] = {'animation_length': .5, 'bones': {
        'root': {'rotation': keys({0:R0, .017:(-9,1.6,-5), .05:(-12.5,1.2,-4), .11:(-8,.5,-1), .2:(-2.5,-.3,1.2), .32:(1,-.3,.6), .5:R0}), 'position': keys({0:R0, .017:(0,.1,1.9), .05:(0,.35,2.5), .13:(0,.15,1.2), .27:(0,-.12,-.1), .5:R0})},
        'hammer': {'rotation': keys({0:(26,0,0), .36:(26,0,0), .42:R0, .5:R0}, False)}, 'trigger': {'rotation': keys({0:(16,0,0), .12:(16,0,0), .18:R0, .5:R0}, False)}, 'constraint': CONK,
        'camera': {'rotation': keys({0:R0, .03:(-1.2,.25,1.6), .08:(.6,0,-1), .15:(-.25,0,.45), .28:R0})}}}
    # hip fire: spin-cock. Muzzle drops, the gun swings a full turn around the lever and snaps shut on the way up.
    L = .62; s = spin(L, {0:0, .05:-6, .13:28, .44:345, .505:367, .56:358, .62:360}, {0:0, .04:0, .13:OPEN, .40:OPEN, .485:0, .62:0})
    A['bolt'] = {'animation_length': L, 'bones': {**s,
        'root': {'rotation': keys({0:R0, .1:(2,-5,-9), .25:(3,-8,-13), .42:(-3,-5,-8), .5:(3,0,-1), .56:(-1,0,.5), .62:R0}), 'position': keys({0:R0, .1:(-1.2,.8,-1.8), .25:(-2.6,2.2,-4.2), .42:(-1.8,1.3,-2.6), .5:(0,-.3,.4), .56:(0,.05,.1), .62:R0})},
        'righthand': hands('r', {0:RH, .06:RL, .48:RL, .6:RH, .62:RH}), 'lefthand': hands('l', {0:LH, .12:AWAY, .42:AWAY, .59:LH, .62:LH}),
        'loose_shell': ZERO, 'chamber_shell': {'scale': step({0:1, .12:0, .62:0})}, 'camera': {'rotation': keys({0:R0, .2:(.3,.2,-.5), .48:(-.2,0,.2), .52:(.7,0,.4), .62:R0})}},
        'sound_effects': SND({.03:'m1866/m1866_leverout', .1:'rhino357/rhino_inspect_rotate_1', .4:'m1897/m1897_bolt_in'})}
    # aiming: keep it at the shoulder and just work the lever
    lev = curve({0:0, .08:0, .22:OPEN, .3:OPEN, .45:0, .62:0}); grip = lambda t: P + rx(lev(t), H-P) + (-1.3, -.1, .3)
    A['bolt_aim'] = {'animation_length': L, 'bones': {'gun': {'position': [0]*3, 'rotation': [0]*3}, 'lever': {'rotation': keys({i/60: (lev(i/60),0,0) for i in range(38) if i/60 <= L}, False)},
        'root': {'rotation': keys({0:R0, .22:(2.2,0,-2.5), .32:(1.6,0,-2), .45:(-1.2,0,.6), .54:(.3,0,0), .62:R0}), 'position': keys({0:R0, .22:(0,-.35,.3), .45:(0,-.1,.35), .62:R0})},
        'righthand': hands('r', {0:RH, .08: hand('r', grip(.08), (-.8,-.7,.9), 0, S8), **{t: hand('r', grip(t), (-.8,-.7,.9), 0, S8) for t in (.12,.16,.2,.24,.3,.34,.38,.42,.46)}, .58:RH, .62:RH}),
        'lefthand': LH, 'loose_shell': ZERO, 'chamber_shell': {'scale': step({0:1, .18:0, .62:0})}},
        'sound_effects': SND({.08:'m1866/m1866_leverout', .3:'m1897/m1897_bolt_in'})}
    A['draw'] = {'animation_length': .5, 'bones': {'root': {'rotation': keys({0:(46,-12,24), .16:(18,-8,15), .3:(-6,-1,3), .4:(1.2,.4,-.8), .5:R0}), 'position': keys({0:(-1.5,-10,3), .16:(-.5,-3,1.2), .3:(0,.4,.1), .5:R0})},
        'lefthand': hands('l', {0:AWAY, .14:AWAY, .36:LH, .5:LH})}}
    A['put_away'] = {'animation_length': .42, 'bones': {'root': {'rotation': keys({0:R0, .1:(-4,-2,3), .25:(18,-8,14), .42:(48,-12,24)}), 'position': keys({0:R0, .1:(0,.3,0), .26:(-.4,-3,1), .42:(-1.5,-10.5,3)})},
        'lefthand': hands('l', {0:LH, .12:LH, .3:AWAY, .42:AWAY})}}

    A.update(reload())
    # ---- inspect: flick a shell out, catch it, look it over, thumb it back in, shut the action and twirl
    def inspect(full):
        L = 5.0; I1, J1 = (-8, 4, 26), (-1.6, .6, -3.2); I2, J2 = (-6, -8, 4), (-3.0, 1.0, -4.6)
        s = spin(L, {0:0, .5:0, .62:7, .72:0, 2.72:0, 2.86:-10, 2.98:20, 4.05:1060, 4.16:1088, 4.28:1080, L:1080}, {0:0, .5:0, .6:OPEN, 2.5:OPEN, 2.62:0, 2.9:0, 3.0:-26, 4.0:-26, 4.12:0, L:0})
        b = {**s, 'root': {'rotation': keys({0:R0, .35:I1, .5:(-7,4,25), .6:(-11,4,28), .8:I1, 1.3:(-5,6,20), 2.0:(-5,6,20), 2.3:I1, 2.5:(-7,4,26), 2.6:(-10,3,24), 2.95:I2, 4.0:I2, 4.14:(-9,-6,5), 4.35:(-5,-4,3), 4.75:(1,.3,-.4), L:R0}),
                         'position': keys({0:R0, .35:J1, .6:(-1.6,.9,-3.2), .8:J1, 1.3:(-2,-.6,-3), 2.0:(-2,-.6,-3), 2.3:J1, 2.6:(-1.6,.9,-3), 2.95:J2, 4.0:J2, 4.14:(-2.6,.6,-4), 4.35:(-1.6,.6,-2.4), 4.75:(0,-.15,.1), L:R0})},
             'righthand': hands('r', {0:RH, .3:RH, .48:RL, 4.2:RL, 4.45:RH, L:RH}), 'chamber_shell': ZERO, 'loose_shell': ZERO}
        snd = {0:'m1866/m1866_inspect_start', .5:'m1866/m1866_leverout', 2.48:'m1866/m1866_leverin', 2.92:'rhino357/rhino_inspect_rotate_1', 3.3:'rhino357/rhino_inspect_rotate_2', 3.65:'rhino357/rhino_inspect_rotate_1', 4.02:'m1897/m1897_bolt_in', 4.4:'m1866/m1866_inspect_end'}
        if full:
            C = up(4.6, .6, 1.6); t0, t1 = .6, 1.2; v = {}           # flight: straight ballistic arc, two and a half turns, into the palm
            for i in range(13):
                u = i/12; v[t0+(t1-t0)*u] = port + (C-port)*u + np.array([0, 4*4.6*u*(1-u), 0])
            v.update({1.27: C-(0,.7,0), 1.4: C-(0,.2,0), 1.65: C+(-.8,1.3,2.0), 1.95: C+(-.8,1.3,2.0), 2.12: up(1.2,3,2), 2.22: up(.1,TOP,.9), 2.32: up(.05,1.2,.5), 2.42: up(0,.02,0), L: up(0,.02,0)})
            b['loose_shell'] = {'position': keys({t: p-SH for t, p in v.items()}, False), 'scale': step({0:0, .6:1, 2.45:0, L:0}),
                'rotation': keys({0:R0, .6:R0, 1.2:(-720,62,0), 1.27:(-724,75,0), 1.4:(-720,80,0), 1.65:(-720,40,0), 1.95:(-720,110,0), 2.12:(-706,20,0), 2.22:(-700,0,0), 2.42:(-720,0,0), L:(-720,0,0)}, False)}
            b['chamber_shell'] = {'scale': step({0:1, .6:0, 2.45:1, 2.8:0, L:0})}
            b['lefthand'] = hands('l', {0:LH, .25: hold(C+(2,-6,2)), .6: hold(C+(1,-4.5,1.5)), .95: hold(C+(.2,-1.8,.4)), 1.12: hold(C+(0,-.7,0)), 1.2: hold(C), 1.27: hold(C-(0,.7,0)), 1.4: hold(C-(0,.2,0)), 1.65: hold(C+(-.8,1.3,2.0)), 1.95: hold(C+(-.8,1.3,2.0)),
                2.12: shell_in(up(1.3,3.5,2)), 2.22: shell_in(up(.5,TOP+.5,.9)), 2.32: shell_in(up(.25,TOP+.5,.7)), 2.42: shell_in(up(.7,TOP+.6,.5)), 2.55: shell_in(up(5,3,1.5)), 2.75: AWAY, 4.3: AWAY, 4.65: LH, L: LH})
            snd.update({.58:'m870/m870_inspect_shelleject', 1.14:'m870/m870_inspect_shellcatch', 2.12:'m1897/m1897_reload_shellinsert'})
        else: b['lefthand'] = hands('l', {0:LH, .3:AWAY, 4.3:AWAY, 4.65:LH, L:LH})
        return {'animation_length': L, 'bones': b, 'sound_effects': SND(snd)}
    A['inspect'] = inspect(True); A['inspect_empty'] = inspect(False)
    return A

ALL = {'m1887': m1887}
def dump(g, path): json.dump({'format_version': '1.8.0', 'animations': ALL[g]()}, open(path, 'w'), separators=(',', ':'))
