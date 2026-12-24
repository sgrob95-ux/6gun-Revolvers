"""One-slot akimbo versions: both guns live in one model, each under its own arm (right_a / left_a)."""
import copy, json
import numpy as np
import guns, anims
from view import F
from anims import keys, step, ZERO, CON, CONK, SND
from poses import hand
from view import Scene, sample

X = 3.5                                 # half the distance between the guns
LEFT_3P = 12.5                          # where the left gun rests in third person (first person overrides it)
PARK = .2
# TaCZ shows the flash for 50 ms; follow the recoiling muzzle a frame longer, but stop before the next shot is due
FLASH = {'shoot': .075, 'shoot_fast': .052}

def model(f):
    src = f(); m = copy.copy(src); m.name = src.name + '_akimbo'; m.bones = {}; m.order = []
    kids = lambda n: [n] + [k for c in src.order if src.bones[c].get('parent') == n for k in kids(c)]
    rp = src.bones['root']['pivot']; m.bone('root', None, rp)
    for s, dx in (('right', -X), ('left', LEFT_3P - X)):
        m.bone(s, 'root', (rp[0]+dx, *rp[1:])); m.bone(s+'_a', s, (rp[0]+dx, *rp[1:]))
        for n in kids('gun') + kids(s+'hand'):
            b = copy.deepcopy(src.bones[n]); own = 'hand' in n
            if n == 'muzzle_flash': b['name'] = 'muzzle'
            name = n if own else b['name']+'_'+s[0]; b['name'] = name; p = b.get('parent')
            b['parent'] = s+'_a' if p == 'root' else p if own else p+'_'+s[0]
            b['pivot'] = [round(b['pivot'][0]+dx, 5), *b['pivot'][1:]]
            for c in b['cubes']:
                c['origin'][0] = round(c['origin'][0]+dx, 5)
                if 'pivot' in c: c['pivot'][0] = round(c['pivot'][0]+dx, 5)
            m.bones[name] = b; m.order.append(name)
    mz = src.bones['muzzle_flash']['pivot']; m.bone('muzzle_flash', 'root', (mz[0]-X, *mz[1:]))
    g = src.bones['constraint']['pivot']; m.bone('constraint', 'root', g)
    for n in src.order:
        if n in m.bones or n in kids('root') : continue
        b = copy.deepcopy(src.bones[n]); m.bones[n] = b; m.order.append(n)
        if n == 'thirdperson_hand': b['pivot'][0] -= X
        if n in ('idle_view', 'camera'): b['pivot'] = [0, 13.0, 15.6]
        if n == 'iron_view': b['pivot'] = [0, 12.3, 14.2]
    return m

RH, LH = hand('r', (-.55, 6.5, 2.5), (-.12, -.32, 1)), hand('l', (.55, 6.5, 2.5), (.12, -.32, 1))
def sides(f):
    """Merge per-side bones; f(side, k) with k = 1 for the right gun and -1 for the left (mirrors yaw, roll and x)."""
    return {n: v for s, k in (('r', 1), ('l', -1)) for n, v in f(s, k).items()}
arm = lambda s: {'r': 'right_a', 'l': 'left_a'}[s]
def move(s, k, rot, pos, dt=0.):
    d = dt if s == 'l' else 0.
    f = lambda q, sg: keys({(t + d if t > 0 else 0): tuple(a*b for a, b in zip(v, sg)) for t, v in q.items()})
    return {arm(s): {'rotation': f(rot, (1, k, k)), 'position': f(pos, (k, 1, 1))}}
def lin(q, d=0.): return keys({(t + d if t > 0 else 0): v for t, v in q.items()}, False)
def stp(q, d=0.): return step({(t + d if t > 0 else 0): v for t, v in q.items()})
LAG = .55                                # the left gun reloads this much later, so one of them is nearly always in view

# Both guns are upright, but the hands are held, breathe and kick differently: a pair of identical guns, not a mirror image.
HOLD = {'r': ((0, -1, 0), (0, .1, -1.6)), 'l': ((1, -3, 0), (-.2, -.5, 1.0))}
def statics(cocked, extra):
    T = 6.0; w = 2*np.pi/T; ts = np.linspace(0, T, 13)
    def sway(rot, pos, n, ph, off=0.):
        return {'rotation': keys({float(t): np.add(rot, (.35*np.sin(n*w*t+ph), .25*np.sin(w*t+ph*2), .4*np.sin(n*w*t+1.3*ph))) for t in ts}),
                'position': keys({float(t): (pos[0]+off, pos[1]+.05*np.sin(n*w*t+ph+.8), pos[2]) for t in ts})}
    b = {'root': {'rotation': [0,0,0], 'position': [0,0,0]}, 'right': sway(*HOLD['r'], 2, 0.), 'left': sway(*HOLD['l'], 1, 2.1, 2*X-LEFT_3P),
         'righthand': RH, 'lefthand': LH, 'constraint': CON}
    for s in 'rl':
        b[arm(s)] = {'rotation': [0,0,0], 'position': [0,0,0]}; b['hammer_'+s] = {'rotation': [cocked,0,0]}
        for n in extra: b[n+'_'+s] = ZERO
    return {'loop': True, 'animation_length': T, 'bones': b}

def split(src, s, k, parts, cam=.8):
    """Turn a one-gun shot from anims.py into the same shot on one side."""
    out = {'animation_length': src['animation_length'], 'bones': {}}
    for n, v in src['bones'].items():
        if n == 'root':                       # the off hand kicks a little higher and rolls the other way
            f = lambda ch, m: {t: {'post': [round(q*w, 3) for q, w in zip(p['post'], m)], 'lerp_mode': 'catmullrom'} for t, p in ch.items()}
            out['bones'][arm(s)] = v if s == 'r' else {'rotation': f(v['rotation'], (1.12, -.6, -1.5)), 'position': f(v['position'], (1, 1.2, 1.1))}
        elif n in parts: out['bones'][n+'_'+s] = v
        elif n == 'constraint': out['bones'][n] = v
        elif n == 'camera': out['bones'][n] = {'rotation': {t: {'post': [q['post'][0]*cam, q['post'][1]*k*cam, q['post'][2]*k*cam], 'lerp_mode': 'catmullrom'} for t, q in v['rotation'].items()}}
    if 'sound_effects' in src: out['sound_effects'] = src['sound_effects']
    return out

def peacemaker():
    P = anims.peacemaker(); A = {}; C = -45; parts = ('hammer', 'cylinder', 'trigger')
    A['static_idle'] = statics(C, ('loose_round', 'spent_case'))
    for s, k in (('r', 1), ('l', -1)):
        A['shoot_'+s] = split(P['shoot'], s, k, parts); f = split(P['shoot_fan'], s, k, parts)
        f['bones']['hammer_'+s] = {'rotation': lin({0:(45,0,0), .03:(45,0,0), .085:(0,0,0), .26:(0,0,0)})}; f['bones']['cylinder_'+s] = {'rotation': lin({0:(0,0,0), .03:(0,0,0), .085:(0,0,-60), .26:(0,0,-60)})}
        A['shoot_fast_'+s] = f
    twirl = lambda s, a: {'gun_'+s: {'rotation': lin(a)}}
    A['draw'] = {'animation_length': .66, 'bones': sides(lambda s, k: {**move(s, k, {0:(60,-6,10), .12:(34,-5,9), .26:(-7,-3,5), .36:(-4,1,-2), .56:(0,0,0)}, {0:(-1,-9.5,3), .14:(-.4,-3.4,1.4), .28:(0,.5,0), .4:(0,.1,.1), .56:(0,0,0)}, .1), **twirl(s, {0:(360,0,0), .08:(300,0,0), .4:(0,0,0), .56:(0,0,0)} if s == 'r' else {0:(360,0,0), .18:(300,0,0), .5:(0,0,0), .66:(0,0,0)})}), 'sound_effects': SND({0:'rhino357/rhino_inspect_rotate_1'})}
    A['put_away'] = {'animation_length': .42, 'bones': sides(lambda s, k: {**move(s, k, {0:(0,0,0), .1:(-9,-3,5), .24:(22,-6,10), .42:(64,-8,14)}, {0:(0,0,0), .1:(0,.5,-.2), .26:(-.3,-2.6,1.2), .42:(-1,-10,3)}), **twirl(s, {0:(0,0,0), .05:(0,0,0), .33:(-360,0,0), .42:(-360,0,0)})})}
    LOW = ((9, 4, 8), (-1.3, -2.6, .3)); Z3 = (0, 0, 0)
    def insp(s, k):
        if s == 'r':                          # forward spins, then the left side of the frame
            rot = {0:Z3, .3:(-8,-3,-5), 1.4:(-11,-4,-6), 1.6:(-6,-4,-5), 1.95:(-10,-34,-14), 2.75:(-13,-38,-17), 3.1:LOW[0], 4.25:LOW[0], 4.55:(-2,-1,-1), 4.8:Z3}
            pos = {0:Z3, .3:(.2,1.4,-.6), 1.4:(.3,1.9,-.8), 1.6:(.2,1.4,-.6), 1.95:(1.0,2.2,-1.6), 2.75:(1.1,2.4,-1.7), 3.1:LOW[1], 4.25:LOW[1], 4.55:(0,.15,0), 4.8:Z3}
            spin = {0:Z3, .3:(-8,0,0), .42:(20,0,0), 1.3:(1080,0,0), 1.42:(1092,0,0), 1.55:(1070,0,0), 1.7:(1080,0,0), 4.8:(1080,0,0)}; cyl = {0:Z3, 2.1:Z3, 2.6:(0,0,-360), 4.8:(0,0,-360)}
        else:                                 # starts later, spins backwards, then shows the loading gate
            rot = {0:Z3, .55:(-5,2,3), .75:(-9,-2,4), 1.75:(-7,-3,2), 1.95:LOW[0], 2.8:LOW[0], 3.2:(-14,-30,-20), 4.1:(-17,-35,-24), 4.5:(1.5,1,1), 4.8:Z3}
            pos = {0:Z3, .55:(0,.6,-.3), .75:(.1,1.1,-.5), 1.75:(.1,1.2,-.5), 1.95:LOW[1], 2.8:LOW[1], 3.2:(1.0,2.0,-1.6), 4.1:(1.1,2.3,-1.7), 4.5:(0,-.1,.1), 4.8:Z3}
            spin = {0:Z3, .65:Z3, .75:(-15,0,0), 1.55:(-720,0,0), 1.65:(-730,0,0), 1.75:(-720,0,0), 4.8:(-720,0,0)}; cyl = {0:Z3, 3.35:Z3, 3.95:(0,0,300), 4.8:(0,0,300)}
        return {**move(s, k, rot, pos), **twirl(s, spin), 'cylinder_'+s: {'rotation': lin(cyl)}}
    A['inspect'] = {'animation_length': 4.8, 'bones': sides(insp), 'sound_effects': SND({.1:'rhino357/rhino_inspect_start', .4:'rhino357/rhino_inspect_rotate_1', .8:'rhino357/rhino_inspect_rotate_2', 1.55:'rhino357/rhino_inspect_rotate_end', 2.1:'rhino357/rhino_cylinder_spin', 3.35:'rhino357/rhino_cylinder_spin', 4.45:'rhino357/rhino_inspect_reset'})}
    # tip up and rake the empties out through the gates, drop out of sight to load, spin back up
    D = LAG; half = -14; L = 4.25
    def rl(s, k):
        d = D if s == 'l' else 0; UPR, UPP = (((-46, 20, 14), (1.0, 1.2, -.6)) if s == 'r' else ((-46, 24, 0), (.9, 1.2, -.6)))
        pumps = [.52, .72, .92, 1.12]
        ej = {0:(0,0,0), 3.65:(0,0,0)}; pos = {0:(0,0,-1.2)}; rot = {0:(0,0,0)}; vis = {0:0}
        for t in pumps:
            ej.update({t:(0,0,0), t+.05:(0,0,2.6), t+.12:(0,0,0)}); pos.update({t:(0,0,-1.2), t+.05:(0,0,.7), t+.12:(-1.2*1,.3,2.4), t+.185:(-3.0,-4.0,4.0)}); rot.update({t:(0,0,0), t+.05:(0,0,0), t+.185:(-200,60,0)}); vis.update({t+.01:1, t+.187:0})
        return {**move(s, k, {0:(0,0,0), .14:(-7,3,6), .42:UPR, 1.3:(UPR[0]+3,UPR[1],UPR[2]), 1.62:(24,-6,16), 2.7:(50,-6,12), 2.95:(18,-5,10), 3.17:(-9,-3,5), 3.35:(-2,1,-1.5), 3.5:(1,.2,.4), 3.65:(0,0,0)},
                      {0:(0,0,0), .14:(0,-.2,.2), .42:UPP, 1.3:UPP, 1.62:(-.9,-10.5,2.5), 2.7:(-.8,-10.5,2.5), 2.95:(-.4,-3.6,1.2), 3.17:(0,.6,0), 3.37:(0,.1,.1), 3.65:(0,0,0)}, d),
                **twirl(s, {0:(0,0,0), 2.75:(0,0,0), 3.25:(-360,0,0), 3.65:(-360,0,0)}),
                'hammer_'+s: {'rotation': lin({0:(C,0,0), .2:(C,0,0), .3:(half,0,0), 3.2:(half,0,0), 3.31:(C,0,0), 3.65:(C,0,0)}, d)},
                'gate_'+s: {'rotation': lin({0:(0,0,0), .34:(0,0,0), .44:(0,0,-78), 2.65:(0,0,-78), 2.67:(0,0,0), 3.65:(0,0,0)}, d)},
                'cylinder_'+s: {'rotation': lin({0:(0,0,0), .64:(0,0,0), .71:(0,0,-60), .84:(0,0,-60), .91:(0,0,-120), 1.04:(0,0,-120), 1.11:(0,0,-180), 3.2:(0,0,-180), 3.31:(0,0,-240), 3.65:(0,0,-240)}, d)},
                'ejector_'+s: {'position': lin(ej, d)}, 'spent_case_'+s: {'position': lin(pos, d), 'rotation': lin(rot, d), 'scale': stp(vis, d)}}
    r = {'animation_length': L, 'bones': sides(rl), 'sound_effects': SND({.03:'rhino357/rhino_reload_raise', .3:'rhino357/rhino_cocked', .55:'rhino357/rhino_reload_shell', .8:'rhino357/rhino_reload_shell', 1.1:'rhino357/rhino_reload_shell', 1.5:'rhino357/rhino_reload_shell',
        1.75:'rhino357/rhino_reload_bulletin', 2.0:'rhino357/rhino_reload_bulletin', 2.25:'rhino357/rhino_reload_bulletin', 2.5:'rhino357/rhino_reload_bulletin', 2.75:'rhino357/rhino_reload_bulletin', 2.85:'rhino357/rhino_inspect_rotate_1', 3.3:'rhino357/rhino_cocked', 3.85:'rhino357/rhino_cocked'})}
    A['reload_tactical'] = r; A['reload_empty'] = copy.deepcopy(r); return A

def raging_bull():
    P = anims.raging_bull(); A = {}; parts = ('hammer', 'cylinder', 'trigger')
    A['static_idle'] = statics(0, ('loader',))
    for s, k in (('r', 1), ('l', -1)): A['shoot_'+s] = split(P['shoot'], s, k, parts)
    A['draw'] = {'animation_length': .6, 'bones': sides(lambda s, k: move(s, k, {0:(48,-8,14), .14:(20,-6,10), .27:(-7,-2,4), .38:(1.5,.5,-1), .5:(0,0,0)}, {0:(-1,-9.5,2), .14:(-.4,-2.9,1), .28:(0,.35,.1), .5:(0,0,0)}, .1))}
    A['put_away'] = {'animation_length': .42, 'bones': sides(lambda s, k: move(s, k, {0:(0,0,0), .1:(-5,-2,3), .25:(16,-6,10), .42:(50,-9,16)}, {0:(0,0,0), .1:(0,.25,0), .26:(-.3,-2.6,.9), .42:(-1,-10,2)}))}
    OPEN = 84; Z3 = (0, 0, 0)                                 # both cylinders swing out to the shooter's left, as on the real gun
    LOW = ((9, 4, 8), (-1.3, -2.8, .3))
    def insp(s, k):
        if s == 'r':                          # turned to show the name, cylinder out, spun and flicked shut
            return {**move(s, k, {0:Z3, .35:(-9,-32,-12), .9:(-11,-36,-14), 1.15:(-20,-26,-6), 1.95:(-21,-27,-7), 2.12:(-14,-16,12), 2.3:(-6,-4,2), 2.6:LOW[0], 4.1:LOW[0], 4.4:(-2,-1,-1), 4.7:Z3},
                                 {0:Z3, .35:(1.0,2.0,-1.6), .9:(1.1,2.2,-1.7), 1.15:(.7,2.0,-1.5), 1.95:(.7,2.1,-1.5), 2.12:(.4,1.8,-1), 2.3:(.2,1.0,-.5), 2.6:LOW[1], 4.1:LOW[1], 4.4:(0,.15,0), 4.7:Z3}),
                    'crane_r': {'rotation': lin({0:Z3, 1.05:Z3, 1.2:(0,0,OPEN), 1.98:(0,0,OPEN), 2.08:Z3, 4.7:Z3})}, 'cylinder_r': {'rotation': lin({0:Z3, 1.28:Z3, 1.95:(0,0,-600), 1.99:(0,0,-600), 2.08:(0,0,-720), 4.7:(0,0,-720)})}}
        return {**move(s, k, {0:Z3, .3:LOW[0], 2.15:LOW[0], 2.6:(-12,-30,-16), 3.3:(-14,-35,-20), 3.65:(-34,-12,4), 4.05:(-33,-10,6), 4.4:(1.5,1,-1), 4.7:Z3},
                             {0:Z3, .3:LOW[1], 2.15:LOW[1], 2.6:(1.0,2.0,-1.6), 3.3:(1.1,2.2,-1.7), 3.65:(.2,1.4,-1.2), 4.05:(.2,1.5,-1.2), 4.4:(0,-.1,.1), 4.7:Z3})}
    A['inspect'] = {'animation_length': 4.7, 'bones': sides(insp),
        'sound_effects': SND({.05:'rhino357/rhino_inspect_start', 1.05:'rhino357/rhino_reload_cylinder_turn', 1.3:'rhino357/rhino_cylinder_spin', 2.03:'rhino357/rhino_reload_cylinder_close', 2.3:'rhino357/rhino_inspect_rotate_1', 3.4:'rhino357/rhino_inspect_rotate_2', 4.4:'rhino357/rhino_inspect_reset'})}
    # crack both open, dump twelve cases, drop out of sight to load, snap both shut with the wrists
    D = LAG; F6 = ['fresh%d' % i for i in range(1, 7)]
    def rl(s, k):
        d = D if s == 'l' else 0; UP = (-60, 6, 12) if s == 'r' else (-58, 18, 2)
        b = {**move(s, k, {0:(0,0,0), .15:(-9,3,6), .5:UP, .95:UP, 1.3:(20,-4,10), 2.25:(44,-6,10), 2.5:(4,-6,-16), 2.67:(-9,-3,16), 2.85:(-3,-1,-3), 3.05:(1.2,.3,.6), 3.3:(0,0,0)},
                         {0:(0,0,0), .15:(0,-.2,.2), .5:(-.6,1.0,-.8), .95:(-.6,1.0,-.8), 1.3:(-.9,-10.5,2), 2.25:(-.8,-10.5,2), 2.5:(-.3,-.6,.4), 2.67:(0,.9,-.4), 2.87:(0,.1,.1), 3.3:(0,0,0)}, d),
             'latch_'+s: {'position': lin({0:(0,0,0), .2:(0,0,0), .26:(0,0,-.2), .4:(0,0,0), 3.3:(0,0,0)}, d)},
             'crane_'+s: {'rotation': lin({0:(0,0,0), .26:(0,0,0), .42:(0,0,88), .5:(0,0,OPEN), 2.57:(0,0,OPEN), 2.67:(0,0,0), 3.3:(0,0,0)}, d)},
             'ejector_'+s: {'position': lin({0:(0,0,0), .62:(0,0,0), .68:(0,0,1.15), .8:(0,0,1.15), .9:(0,0,0), 3.3:(0,0,0)}, d)},
             'cases_'+s: {'position': lin({0:(0,0,0), .62:(0,0,0), .68:(0,0,1.3), .73:(0,0,1.9), 1.0:(-6.5,-1.0,8), 1.02:(0,0,0), 3.3:(0,0,0)}, d), 'scale': stp({0:1, 1.0:0, 2.0:1, 3.3:1}, d)},
             'loader_'+s: ZERO}
        for i in range(1, 7): b[f'case{i}_head_{s}'] = {'scale': stp({0:0, 2.0:1, 3.3:1}, d)}
        return b
    r = {'animation_length': 3.9, 'bones': sides(rl), 'sound_effects': SND({.03:'rhino357/rhino_reload_raise', .27:'rhino357/rhino_reload_cylinder_turn', .64:'rhino357/rhino_reload_eject', .82:'rhino357/rhino_reload_cylinder_turn', 1.19:'rhino357/rhino_reload_eject', 1.6:'rhino357/rhino_reload_bulletin', 2.2:'rhino357/rhino_reload_bulletin', 2.63:'rhino357/rhino_reload_cylinder_close', 3.18:'rhino357/rhino_reload_cylinder_close', 3.5:'rhino357/rhino_reload_reset'})}
    A['reload_tactical'] = r; A['reload_empty'] = copy.deepcopy(r); return A

ALL = {'peacemaker': peacemaker, 'raging_bull': raging_bull}
def dump(g, geo, tex, path):
    """TaCZ starts the flash and the bullet trail at one muzzle marker, and reads it again when the server's bullet
    arrives. side_r / side_l therefore keep the marker on the gun that fired for PARK seconds, then
    move it to the other gun, which fires next: a bullet that arrives within the same frame is then right as well."""
    A = ALL[g](); sc = Scene(geo, tex); base = (A['static_idle'], 0, False); at = lambda L, n: sc.mats(L)[n][1]; home = at([], 'muzzle_flash')
    for s in 'rl':
        rest = at([base], 'muzzle_'+s); here, there = (rest-home)*F, (at([base], 'muzzle_'+('l' if s == 'r' else 'r'))-home)*F
        A['side_'+s] = {'animation_length': PARK+.05, 'bones': {'muzzle_flash': {'position': keys({0:here, PARK:here, PARK+.001:there, PARK+.05:there}, False)}}}
        for n in [n for n in A if n.startswith('shoot') and n.endswith('_'+s)]:
            a = A[n]; end = FLASH[n[:-2]]
            q = {t: (at([base, (a, t, True)], 'muzzle_'+s) - rest)*F for t in (0., .012, .025, .037, .05, end-.001)}
            q[end] = (0, 0, 0); q[a['animation_length']] = (0, 0, 0); a['bones']['muzzle_flash'] = {'position': keys(q, False)}
    for n, a in A.items():
        for b in a['bones']: assert b in sc.b, (g, n, b)
    json.dump({'format_version': '1.8.0', 'animations': A}, open(path, 'w'), separators=(',', ':'))

def player_pose(path):
    """Third person: both arms level and side by side (used when the Player Animator mod is installed)."""
    def arms(rot, L=.5, loop=True):
        f = lambda sx: {'rotation': keys({t: (v, 0, 0) for t, v in rot.items()}), 'position': {'0.0': [2.25*sx, -1.5, 0]}}
        a = {'animation_length': L, 'bones': {'right_arm': f(1), 'left_arm': f(-1)}}
        if loop: a['loop'] = True
        return a
    fire = {0:-90, .05:-102, .15:-96, .3:-90}; P = {}
    for n in ('hold', 'walk', 'aim', 'crouch_walk'): P[n+'_upper'] = arms({0:-90, 1:-88.5, 2:-90}, 2)
    P['run_upper'] = arms({0:-62, .3:-70, .6:-62}, .6); P['reload_upper'] = arms({0:-90, .4:-118, .8:-115, 1.4:-45, 2.6:-45, 3.2:-94, 3.6:-90}, 3.6, False)
    P['normal_fire_upper'] = P['aim_fire_upper'] = arms(fire, .3, False)
    for n in ('lie', 'lie_aim', 'lie_move'): P[n] = arms({0:-175}, .5)
    for n in ('lie_normal_fire', 'lie_aim_fire', 'lie_reload'): P[n] = arms({0:-175, .15:-180, .3:-175}, .3, False)
    json.dump({'format_version': '1.8.0', 'animations': P}, open(path, 'w'), separators=(',', ':'))
