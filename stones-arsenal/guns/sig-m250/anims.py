"""Animations of the single M250 (plain and creative share them)."""
from akit import *
from guns import belt_path, NB
RH = hand('r', (-.62, 4.75, 5.55), (-.14, -.42, 1)); LH = hand('l', (1.2, 6.1, -8.6), (.62, -.62, 1)); LB = hand('l', (1.15, 3.3, 5.1), (.75, -.62, .8))
AWAY = hand('l', (7, -4, 6), (.6, -.7, 1))
Z3 = (0, 0, 0); DOWN, FOLD = (84, 0, 0), (0, 0, 0)
P = belt_path(NB+1)
def legs(v, splay=11): return {'leg_l': {'rotation': [v[0], 0, splay*(v[0] > 0)]}, 'leg_r': {'rotation': [v[0], 0, -splay*(v[0] > 0)]}}
def advance(T=.06, amp=1.):
    """The belt climbs one round into the tray for every shot."""
    out = {}
    for i in range(NB):
        dx, dy = P[i+1][0]-P[i][0], P[i+1][1]-P[i][1]; out[f'rd{i}'] = {'position': keys({0:(dx*amp, dy*amp, 0), T:Z3, T+.02:Z3}, False)}
    return out
BOLT = lambda: {'position': keys({0:(0,0,0), .012:(0,0,2.6), .03:(0,0,2.6), .06:(0,0,0), .08:(0,0,0)}, False)}

def build():
    A = {}; base = lambda l, rot=Z3, pos=Z3, lg=FOLD, con=CON: {'loop': True, 'animation_length': .5, 'bones': {'root': {'rotation': list(rot), 'position': list(pos)}, 'righthand': RH, 'lefthand': l, 'constraint': con, 'feed_door': {'rotation': [0,0,0]}, **legs(lg)}}
    A['static_idle'] = base(LH)
    A['static_bipod'] = base(LB, (0, -.6, 0), (1.35, .55, -1.2), DOWN, {'rotation': [0,0,0], 'position': [0,0,0]})
    kick = lambda k, T: {'root': {'rotation': keys({0:Z3, .014:(-1.5*k,.35*k,-.9*k), .04:(-1.2*k,-.25*k,.55*k), .085:(-.5*k,.1*k,-.2*k), T:Z3}), 'position': keys({0:Z3, .014:(0,.05*k,.95*k), .045:(0,.04*k,.5*k), .09:(0,0,.1*k), T:Z3})},
                         'camera': {'rotation': keys({0:Z3, .02:(-.18*k,.08*k,.5*k), .05:(.1*k,-.05*k,-.3*k), .09:(0,0,.08*k), T:Z3})}}
    rest = lambda: {'bolt': BOLT(), 'trigger': {'rotation': [14, 0, 0]}, 'constraint': {'rotation': {'0.0':[.4,.3,.3], '0.12':[.0,.0,.0]}, 'position': {'0.0':[.35,.35,.35], '0.12':[0,0,0]}}, **advance()}
    A['shoot'] = {'animation_length': .16, 'bones': {**kick(1.35, .16), **rest()}}; A['shoot_bipod'] = {'animation_length': .13, 'bones': {**kick(.4, .13), **rest()}}
    A['shoot_calm'] = {'animation_length': .12, 'bones': {**kick(.12, .12), **rest()}}
    S = lambda n: 'm249/m249_'+n
    A['draw'] = {'animation_length': .95, 'bones': {'root': {'rotation': keys({0:(38,-22,30), .3:(16,-10,16), .52:(-6,3,-4), .7:(1.5,-.6,1), .95:Z3}), 'position': keys({0:(-3,-13,4), .3:(-.8,-3.6,1.6), .52:(0,.5,-.2), .7:(0,-.12,.1), .95:Z3})},
        'lefthand': hands('l', {0: AWAY, .3: AWAY, .55: LH, .95: LH}), 'camera': {'rotation': keys({0:Z3, .45:(.5,-.2,.6), .62:(-.4,.1,-.4), .95:Z3})}}, 'sound_effects': SND({0: S('draw')})}
    A['put_away'] = {'animation_length': .6, 'bones': {'root': {'rotation': keys({0:Z3, .12:(-4,2,-3), .35:(18,-14,18), .6:(42,-26,34)}), 'position': keys({0:Z3, .12:(0,.3,0), .35:(-.9,-4,1.6), .6:(-3,-14,4)})}}, 'sound_effects': SND({0: S('put_away')})}

    # ---- reload: side door, belt out, box off, new box on, belt in, door shut (empty: rack the charging handle)
    LOOK, LP = (-10, -30, -20), (2.3, 3.0, -3.6); D = lambda a, b, c: (LOOK[0]+a, LOOK[1]+b, LOOK[2]+c); W = lambda w, root=LOOK: world_dir(w, root)
    lh = lambda p, w=(.75, -1, .7), root=LOOK, roll=0: hand('l', p, W(w, root), roll)
    DOOR = (0, 0, 118)
    def reload(empty, dx=0.):                    # dx: how much further out the hand grips one of the oversized magazines
        t = lambda x: x
        E = 6.1 if empty else 5.2; mz = (0, -9, 2.5); gone = (3.5, -22, 7)
        rot = {0:Z3, .22:(-3,-7,-5), .55:LOOK, .82:D(1,-1,-3), 1.25:LOOK, 1.62:D(-2,1,3), 1.85:D(2,-1,-1), 2.55:D(1,0,1), 2.98:LOOK, 3.06:D(-3,1,2), 3.25:LOOK, 3.95:D(1,-1,-2), 4.16:D(-2,2,3), 4.35:D(1,4,3)}
        pos = {0:Z3, .22:(.5,.6,-.6), .55:LP, 1.25:LP, 1.62:(LP[0],LP[1]-.35,LP[2]), 1.85:LP, 2.98:LP, 3.06:(LP[0],LP[1]+.4,LP[2]), 3.25:LP, 4.1:LP, 4.18:(LP[0],LP[1]-.3,LP[2]), 4.35:(1.4,2.9,-2.9)}
        if empty:
            C, CP = (-8, 20, 15), (1.7, 2.6, -2.4)                     # roll the right side up to rack the handle
            rot.update({4.62:C, 4.88:(-6,20,17), 5.02:(-10,19,13), 5.14:(-5,20,16), 5.4:(-2,4,3), 5.65:(1,-.4,-.8), E:Z3}); pos.update({4.62:CP, 4.88:(1.7,2.6,-1.8), 5.02:(1.7,2.65,-1.5), 5.14:(1.7,2.5,-2.8), 5.4:(.2,.3,-.3), 5.65:(0,-.1,.05), E:Z3})
        else: rot.update({4.6:(-3,-6,-4), 4.85:(1,.4,-.8), E:Z3}); pos.update({4.6:(.3,.5,-.4), 4.85:(0,-.12,.08), E:Z3})
        door = {0:Z3, .72:Z3, .9:(0,0,126), 1.0:DOOR, 3.98:DOOR, 4.14:Z3, E:Z3}
        L = {0: LH, .2: LH, .5: lh((2.3, 9.0, -1.0)), .72: lh((2.2, 9.1, -1.0)), .9: lh((3.4, 10.8, -1.0)), 1.05: lh((2.9, 9.3, -1.2)), 1.2: lh((2.5, 8.6, -1.4)), 1.42: lh((3.4, 6.4, -1.4)), 1.55: lh((2.9, 3.6, -1.5)), 1.66: lh((2.9, 3.2, -1.5)), 1.95: lh((3.4, -7, 1.6)), 2.2: lh((6, -19, 6)), 2.5: lh((6, -19, 6)), 2.78: lh((3.4, -3, .4)), 2.96: lh((2.9, 3.0, -1.5)), 3.1: lh((2.9, 3.5, -1.5)), 3.28: lh((2.7, 6.2, -1.4)), 3.42: lh((3.6, 7.6, -1.4)), 3.62: lh((2.7, 8.9, -1.4)), 3.76: lh((3.4, 9.9, -1.2)), 3.92: lh((3.7, 10.9, -1.0)), 4.13: lh((2.3, 9.3, -1.0)), 4.25: lh((2.5, 9.0, -1.0))}
        L = {q: (dict(h, position=[h['position'][0]+dx, *h['position'][1:]]) if 1.5 < q < 3.2 else h) for q, h in L.items()}; L.update({4.75: LH, E: LH})
        b = {'root': {'rotation': keys(rot), 'position': keys(pos)}, 'lefthand': hands('l', L), 'feed_door': {'rotation': keys(door, False)},
             'magazine': {'position': keys({0:Z3, 1.6:Z3, 1.72:(0,-1.2,.2), 1.95:mz, 2.2:gone, 2.5:gone, 2.78:(.6,-6.2,1.8), 2.94:(0,-.5,.1), 3.02:Z3, E:Z3}, False), 'rotation': keys({0:Z3, 1.72:Z3, 1.95:(12,0,-14), 2.2:(30,0,-30), 2.5:(30,0,-30), 2.78:(10,0,-8), 2.96:Z3, E:Z3}, False)},
             # the loose end of the belt: lifted out, hangs outside the box, then laid back in the tray
             'bullet_chain': {'position': keys({0:Z3, 1.18:Z3, 1.42:(.9,-2.3,0), 1.6:(.9,-2.5,0), 3.3:(.9,-2.5,0), 3.42:(.9,-1.2,0), 3.6:(.15,.15,0), 3.68:Z3, E:Z3}, False), 'rotation': keys({0:Z3, 1.18:Z3, 1.42:(0,0,14), 3.35:(0,0,14), 3.6:(0,0,-3), 3.68:Z3, E:Z3}, False)}}
        snd = {.02: S('reload_raise'), .7: S('reload_empty_cover_open'), 1.55: S('reload_magout'), 2.86: S('reload_empty_magin'), 3.5: S('reload_fast_cloth'), 4.0: S('reload_empty_cover_close')}
        if empty:
            grip = lambda p, r: hand('r', p, world_dir((-.55, -1, .75), r)); q = (-1.9, 7.0, -.1)
            b['righthand'] = hands('r', {0: RH, 4.38: RH, 4.64: grip(q, C), 4.72: grip(q, C), 4.95: grip((q[0], q[1], q[2]+4.6), C), 5.0: grip((q[0], q[1], q[2]+4.6), C), 5.08: grip((q[0]-.8, q[1], q[2]+3.2), C), 5.42: RH, E: RH})
            b['charge'] = {'position': keys({0:Z3, 4.72:Z3, 4.95:(0,0,4.6), 5.02:(0,0,4.6), 5.09:Z3, E:Z3}, False)}; b['bolt'] = {'position': keys({0:Z3, 4.72:Z3, 4.95:(0,0,3.4), 5.03:(0,0,3.4), 5.09:Z3, E:Z3}, False)}
            snd[4.74] = 'rpk/rpk_reload_empty_charge'
        return {'animation_length': E, 'bones': b, 'sound_effects': SND(snd)}
    A['reload_tactical'] = reload(False); A['reload_empty'] = reload(True)
    for n, dx in (('5000', 4.0), ('9999', 1.4)): A['reload_tactical_'+n] = reload(False, dx); A['reload_empty_'+n] = reload(True, dx)
    A['inspect'] = {'animation_length': 6.2, 'bones': {
        'root': {'rotation': keys({0:Z3, .5:LOOK, 1.0:D(0,-1,-2), 1.9:D(-2,-4,-4), 2.5:(-9,22,18), 3.0:(-11,27,22), 4.0:(-13,30,24), 4.6:(-26,8,6), 5.3:(-28,6,4), 5.8:(1.5,.6,1), 6.2:Z3}),
                 'position': keys({0:Z3, .5:LP, 1.9:(2.5,3.2,-3.8), 2.5:(1.8,3.0,-3.2), 4.0:(2.0,3.4,-3.6), 4.6:(1.4,1.6,-2), 5.3:(1.4,1.7,-2), 5.8:(0,-.15,.1), 6.2:Z3})},
        'lefthand': hands('l', {0: LH, .25: LH, .6: lh((2.3,9.0,-1)), .95: lh((2.3,9.1,-1)), 1.12: lh((3.4,10.8,-1)), 1.55: lh((3.5,10.9,-1)), 1.75: lh((2.3,9.2,-1)), 2.2: LH, 6.2: LH}),
        'feed_door': {'rotation': keys({0:Z3, .95:Z3, 1.12:(0,0,124), 1.2:DOOR, 1.58:DOOR, 1.74:Z3, 6.2:Z3}, False)},
        'leg_l': {'rotation': keys({0:Z3, 4.45:Z3, 4.62:(92,0,11), 4.72:(84,0,11), 5.25:(84,0,11), 5.45:Z3, 6.2:Z3}, False)}, 'leg_r': {'rotation': keys({0:Z3, 4.5:Z3, 4.67:(92,0,-11), 4.77:(84,0,-11), 5.3:(84,0,-11), 5.5:Z3, 6.2:Z3}, False)}},
        'sound_effects': SND({.05:S('reload_raise'), .95:S('inspect_empty_fast_cover_open'), 1.66:S('inspect_empty_fast_cover_close'), 2.3:S('inspect_empty_fast_mvmnt'), 4.5:'rpk/rpk_inspect_rotate', 5.6:'rpk/rpk_inspect_end'})}
    A['inspect_empty'] = copy.deepcopy(A['inspect'])
    A['over_heat'] = {'animation_length': 1.3, 'bones': {'root': {'rotation': keys({0:Z3, .08:(3,-1,2), .2:(-1.5,.5,-1), .5:(4,-1.5,4), 1.0:(3,-1,3), 1.3:Z3}), 'position': keys({0:Z3, .1:(0,-.5,.3), .5:(-.1,-.7,.2), 1.0:(0,-.5,.1), 1.3:Z3})}}}
    A['melee_stock'] = {'animation_length': .8, 'bones': {'root': {'rotation': keys({0:Z3, .12:(-8,30,14), .26:(-4,72,10), .42:(-2,40,6), .78:Z3}), 'position': keys({0:Z3, .12:(1.5,.6,2), .26:(-2.5,1,-5), .42:(-1,.4,-2), .78:Z3})}}}
    return A
def dump(path):
    A = build(); json.dump({'format_version': '1.8.0', 'animations': A}, open(path, 'w'), separators=(',', ':'))
