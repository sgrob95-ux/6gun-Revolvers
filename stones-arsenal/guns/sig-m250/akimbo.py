"""One-slot akimbo M250s: two whole guns in one model, each on its own arm. The right gun keeps the plain bone
names (TaCZ hangs attachments on those); every bone of the left gun ends in _l and is filled in by the mod."""
import copy, json
import guns, anims
from akit import *
from anims import advance, BOLT, FOLD, legs
from view import Scene, sample

X = 7.2                                 # half the distance between the guns
LEFT_3P = 15.0                          # where the left gun rests in third person (first person overrides it)
PARK = .2; FLASH = .045
DROP = (0, -3.4, 0)
def nm(n, s):
    if s == 'r' or 'hand' in n and n != 'handguard': return n
    if n == 'shell': return 'shell_1'
    return n[:-12]+'_l_illuminated' if n.endswith('_illuminated') else n+'_l'

def model(creative=False):
    src = guns.m250(creative); m = copy.copy(src); m.name = src.name+'_akimbo'; m.bones = {}; m.order = []
    kids = lambda n: [n] + [k for c in src.order if src.bones[c].get('parent') == n for k in kids(c)]
    rp = src.bones['root']['pivot']; m.bone('root', None, rp)
    for s, dx in (('r', -X), ('l', LEFT_3P-X)):
        side = {'r': 'right', 'l': 'left'}[s]
        m.bone(side, 'root', (rp[0]+dx, *rp[1:])); m.bone(side+'_a', side, (rp[0]+dx, *rp[1:]))
        for n in kids('gun') + kids(side+'hand'):
            b = copy.deepcopy(src.bones[n]); name = 'muzzle_'+s if n == 'muzzle_flash' else nm(n, s); p = b.get('parent'); b['name'] = name
            b['parent'] = side+'_a' if p == 'root' else nm(p, s)
            b['pivot'] = [round(b['pivot'][0]+dx, 5), *b['pivot'][1:]]
            for c in b['cubes']:
                c['origin'][0] = round(c['origin'][0]+dx, 5)
                if 'pivot' in c: c['pivot'][0] = round(c['pivot'][0]+dx, 5)
            m.bones[name] = b; m.order.append(name)
    mz = src.bones['muzzle_flash']['pivot']; m.bone('muzzle_flash', 'root', (mz[0]-X, *mz[1:])); m.bone('constraint', 'root', src.bones['constraint']['pivot'])
    for n in src.order:
        if n in m.bones or n in kids('root'): continue
        b = copy.deepcopy(src.bones[n]); m.bones[n] = b; m.order.append(n)
        if n == 'thirdperson_hand': b['pivot'][0] -= X
        if n in ('idle_view', 'camera'): b['pivot'] = [0, 13.6, 17.0]
        if n == 'iron_view': b['pivot'] = [0, 12.9, 15.5]
        if n.startswith('refit') and n != 'refit_view': b['pivot'][0] -= X
    return m

RH, LH = hand('r', (-.55, 4.7, 5.5), (-.12, -.5, 1)), hand('l', (.55, 4.7, 5.5), (.12, -.5, 1)); Z3 = (0, 0, 0)
arm = lambda s: {'r': 'right_a', 'l': 'left_a'}[s]
def move(s, rot, pos, d=0.):            # k mirrors yaw, roll and x so both guns lean inwards; everything else differs in time and size
    k = 1 if s == 'r' else -1; f = lambda q, sg: keys({(t+d if t > 0 else 0): tuple(a*b for a, b in zip(v, sg)) for t, v in q.items()})
    return {arm(s): {'rotation': f(rot, (1, k, k)), 'position': f(pos, (k, 1, 1))}}
lin = lambda q, d=0.: keys({(t+d if t > 0 else 0): v for t, v in q.items()}, False)
stp = lambda q, d=0.: step({(t+d if t > 0 else 0): v for t, v in q.items()})
HOLD = {'r': ((0, -1.5, -3), DROP), 'l': ((-1.5, 2.5, 5), (.3, DROP[1]-.35, -1.5))}
LAG = .6

def build():
    A = {}; T = 6.0; w = 2*np.pi/T; ts = np.linspace(0, T, 13)
    def sway(rot, pos, n, ph, off=0.):
        return {'rotation': keys({float(t): np.add(rot, (.35*np.sin(n*w*t+ph), .25*np.sin(w*t+ph*2), .4*np.sin(n*w*t+1.3*ph))) for t in ts}),
                'position': keys({float(t): (pos[0]+off, pos[1]+.06*np.sin(n*w*t+ph+.8), pos[2]) for t in ts})}
    b = {'root': {'rotation': [0,0,0], 'position': [0,0,0]}, 'right': sway(*HOLD['r'], 2, 0.), 'left': sway(*HOLD['l'], 1, 2.1, 2*X-LEFT_3P), 'righthand': RH, 'lefthand': LH, 'constraint': CON}
    for s in 'rl':
        b[arm(s)] = {'rotation': [0,0,0], 'position': [0,0,0]}; b[nm('feed_door', s)] = {'rotation': [0,0,0]}
        for n, v in legs(FOLD).items(): b[nm(n, s)] = v
    A['static_idle'] = {'loop': True, 'animation_length': T, 'bones': b}; one = anims.build()
    def shot(src, s):
        out = {'animation_length': src['animation_length'], 'bones': {}}
        for n, v in src['bones'].items():
            if n == 'root':
                f = lambda ch, m: {t: {'post': [round(q*x, 3) for q, x in zip(p['post'], m)], 'lerp_mode': 'catmullrom'} for t, p in ch.items()}
                out['bones'][arm(s)] = v if s == 'r' else {'rotation': f(v['rotation'], (1.12, -.7, -1.4)), 'position': f(v['position'], (1, 1.2, 1.1))}
            elif n in ('constraint', 'camera'): out['bones'][n] = v
            else: out['bones'][nm(n, s)] = v
        return out
    for s in 'rl': A['shoot_'+s] = shot(one['shoot'], s); A['shoot_calm_'+s] = shot(one['shoot_calm'], s)
    S = lambda n: 'm249/m249_'+n
    both = lambda f: {n: v for s in 'rl' for n, v in f(s).items()}
    A['draw'] = {'animation_length': 1.1, 'bones': both(lambda s: move(s, {0:(46,-8,14), .28:(20,-6,10), .5:(-6,-2,4), .68:(1.5,.5,-1), .95:Z3}, {0:(-1.5,-13,3), .28:(-.6,-4,1.4), .5:(0,.5,-.1), .7:(0,-.15,.1), .95:Z3}, .14 if s == 'l' else 0)), 'sound_effects': SND({0: S('draw'), .3: S('draw')})}
    A['put_away'] = {'animation_length': .6, 'bones': both(lambda s: move(s, {0:Z3, .12:(-4,-2,3), .35:(18,-6,10), .6:(46,-9,16)}, {0:Z3, .12:(0,.3,0), .35:(-.4,-4,1.4), .6:(-1.5,-14,3)})), 'sound_effects': SND({0: S('put_away')})}
    # reload: tip each gun up, let the door and the empty box fall, dip out of sight to load, come back up and slap the door shut
    def rl(s):
        d = LAG if s == 'l' else 0; UP = (-26, -12, 26) if s == 'r' else (-22, 14, -18); E = 4.6
        m = move(s, {0:Z3, .16:(4,2,-4), .5:UP, 1.25:(UP[0]-3, UP[1], UP[2]), 1.7:(26,-6,12), 3.2:(44,-6,10), 3.5:(6,-5,-14), 3.68:(-8,-3,12), 3.86:(-2,-1,-3), 4.05:(1,.3,.6), 4.3:Z3},
                    {0:Z3, .16:(0,-.3,.2), .5:(-.8,2.6,-2), 1.25:(-.8,2.9,-2), 1.7:(-1.2,-13,2), 3.2:(-1,-14,2), 3.5:(-.3,-1,.4), 3.68:(0,.9,-.4), 3.88:(0,.1,.1), 4.3:Z3}, d)
        n = lambda q: nm(q, s)
        m[n('feed_door')] = {'rotation': lin({0:Z3, .5:Z3, .62:(0,0,126), .72:(0,0,118), 3.56:(0,0,118), 3.68:Z3, E:Z3}, d)}
        m[n('bullet_chain')] = {'position': lin({0:Z3, .66:Z3, .85:(1.4,-1.8,0), 1.02:(1.8,-12,1), 1.5:(1.8,-30,2), 1.52:Z3, E:Z3}, d), 'scale': stp({0:1, 1.5:0, 2.4:1, E:1}, d)}
        m[n('magazine')] = {'position': lin({0:Z3, .8:Z3, .92:(0,-1.6,.3), 1.3:(1,-24,3), 1.5:(1,-34,4), 1.52:Z3, E:Z3}, d), 'rotation': lin({0:Z3, .92:Z3, 1.5:(50,0,-30), 1.52:Z3, E:Z3}, d), 'scale': stp({0:1, 1.5:0, 2.4:1, E:1}, d)}
        return m
    r = {'animation_length': 5.0, 'bones': both(rl), 'sound_effects': SND({.03:S('reload_raise'), .5:S('reload_empty_cover_open'), .86:S('reload_magout'), 1.12:S('reload_empty_cover_open'), 1.46:S('reload_magout'), 2.2:S('reload_empty_magin'), 2.9:S('reload_empty_magin'), 3.62:S('reload_empty_cover_close'), 4.22:S('reload_empty_cover_close')})}
    A['reload_tactical'] = r; A['reload_empty'] = copy.deepcopy(r)
    LOW = ((10, 4, 6), (-1.6, -3.4, .4))
    def insp(s):
        n = lambda q: nm(q, s); E = 6.0
        if s == 'r':       # tip up and look along the top, legs flick out, then lean out to show the feed side
            m = move(s, {0:Z3, .45:(-24,-6,8), 1.6:(-27,-8,10), 1.95:(-10,-20,-16), 2.8:(-12,-24,-20), 3.2:LOW[0], 5.3:LOW[0], 5.6:(-2,-1,-1), 6:Z3}, {0:Z3, .45:(.4,2.2,-2), 1.6:(.5,2.5,-2), 1.95:(.9,2.6,-2.6), 2.8:(1.0,2.9,-2.8), 3.2:LOW[1], 5.3:LOW[1], 5.6:(0,.2,0), 6:Z3})
            m[n('leg_l')] = {'rotation': lin({0:Z3, .55:Z3, .7:(92,0,11), .8:(84,0,11), 1.45:(84,0,11), 1.62:Z3, 6:Z3})}; m[n('leg_r')] = {'rotation': lin({0:Z3, .6:Z3, .75:(92,0,-11), .85:(84,0,-11), 1.5:(84,0,-11), 1.67:Z3, 6:Z3})}
        else:              # hangs low first, then rolls over, the feed door is flicked open and shut
            m = move(s, {0:Z3, .4:LOW[0], 2.7:LOW[0], 3.2:(-14,-16,28), 4.6:(-17,-20,33), 4.95:(-20,-6,-8), 5.3:(-18,-4,-6), 5.7:(1.5,1,1), 6:Z3}, {0:Z3, .4:LOW[1], 2.7:LOW[1], 3.2:(.2,3.0,-2.6), 4.6:(.3,3.3,-2.8), 4.95:(.3,1.8,-1.6), 5.3:(.3,1.7,-1.6), 5.7:(0,-.15,.1), 6:Z3})
            m[n('feed_door')] = {'rotation': lin({0:Z3, 3.4:Z3, 3.54:(0,0,126), 3.62:(0,0,118), 4.7:(0,0,118), 4.88:Z3, 6:Z3})}
        return m
    A['inspect'] = {'animation_length': 6.0, 'bones': both(insp), 'sound_effects': SND({.05:S('reload_raise'), .55:'rpk/rpk_inspect_rotate', 1.9:S('inspect_empty_fast_mvmnt'), 3.4:S('inspect_empty_fast_cover_open'), 4.8:S('inspect_empty_fast_cover_close'), 5.5:'rpk/rpk_inspect_end'})}
    A['inspect_empty'] = copy.deepcopy(A['inspect'])
    A['over_heat'] = {'animation_length': 1.3, 'bones': both(lambda s: move(s, {0:Z3, .08:(3,-1,2), .2:(-1.5,.5,-1), .5:(5,-1.5,4), 1.0:(4,-1,3), 1.2:Z3}, {0:Z3, .1:(0,-.5,.3), .5:(-.1,-.8,.2), 1.0:(0,-.6,.1), 1.2:Z3}, .08 if s == 'l' else 0))}
    A['melee_push'] = {'animation_length': .75, 'bones': both(lambda s: move(s, {0:Z3, .1:(6,2,-3), .24:(-5,-6,4), .4:(-2,-2,1), .7:Z3}, {0:Z3, .1:(0,-.6,2.6), .24:(-1.2,.6,-7), .4:(-.4,.2,-2), .7:Z3}, .05 if s == 'l' else 0))}
    return A

def dump(geo, tex, path):
    """TaCZ starts the flash and the bullet trail at one muzzle marker, and reads it again when the server's bullet arrives.
    side_r / side_l keep the marker on the gun that fired for a moment, then move it to the other gun, which fires next."""
    A = build(); sc = Scene(geo, tex); base = (A['static_idle'], 0, False); at = lambda L, n: sc.mats(L)[n][1]; home = at([], 'muzzle_flash')
    for s in 'rl':
        rest = at([base], 'muzzle_'+s); here, there = (rest-home)*F, (at([base], 'muzzle_'+('l' if s == 'r' else 'r'))-home)*F
        A['side_'+s] = {'animation_length': PARK+.05, 'bones': {'muzzle_flash': {'position': keys({0:here, PARK:here, PARK+.001:there, PARK+.05:there}, False)}}}
        for n in ('shoot_'+s, 'shoot_calm_'+s):
            a = A[n]; q = {t: (at([base, (a, t, True)], 'muzzle_'+s)-rest)*F for t in (0., .012, .025, .035, FLASH-.001)}; q[FLASH] = Z3; q[a['animation_length']] = Z3; a['bones']['muzzle_flash'] = {'position': keys(q, False)}
    for n, a in A.items():
        for b in a['bones']: assert b in sc.b, (n, b)
    json.dump({'format_version': '1.8.0', 'animations': A}, open(path, 'w'), separators=(',', ':')); return A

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

if __name__ == '__main__':
    from sheet import sheet
    from PIL import Image
    m = model(); m.save('out/a.json', 'out/a.png'); A = dump('out/a.json', 'out/a.png', 'out/a.anim.json')
    sheet('out/a.json', 'out/a.png', A, [('',0)]+[('reload_empty',t) for t in (.5,.7,.95,1.1,1.3,1.6,1.9,3.3,3.55,3.75,4.1,4.3)]+[('inspect',t) for t in (.45,1.2,2.4,3.0,3.5,4.2,5.0)]+[('shoot_l',.015),('shoot_r',.015),('draw',.3),('draw',.5)], hide=('mag_ext','heat','sight_folded'), out='out/asheet.png')
