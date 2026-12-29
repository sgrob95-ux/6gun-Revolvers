"""The 2.500 Magnum: a five-shot double-action revolver for a 2.5 inch round. Grip, trigger and hammer are the size of a normal gun, everything in front of them is not.
-z is forward, +x is the shooter's left."""
import math, numpy as np
from geo import *

FONT.update({'0': '111101101101111', '2': '111001111100111', '-': '000000111000000'})
def label(txt, fg, bg):                             # like text_art, but with an M that is five wide
    a = text_art(txt, fg, bg); o = []
    for i, ch in enumerate(txt):
        g = a[:, i*4:i*4+4]
        if ch == 'M':
            g = np.repeat(a[:1, :1], 7, 0).repeat(6, 1)
            for y, r in enumerate(('10001', '11011', '10101', '10001', '10001')):
                for x, b in enumerate(r):
                    if b == '1': g[y+1, x+1, :3] = fg
        o.append(g)
    return dict(art=np.concatenate([*o, a[:, :1]], 1))
MATS = {
 'blue': dict(c=(47,50,60), n=.03, edge=.24, brush=.02), 'blued': dict(c=(33,35,43), n=.03, edge=.2), 'black': dict(c=(30,30,33), n=.05, edge=.22), 'dark': dict(c=(10,10,12), n=.05, edge=0),
 'steel': dict(c=(158,161,167), n=.015, brush=.03, edge=.15), 'steel2': dict(c=(112,115,122), n=.02, brush=.03, edge=.18), 'gold': dict(c=(206,160,66), n=.025, edge=.16, brush=.015),
 'wood': dict(c=(112,60,30), n=.03, grain=.12, edge=.08), 'rubber': dict(c=(28,28,30), n=.09, edge=.12), 'red': dict(c=(206,38,30), n=.04, edge=.1),
 'brass': dict(c=(206,164,74), n=.03, edge=.14), 'brassd': dict(c=(150,114,48), n=.03, edge=.1), 'copper': dict(c=(190,108,66), n=.03, edge=.12), 'primer': dict(c=(188,176,150), n=.02, edge=.1),
 'cal': label('2.500 MAGNUM', (214,170,72), (47,50,60)),
}
SHOTS = 5
B, C = 12.4, 10.9                                   # bore axis, cylinder axis
RC = B-C                                            # chambers around the cylinder axis
R0, CH = 2.5, .72                                   # radius of the cylinder and of a chamber
Z0, Z1 = -3.4, 1.3                                  # front and rear of the cylinder
MUZ = -18.6
CRANE = (1.0, 8.3, 0)
OUT = np.array([3.48, 9.57, Z1])                    # rear centre of the cylinder once it is swung out by 84 degrees
SIGHT = 15.12

def smooth(path, n):
    p = np.array(path, float); t = np.linspace(0, len(p)-1, n+1); i = np.minimum(t.astype(int), len(p)-2); u = (t-i)[:, None]
    a, b, c, d = p[np.maximum(i-1, 0)], p[i], p[i+1], p[np.minimum(i+2, len(p)-1)]
    return ((2*b) + (c-a)*u + (2*a-5*b+4*c-d)*u**2 + (3*b-a-3*c+d)*u**3) / 2
def swept(m, bone, path, w, mat, scale=1.0, dz=0., cap=0.):
    for (y0, z0, d0), (y1, z1, d1) in zip(path, path[1:]):
        L = math.hypot(y1-y0, z1-z0); ang = math.degrees(math.atan2(z1-z0, y0-y1)); d = (d0+d1)/2*scale; cy, cz = (y0+y1)/2, (z0+z1)/2
        m.box(bone, (-w/2, cy-L/2-.1-cap, cz-d/2+dz), (w/2, cy+L/2+.1+cap, cz+d/2+dz), mat, rot=(ang, 0, 0), pivot=(0, cy, cz))

def cartridge(m, bone, x, y, z, head):
    """Its rim is at z. The bullet sits in a bone of its own, so that a fired case can be shown without it."""
    L = Z1-Z0-.35; r = CH*.95
    m.cyl(bone, x, y, r, z-L+1.0, z-.1, 'brass', 12); m.cyl(bone, x, y, r*1.02, z-.62, z-.45, 'brassd', 12); m.cyl(bone, x, y, r*1.13, z-.1, z+.05, 'brass', 12)
    m.cyl(bone, x, y, r*.36, z+.05, z+.062, 'primer', 8); m.cyl(bone, x, y, r*.8, z-L+.985, z-L+1.03, 'dark', 12)
    m.bone(head, bone, (x, y, z-L+1)); m.cyl(head, x, y, r*.93, z-L+.45, z-L+1.06, 'copper', 12); m.cyl(head, x, y, r*.74, z-L+.12, z-L+.5, 'copper', 12); m.cyl(head, x, y, r*.45, z-L, z-L+.15, 'dark', 8)
def around(i, r=RC): a = math.radians(360/SHOTS*i); return r*math.sin(a), C+r*math.cos(a)

def drum(m, b):
    R = R0; step = 360/SHOTS
    m.cyl(b, 0, C, R*.905, Z0+.03, Z1, 'steel', 20); m.cyl(b, 0, C, R, Z1-1.75, Z1-.08, 'steel', 20); m.cyl(b, 0, C, R*1.004, Z1-1.35, Z1-1.2, 'gold', 20)
    for i in range(SHOTS):
        for o in (-14, 0, 14):                       # lands between the flutes
            m.box(b, (-.15*R, C+R*.8, Z0+.06), (.15*R, C+R*(.992 if o else .996), Z1-1.7), 'steel', rot=(0, 0, step*i+step/2+o), pivot=(0, C, 0))
        m.box(b, (-.12*R, C+R*.88, Z0+.3), (.12*R, C+R*.912, Z1-1.8), 'steel2', rot=(0, 0, step*i), pivot=(0, C, 0))
        x, y = around(i); m.cyl(b, x, y, CH*1.08, Z0-.004, Z0+.05, 'steel2', 12); m.cyl(b, x, y, CH, Z0-.012, Z0+.05, 'dark', 12)
        m.box(b, (-.14, C+R*.98, Z1-.7), (.14, C+R*1.006, Z1-.36), 'dark', rot=(0, 0, step*i+18), pivot=(0, C, 0))
    m.cyl(b, 0, C, .5, Z0-.08, Z0+.05, 'steel2', 12); m.cyl(b, 0, C, .55, Z1-.02, Z1+.03, 'steel2', 10)

def trigger_guard(m, bone, y1, y0, z0, z1, w, mat):
    t = .16
    m.box(bone, (-w/2, y0, z0+.35), (w/2, y0+t, z1-.4), mat); m.box(bone, (-w/2, y0+.33, z0-.02), (w/2, y1, z0+t), mat); m.box(bone, (-w/2, y0+.38, z1-t), (w/2, y1, z1+.02), mat)
    m.box(bone, (-w/2+.002, y0+.13, z0), (w/2-.002, y0+.13+t, z0+.56), mat, rot=(-42,0,0), pivot=(0, y0+.2, z0+.2)); m.box(bone, (-w/2+.002, y0+.15, z1-.58), (w/2-.002, y0+.15+t, z1+.02), mat, rot=(42,0,0), pivot=(0, y0+.22, z1-.22))

def common(m, idle, iron):
    m.bone('lefthand', 'root', (-6, 19, 0)); m.bone('lefthand_pos', 'lefthand', (0, 8, 0)); m.bone('righthand', 'root', (6, 19, 0)); m.bone('righthand_pos', 'righthand', (0, 8, 0)); m.bone('constraint', 'root', (0, 6.4, 3.8))
    m.bone('positioning'); m.bone('fixed', 'positioning', (.7, 10.6, -5.5), (0, 90, 0)); m.bone('ground', 'positioning', (0, 3.2, -3)); m.bone('thirdperson_hand', 'positioning', (0, 6.2, 3.9))
    m.bone('view'); m.bone('iron_view', 'view', iron); m.bone('idle_view', 'view', idle); m.bone('refit_view', 'view', (22, 11.4, -5), (0, 89.9, 0)); m.bone('camera', None, idle)

def mag2500():
    m = Model('mag2500', dict(MATS), 1024); m.bone('root', None, (0, 7.6, 2.6)); m.bone('gun', 'root', (0, 7.75, .8)); m.bone('frame', 'gun', (0, 0, 0)); m.bone('barrel', 'gun', (0, B, -4)); m.bone('grip', 'gun', (0, 8, 2.8))
    b = 'barrel'; E = MUZ+2.7                                                      # E: rear of the compensator
    m.cyl(b, 0, B, 1.22, E-.1, -4.3, 'blue', 20); m.box(b, (-.86, C-.45, E+.1), (.86, B, -4.32), 'blue'); m.cyl(b, 0, C-.42, .86, E+.16, -4.34, 'blue', 16)       # full underlug
    m.box(b, (-1.0, B-1.0, E+.7), (1.0, B-.5, -4.6), 'blued')
    for z in (-6.2, -8.4, -10.6, -12.8):
        for s in (-1, 1): m.box(b, (s*.84, C-.4, z-.75), (s*.875, C+.02, z+.75), 'dark')
    # compensator
    m.cyl(b, 0, B, 1.45, MUZ+.25, E, 'blue', 20); m.cyl(b, 0, B, 1.36, MUZ, MUZ+.3, 'blue', 20); m.cyl(b, 0, B, 1.475, E-.35, E-.12, 'gold', 20); m.cyl(b, 0, B, 1.24, -4.75, -4.55, 'gold', 20)
    m.cyl(b, 0, B, 1.02, MUZ-.03, MUZ+.05, 'steel2', 16); m.cyl(b, 0, B, CH, MUZ-.045, MUZ+.05, 'dark', 16)
    for i in range(3):
        for s in (-1, 1):
            z = MUZ+.55+i*.6; m.box(b, (s*1.2, B-.5, z), (s*1.462, B+.5, z+.3), 'dark'); m.box(b, (-.42, B+1.2, z), (.42, B+1.462, z+.3), 'dark', rot=(0, 0, s*38), pivot=(0, B, 0))
    # vented rib
    m.box(b, (-.42, B+1.1, E), (.42, B+1.34, -4.0), 'blue'); m.box(b, (-.2, B+1.3, E+.2), (.2, B+1.75, -4.1), 'dark'); m.box(b, (-.42, B+1.72, E), (.42, B+2.0, -4.0), 'blue'); n = 7
    for i in range(n): z = E+(abs(E)-4.0-.8)/(n-1)*i; m.box(b, (-.4, B+1.25, z), (.4, B+1.8, z+.8), 'blue')
    for i in range(18): m.box(b, (-.3, B+1.99, E+1.9+i*.5), (.3, B+2.015, E+2.1+i*.5), 'dark')
    for s in (-1, 1): m.box(b, (s*1.1, B-.5, -13.6), (s*1.245, B+.42, -6.0), 'blue', faces={('west' if s > 0 else 'east'): 'cal'})
    F0 = B+2.0; m.box(b, (-.13, F0-.05, E+.1), (.13, F0+.3, E+1.7), 'black'); m.box(b, (-.12, F0+.2, E+.55), (.12, SIGHT-.08, E+1.5), 'black'); m.box(b, (-.12, F0+.1, E+.75), (.12, SIGHT, E+1.5), 'black'); m.box(b, (-.085, SIGHT-.42, E+1.48), (.085, SIGHT-.06, E+1.54), 'red')
    # frame around the cylinder
    f = 'frame'; W = .98
    m.box(f, (-W, 8.2, -4.55), (W, B+.9, -3.55), 'blue'); m.cyl(f, 0, B, 1.36, -4.6, -3.55, 'blue', 20)
    m.box(f, (-.8, 7.6, -4.5), (.8, 8.28, 2.6), 'blue'); m.box(f, (-.78, C+R0+.06, -4.5), (.78, B+1.62, 2.4), 'blue'); m.box(f, (-.55, B+1.55, -4.45), (.55, B+1.86, 2.2), 'blue'); m.box(f, (-.42, B+1.8, -4.1), (.42, B+2.0, 1.0), 'blued')
    m.cyl(f, 0, C, R0*.93, Z1+.1, Z1+.6, 'blue', 20); m.box(f, (-.95, 7.65, Z1+.1), (.95, B+1.4, 2.62), 'blue'); m.box(f, (-.72, 7.8, 2.5), (.72, 11.2, 3.35), 'blue')
    for s in (-1, 1):                               # cheeks beside the hammer
        m.box(f, (s*.3, 11.0, 2.5), (s*.71, 12.5, 3.3), 'blue'); m.box(f, (s*.305, 11.9, 2.45), (s*.705, 13.75, 3.25), 'blue', rot=(26, 0, 0), pivot=(0, 12.4, 3.25))
    for x, y, z in ((.96, 8.7, 1.95), (.8, 8.0, -3.6), (.73, 8.5, 3.05), (.99, 9.2, -4.05), (.96, 12.9, 2.05)): m.box(f, (-x-.03, y-.13, z-.13), (x+.03, y+.13, z+.13), 'gold')
    m.box(f, (-.5, B+1.84, 1.1), (.5, B+2.1, 2.5), 'black'); m.box(f, (-.56, B+2.05, 2.0), (-.15, SIGHT, 2.45), 'black'); m.box(f, (.15, B+2.05, 2.0), (.56, SIGHT, 2.45), 'black'); m.box(f, (-.5, B+2.05, 2.02), (.5, SIGHT-.42, 2.42), 'black')
    for s in (-1, 1): m.box(f, (s*.27, SIGHT-.3, 2.44), (s*.42, SIGHT-.14, 2.47), 'gold')
    trigger_guard(m, f, 7.75, 5.4, -1.7, 2.3, .7, 'blue')
    m.bone('latch', 'gun', (1.0, 11.2, 2.0)); m.box('latch', (.9, 10.9, 1.95), (1.2, 11.7, 2.55), 'steel2'); m.box('latch', (1.15, 11.0, 2.2), (1.28, 11.6, 2.52), 'black')
    # the cylinder swings out on its crane, which turns low on the left
    m.bone('crane', 'gun', CRANE); m.box('crane', (.1, 8.32, -4.4), (1.1, 9.2, -3.52), 'steel2'); m.box('crane', (-.4, 8.9, -4.38), (.6, 10.9, -3.54), 'steel2'); m.cyl('crane', 0, C, .42, -4.36, -3.0, 'steel2', 12)
    m.bone('cylinder', 'crane', (0, C, 0)); drum(m, 'cylinder')
    m.bone('ejector', 'cylinder', (0, C, Z1)); m.cyl('ejector', 0, C, .2, -6.4, Z1, 'steel2', 8); m.cyl('ejector', 0, C, .3, -6.7, -6.2, 'steel', 8); m.cyl('ejector', 0, C, .92, Z1-.05, Z1+.045, 'steel2', 10)
    m.bone('cases', 'cylinder', (0, C, Z1))
    for i in range(SHOTS): x, y = around(i); n = f'case{i+1}'; m.bone(n, 'cases', (x, y, Z1)); cartridge(m, n, x, y, Z1, n+'_head')
    L = Z1+.12
    m.bone('loader', 'cylinder', (0, C, L)); m.cyl('loader', 0, C, 2.2, L, L+.55, 'black', 20); m.cyl('loader', 0, C, 2.22, L+.18, L+.34, 'gold', 20); m.cyl('loader', 0, C, .62, L+.5, L+1.5, 'black', 12); m.cyl('loader', 0, C, .8, L+1.0, L+1.4, 'red', 12)
    for i in range(SHOTS): x, y = around(i); n = f'fresh{i+1}'; m.bone(n, 'loader', (x, y, Z1)); cartridge(m, n, x, y, Z1+.06, n+'_head')
    m.bone('trigger', 'gun', (0, 7.9, .85)); m.box('trigger', (-.22, 6.8, .55), (.22, 7.95, 1.05), 'gold', rot=(12,0,0), pivot=(0,7.9,.85)); m.box('trigger', (-.22, 5.95, .64), (.22, 6.95, .96), 'gold', rot=(-14,0,0), pivot=(0,6.9,.8))
    h = 'hammer'; m.bone(h, 'gun', (0, 10.9, 3.0)); m.box(h, (-.24, 10.8, 2.7), (.24, 13.1, 3.5), 'steel2'); m.box(h, (-.24, 12.6, 2.6), (.24, 13.7, 3.6), 'steel2'); m.box(h, (-.1, B-.1, 2.4), (.1, B+.1, 2.8), 'steel')
    m.box(h, (-.34, 13.35, 3.4), (.34, 13.7, 4.5), 'steel2', rot=(-22,0,0), pivot=(0,13.5,3.5))
    for i in range(4): m.box(h, (-.31, 13.69, 3.66+i*.2), (.31, 13.74, 3.75+i*.2), 'dark', rot=(-22,0,0), pivot=(0,13.5,3.5))
    # walnut grip with a rubber back, as oversized as the rest of the gun
    P = smooth([(10.2,2.9,1.9),(9.0,3.1,2.1),(7.6,3.45,2.3),(6.0,4.0,2.45),(4.3,4.7,2.55),(2.4,5.5,2.95)], 10)
    swept(m, 'grip', P, 1.55, 'wood', 1.0); swept(m, 'grip', P, 1.98, 'wood', .7, dz=.02, cap=-.02); swept(m, 'grip', P[1:], .9, 'rubber', .34, dz=.98)
    for y, z in ((6.9, 2.65), (5.7, 3.03), (4.5, 3.5), (3.3, 4.0)): m.box('grip', (-.66, y-.36, z-.25), (.66, y+.3, z+.6), 'wood', rot=(24,0,0), pivot=(0,y,z))
    m.box('grip', (-1.02, 1.95, 3.95), (1.02, 2.4, 7.25), 'gold', rot=(23,0,0), pivot=(0,2.2,5.55))
    for s in (-1, 1): m.box('grip', (s*.95, 7.0, 3.25), (s*1.03, 7.7, 3.95), 'gold')
    m.bone('muzzle_flash', 'gun', (0, B, MUZ-.2)); common(m, (5.2, 16.3, 16.2), (0, SIGHT+.02, 19.5)); return m
