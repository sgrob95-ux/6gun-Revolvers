"""The akimbo pair in one slot: both guns live in one model, each under its own arm (right_a / left_a)."""
import copy, json
import numpy as np
import guns, anims
from view import F
from anims import keys, step, ZERO, CON, SND, COCK, TURN, Z3, CASES
from poses import hand
from view import Scene, sample

X = 5.4                                 # half the distance between the guns
LEFT_3P = 11.5                          # where the left gun rests in third person (first person overrides it)
PARK = .2
# TaCZ shows the flash for 50 ms; follow the recoiling muzzle a frame longer, but stop before the next shot is due
FLASH = .075

def model():
    src = guns.mag2500(); m = copy.copy(src); m.name = src.name + '_akimbo'; m.bones = {}; m.order = []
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
        if n in ('idle_view', 'camera'): b['pivot'] = [0, 16.7, 18.6]
        if n == 'iron_view': b['pivot'] = [0, 16.1, 17.0]
    return m

RH, LH = hand('r', (-.75, 6.4, 3.5), (-.12, -.32, 1)), hand('l', (.75, 6.4, 3.5), (.12, -.32, 1))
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
LAG = .8                                # the left gun reloads this much later, so one of them is nearly always in view

# Both guns are upright, but the hands are held, breathe and kick differently: a pair of identical guns, not a mirror image.
HOLD = {'r': ((0, -1, 0), (0, .1, -1.6)), 'l': ((1, -3, 0), (-.2, -.2, .1))}
def statics():
    T = 6.0; w = 2*np.pi/T; ts = np.linspace(0, T, 13)
    def sway(rot, pos, n, ph, off=0.):
        return {'rotation': keys({float(t): np.add(rot, (.35*np.sin(n*w*t+ph), .25*np.sin(w*t+ph*2), .4*np.sin(n*w*t+1.3*ph))) for t in ts}),
                'position': keys({float(t): (pos[0]+off, pos[1]+.05*np.sin(n*w*t+ph+.8), pos[2]) for t in ts})}
    b = {'root': {'rotation': [0,0,0], 'position': [0,0,0]}, 'right': sway(*HOLD['r'], 2, 0.), 'left': sway(*HOLD['l'], 1, 2.1, 2*X-LEFT_3P),
         'righthand': RH, 'lefthand': LH, 'constraint': CON}
    for s in 'rl':
        b[arm(s)] = {'rotation': [0,0,0], 'position': [0,0,0]}; b['hammer_'+s] = {'rotation': [COCK,0,0]}; b['loader_'+s] = ZERO
    return {'loop': True, 'animation_length': T, 'bones': b}

def split(src, s, k, parts, cam=.8, kick=.85):
    """Turn a one-gun shot from anims.py into the same shot on one side."""
    out = {'animation_length': src['animation_length'], 'bones': {}}
    for n, v in src['bones'].items():
        if n == 'root':                       # the off hand kicks a little higher and rolls the other way
            f = lambda ch, m: {t: {'post': [round(q*w, 3) for q, w in zip(p['post'], m)], 'lerp_mode': 'catmullrom'} for t, p in ch.items()}
            out['bones'][arm(s)] = {'rotation': f(v['rotation'], (kick, 1, 1)), 'position': v['position']} if s == 'r' else {'rotation': f(v['rotation'], (1.1*kick, -.6, -1.5)), 'position': f(v['position'], (1, 1.2, 1.1))}
        elif n in parts: out['bones'][n+'_'+s] = v
        elif n == 'constraint': out['bones'][n] = v
        elif n == 'camera': out['bones'][n] = {'rotation': {t: {'post': [q['post'][0]*cam, q['post'][1]*k*cam, q['post'][2]*k*cam], 'lerp_mode': 'catmullrom'} for t, q in v['rotation'].items()}}
    if 'sound_effects' in src: out['sound_effects'] = src['sound_effects']
    return out

def pair():
    P = anims.mag2500(); A = {'static_idle': statics()}; half = -14
    for s, k in (('r', 1), ('l', -1)): A['shoot_'+s] = split(P['shoot'], s, k, ('hammer', 'cylinder', 'trigger'))
    A['draw'] = {'animation_length': .75, 'bones': sides(lambda s, k: move(s, k, {0:(52,-8,14), .2:(24,-6,10), .38:(-7,-2,4), .5:(1.5,.5,-1), .64:Z3}, {0:(-1,-13,2), .2:(-.4,-4.4,1), .38:(0,.4,.1), .52:(0,-.1,0), .64:Z3}, .1))}
    A['put_away'] = {'animation_length': .6, 'bones': sides(lambda s, k: move(s, k, {0:Z3, .14:(-5,-2,3), .36:(18,-6,10), .6:(54,-9,16)}, {0:Z3, .14:(0,.3,0), .36:(-.3,-4.2,.9), .6:(-1,-14,2)}))}
    OPEN = 84; LOW = ((12, 4, 8), (-1.6, -5.5, .3))          # both cylinders swing out to the shooter's left, as on the single gun
    def insp(s, k):
        if s == 'r':                          # turned to show the name, cylinder out, spun and flicked shut
            return {**move(s, k, {0:Z3, .45:(-8,-30,-12), 1.15:(-10,-34,-14), 1.5:(-20,-24,-6), 2.5:(-21,-25,-7), 2.72:(-14,-16,12), 2.95:(-6,-4,2), 3.3:LOW[0], 4.9:LOW[0], 5.25:(-2,-1,-1), 5.6:Z3},
                                 {0:Z3, .45:(1.2,.8,-3.4), 1.15:(1.3,1.0,-3.5), 1.5:(1.2,.6,-3.0), 2.5:(1.2,.7,-3.0), 2.72:(.8,.6,-2), 2.95:(.4,.4,-1), 3.3:LOW[1], 4.9:LOW[1], 5.25:(0,.2,0), 5.6:Z3}),
                    'hammer_r': {'rotation': lin({0:(COCK,0,0), 1.2:(COCK,0,0), 1.3:Z3, 5.2:Z3, 5.32:(COCK,0,0), 5.6:(COCK,0,0)})},
                    'crane_r': {'rotation': lin({0:Z3, 1.4:Z3, 1.6:(0,0,87), 1.68:(0,0,OPEN), 2.54:(0,0,OPEN), 2.68:Z3, 5.6:Z3})}, 'cylinder_r': {'rotation': lin({0:Z3, 1.7:Z3, 2.0:(0,0,-360), 2.5:(0,0,-720), 5.6:(0,0,-720)})}}
        return {**move(s, k, {0:Z3, .35:LOW[0], 2.8:LOW[0], 3.3:(-10,-30,-14), 4.0:(-12,-34,-18), 4.4:(-32,-10,4), 4.85:(-31,-8,6), 5.25:(1.5,1,-1), 5.6:Z3},
                             {0:Z3, .35:LOW[1], 2.8:LOW[1], 3.3:(1.2,.8,-3.4), 4.0:(1.3,1.0,-3.5), 4.4:(.2,.8,-2.4), 4.85:(.2,.9,-2.4), 5.25:(0,-.1,.1), 5.6:Z3})}
    A['inspect'] = {'animation_length': 5.6, 'bones': sides(insp), 'sound_effects': SND({.05: 'inspect_mvt1', .45: 'inspect_mvt2', 1.4: 'reload_cylinder_off', 1.7: 'inspect_rotate_1', 2.6: 'reload_cylinder_turn', 3.0: 'inspect_mvt3', 5.22: 'cocked', 5.35: 'inspect_end'})}
    # crack both open, throw ten cases out, drop out of sight to load, snap both shut with the wrists and cock them
    E = 4.1
    def rl(s, k):
        d = LAG if s == 'l' else 0; UP = (-58, 6, 12) if s == 'r' else (-56, 16, 2); n = lambda *o: tuple(np.add(UP, o))
        b = {**move(s, k, {0:Z3, .2:(-9,3,6), .65:UP, .9:n(5,0,1), 1.02:n(-2,0,0), 1.25:UP, 1.65:(20,-4,10), 2.75:(46,-6,10), 3.05:(6,-6,-16), 3.27:(-10,-3,16), 3.5:(-3,-1,-3), 3.75:(1.2,.3,.6), E:Z3},
                         {0:Z3, .2:(0,-.2,.2), .65:(-.6,-.1,-3.8), .9:(-.6,-.6,-3.8), 1.25:(-.6,-.1,-3.8), 1.65:(-.9,-14,1), 2.75:(-.8,-15,1), 3.05:(-.3,-1.4,.2), 3.27:(0,.7,-.4), 3.52:(0,.1,.1), E:Z3}, d),
             'hammer_'+s: {'rotation': lin({0:(COCK,0,0), .12:(COCK,0,0), .22:(half,0,0), 3.45:(half,0,0), 3.58:(COCK,0,0), E:(COCK,0,0)}, d)},
             'latch_'+s: {'position': lin({0:Z3, .26:Z3, .32:(0,0,-.25), .5:Z3, E:Z3}, d)},
             'crane_'+s: {'rotation': lin({0:Z3, .34:Z3, .54:(0,0,88), .64:(0,0,OPEN), 3.13:(0,0,OPEN), 3.27:Z3, E:Z3}, d)},
             'cylinder_'+s: {'rotation': lin({0:Z3, 3.27:Z3, 3.43:(0,0,-TURN), E:(0,0,-TURN)}, d)},
             'ejector_'+s: {'position': lin({0:Z3, .82:Z3, .92:(0,0,2.5), 1.05:(0,0,2.5), 1.16:Z3, E:Z3}, d)},
             'cases_'+s: {'position': lin({0:Z3, .82:Z3, .92:(0,0,2.7), 1.02:(0,0,5.2), 1.4:(-9,-2.5,17), 1.41:Z3, E:Z3}, d), 'scale': stp({0:1, 1.4:0, 2.4:1, E:1}, d)}, 'loader_'+s: ZERO}
        for i, c in enumerate(CASES):
            a = np.radians(TURN*i); b[c+'_'+s] = {'position': lin({0:Z3, 1.02:Z3, 1.4:(1.8*np.sin(a), 1.8*np.cos(a), .6*i), 1.41:Z3, E:Z3}, d), 'rotation': lin({0:Z3, 1.02:Z3, 1.4:(40-25*i, 30*(i%2)-15, 0), 1.41:Z3, E:Z3}, d)}
            b[f'{c}_head_{s}'] = {'scale': stp({0:0, 2.4:1, E:1}, d)}
        return b
    r = {'animation_length': E+LAG, 'bones': sides(rl), 'sound_effects': SND({.05: 'inspect_mvt1', .34: 'reload_cylinder_off', .84: 'reload_bullet_eject', .34+LAG: 'reload_cylinder_off', .84+LAG: 'reload_bullet_eject', 1.6: 'reload_shell', 2.25: 'reload_bullet_in', 2.3+LAG: 'reload_bullet_in', 3.17: 'reload_cylinder_turn', 3.45: 'cocked', 3.17+LAG: 'reload_cylinder_turn', 3.45+LAG: 'cocked', 4.5: 'reload_end'})}
    A['reload_tactical'] = r; A['reload_empty'] = copy.deepcopy(r); return A

def dump(geo, tex, path):
    """TaCZ starts the flash and the bullet trail at one muzzle marker, and reads it again when the server's bullet
    arrives. side_r / side_l therefore keep the marker on the gun that fired for PARK seconds, then
    move it to the other gun, which fires next: a bullet that arrives within the same frame is then right as well."""
    A = pair(); sc = Scene(geo, tex); base = (A['static_idle'], 0, False); at = lambda L, n: sc.mats(L)[n][1]; home = at([], 'muzzle_flash')
    for s in 'rl':
        rest = at([base], 'muzzle_'+s); here, there = (rest-home)*F, (at([base], 'muzzle_'+('l' if s == 'r' else 'r'))-home)*F
        A['side_'+s] = {'animation_length': PARK+.05, 'bones': {'muzzle_flash': {'position': keys({0:here, PARK:here, PARK+.001:there, PARK+.05:there}, False)}}}
        for n in [n for n in A if n.startswith('shoot') and n.endswith('_'+s)]:
            a = A[n]; end = FLASH
            q = {t: (at([base, (a, t, True)], 'muzzle_'+s) - rest)*F for t in (0., .012, .025, .037, .05, end-.001)}
            q[end] = (0, 0, 0); q[a['animation_length']] = (0, 0, 0); a['bones']['muzzle_flash'] = {'position': keys(q, False)}
    for n, a in A.items():
        for b in a['bones']: assert b in sc.b, (n, b)
    json.dump({'format_version': '1.8.0', 'animations': A}, open(path, 'w'), separators=(',', ':'))
