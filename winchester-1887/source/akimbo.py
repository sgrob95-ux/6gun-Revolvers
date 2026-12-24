"""One-slot akimbo version: both guns live in one model, each under its own arm (right_a / left_a)."""
import copy, json, sys
import numpy as np
import guns, anims
from anims import keys, step, hands, spin, onroot, ZERO, CON, SND, OPEN, S8
from guns import SH
from poses import hand
from view import F, Scene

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
    for s in 'rl': b.update({ARM[s]: z, HAND[s]: GRIP[s], 'gun_'+s: z, 'lever_'+s: {'rotation': [0]*3}, 'loose_shell_'+s: ZERO, 'chamber_shell_'+s: ZERO})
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

    # ---- reload: one gun dips to the belt for a shell and spins back up while the other goes down for its own
    UP, UPP = (-5, -2, -2), (-.2, .5, -1.4); DN, DNP = (34, -6, 8), (-.8, -12.5, 2.5)
    z = {'loose_shell_r': ZERO, 'loose_shell_l': ZERO}
    def down(s, k, L, t0, grip=False):                              # ready -> belt, lever falls open on the way
        t = lambda u: t0 + (L-t0)*u; a, b = (Z3, Z3) if grip else (UP, UPP)
        return {**move(s, k, {0:a, **({t0:a} if t0 else {}), t(.25):(-9,-2,-1), t(.8):DN, L:DN}, {0:b, **({t0:b} if t0 else {}), t(.25):(b[0],b[1]+.4,b[2]), t(.8):(DNP[0],DNP[1]+1,DNP[2]), L:DNP}), **track(s, L, {0:0, L:0}, {0:0, t(.3):0, t(.75):OPEN, L:OPEN}),
                **(grab(s, {0:GRIP[s], t0:GRIP[s], t(.45):LOOP[s], L:LOOP[s]}) if grip else {HAND[s]: LOOP[s]}), 'chamber_shell_'+s: ZERO}
    L = .5
    def rise(s, k):                                                 # belt -> ready with the shell already in the breech; the spin slams it shut
        return {**move(s, k, {0:DN, .06:DN, .2:(-2,-6,-6), .34:(0,-7,-8), .43:(1,-2,-2), L:UP}, {0:DNP, .06:(DNP[0],DNP[1]+1,DNP[2]), .17:(-1.2,-1.5,-1.5), .32:(-1.8,1.5,-3.6), .43:(-.6,.1,-1.2), L:UPP}),
                **track(s, L, {0:0, .13:0, .2:20, .405:342, .45:366, L:360}, {0:OPEN, .38:OPEN, .44:0, L:0}), HAND[s]: LOOP[s], 'chamber_shell_'+s: {'scale': step({0:1, .46:0, L:0})}}
    I = .5
    A['reload_intro'] = {'animation_length': I, 'bones': {**down('r', 1, I, .2, True), **move('l', -1, {0:Z3, .2:Z3, .4:UP, I:UP}, {0:Z3, .2:Z3, .4:UPP, I:UPP}), **track('l', I, {0:0, I:0}, {0:0, I:0}), **grab('l', {0:GRIP['l'], .2:GRIP['l'], .4:LOOP['l'], I:LOOP['l']}), 'chamber_shell_l': ZERO, **z}, 'sound_effects': SND({.1:'m1866/m1866_reload_start'})}
    E = .42
    for s, k, o in (('r', 1, 'l'), ('l', -1, 'r')):
        A['reload_loop_'+s] = {'animation_length': L, 'bones': {**rise(s, k), **down(o, -k, L, 0), **z}, 'sound_effects': SND({0:'m870/m870_reload_loop_shellin_01', .14:'rhino357/rhino_inspect_rotate_1', .36:'m1897/m1897_bolt_in'})}
        A['reload_last_'+s] = {'animation_length': L, 'bones': {**rise(s, k), **move(o, -k, {0:UP, L:UP}, {0:UPP, L:UPP}), **track(o, L, {0:0, L:0}, {0:0, L:0}), HAND[o]: LOOP[o], 'chamber_shell_'+o: ZERO, **z}, 'sound_effects': A['reload_loop_'+s]['sound_effects']}
        # the gun that just spun settles, the other one comes back from the belt
        A['reload_end_'+s] = {'animation_length': E, 'bones': {**move(s, k, {0:UP, .2:(1,.4,.4), E:Z3}, {0:UPP, .2:(0,-.1,.1), E:Z3}), **track(s, E, {0:0, E:0}, {0:0, E:0}), **grab(s, {0:LOOP[s], .18:GRIP[s], E:GRIP[s]}),
            **move(o, -k, {0:DN, .22:(-4,-3,2), .34:(1,0,0), E:Z3}, {0:DNP, .2:(-.2,-.8,0), .3:(0,.3,.1), E:Z3}), **track(o, E, {0:0, E:0}, {0:OPEN, .12:OPEN, .24:0, E:0}), **grab(o, {0:LOOP[o], .24:LOOP[o], .38:GRIP[o], E:GRIP[o]}), 'chamber_shell_r': ZERO, 'chamber_shell_l': ZERO, **z},
            'sound_effects': SND({0:'m1866/m1866_reload_end', .15:'m1866/m1866_leverin'})}

    A['reload_end'] = {'animation_length': E, 'bones': {**sides(lambda s, k: {**move(s, k, {0:UP, .2:(1,.4,.4), E:Z3}, {0:UPP, .2:(0,-.1,.1), E:Z3}), **track(s, E, {0:0, E:0}, {0:0, E:0}), **grab(s, {0:LOOP[s], .18:GRIP[s], E:GRIP[s]}), 'chamber_shell_'+s: ZERO}), **z}, 'sound_effects': SND({0:'m1866/m1866_reload_end'})}

    # ---- inspect: no hand is free, so each gun tosses its own shell and catches it in the open breech, then twirls
    T = 5.8; LOW, LOWP = (12, -4, 6), (-1.2, -3.6, .4); port = onroot(SH, 0, OPEN)
    def look(full):
        def one(s, k):
            d = 0 if s == 'r' else 2.35; t = lambda x: x + d; n = 2 if s == 'r' else 3; W = .42*n; e = 1.5 + W
            pre = {0:Z3} if s == 'r' else {0:Z3, .3:LOW, 2.2:LOW}; prp = {0:Z3} if s == 'r' else {0:Z3, .3:LOWP, 2.2:LOWP}
            post = {t(e+.35):LOW, 5.2:LOW, 5.6:(-1.5,0,-.5), T:Z3} if s == 'r' else {5.6:(1,.3,0), T:Z3}; psp = {t(e+.35):LOWP, 5.2:LOWP, 5.6:(0,.15,0), T:Z3} if s == 'r' else {5.6:(0,-.1,.1), T:Z3}
            HI, HIP = (-6, 6, 12), (.6, .6, -2.6); SP, SPP = (-4, -5, -4), (-1.0, 1.2, -4.0)
            b = {**move(s, k, {**pre, t(.35):HI, t(.5):(-3,6,12), t(.6):(-11,6,13), t(.85):HI, t(1.12):(-7,6,12), t(1.22):(-3,6,11), t(1.42):SP, t(1.42+W):SP, t(e+.06):(-7,-3,-2), **post},
                                 {**prp, t(.35):HIP, t(.5):(.6,.3,-2.6), t(.6):(.6,1.0,-2.7), t(.85):HIP, t(1.12):(.6,.8,-2.6), t(1.22):(.6,.1,-2.5), t(1.42):SPP, t(1.42+W):SPP, t(e+.06):(-.7,.7,-3.2), **psp}),
                 **track(s, T, {0:0, t(1.42):0, t(1.5):-10, t(1.6):25, t(1.4+W):360*n-16, t(1.47+W):360*n+8, t(1.55+W):360*n, T:360*n}, {0:0, t(.5):0, t(.58):OPEN, t(1.2):OPEN, t(1.29):0, t(1.52):0, t(1.6):-26, t(1.36+W):-26, t(1.44+W):0, T:0}),
                 **grab(s, {0:GRIP[s], t(.25):GRIP[s], t(.45):LOOP[s], t(e+.1):LOOP[s], t(e+.35):GRIP[s], T:GRIP[s]}), 'chamber_shell_'+s: ZERO, 'loose_shell_'+s: ZERO}
            if full:
                a, c = t(.58), t(1.16); H_ = 5.2 if s == 'r' else 4.4; v = {a+(c-a)*i/12: port-SH+(0, 4*H_*(i/12)*(1-i/12), 0) for i in range(13)}
                b['chamber_shell_'+s] = {'scale': step({0:0, t(.45):1, a:0, c:1, t(1.34):0, T:0})}
                b['loose_shell_'+s] = {'position': keys({0:port-SH, **v, T:port-SH}, False), 'rotation': keys({0:Z3, a:Z3, c:(-720 if s == 'r' else -360,0,0), T:(-720 if s == 'r' else -360,0,0)}, False), 'scale': step({0:0, a:1, c:0, T:0})}
            return b
        snd = {0:'m1866/m1866_inspect_start', 5.45:'m1866/m1866_inspect_end'}
        for d, w in ((0, .84), (2.35, 1.26)):
            snd.update({d+.48:'m1866/m1866_leverout', d+1.17:'m1866/m1866_leverin', d+1.5:'rhino357/rhino_inspect_rotate_1', d+1.92:'rhino357/rhino_inspect_rotate_2', d+1.36+w:'m1897/m1897_bolt_in'})
            if full: snd.update({d+.57:'m870/m870_inspect_shelleject', d+1.02:'m870/m870_inspect_shellcatch'})
        return {'animation_length': T, 'bones': sides(one), 'sound_effects': SND(snd)}
    A['inspect'] = look(True); A['inspect_empty'] = look(False)
    return A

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
