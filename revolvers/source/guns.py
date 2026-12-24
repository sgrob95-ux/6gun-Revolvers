import math, numpy as np
from geo import *

MATS = {
 'blue': dict(c=(52,56,68), n=.03, edge=.28, brush=.02), 'blued': dict(c=(38,41,50), n=.03, edge=.2),
 'case': dict(c=(110,110,116), n=.03, edge=.12, case=1), 'steel': dict(c=(146,149,155), n=.015, brush=.03, edge=.16),
 'steel2': dict(c=(112,115,122), n=.02, brush=.03, edge=.18), 'dark': dict(c=(16,16,18), n=.05, edge=0), 'black': dict(c=(38,38,41), n=.05, edge=.2),
 'rubber': dict(c=(33,33,35), n=.09, edge=.12), 'red': dict(c=(176,28,30), n=.05, edge=.1), 'wood': dict(c=(118,66,34), n=.03, grain=.2, edge=.12),
 'brass': dict(c=(206,164,74), n=.03, edge=.15), 'lead': dict(c=(120,118,120), n=.03, edge=.1), 'copper': dict(c=(186,110,70), n=.03, edge=.12),
 'medal': dict(c=(196,170,96), n=.05, edge=.2), 'white': dict(c=(235,235,230), n=.01, edge=0),
 'hand': dict(c=(0,0,0)),
}
TXT = lambda t, fg, bg: dict(art=text_art(t, fg, bg))

def common(m, rp, lp, idle, iron, grip, trig, muzzle):
    m.bone('lefthand', 'root', (-6, 19, 0)); m.bone('lefthand_pos', 'lefthand', (0, 8, 0))
    m.bone('righthand', 'root', (6, 19, 0)); m.bone('righthand_pos', 'righthand', (0, 8, 0))
    for h, x in (('lefthand_pos', -8), ('righthand_pos', 4)):   # placeholder arms: need a (hidden) cube so the bone is drawn
        pass
    m.bone('constraint', 'root', grip)
    m.bone('positioning'); m.bone('fixed', 'positioning', (.7, 8.6, -2.0), (0, 90, 0)); m.bone('ground', 'positioning', (0, 2.2, 0)); m.bone('thirdperson_hand', 'positioning', (0, 7.4, 2.9))
    m.bone('view'); m.bone('iron_view', 'view', iron); m.bone('idle_view', 'view', idle)
    m.bone('refit_view', 'view', (15, 9.2, -1.5), (0, 89.9, 0)); m.bone('refit_muzzle_view', 'view', (9.1, 10.2, muzzle - 8), (0, 120, 0))
    m.bone('refit_scope_view', 'view', (8, 14.4, 9), (12.5, 32.5, 0)); m.bone('refit_extended_mag_view', 'view', (8, 11, 2.3), (0, 90, -10)); m.bone('refit_laser_view', 'view', (8, 9.7, -.8), (0, 70, -2.5))
    m.bone('camera', None, idle)

def smooth(path, n):
    p = np.array(path, float); t = np.linspace(0, len(p)-1, n+1); i = np.minimum(t.astype(int), len(p)-2); u = (t-i)[:, None]
    a, b, c, d = p[np.maximum(i-1, 0)], p[i], p[i+1], p[np.minimum(i+2, len(p)-1)]
    return ((2*b) + (c-a)*u + (2*a-5*b+4*c-d)*u**2 + (3*b-a-3*c+d)*u**3) / 2

def swept(m, bone, path, w, mat, scale=1.0, dz=0., cap=0.):
    """Chain of boxes following (y, z, depth) points: used for grips."""
    for (y0, z0, d0), (y1, z1, d1) in zip(path, path[1:]):
        L = math.hypot(y1-y0, z1-z0); ang = math.degrees(math.atan2(z1-z0, y0-y1)); d = (d0+d1)/2*scale; cy, cz = (y0+y1)/2, (z0+z1)/2 
        m.box(bone, (-w/2, cy-L/2-.1-cap, cz-d/2+dz), (w/2, cy+L/2+.1+cap, cz+d/2+dz), mat, rot=(ang, 0, 0), pivot=(0, cy, cz))

def cartridge(m, bone, x, y, z0, z1, r, bullet=.45, tip='lead', head=True):
    m.cyl(bone, x, y, r, z0, z1, 'brass', 8); m.cyl(bone, x, y, r*1.18, z1-.02, z1+.07, 'brass', 8); m.cyl(bone, x, y, r*.4, z1+.07, z1+.075, 'steel2', 4)
    if head:
        h = bone + '_head'; m.bone(h, bone, (x, y, z0)); m.cyl(h, x, y, r*.9, z0-bullet*.55, z0+.02, tip, 8); m.cyl(h, x, y, r*.6, z0-bullet, z0-bullet*.5, tip, 8)

def drum(m, bone, cy, R, z0, z1, rc, chamber, mat, flute, rear):
    """Fluted six-shot cylinder with visible chamber mouths."""
    N = 12
    m.cyl(bone, 0, cy, R*.965, z0+.02, z1, mat, 12)
    m.cyl(bone, 0, cy, R, z0+(z1-z0)*.60, z1-.06, mat, 24)          # unfluted rear band
    for i in range(6):                                                # lands between the flutes
        a = 60*i + 30; t = .30*R
        m.box(bone, (-t, cy+R*.8, z0+.05), (t, cy+R*.995, z0+(z1-z0)*.62), mat, rot=(0,0,a), pivot=(0,cy,z0))
        b = 60*i; x = rc*math.sin(math.radians(b)); y = cy + rc*math.cos(math.radians(b))
        m.box(bone, (-.15*R, cy+R*.93, z0+.15), (.15*R, cy+R*.972, z0+(z1-z0)*.56), flute, rot=(0,0,b), pivot=(0,cy,z0))
        m.cyl(bone, x, y, chamber, z0-.004, z0+.03, 'dark', 8)
        m.box(bone, (-.07, cy+R*.98, z1-.42), (.07, cy+R*1.004, z1-.2), 'dark', rot=(0,0,b+14), pivot=(0,cy,z0))
    m.cyl(bone, 0, cy, R*.22, z0-.05, z0+.05, 'steel2', 8)
    m.cyl(bone, 0, cy, R*.3, z1-.02, z1+.06, 'steel2', 6)

def trigger_guard(m, bone, y1, y0, z0, z1, w, mat):
    t = .13
    m.box(bone, (-w/2, y0, z0+.35), (w/2, y0+t, z1-.4), mat)
    m.box(bone, (-w/2, y0+.33, z0-.02), (w/2, y1, z0+t), mat)
    m.box(bone, (-w/2, y0+.38, z1-t), (w/2, y1, z1+.02), mat)
    m.box(bone, (-w/2+.002, y0+.13, z0), (w/2-.002, y0+.13+t, z0+.56), mat, rot=(-42,0,0), pivot=(0, y0+.2, z0+.2))
    m.box(bone, (-w/2+.002, y0+.15, z1-.58), (w/2-.002, y0+.15+t, z1+.02), mat, rot=(42,0,0), pivot=(0, y0+.22, z1-.22))

def peacemaker():
    M = dict(MATS)
    m = Model('peacemaker', M); B = 10.0; C = 9.38
    m.bone('root', None, (0, 7.6, 2.6)); m.bone('gun', 'root', (0, 7.75, .55))      # gun pivots on the trigger finger -> twirl
    m.bone('frame', 'gun', (0, 0, 0)); m.bone('barrel', 'gun', (0, B, -2)); m.bone('grip', 'gun', (0, 8, 2.6))
    b = 'barrel'
    m.cyl(b, 0, B, .50, -2.7, -1.95, 'blue', 16); m.cyl(b, 0, B, .465, -5.2, -2.6, 'blue', 16); m.cyl(b, 0, B, .435, -8.05, -5.15, 'blue', 16)
    m.cyl(b, 0, B, .31, -8.075, -8.0, 'steel2', 8); m.cyl(b, 0, B, .25, -8.085, -8.0, 'dark', 8)
    m.box(b, (-.06, B+.38, -7.85), (.06, B+.86, -7.32), 'blue'); m.box(b, (-.06, B+.38, -7.4), (.06, B+.7, -7.05), 'blue'); m.box(b, (-.058, B+.38, -7.1), (.058, B+.55, -6.8), 'blue')
    # ejector rod housing, lower right
    ex, ey = -.40, B-.52
    m.cyl(b, ex, ey, .2, -7.0, -1.95, 'blue', 8); m.cyl(b, ex, ey, .13, -7.12, -6.98, 'steel2', 8)
    m.bone('ejector', 'gun', (ex, ey, -6.3)); m.box('ejector', (ex-.3, ey-.12, -6.5), (ex-.1, ey+.1, -6.15), 'steel2'); m.box('ejector', (ex-.36, ey-.2, -6.43), (ex-.22, ey+.02, -6.22), 'steel2')
    m.cyl(b, 0, C, .14, -2.75, -1.9, 'steel2', 8)
    # colour case hardened frame
    f = 'frame'
    m.box(f, (-.5, 8.42, -2.0), (.5, 10.72, -1.12), 'case'); m.cyl(f, 0, B, .56, -2.0, -1.12, 'case', 16)
    m.box(f, (-.42, 8.1, -1.95), (.42, 8.44, 2.4), 'case')
    m.box(f, (-.36, 10.46, -2.0), (.36, 10.84, 2.05), 'case'); m.box(f, (-.25, 10.8, -1.9), (.25, 10.93, 2.0), 'case')
    m.box(f, (-.25, 10.9, 1.45), (-.07, 11.0, 2.0), 'case'); m.box(f, (.07, 10.9, 1.45), (.25, 11.0, 2.0), 'case')
    m.cyl(f, 0, C, .98, 1.17, 1.6, 'case', 16); m.cyl(f, 0, C, .84, 1.58, 1.88, 'case', 16); m.cyl(f, 0, C, .66, 1.86, 2.1, 'case', 16)
    m.box(f, (-.44, 8.12, 1.5), (.44, 9.3, 2.75), 'case'); m.box(f, (.12, 9.2, 1.7), (.42, 10.3, 2.4), 'case', rot=(18,0,0), pivot=(.3,9.3,2.2)); m.box(f, (-.42, 9.2, 1.7), (-.12, 10.3, 2.4), 'case', rot=(18,0,0), pivot=(-.3,9.3,2.2))
    for x, y, z in ((.43, 8.75, .2), (.43, 8.6, 1.9), (.43, 9.0, 2.3)):
        m.cyl(f, 0, y, .1, 0, 0, 'blue', 4) if False else m.box(f, (-x-.02, y-.09, z-.09), (x+.02, y+.09, z+.09), 'blue')
    trigger_guard(m, f, 8.15, 6.75, -.85, 1.55, .4, 'blue')
    m.bone('gate', 'gun', (-.62, 8.75, 1.4)); m.box('gate', (-1.06, 8.8, 1.16), (-.72, 9.75, 1.62), 'case'); m.box('gate', (-1.0, 9.0, 1.6), (-.7, 9.62, 1.82), 'case'); m.box('gate', (-1.14, 9.1, 1.25), (-1.0, 9.3, 1.45), 'case')
    m.bone('cylinder', 'gun', (0, C, 0)); drum(m, 'cylinder', C, 1.05, -1.06, 1.08, .62, .235, 'blue', 'blued', None)
    # trigger, hammer
    m.bone('trigger', 'gun', (0, 8.3, .55)); m.box('trigger', (-.12, 7.6, .4), (.12, 8.35, .65), 'steel2', rot=(10,0,0), pivot=(0,8.3,.55)); m.box('trigger', (-.12, 7.12, .42), (.12, 7.7, .6), 'steel2', rot=(-12,0,0), pivot=(0,7.65,.5))
    h = 'hammer'; m.bone(h, 'gun', (0, 8.95, 2.35))
    m.box(h, (-.12, 8.8, 2.1), (.12, 10.2, 2.62), 'steel2'); m.box(h, (-.12, 10.1, 2.05), (.12, 10.62, 2.75), 'steel2'); m.box(h, (-.05, 10.2, 1.9), (.05, 10.32, 2.1), 'steel')
    m.box(h, (-.13, 10.42, 2.6), (.13, 10.66, 3.3), 'steel2', rot=(-14,0,0), pivot=(0,10.5,2.65)); m.box(h, (-.19, 10.6, 3.1), (.19, 10.76, 3.66), 'steel2', rot=(-30,0,0), pivot=(0,10.68,3.15))
    # plow-handle grip: steel straps around walnut
    P = smooth([(9.0,2.42,1.0),(8.2,2.5,1.05),(7.4,2.74,1.1),(6.6,3.08,1.2),(5.85,3.5,1.42),(5.2,3.92,1.72)], 8)
    swept(m, 'grip', P, .46, 'blue', 1.0, cap=0); swept(m, 'grip', P, .86, 'wood', .86, cap=-.02); swept(m, 'grip', P, 1.04, 'wood', .6, cap=-.04)
    m.box('grip', (-.23, 4.98, 3.05), (.23, 5.12, 4.95), 'blue', rot=(31,0,0), pivot=(0,5.12,3.98))
    for s in (-1, 1): m.box('grip', (s*.5, 7.5, 2.56), (s*.535, 7.8, 2.86), 'medal')
    # loose cartridge used by the reload
    m.bone('loose_round', 'gun', (-.62, 9.38, 1.9)); cartridge(m, 'loose_round', -.62, 9.38, 1.9-.75, 1.9+.55, .2, .5)
    m.bone('spent_case', 'gun', (-.62, 9.38, 1.9)); cartridge(m, 'spent_case', -.62, 9.38, 1.9-.65, 1.9+.55, .2, head=False)
    m.bone('muzzle_flash', 'gun', (0, B, -8.2))
    common(m, None, None, (2.55, 12.6, 15.2), (0, 11.05, 16.5), (0, 7.4, 2.9), None, -8)
    return m

def raging_bull():
    M = dict(MATS); M['rb'] = TXT('RAGING BULL', (34,35,38), (146,149,155)); M['mag'] = TXT('.44 MAGNUM', (34,35,38), (146,149,155))
    m = Model('raging_bull', M); B = 10.0; C = 9.34
    m.bone('root', None, (0, 7.6, 2.6)); m.bone('gun', 'root', (0, 7.75, .8))
    m.bone('frame', 'gun', (0,0,0)); m.bone('barrel', 'gun', (0, B, -2)); m.bone('grip', 'gun', (0, 8, 2.8))
    b = 'barrel'; Z = -9.7
    m.cyl(b, 0, B, .60, Z, -1.95, 'steel', 16); m.box(b, (-.44, 8.75, Z+.02), (.44, B, -1.98), 'steel'); m.cyl(b, 0, 8.8, .44, Z+.05, -1.99, 'steel', 12)   # full underlug
    m.box(b, (-.5, 9.0, Z+.12), (.5, B, -2.2), 'steel2')
    m.cyl(b, 0, B, .36, Z-.03, Z+.05, 'steel2', 8); m.cyl(b, 0, B, .27, Z-.04, Z+.05, 'dark', 8)
    m.box(b, (-.27, B+.5, Z), (.27, B+.72, -1.95), 'steel'); m.box(b, (-.27, B+.94, Z), (.27, B+1.14, -1.95), 'steel')        # vent rib
    z = Z
    for i in range(6): m.box(b, (-.25, B+.66, z), (.25, B+1.0, z+.5), 'steel'); z += (abs(Z)-1.95-.5)/5
    m.box(b, (-.12, B+.7, Z+.1), (.12, B+.96, -2), 'dark')
    for s in (-1, 1):
        for i in range(4): m.box(b, (s*.28, B+.36, Z+.55+i*.42), (s*.50, B+.52, Z+.80+i*.42), 'dark', rot=(0,0,-s*0), pivot=None)   # porting
        y0, y1 = B-.42, B+.16
    m.box(b, (.602, B-.35, -7.1), (.612, B+.35, -2.6), 'steel', faces={'west': 'rb'}); m.box(b, (-.612, B-.35, -6.9), (-.602, B+.35, -2.8), 'steel', faces={'east': 'mag'})
    m.box(b, (-.08, B+1.1, Z+.25), (.08, B+1.42, Z+1.25), 'black'); m.box(b, (-.075, B+1.12, Z+.95), (.075, B+1.62, Z+1.3), 'black', rot=(0,0,0)); m.box(b, (-.08, B+1.3, Z+.6), (.08, B+1.52, Z+1.25), 'black')
    m.box(b, (-.055, B+1.3, Z+1.28), (.055, B+1.6, Z+1.32), 'red')
    f = 'frame'
    m.box(f, (-.6, 8.35, -2.0), (.6, 10.75, -1.2), 'steel'); m.cyl(f, 0, B, .66, -2.02, -1.2, 'steel', 16)
    m.box(f, (-.5, 7.98, -1.95), (.5, 8.3, 2.5), 'steel'); m.box(f, (-.44, 10.55, -2.0), (.44, 11.0, 2.5), 'steel'); m.box(f, (-.3, 10.95, -2.0), (.3, 11.14, 2.3), 'steel')
    m.cyl(f, 0, C, 1.02, 1.24, 1.7, 'steel', 16); m.box(f, (-.56, 8.0, 1.24), (.56, 10.6, 2.45), 'steel'); m.box(f, (-.5, 8.1, 2.4), (.5, 9.95, 3.0), 'steel')
    m.box(f, (-.5, 9.6, 2.3), (.5, 10.7, 2.95), 'steel', rot=(32,0,0), pivot=(0,9.8,2.9))
    for x, y, zz in ((.56, 8.55, 1.6), (.5, 8.5, 2.7), (.6, 8.7, -1.6)): m.box(f, (-x-.02, y-.1, zz-.1), (x+.02, y+.1, zz+.1), 'steel2')
    m.box(f, (-.34, 11.1, 1.0), (.34, 11.24, 2.5), 'black'); m.box(f, (-.4, 11.18, 2.15), (-.09, 11.55, 2.5), 'black'); m.box(f, (.09, 11.18, 2.15), (.4, 11.55, 2.5), 'black'); m.box(f, (-.4, 11.18, 2.16), (.4, 11.36, 2.49), 'black')
    trigger_guard(m, f, 8.05, 6.55, -.9, 1.9, .46, 'steel')
    m.bone('latch', 'gun', (.6, 9.75, 2.0)); m.box('latch', (.54, 9.45, 1.75), (.74, 9.95, 2.35), 'steel2'); m.box('latch', (.7, 9.5, 2.05), (.8, 9.9, 2.33), 'black')
    # swing-out cylinder: crane pivots low on the left (+x) side
    m.bone('crane', 'gun', (.42, 8.32, 0)); m.box('crane', (-.2, 8.3, -1.95), (.58, 8.75, -1.22), 'steel2'); m.box('crane', (-.2, 8.6, -1.93), (.2, 9.4, -1.24), 'steel2'); m.cyl('crane', 0, C, .17, -1.9, -1.1, 'steel2', 8)
    m.bone('cylinder', 'crane', (0, C, 0)); drum(m, 'cylinder', C, 1.12, -1.18, 1.16, .66, .235, 'steel', 'steel2', None)
    m.bone('ejector', 'cylinder', (0, C, 1.2)); m.cyl('ejector', 0, C, .12, -.9, 1.2, 'steel2', 6); m.cyl('ejector', 0, C, .42, 1.12, 1.215, 'steel2', 6)
    m.bone('cases', 'cylinder', (0, C, 1.2))
    for i in range(6):
        a = math.radians(60*i); n = 'case%d' % (i+1); m.bone(n, 'cases', (.66*math.sin(a), C+.66*math.cos(a), 1.2)); cartridge(m, n, .66*math.sin(a), C+.66*math.cos(a), -.35, 1.17, .21, .4, 'copper')
    m.bone('loader', 'cylinder', (0, C, 1.4)); m.cyl('loader', 0, C, .88, 1.3, 1.75, 'black', 12); m.cyl('loader', 0, C, .4, 1.75, 2.3, 'black', 8); m.cyl('loader', 0, C, .47, 2.0, 2.25, 'red', 8)
    for i in range(6):
        a = math.radians(60*i); n = 'fresh%d' % (i+1); m.bone(n, 'loader', (.66*math.sin(a), C+.66*math.cos(a), 1.2)); cartridge(m, n, .66*math.sin(a), C+.66*math.cos(a), -.35, 1.17, .21, .4, 'copper')
    m.bone('trigger', 'gun', (0, 8.2, .85)); m.box('trigger', (-.16, 7.4, .65), (.16, 8.25, .98), 'steel2', rot=(12,0,0), pivot=(0,8.2,.85)); m.box('trigger', (-.16, 6.9, .7), (.16, 7.5, .92), 'steel2', rot=(-14,0,0), pivot=(0,7.45,.8))
    h = 'hammer'; m.bone(h, 'gun', (0, 9.1, 2.6))
    m.box(h, (-.16, 9.0, 2.35), (.16, 10.55, 3.0), 'steel2'); m.box(h, (-.16, 10.3, 2.42), (.16, 10.95, 3.1), 'steel2'); m.box(h, (-.22, 10.72, 2.95), (.22, 10.95, 3.62), 'steel2', rot=(-24,0,0), pivot=(0,10.8,3.0))
    for i in range(3): m.box(h, (-.2, 10.95, 3.1+i*.17), (.2, 10.99, 3.18+i*.17), 'dark', rot=(-24,0,0), pivot=(0,10.8,3.0))
    # soft rubber grip with the red recoil insert down the back
    P = smooth([(8.9,2.75,1.3),(8.0,2.85,1.35),(7.2,3.05,1.5),(6.4,3.35,1.62),(5.6,3.68,1.66),(4.8,4.02,1.75)], 7)
    swept(m, 'grip', P, .98, 'rubber', 1.0); swept(m, 'grip', P, 1.24, 'rubber', .66, dz=.02, cap=-.02)
    swept(m, 'grip', P[1:], .5, 'red', .3, dz=.66)
    for (y, zz) in ((7.3, 2.3), (6.5, 2.58), (5.7, 2.92)): m.box('grip', (-.42, y-.24, zz-.18), (.42, y+.2, zz+.4), 'rubber', rot=(25,0,0), pivot=(0,y,zz))
    m.box('grip', (-.5, 4.5, 3.1), (.5, 4.72, 4.95), 'rubber', rot=(23,0,0), pivot=(0,4.7,4.05))
    for s in (-1,1): m.box('grip', (s*.6, 7.3, 2.95), (s*.64, 7.7, 3.35), 'medal')
    m.bone('muzzle_flash', 'gun', (0, B, Z-.15))
    common(m, None, None, (2.7, 12.9, 15.8), (0, 11.58, 17.0), (0, 7.4, 3), None, Z)
    return m

if __name__ == '__main__':
    import os; os.makedirs('out', exist_ok=True)
    for f in (peacemaker, raging_bull):
        m = f(); m.save(f'out/{m.name}.geo.json', f'out/{m.name}.png'); print(m.name, sum(len(b['cubes']) for b in m.bones.values()), 'cubes, atlas row', m.atlas.y)
