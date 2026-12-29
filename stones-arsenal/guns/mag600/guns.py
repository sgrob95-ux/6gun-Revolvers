"""The .600 Magnum: a five-shot double-action hunting revolver. Built and painted in the manner of the Raging Bull .500 of Daffa's Arsenal
(cool stainless steel in few shades and big texels, black rubber grip with a red back strap), but every cube and every texel is our own.
-z is forward, +x is the shooter's left."""
import math, numpy as np
from geo import *

STEEL = [(33,40,43), (52,62,66), (73,85,89), (95,108,112), (117,131,135), (141,156,160), (171,187,192), (205,221,226), (232,243,247)]
RUBBER = [(12,13,15), (20,21,24), (28,31,33), (37,42,44), (49,56,58), (63,71,73)]
RED = [(92,16,18), (124,22,24), (156,32,32), (186,48,46), (208,72,66)]
GOLD = [(120,78,34), (166,114,56), (204,154,92), (236,204,150), (250,238,214)]
BRASS = [(110,72,24), (150,102,36), (190,138,52), (220,174,82), (242,212,134)]
COPPER = [(96,48,28), (136,72,42), (172,98,60), (202,130,88)]
FONT.update({'6': '111100111101111', '0': '111101101101111'})
def plate(txt, bg, fg):                             # letters cut into the steel, on the texel grid of the rest
    a = text_art(txt, fg, bg)[1:6]; o = []
    for i, ch in enumerate(txt):                    # an M needs five texels to be told from an H, the gap gives them up
        q = a[:, i*4:i*4+4]
        if ch == ' ': q = q[:, :2]
        if ch == 'M': q = np.repeat(a[:, :1], 6, 1); q[np.array([[c == '1' for c in '0'+r] for r in ('10001', '11011', '10101', '10001', '10001')]), :3] = fg
        o.append(q)
    a = np.concatenate([*o, a[:, :1]], 1); g = np.random.default_rng(6); cut = (a[..., :3] == fg).all(-1); x = 0
    for r in range(5):
        x = 0
        while x < a.shape[1]: l = int(g.integers(3, 8)); a[r, x:x+l, :3] = STEEL[int(g.choice([4, 4, 5]))]; x += l
    a[cut, :3] = fg; return dict(art=a)
def shades(name, **k): return {name+(f'{d:+d}' if d else ''): dict(ramp=k['ramp'], at=k['at']+d, n=k.get('n', 1), lit=k.get('lit', 1)) for d in (-2, -1, 0, 1, 2)}
MATS = {**shades('steel', ramp=STEEL, at=4), **shades('dim', ramp=STEEL, at=2.5), **shades('brass', ramp=BRASS, at=2, n=.6), **shades('copper', ramp=COPPER, at=1.6, n=.6), **shades('ink', ramp=RUBBER, at=2, n=.7),
 'hole': dict(ramp=[(9,10,12), (15,16,18)], at=0, n=0, lit=0, rim=0), 'black': dict(ramp=RUBBER, at=3, n=.7), 'rubber': dict(ramp=RUBBER, at=3, n=.7), 'inlay': dict(ramp=RUBBER, at=1.6, n=.6, dots=.9, rim=0),
 'red': dict(ramp=RED, at=2.4, n=1), 'dot': dict(ramp=[(222,60,46)], at=0, n=0), 'gold': dict(ramp=GOLD, at=2.4, n=1.2), 'primer': dict(ramp=GOLD, at=3, n=0),
 'cal': plate('600 MAG', STEEL[4], STEEL[1]),
}
SHOTS = 5
B, C = 12.0, 10.85                                  # bore axis, cylinder axis
RC = B-C                                            # chambers around the cylinder axis
R0, CH = 1.9, .5                                    # radius of the cylinder and of a chamber
Z0, Z1 = -3.0, 1.2                                  # front and rear of the cylinder
MUZ = -17.0
CRANE = (.8, 8.75, 0)
OUT = np.array([2.98, 9.77, Z1])                    # rear centre of the cylinder once it is swung out by 84 degrees
SIGHT = 14.45

count = 0
def seg(m, bone, a, b, x, d, mat, faces=None, over=.06):
    """A bar from a to b (both y, z), x wide and d thick."""
    global count; count += 1; x += .012*(count % 4)      # neighbours never share a plane, which would flicker
    L = math.hypot(b[0]-a[0], b[1]-a[1]); ang = math.degrees(math.atan2(b[1]-a[1], a[0]-b[0])); cy, cz = (a[0]+b[0])/2, (a[1]+b[1])/2
    m.box(bone, (-x/2, cy-L/2-over, cz-d/2), (x/2, cy+L/2+over, cz+d/2), mat, rot=(ang, 0, 0), pivot=(0, cy, cz), faces=faces)

def cartridge(m, bone, x, y, z, head):
    """Its rim is at z. The bullet sits in a bone of its own, so that a fired case can be shown without it."""
    L = Z1-Z0-.5; r = CH*.94
    m.cyl(bone, x, y, r, z-L+.9, z-.1, 'brass', 8); m.cyl(bone, x, y, r*1.16, z-.1, z+.05, 'brass', 8)
    m.cyl(bone, x, y, r*.4, z+.05, z+.065, 'primer', 4); m.cyl(bone, x, y, r*.78, z-L+.88, z-L+.92, 'hole', 8)
    m.bone(head, bone, (x, y, z-L+.9)); m.cyl(head, x, y, r*.9, z-L+.4, z-L+.95, 'copper', 8); m.cyl(head, x, y, r*.62, z-L, z-L+.42, 'copper-1', 8)
def around(i, r=RC): a = math.radians(360/SHOTS*i); return r*math.sin(a), C+r*math.cos(a)

def drum(m, b):
    R = R0; step = 360/SHOTS
    m.cyl(b, 0, C, R*.88, Z0+.02, Z1, 'dim', 10, turn=18); m.cyl(b, 0, C, R, Z1-1.6, Z1-.06, 'steel', 20)
    for i in range(SHOTS):                           # broad lands, with the flutes between them
        for o in (-13, 13): m.box(b, (-.42, C+R*.7, Z0), (.42, C+R*(.985 if o > 0 else .98), Z1-1.55), 'steel', rot=(0, 0, step*i+step/2+o), pivot=(0, C, 0))
        x, y = around(i); m.cyl(b, x, y, CH, Z0-.012, Z0+.05, 'hole', 8)
        m.box(b, (-.16, C+R*.98, Z1-.66), (.16, C+R*1.008, Z1-.33), 'hole', rot=(0, 0, step*i+18), pivot=(0, C, 0))
    m.cyl(b, 0, C, .4, Z0-.1, Z0+.05, 'dim', 8)

def common(m, idle, iron):
    m.bone('lefthand', 'root', (-6, 19, 0)); m.bone('lefthand_pos', 'lefthand', (0, 8, 0)); m.bone('righthand', 'root', (6, 19, 0)); m.bone('righthand_pos', 'righthand', (0, 8, 0)); m.bone('constraint', 'root', (0, 6.4, 3.8))
    m.bone('positioning'); m.bone('fixed', 'positioning', (.7, 9.6, -5), (0, 90, 0)); m.bone('ground', 'positioning', (0, 3.2, -3)); m.bone('thirdperson_hand', 'positioning', (0, 6.2, 3.9))
    m.bone('view'); m.bone('iron_view', 'view', iron); m.bone('idle_view', 'view', idle); m.bone('refit_view', 'view', (22, 11.4, -5), (0, 89.9, 0)); m.bone('camera', None, idle)

def mag600():
    m = Model('mag600', dict(MATS), 512); m.bone('root', None, (0, 7.6, 2.6)); m.bone('gun', 'root', (0, 7.75, .8)); m.bone('frame', 'gun', (0, 0, 0)); m.bone('barrel', 'gun', (0, B, -4)); m.bone('grip', 'gun', (0, 8, 2.8))
    b = 'barrel'; Z = -3.7                                                         # Z: front of the frame
    m.cyl(b, 0, B, .92, MUZ, Z+.1, 'steel', 8, turn=22.5); m.cyl(b, 0, B, .74, MUZ-.12, MUZ+.05, 'dim', 8, turn=22.5); m.cyl(b, 0, B, CH, MUZ-.14, MUZ, 'hole', 8, turn=22.5)
    # full lug below, its front cut off at a slant, with a shroud for the ejector rod
    m.box(b, (-.62, C-.98, MUZ+1.5), (.62, B-.4, -5.7), 'steel', skip=('south',)); m.box(b, (-.62, C-.98, -5.75), (.62, C-.36, Z+.05), 'steel'); m.box(b, (-.12, C-.5, -5.75), (.12, C+.5, Z+.05), 'hole'); m.box(b, (-.62, C+.4, -5.75), (.62, B-.3, Z+.05), 'dim')
    m.cyl(b, 0, C-.98, .5, MUZ+1.7, Z+.05, 'steel', 8, turn=22.5); seg(m, b, (B-.55, MUZ+.6), (C-1.0, MUZ+1.75), 1.18, .8, 'steel'); m.box(b, (-.57, C-.3, MUZ+.9), (.57, B-.4, MUZ+1.6), 'steel'); m.box(b, (-.56, C-.9, MUZ+1.3), (.56, C-.2, MUZ+1.6), 'steel')
    for s in (-1, 1): m.box(b, (s*.6, C-1.36, -5.8-29/3), (s*.665, C-1.36+5/3, -5.8), 'steel', faces={('west' if s > 0 else 'east'): 'cal'})
    for s in (-1, 1):                               # ports left and right of the front sight
        for i in range(4): m.box(b, (-.22, B+.8, MUZ+.6+i*.62), (.22, B+.95, MUZ+.95+i*.62), 'hole', rot=(0, 0, s*45), pivot=(0, B, 0))
    # rib, carried by five posts
    m.box(b, (-.4, B+1.3, MUZ+.05), (.4, B+1.72, Z+.05), 'steel'); m.box(b, (-.18, B+.8, MUZ+3.2), (.18, B+1.35, Z), 'hole'); m.box(b, (-.38, B+.7, MUZ), (.38, B+1.35, MUZ+3.3), 'steel')
    for z in (-11.9, -9.7, -7.5, -5.3): m.box(b, (-.38, B+.75, z), (.38, B+1.34, z+.75), 'steel')
    m.box(b, (-.3, B+1.7, MUZ+.25), (.3, B+2.0, MUZ+3.2), 'steel'); seg(m, b, (B+1.95, MUZ+1.9), (B+1.45, MUZ+4.6), .56, .5, 'steel')
    m.box(b, (-.15, B+1.98, MUZ+.4), (.15, SIGHT, MUZ+1.9), 'black'); m.box(b, (-.1, SIGHT-.34, MUZ+1.88), (.1, SIGHT-.03, MUZ+1.95), 'dot')
    # frame around the cylinder
    f = 'frame'; W = .88
    m.box(f, (-W, 9.1, Z), (W, B+.55, Z0-.12), 'steel'); m.cyl(f, 0, B, 1.12, Z-.05, Z0-.12, 'steel', 8, turn=22.5); seg(m, f, (9.5, Z+.35), (8.1, Z+.75), W*1.96, .9, 'steel')
    m.box(f, (-.72, 8.05, Z+.4), (.72, C-R0-.06, 2.0), 'steel'); m.box(f, (-.66, C+R0+.05, Z+.02), (.66, B+1.45, 2.0), 'steel'); m.box(f, (-.46, B+1.4, Z+.02), (.46, B+1.74, 1.9), 'steel+1')
    m.cyl(f, 0, C, R0*.94, Z1+.09, Z1+.5, 'steel', 20); m.box(f, (-.84, 8.0, Z1+.1), (.84, B+.9, 2.1), 'steel'); m.box(f, (-.6, B+.7, 1.2), (.6, B+1.5, 2.3), 'steel')
    seg(m, f, (B+1.2, 1.75), (10.2, 3.5), 1.24, 1.1, 'steel', over=0); seg(m, f, (B-.4, 1.4), (8.4, 2.75), 1.5, 1.7, 'steel'); seg(m, f, (B-1.0, 1.7), (9.1, 2.4), 1.56, .9, 'dim')
    for y, z in ((10.9, 2.75), (8.55, 1.55), (8.4, -2.9)): m.box(f, (-.89, y-.17, z-.17), (.89, y+.17, z+.17), 'hole', rot=(35, 0, 0), pivot=(0, y, z))
    # rear sight on its long spring leaf
    m.box(f, (-.32, B+1.72, -1.0), (.32, B+1.86, 1.2), 'black'); seg(m, f, (B+1.85, .3), (B+2.1, 1.7), .66, .3, 'black'); m.box(f, (-.5, B+1.7, 1.45), (.5, SIGHT-.36, 2.0), 'black')
    for s in (-1, 1): m.box(f, (s*.17, SIGHT-.45, 1.65), (s*.5, SIGHT, 2.0), 'black')
    # round trigger guard out of short bars
    G = [(8.2, -2.35), (7.35, -2.0), (6.35, -1.55), (5.75, -.75), (5.6, .25), (5.75, 1.15), (6.5, 1.85), (7.9, 2.0)]
    for p, q in zip(G, G[1:]): seg(m, f, p, q, .6, .38, 'steel')
    m.bone('latch', 'gun', (.9, 10.4, 1.9)); m.box('latch', (.8, 10.1, 1.6), (1.02, 10.75, 2.35), 'dim')
    # the cylinder swings out on its crane, which turns low on the left
    m.bone('crane', 'gun', CRANE); m.box('crane', (.0, 8.75, Z+.03), (.92, 9.55, Z0-.1), 'dim'); m.box('crane', (-.34, 9.2, Z+.04), (.5, C, Z0-.11), 'dim'); m.cyl('crane', 0, C, .34, Z+.04, Z0+.1, 'dim', 8)
    m.bone('cylinder', 'crane', (0, C, 0)); drum(m, 'cylinder')
    m.bone('ejector', 'cylinder', (0, C, Z1)); m.cyl('ejector', 0, C, .17, -5.4, Z1, 'steel', 8); m.cyl('ejector', 0, C, .27, -5.65, -5.0, 'ink', 8); m.cyl('ejector', 0, C, .72, Z1-.05, Z1+.045, 'dim', 10)
    m.bone('cases', 'cylinder', (0, C, Z1))
    for i in range(SHOTS): x, y = around(i); n = f'case{i+1}'; m.bone(n, 'cases', (x, y, Z1)); cartridge(m, n, x, y, Z1, n+'_head')
    L = Z1+.12
    m.bone('loader', 'cylinder', (0, C, L)); m.cyl('loader', 0, C, 1.72, L, L+.5, 'ink', 10); m.cyl('loader', 0, C, .55, L+.45, L+1.3, 'ink', 8); m.cyl('loader', 0, C, .7, L+.95, L+1.5, 'red', 8)
    for i in range(SHOTS): x, y = around(i); n = f'fresh{i+1}'; m.bone(n, 'loader', (x, y, Z1)); cartridge(m, n, x, y, Z1+.06, n+'_head')
    m.bone('trigger', 'gun', (0, 8.1, .5)); T = [(8.2, .45), (7.4, .35), (6.75, .6), (6.35, .2)]
    for p, q in zip(T, T[1:]): seg(m, 'trigger', p, q, .36, .36, 'steel')
    h = 'hammer'; m.bone(h, 'gun', (0, 10.4, 2.8)); seg(m, h, (10.3, 2.8), (12.0, 2.75), .4, .8, 'steel'); seg(m, h, (12.0, 2.75), (13.0, 2.5), .4, .7, 'steel'); m.box(h, (-.1, B-.1, 1.9), (.1, B+.15, 2.5), 'dim')
    seg(m, h, (12.75, 2.7), (13.3, 3.8), .5, .36, 'dim'); 
    # rubber grip: bars from the frame down to the butt, finger grooves in front, a red strap down the back and an inlay on both sides
    P = [(10.55, 2.95), (9.3, 3.2), (7.9, 3.65), (6.4, 4.3), (4.8, 5.05), (3.1, 5.75), (1.9, 6.1)]; D = [1.5, 2.2, 2.5, 2.45, 2.5, 2.75, 2.6]; X = [1.5, 1.72, 1.84, 1.84, 1.84, 1.9, 1.78]
    for i, (p, q) in enumerate(zip(P, P[1:])): seg(m, 'grip', p, q, (X[i]+X[i+1])/2, (D[i]+D[i+1])/2, 'rubber', over=.14); seg(m, 'grip', p, q, (X[i]+X[i+1])/2+.1, (D[i]+D[i+1])/2*.56, 'inlay', over=.02+.02*(i % 2))
    for p, q in zip(P[1:], P[2:]):
        k = 1.36; dy, dz = q[0]-p[0], q[1]-p[1]; l = math.hypot(dy, dz); ny, nz = dz/l*k, -dy/l*k; seg(m, 'grip', (p[0]+ny, p[1]+nz), (q[0]+ny, q[1]+nz), 1.0, .5, 'red', over=.1)
    for y, z in ((6.75, 2.95), (5.15, 3.6), (3.55, 4.4)): m.box('grip', (-.76, y-.62, z-.4), (.76, y+.55, z+.9), 'rubber', rot=(24, 0, 0), pivot=(0, y, z)); m.box('grip', (-.6, y-.3, z-.58), (.6, y+.3, z), 'rubber', rot=(24, 0, 0), pivot=(0, y, z))
    seg(m, 'grip', (9.2, 1.95), (7.4, 2.45), 1.66, 1.3, 'rubber'); seg(m, 'grip', (2.9, 4.5), (1.75, 4.35), 1.5, 1.2, 'rubber')
    m.box('grip', (-.84, 1.35, 4.95), (.84, 1.95, 7.1), 'black', rot=(20, 0, 0), pivot=(0, 1.7, 6))
    for s in (-1, 1): m.box('grip', (s*.94, 3.15, 5.25), (s*1.04, 3.95, 6.05), 'gold', rot=(45, 0, 0), pivot=(0, 3.55, 5.65))
    m.bone('muzzle_flash', 'gun', (0, B, MUZ-.2)); common(m, (5.0, 16.0, 15.6), (0, SIGHT+.02, 18.5)); return m
