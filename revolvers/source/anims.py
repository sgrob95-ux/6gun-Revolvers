"""Animations for both revolvers. All poses are authored in model space; see poses.hand()."""
import json, copy
from poses import *

ZERO = {'scale': [0, 0, 0]}
def K(cat=True, **_): pass
def keys(d, smooth=True):
    if not isinstance(d, dict): return d
    f = lambda v: [round(float(x), 3) for x in v]
    return {f'{t:.4f}'.rstrip('0').ljust(3, '0') if '.' in f'{t:.4f}' else str(t): ({'post': f(v), 'lerp_mode': 'catmullrom'} if smooth else f(v)) for t, v in sorted(d.items())}
def step(d):                      # hard switch keys for show / hide
    out = {}
    prev = None
    for t, v in sorted(d.items()):
        out[f'{t:.4f}'] = {'pre': [prev]*3 if prev is not None else [v]*3, 'post': [v]*3}; prev = v
    return out
def hands(side, seq, smooth=True):
    """seq: {t: hand dict}; keeps euler angles continuous between keys."""
    pos, rot = {}, {}; last = None
    for t, h in sorted(seq.items()):
        r = np.array(h['rotation'], float)
        if last is not None:
            alt = np.array([r[0]+180, 180-r[1], r[2]+180]); c = []
            for q in (r, alt): c.append(q - 360*np.round((q-last)/360))
            r = min(c, key=lambda q: np.abs(q-last).sum())
        last = r; pos[t] = h['position']; rot[t] = r
    return {'position': keys(pos, smooth), 'rotation': keys(rot, smooth), 'scale': seq[min(seq)]['scale']}
def world_dir(w, root):           # forearm direction given in view space -> root space
    return F * (R(*root).T @ (np.array(w, float) * F))
SND = lambda d: {f'{t:.4f}': {'effect': 'tacz:' + s} for t, s in sorted(d.items())}
CON = {'rotation': [.15, .1, .15], 'position': [.15, .15, .15]}
CONK = {'rotation': {'0.0': [.5, .3, .3], '0.3': [.15, .1, .15]}, 'position': {'0.0': [.3, .3, .3], '0.3': [.15, .15, .15]}}
RH = hand('r', (-.55, 6.5, 2.5), (-.12, -.32, 1)); LH = hand('l', (1.5, 5.2, 2.2), (.62, -.5, 1))
FH = hand('l', (2.9, 8.2, 2.6), (1, -.7, .35), 60, (.72, 1.4, .72))   # palm waits beside the hammer so the gun stays in view
AWAY = hand('l', (6, -3, 8), (.6, -.7, 1))

def peacemaker():
    A = {}; COCK = -45; hide = {'loose_round': ZERO, 'spent_case': ZERO}
    base = lambda l: dict(root={'rotation': [0,0,0], 'position': [0,0,0]}, righthand=RH, lefthand=l, hammer={'rotation': [COCK,0,0]}, constraint=CON, **hide)
    A['static_idle'] = {'loop': True, 'animation_length': .5, 'bones': base(LH)}
    A['static_fan'] = {'loop': True, 'animation_length': .5, 'bones': base(FH)}
    # aimed single action shot, then the thumb cocks the hammer for the next one
    A['shoot'] = {'animation_length': .46, 'bones': {
        'root': {'rotation': keys({0:(0,0,0), .017:(-12,1.6,-4), .05:(-15,1.2,-3), .11:(-8,.6,-1), .18:(-2.5,-.5,2), .27:(1.6,-1,3), .36:(.4,-.2,.6), .46:(0,0,0)}),
                 'position': keys({0:(0,0,0), .017:(0,.1,1.0), .05:(0,.25,1.15), .13:(0,0,.4), .26:(0,-.15,.05), .46:(0,0,0)})},
        'hammer': {'rotation': keys({0:(45,0,0), .16:(45,0,0), .29:(-4,0,0), .33:(0,0,0), .46:(0,0,0)}, False)},
        'cylinder': {'rotation': keys({0:(0,0,0), .16:(0,0,0), .29:(0,0,-60), .46:(0,0,-60)}, False)},
        'trigger': {'rotation': keys({0:(22,0,0), .1:(22,0,0), .16:(0,0,0)}, False)}, 'constraint': CONK,
        'camera': {'rotation': keys({0:(0,0,0), .03:(-.5,.1,.7), .08:(.2,0,-.4), .16:(0,0,.1), .25:(0,0,0)})}},
        'sound_effects': SND({.17: 'rhino357/rhino_cocked'})}
    # fanned shot. Fired every ~55 ms, so everything the next shot touches is settled by then; only the muzzle climb carries over.
    A['shoot_fan'] = {'animation_length': .26, 'bones': {
        'root': {'rotation': keys({0:(0,0,0), .012:(-5.5,.9,-1.8), .035:(-4.6,-.5,.9), .08:(-3.2,.2,-.3), .16:(-1.1,0,0), .26:(0,0,0)}),
                 'position': keys({0:(0,0,0), .012:(0,.05,.55), .045:(0,.05,.18), .12:(0,.02,.05), .26:(0,0,0)})},
        'hammer': {'rotation': keys({0:(45,0,0), .018:(45,0,0), .046:(0,0,0), .26:(0,0,0)}, False)},
        'cylinder': {'rotation': keys({0:(0,0,0), .018:(0,0,0), .046:(0,0,-60), .26:(0,0,-60)}, False)},
        'trigger': {'rotation': keys({0:(22,0,0), .05:(22,0,0), .055:(0,0,0)}, False)},
        'lefthand': {'position': keys({0:(-1.5,.3,1.3), .012:(-.3,.9,.2), .024:(-.7,1.1,-.5), .046:(-1.5,.3,1.3), .075:(-1.1,.5,1.0), .15:(0,0,0), .26:(0,0,0)}, False),
                     'rotation': keys({0:(6,0,0), .024:(-6,0,0), .046:(6,0,0), .15:(0,0,0), .26:(0,0,0)}, False)}, 'constraint': {c: {k if k == '0.0' else '0.25': v for k, v in d.items()} for c, d in CONK.items()},
        'camera': {'rotation': keys({0:(0,0,0), .02:(-.3,0,.45), .05:(.1,0,-.25), .1:(0,0,0)})}}}
    A['draw'] = {'animation_length': .52, 'bones': {
        'root': {'rotation': keys({0:(62,-8,16), .1:(38,-7,14), .22:(-7,-4,8), .32:(-5,1,-3), .42:(1.2,.4,-.8), .52:(0,0,0)}), 'position': keys({0:(-1,-9,3), .12:(-.4,-3.4,1.6), .24:(0,.5,0), .36:(0,.1,.2), .52:(0,0,0)})},
        'gun': {'rotation': keys({0:(360,0,0), .08:(300,0,0), .36:(0,0,0), .52:(0,0,0)}, False)}}, 'sound_effects': SND({.0: 'rhino357/rhino_inspect_rotate_1'})}
    A['put_away'] = {'animation_length': .42, 'bones': {
        'root': {'rotation': keys({0:(0,0,0), .1:(-9,-3,5), .24:(22,-7,12), .42:(64,-9,18)}), 'position': keys({0:(0,0,0), .1:(0,.5,-.2), .26:(-.3,-2.6,1.2), .42:(-1,-9.5,3)})},
        'gun': {'rotation': keys({0:(0,0,0), .05:(0,0,0), .33:(-360,0,0), .42:(-360,0,0)}, False)}}}
    # showing off: forward spin, reverse spin, then a look at each side
    def inspect(end):
        return {'animation_length': 4.3, 'bones': {
          'root': {'rotation': keys({0:(0,0,0), .3:(-8,14,6), 1.4:(-10,16,7), 1.7:(-6,14,8), 2.35:(-9,12,4), 2.65:(-7,42,24), 3.2:(-6,46,27), 3.45:(-14,-26,-24), 3.85:(-13,-30,-26), 4.12:(1.5,2,2), 4.3:(0,0,0)}),
                   'position': keys({0:(0,0,0), .3:(1.2,1.6,-1), 1.4:(1.3,1.9,-1.2), 1.7:(1.2,1.6,-1), 2.35:(1.2,1.7,-1), 2.65:(1.9,2.2,-.6), 3.2:(2,2.3,-.6), 3.45:(1.3,2.2,-.8), 3.85:(1.3,2.3,-.8), 4.12:(0,-.1,.1), 4.3:(0,0,0)})},
          'gun': {'rotation': keys({0:(0,0,0), .3:(-8,0,0), .42:(20,0,0), 1.35:(1080,0,0), 1.5:(1092,0,0), 1.62:(1070,0,0), 2.25:(360,0,0), 2.35:(350,0,0), 2.45:(360,0,0), 4.3:(360,0,0)}, False)},
          'lefthand': hands('l', {0: LH, .3: AWAY, 3.8: AWAY, 4.3: end}), 'cylinder': {'rotation': keys({0:(0,0,0), 2.7:(0,0,0), 3.1:(0,0,-360), 4.3:(0,0,-360)}, False)}},
          'sound_effects': SND({.1:'rhino357/rhino_inspect_start', .4:'rhino357/rhino_inspect_rotate_1', .75:'rhino357/rhino_inspect_rotate_2', 1.6:'rhino357/rhino_inspect_rotate_3', 2.3:'rhino357/rhino_inspect_rotate_end', 2.7:'rhino357/rhino_cylinder_spin', 4.0:'rhino357/rhino_inspect_reset'})}
    A['inspect'] = inspect(LH); A['inspect_fan'] = inspect(FH)
    # loading gate reload: one empty out, one round in, turn, repeat
    RR = (-24, 22, 52); RP = (2.6, 1.2, -.4)
    G = np.array([-.62, 9.38, 1.9])
    def gate_hand(off, w=(.75, -.85, .5)):
        d = world_dir(w, RR); d = d/np.linalg.norm(d); return hand('l', G + d*1.5 + np.array(off), d, 0, (.72, 1.4, .72))
    H0, H1, H2 = gate_hand((-.2, .4, 1.0)), gate_hand((-3.0, -1.4, 4.2)), gate_hand((-.1, .1, .1)); POUCH = gate_hand((-3, -8, 7))
    gate = {'rotation': [0, 0, -78]}; half = -14
    A['reload_intro'] = {'loop': 'hold_on_last_frame', 'animation_length': .7, 'bones': {
        'root': {'rotation': keys({0:(0,0,0), .12:(-5,3,-6), .4:(-26,23,55), .55:RR, .7:RR}), 'position': keys({0:(0,0,0), .15:(.3,-.3,.2), .42:(2.7,1.35,-.5), .55:RP, .7:RP})},
        'righthand': RH, 'hammer': {'rotation': keys({0:(COCK,0,0), .2:(COCK,0,0), .3:(half,0,0), .7:(half,0,0)}, False)}, 'cylinder': {'rotation': keys({0:(0,0,0), .3:(0,0,0), .42:(0,0,-30), .7:(0,0,-30)}, False)},
        'gate': {'rotation': keys({0:(0,0,0), .4:(0,0,0), .48:gate['rotation'], .7:gate['rotation']}, False)}, 'lefthand': hands('l', {0: LH, .28: AWAY, .45: POUCH, .7: H1}), **hide},
        'sound_effects': SND({.02:'rhino357/rhino_reload_raise', .26:'rhino357/rhino_cocked', .42:'rhino357/rhino_reload_cylinder_turn'})}
    A['reload_loop'] = {'loop': True, 'animation_length': .42, 'bones': {
        'root': {'rotation': keys({0:RR, .05:(RR[0]-1.6,RR[1],RR[2]+1.4), .2:RR, .27:(RR[0]+1.6,RR[1]+.8,RR[2]-1.8), .42:RR}), 'position': RP and list(RP)},
        'righthand': RH, 'hammer': {'rotation': [half,0,0]}, 'gate': gate,
        'cylinder': {'rotation': keys({0:(0,0,-30), .3:(0,0,-30), .39:(0,0,-90), .42:(0,0,-90)}, False)},
        'ejector': {'position': keys({0:(0,0,0), .045:(0,0,2.6), .11:(0,0,0), .42:(0,0,0)}, False)},
        'spent_case': {'position': keys({0:(0,0,-1.2), .05:(0,0,.6), .12:(-1.6,1.0,2.2), .2:(-4.5,-2.5,4.5)}, False), 'rotation': keys({0:(0,0,0), .05:(0,0,0), .2:(-150,40,0)}, False), 'scale': step({0:0, .012:1, .2:0, .42:0})},
        'loose_round': {'position': keys({0:(-2.9,-1.6,3.7), .16:(-.1,.2,.9), .2:(0,0,.35), .27:(0,0,-1.3), .42:(0,0,-1.3)}, False), 'scale': step({0:0, .01:1, .28:0, .42:0})},
        'lefthand': hands('l', {0: H1, .16: H0, .2: gate_hand((-.1,.1,.55)), .27: H2, .33: gate_hand((-.6,0,.8)), .42: H1})},
        'sound_effects': SND({.03:'rhino357/rhino_reload_shell', .2:'rhino357/rhino_reload_bulletin'})}
    def rend(end):
        return {'animation_length': .62, 'bones': {
          'root': {'rotation': keys({0:RR, .1:(RR[0]-2,RR[1]+2,RR[2]+6), .3:(-10,5,8), .42:(-7,-2,-4), .54:(1.2,.3,.6), .62:(0,0,0)}), 'position': keys({0:RP, .12:(2.7,1.3,-.4), .32:(.6,.5,0), .46:(0,.15,.2), .62:(0,0,0)})},
          'righthand': RH, 'hammer': {'rotation': keys({0:(half,0,0), .32:(half,0,0), .44:(COCK,0,0), .62:(COCK,0,0)}, False)}, 'cylinder': {'rotation': keys({0:(0,0,-30), .32:(0,0,-30), .44:(0,0,-60), .62:(0,0,-60)}, False)},
          'gate': {'rotation': keys({0:gate['rotation'], .06:gate['rotation'], .14:(0,0,0), .62:(0,0,0)}, False)}, 'lefthand': hands('l', {0: H1, .14: gate_hand((-1.2,.2,.8)), .36: hand('l', (4.5, 3, 5), (.62, -.6, 1)), .62: end}), **hide},
          'sound_effects': SND({.1:'rhino357/rhino_reload_cylinder_close', .33:'rhino357/rhino_cocked'})}
    A['reload_end'] = rend(LH); A['reload_end_fan'] = rend(FH)
    return A

def raging_bull():
    A = {}; F6 = ['fresh%d' % i for i in range(1, 7)]; C6 = ['case%d' % i for i in range(1, 7)]
    LB = hand('l', (1.55, 5.1, 2.4), (.62, -.5, 1)); RB = hand('r', (-.55, 6.4, 2.7), (-.12, -.32, 1))
    A['static_idle'] = {'loop': True, 'animation_length': .5, 'bones': dict(root={'rotation': [0,0,0], 'position': [0,0,0]}, righthand=RB, lefthand=LB, loader=ZERO, constraint=CON)}
    A['shoot'] = {'animation_length': .6, 'bones': {
        'root': {'rotation': keys({0:(0,0,0), .017:(-19,2.5,-6), .05:(-25,2,-7), .1:(-19,1.2,-4), .2:(-7,.3,-1), .33:(1.6,-.4,.8), .45:(-.4,.1,-.2), .6:(0,0,0)}),
                 'position': keys({0:(0,0,0), .017:(0,.2,1.7), .05:(0,.5,2.1), .13:(0,.3,1.1), .28:(0,-.15,-.1), .6:(0,0,0)})},
        'hammer': {'rotation': keys({0:(-42,0,0), .02:(0,0,0), .6:(0,0,0)}, False)}, 'cylinder': {'rotation': keys({0:(0,0,24), .03:(0,0,0), .6:(0,0,0)}, False)},
        'trigger': {'rotation': keys({0:(26,0,0), .12:(26,0,0), .2:(0,0,0)}, False)}, 'constraint': CONK,
        'camera': {'rotation': keys({0:(0,0,0), .03:(-1.1,.2,1.4), .08:(.5,0,-.9), .15:(-.2,0,.4), .28:(0,0,0)})}}}
    A['draw'] = {'animation_length': .5, 'bones': {'root': {'rotation': keys({0:(48,-10,20), .14:(20,-7,13), .27:(-7,-2,4), .38:(1.5,.5,-1), .5:(0,0,0)}), 'position': keys({0:(-1,-8,2), .14:(-.4,-2.6,1), .28:(0,.35,.1), .5:(0,0,0)})}}}
    A['put_away'] = {'animation_length': .42, 'bones': {'root': {'rotation': keys({0:(0,0,0), .1:(-5,-2,3), .25:(16,-7,14), .42:(50,-11,22)}), 'position': keys({0:(0,0,0), .1:(0,.25,0), .26:(-.3,-2.6,.9), .42:(-1,-8.8,2)})}}}
    A['inspect'] = {'animation_length': 4.0, 'bones': {
        'root': {'rotation': keys({0:(0,0,0), .35:(-7,44,22), 1.2:(-5,49,26), 1.55:(-14,-30,-26), 2.4:(-12,-35,-29), 2.7:(-30,14,34), 3.4:(-28,16,36), 3.75:(1.5,1,2), 4:(0,0,0)}),
                 'position': keys({0:(0,0,0), .35:(2.2,2.1,-1.2), 1.2:(2.3,2.3,-1.2), 1.55:(1.5,2.3,-1.4), 2.4:(1.5,2.4,-1.4), 2.7:(2.4,1.7,-1), 3.4:(2.4,1.8,-1), 3.75:(0,-.1,.1), 4:(0,0,0)})},
        'lefthand': hands('l', {0: LB, .3: AWAY, 3.5: AWAY, 4: LB}), 'crane': {'rotation': keys({0:(0,0,0), 2.65:(0,0,0), 2.8:(0,0,84), 3.32:(0,0,84), 3.42:(0,0,0), 4:(0,0,0)}, False)},
        'cylinder': {'rotation': keys({0:(0,0,0), 2.85:(0,0,0), 3.3:(0,0,-360), 4:(0,0,-360)}, False)}},
        'sound_effects': SND({.05:'rhino357/rhino_inspect_start', .3:'rhino357/rhino_inspect_rotate_1', 1.4:'rhino357/rhino_inspect_rotate_2', 2.68:'rhino357/rhino_reload_cylinder_turn', 2.85:'rhino357/rhino_cylinder_spin', 3.36:'rhino357/rhino_reload_cylinder_close', 3.7:'rhino357/rhino_inspect_reset'})}
    # speedloader reload
    UP, DN = (-62, 10, 14), (12, 4, 14); PU, PD = (1.8, .6, -.6), (2.0, 1.3, -2.6)
    CC = np.array([1.45, 8.45, 1.2])                           # cylinder centre once swung out
    def lh(off, w=(.55, -1.0, .22), root=DN):
        d = world_dir(w, root); d = d/np.linalg.norm(d); return hand('l', CC + np.array(off) + d*.4, d, 0, (.72, 1.4, .72))
    out = lambda w: tuple(F * (R(0, 0, 84).T @ (np.array(w, float) * F)))   # view-ish direction -> swung-out cylinder space
    b = {'root': {'rotation': keys({0:(0,0,0), .15:(-9,5,8), .36:(-22,12,22), .58:UP, .86:UP, 1.12:DN, 1.55:DN, 1.63:(DN[0]+4,DN[1],DN[2]-1), 1.75:DN, 1.98:(8,10,16), 2.1:(4,2,-7), 2.3:(-2,-1,1), 2.55:(0,0,0), 2.8:(0,0,0)}),
                  'position': keys({0:(0,0,0), .36:(1.6,.8,-.4), .58:PU, .86:PU, 1.12:PD, 1.55:PD, 1.75:PD, 2.0:(1.3,1.4,-.7), 2.2:(.1,.2,0), 2.55:(0,0,0), 2.8:(0,0,0)})},
         'righthand': RB, 'latch': {'position': keys({0:(0,0,0), .18:(0,0,0), .24:(0,0,-.2), .4:(0,0,0), 2.8:(0,0,0)}, False)},
         'crane': {'rotation': keys({0:(0,0,0), .24:(0,0,0), .4:(0,0,88), .46:(0,0,82), .52:(0,0,84), 1.95:(0,0,84), 2.06:(0,0,0), 2.8:(0,0,0)}, False)},
         'ejector': {'position': keys({0:(0,0,0), .64:(0,0,0), .7:(0,0,1.15), .8:(0,0,1.15), .88:(0,0,0), 2.8:(0,0,0)}, False)},
         'cases': {'position': keys({0:(0,0,0), .64:(0,0,0), .7:(0,0,1.3), .74:(0,0,1.8), .98:out((.5,-7,7)), 1.0:(0,0,0), 2.8:(0,0,0)}, False), 'scale': step({0:1, .98:0, 1.64:1, 2.8:1})},
         'loader': {'position': keys({0:out((3,-10,3)), 1.05:out((3,-10,3)), 1.2:out((1,-3.4,2.8)), 1.36:(.1,0,2.3), 1.46:(0,0,1.55), 1.6:(0,0,-.05), 1.68:(0,0,0), 1.78:(.2,.1,1.4), 2.02:out((3.5,-8,3)), 2.8:out((3.5,-8,3))}, False),
                    'rotation': keys({0:(0,0,0), 1.6:(0,0,0), 1.68:(0,0,-25), 1.78:(0,0,-25), 2.02:(60,20,-25), 2.8:(60,20,-25)}, False), 'scale': step({0:0, 1.05:1, 2.02:0, 2.8:0})},
         'lefthand': hands('l', {0: LB, .22: lh((1.6,-1,1.5), root=(-15,8,15)), .4: lh((1.9,-.8,.6), root=(-22,12,22)), .6: lh((.8,.9,-3.2), root=UP), .7: lh((.8,.9,-2.2), root=UP), .84: lh((1.5,0,-2), root=UP), 1.05: lh((4,-13,4)), 1.2: lh((1.4,-5.4,3.6)), 1.36: lh((.5,-2.1,3.3)), 1.46: lh((.4,-2.0,2.7)), 1.6: lh((.4,-1.9,1.5)), 1.7: lh((.4,-1.9,1.6)), 1.82: lh((2.2,-3.2,2.0)), 1.95: lh((2.3,-1.4,.2)), 2.07: lh((.7,-.6,0), root=(5,3,-4)), 2.45: LB, 2.8: LB})}
    for n in C6: b[n+'_head'] = {'scale': step({0:0, 1.64:1, 2.8:1})}
    for n in F6: b[n] = {'scale': step({0:1, 1.64:0, 2.8:0})}
    A['reload_tactical'] = {'animation_length': 2.8, 'bones': b, 'sound_effects': SND({.03:'rhino357/rhino_reload_raise', .25:'rhino357/rhino_reload_cylinder_turn', .66:'rhino357/rhino_reload_eject', .92:'rhino357/rhino_reload_shell', 1.5:'rhino357/rhino_reload_bulletin', 2.0:'rhino357/rhino_reload_cylinder_close', 2.3:'rhino357/rhino_reload_reset'})}
    A['reload_empty'] = copy.deepcopy(A['reload_tactical'])
    return A

ALL = {'peacemaker': peacemaker, 'raging_bull': raging_bull}
def dump(g, path): json.dump({'format_version': '1.8.0', 'animations': ALL[g]()}, open(path, 'w'), separators=(',', ':'))
