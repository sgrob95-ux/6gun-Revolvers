"""The XM29 OICW: a 5.56 mm rifle (the KE module, below) and a 20 mm airburst launcher (the HE module, above and in the stock) with one trigger, and the
fire control box on top. Modelled after the layout and the sizes of the real prototype.
One unit is about 26 mm. -z is forward, +x is the shooter's left, so the ejection ports are at -x."""
import math, numpy as np
from geo import *

FONT.update({k: v for k, v in {'2': '111001111100111', '9': '111101111001111', 'X': '101101010101101', 'E': '111100110100111', 'W': '101101111111101', 'H': '101101111101101', 'K': '101110100110101', 'F': '111100110100100', '0': '111101101101111', '3': '111001011001111', '6': '111100111101111', 'P': '111101111100100', 'S': '111100111001111'}.items() if k not in FONT})
TXT = lambda t, fg, bg: dict(art=text_art(t, fg, bg))
OLIVE, BLACK, PALE = (88, 92, 76), (36, 37, 39), (188, 186, 168)
MATS = {
 'olive': dict(c=OLIVE, n=.03, edge=.15), 'olive2': dict(c=(72,76,62), n=.035, edge=.16), 'olive3': dict(c=(104,108,90), n=.03, edge=.16),
 'black': dict(c=BLACK, n=.04, edge=.24), 'poly': dict(c=(46,47,49), n=.045, edge=.2), 'poly2': dict(c=(58,59,61), n=.04, edge=.2), 'rubber': dict(c=(24,24,26), n=.07, edge=.12), 'dark': dict(c=(12,12,14), n=.05, edge=0),
 'steel': dict(c=(92,95,101), n=.02, brush=.03, edge=.17), 'gun': dict(c=(56,58,62), n=.025, brush=.03, edge=.22), 'bright': dict(c=(166,169,174), n=.015, brush=.03, edge=.15),
 'brass': dict(c=(204,162,74), n=.03, edge=.14), 'copper': dict(c=(184,108,66), n=.03, edge=.12), 'white': dict(c=(206,204,190), n=.02, edge=.1), 'red': dict(c=(176,44,34), n=.03, edge=.12), 'yellow': dict(c=(214,172,52), n=.03, edge=.12),
 'lens': dict(c=(56,44,96), n=.06, edge=.25), 'glass': dict(c=(118,36,40), n=.05, edge=.2), 'teal': dict(c=(40,88,92), n=.05, edge=.25),
 'name': TXT('XM29 OICW', PALE, OLIVE), 'he': TXT('20 MM', PALE, (72,76,62)), 'ke': TXT('5.56', PALE, (46,47,49)), 'fcs': TXT('FCS', PALE, OLIVE),
}
HB, KB = 10.0, 7.0                                   # the two bore axes: 20 mm and 5.56 mm
TOP = 11.6                                           # top of the body, the fire control sits on it
BUTT = 12.2                                          # rear end
MUZ, KMUZ = -22.6, -19.6                             # ends of the 20 mm and the 5.56 mm barrel
HM = (6.9, 7.2)                                      # 20 mm magazine: height of its top and middle, y and z
KM = (4.9, -6.6)                                     # 5.56 mm magazine, the same
SY = 2.35                                            # line of sight above the bottom of the fire control
SZ = -3.2                                            # where the fire control sits

def bar(m, bone, a, b, w, t, mat, cap=.05, x=0):
    (y0, z0), (y1, z1) = a, b; L = math.hypot(y1-y0, z1-z0); g = math.degrees(math.atan2(z1-z0, y0-y1)); cy, cz = (y0+y1)/2, (z0+z1)/2
    m.box(bone, (x-w/2, cy-L/2-cap, cz-t/2), (x+w/2, cy+L/2+cap, cz+t/2), mat, rot=(g, 0, 0), pivot=(0, cy, cz))
def ring(m, b, cx, cy, r, t, z0, z1, mat, n=12):
    h = r*math.tan(math.pi/n)+.01
    for i in range(n): m.box(b, (cx-h, cy+r-t, z0), (cx+h, cy+r, z1), mat, rot=(0, 0, 360/n*i), pivot=(cx, cy, 0))
def both(m, bone, x0, x1, lo, hi, mat, **k):
    for s in (-1, 1): m.box(bone, (s*x0, *lo), (s*x1, *hi), mat, **k)
def chamfer(m, bone, x, y, w, z0, z1, mat):
    for s in (-1, 1): m.box(bone, (s*x-w/2, y-.09, z0), (s*x+w/2, y+.09, z1), mat, rot=(0, 0, -s*45), pivot=(s*x, y, 0))
def label(m, b, x, lo, hi, mat):
    """Writing on both sides."""
    for s in (-1, 1): m.box(b, (s*x, *lo), (s*(x+.03), *hi), 'olive', faces={'east': mat, 'west': mat})

def cartridge(m, b, c):      # 5.56 mm
    x, y, z = c; m.cyl(b, x, y, .19, z-.5, z+.95, 'brass', 8); m.cyl(b, x, y, .13, z-.72, z-.45, 'brass', 8); m.cyl(b, x, y, .11, z-1.2, z-.7, 'copper', 8)
def heab(m, b, c, case=False, flying=False):
    """20 mm airburst round: short case, warhead with a yellow band, fuze in the middle, dark nose."""
    x, y, z = c
    if not flying: m.cyl(b, x, y, .47, z-.1, z+1.25, 'brass', 12); m.cyl(b, x, y, .52, z+1.15, z+1.3, 'brass', 12); m.cyl(b, x, y, .2, z+1.3, z+1.31, 'copper', 8)
    if case: m.cyl(b, x, y, .4, z-.115, z-.1, 'dark', 12); return
    m.cyl(b, x, y, .43, z-1.35, z-.1, 'olive2', 12); m.cyl(b, x, y, .445, z-.75, z-.5, 'bright', 12); m.cyl(b, x, y, .445, z-1.25, z-1.08, 'yellow', 12); m.cyl(b, x, y, .33, z-1.7, z-1.3, 'poly', 12); m.cyl(b, x, y, .2, z-1.9, z-1.65, 'poly', 8)

def fcs(m, b, y, z0, ring_bone=None):
    """The fire control box. Hollow along the line of sight so that nothing stands between the eye and the target."""
    s = y+SY; w = 1.9; q = lambda lo, hi, mat, **k: m.box(b, (lo[0], y+lo[1], z0+lo[2]), (hi[0], y+hi[1], z0+hi[2]), mat, **k)
    for z in (-3.4, 2.2): q((-1.1, -.1, z), (1.1, .5, z+1.5), 'black'); q((-1.35, .1, z+.35), (1.35, .4, z+1.15), 'steel')
    q((-w, .45, -5.4), (w, 1.3, 4.6), 'olive'); q((-w, 3.4, -5.4), (w, 4.0, 4.6), 'olive'); q((1.12, 1.2, -5.4), (w, 3.5, 4.6), 'olive'); q((-w, 1.2, -5.4), (-1.12, 3.5, 4.6), 'olive')
    for x in (-1.62, 1.62): m.box(b, (x-.42, y+3.88, z0-5.3), (x+.42, y+4.06, z0+4.5), 'olive3', rot=(0, 0, -45 if x > 0 else 45), pivot=(x, y+3.9, 0))
    # the higher electronics hump and the thermal head beside the line of sight, at the front
    q((-1.5, 3.95, -4.6), (1.5, 4.5, 1.2), 'olive2'); q((-1.2, 4.45, -4.2), (1.2, 4.62, .6), 'olive3')
    for i in range(6): q((-1.0, 4.6, -3.8+i*.7), (1.0, 4.72, -3.5+i*.7), 'poly')
    q((-3.0, .7, -6.0), (-1.85, 3.3, -1.0), 'olive2'); q((-2.9, .9, -6.08), (-1.95, 1.75, -5.95), 'glass'); q((-2.9, 1.95, -6.08), (-1.95, 3.1, -5.95), 'teal'); q((-3.08, 1.0, -5.4), (-2.98, 2.9, -1.6), 'poly')
    for i in range(4): q((-3.14, 1.2+i*.42, -5.2), (-3.05, 1.42+i*.42, -1.8), 'poly2')
    # front bezel around the direct view window
    for lo, hi in (((-1.95, .5), (1.95, 1.32)), ((-1.95, 3.38), (1.95, 3.95)), ((-1.95, .5), (-1.12, 3.95)), ((1.12, .5), (1.95, 3.95))): m.box(b, (lo[0], y+lo[1], z0-5.8), (hi[0], y+hi[1], z0-5.3), 'black')
    # left: battery cap, keys. rear: key pad beside the eyepiece
    q((1.88, .8, -4.6), (2.06, 3.2, 3.4), 'olive2')
    m.box(b, (1.9, y+1.3, z0-4.0), (2.4, y+2.8, z0-2.5), 'poly', rot=(45, 0, 0), pivot=(0, y+2.05, z0-3.25)); m.box(b, (1.9, y+1.3, z0-4.0), (2.4, y+2.8, z0-2.5), 'poly'); q((2.38, 1.95, -3.9), (2.46, 2.15, -2.6), 'steel')
    for i in range(3): q((2.04, 1.1, -.9+i*1.2), (2.18, 1.75, -.1+i*1.2), 'rubber')
    q((2.05, 2.15, -1.2), (2.1, 3.0, 3.0), 'olive', faces={'east': 'fcs', 'west': 'fcs'})
    for lo, hi in (((-1.75, .55), (1.75, 1.3)), ((-1.75, 3.38), (1.75, 3.85)), ((-1.75, .55), (-1.1, 3.85)), ((1.1, .55), (1.75, 3.85))): m.box(b, (lo[0], y+lo[1], z0+4.5), (hi[0], y+hi[1], z0+4.75), 'black')
    # the tube with the eyecup
    ring(m, b, 0, s, 1.12, .16, z0-5.5, z0+4.8, 'black', 16); ring(m, b, 0, s, 1.2, .24, z0+4.7, z0+5.6, 'rubber', 16)
    r = ring_bone or b
    for i in range(16): m.box(r, (-.22, s+.92, z0+5.55), (.22, s+1.2, z0+5.8), 'rubber', rot=(0, 0, 22.5*i), pivot=(0, s, 0))

def mag_he(m, g, rounds):
    """Six 20 mm rounds, behind the grip."""
    y, z = HM; m.box(g, (-.72, y-4.6, z-1.85), (.72, y+.3, z+1.75), 'poly'); m.box(g, (-.8, y-4.3, z-1.5), (.8, y-.9, z+1.4), 'poly2'); m.box(g, (-.86, y-4.95, z-2.0), (.86, y-4.45, z+1.9), 'black'); m.box(g, (-.76, y-.95, z-1.92), (.76, y-.7, z+1.82), 'black')
    for i in range(4): m.box(g, (-.84, y-3.9+i*.72, z-1.3), (.84, y-3.62+i*.72, z+1.2), 'poly')
    m.box(g, (-.6, y+.28, z-1.7), (.6, y+.34, z+1.6), 'dark'); heab(m, rounds, (0, y+.42, z+.2))
def mag_ke(m, g, rounds):
    """Thirty 5.56 mm rounds, curved forward."""
    y, z = KM; P = [(y+1.0, z), (y-1.0, z-.05), (y-2.6, z-.32), (y-4.1, z-.85), (y-5.4, z-1.55)]
    for i, (p, q) in enumerate(zip(P, P[1:])): bar(m, g, p, q, 1.0, 2.5-.002*i, 'gun', .12); bar(m, g, p, q, 1.1, .34, 'steel', .02) if i else None
    for a, k in ((-.8, 0), (.8, 0)):
        for p, q in list(zip(P, P[1:]))[1:]: bar(m, g, (p[0], p[1]+a), (q[0], q[1]+a), 1.08, .22, 'gun', .02)
    m.box(g, (-.62, P[-1][0]-.35, P[-1][1]-1.4), (.62, P[-1][0]+.1, P[-1][1]+1.4), 'black', rot=(-28, 0, 0), pivot=(0, *P[-1]))
    for x, dy in ((.16, .0), (-.18, -.2)): cartridge(m, rounds, (x, y+1.12+dy, z+.1))

def xm29(full=False, he=False):
    """he: flash and empty cases come from the 20 mm launcher. full: with the fire control on it, for pictures. In the game that is a built-in attachment, because TaCZ only looks through those."""
    m = Model('xm29', dict(MATS), 1024); m.bone('root', None, (0, 7, 1)); m.bone('gun', 'root', (0, 7, 1)); b = 'body'; m.bone(b, 'gun', (0, HB, 0))
    # ======== HE module: one long shell from the butt to the 20 mm barrel
    m.box(b, (-1.45, 8.5, -13.6), (1.45, 11.1, 11.2), 'olive'); m.box(b, (-1.1, 11.0, -13.2), (1.1, TOP, 10.2), 'olive'); chamfer(m, b, 1.27, 11.28, .62, -13.3, 10.4, 'olive3')
    both(m, b, 1.44, 1.56, (8.7, -13.2), (9.05, 10.8), 'olive2'); m.box(b, (-1.3, 8.2, -13.0), (1.3, 8.6, 3.2), 'olive2')
    # stock: deep behind the magazine, cheek piece, rubber butt plate
    m.box(b, (-1.2, 6.5, 4.2), (1.2, 8.6, 10.9), 'olive'); m.box(b, (-1.3, 6.3, 4.6), (1.3, 7.1, 9.9), 'olive2'); m.box(b, (-1.2, 4.2, 9.6), (1.2, 11.0, 11.3), 'olive'); bar(m, b, (4.4, 10.0), (6.6, 9.3), 2.2, 1.0, 'olive')
    m.box(b, (-1.32, 3.9, 11.2), (1.32, 11.45, BUTT), 'rubber')
    for i in range(9): m.box(b, (-1.22, 4.3+i*.76, BUTT-.05), (1.22, 4.66+i*.76, BUTT+.1), 'black')
    both(m, b, 1.4, 1.62, (9.35, 4.8), (10.9, 10.6), 'poly'); m.box(b, (-1.0, 11.5, 4.6), (1.0, 11.78, 10.3), 'poly'); label(m, b, 1.62, (9.75, 5.4), (10.55, 10.0), 'name')
    for x in (-1, 1): m.box(b, (x*1.18, 6.75, 5.2), (x*1.34, 8.2, 9.3), 'olive3')
    m.box(b, (-.9, 6.2, 5.0), (.9, 6.35, 9.4), 'dark'); m.bone('catch_he', 'gun', (0, 6.4, 9.6)); m.box('catch_he', (-.55, 5.7, 9.3), (.55, 6.4, 9.62), 'steel')
    # 20 mm action: ejection port on the right, charging handle on the left
    m.box(b, (-1.53, 9.25, 1.0), (-1.44, 10.85, 4.4), 'dark'); m.box(b, (-1.62, 10.8, .8), (-1.44, 11.0, 4.6), 'olive2'); m.box(b, (-1.62, 9.08, .8), (-1.44, 9.28, 4.6), 'olive2')
    m.bone('bolt_he', 'gun', (0, HB, 2)); m.box('bolt_he', (-1.56, 9.3, 1.05), (-1.4, 10.8, 4.3), 'steel'); m.box('bolt_he', (-1.6, 9.7, 1.4), (-1.5, 10.4, 1.8), 'gun')
    m.box(b, (1.42, 10.1, -9.6), (1.5, 10.5, -4.2), 'dark'); m.box('bolt_he', (1.4, 10.12, -9.3), (2.2, 10.48, -8.7), 'gun'); m.box('bolt_he', (2.1, 9.9, -9.45), (2.5, 10.7, -8.55), 'black')
    for z in (-12.4, -2.6, 3.0): both(m, b, 1.44, 1.52, (10.55, z-.16), (10.85, z+.16), 'steel')
    label(m, b, 1.45, (9.35, -12.2), (9.95, -10.1), 'he')
    # front end with cooling slots, 20 mm barrel and its brake
    f = 'barrel_he'; m.bone(f, 'gun', (0, HB, -14)); m.box(b, (-1.3, 8.6, -15.4), (1.3, 11.2, -13.5), 'olive2'); bar(m, b, (11.35, -13.4), (10.9, -15.3), 2.1, .3, 'olive3')
    for i in range(3): both(m, b, 1.28, 1.36, (9.1, -15.1+i*.55), (10.7, -14.8+i*.55), 'dark')
    m.cyl(f, 0, HB, .98, -16.2, -15.3, 'gun', 16); m.cyl(f, 0, HB, .74, -20.4, -15.4, 'gun', 16); m.cyl(f, 0, HB, .84, -18.4, -18.0, 'steel', 16)
    m.cyl(f, 0, HB, .98, MUZ+.05, -20.2, 'black', 16); m.cyl(f, 0, HB, 1.06, MUZ, MUZ+.4, 'gun', 16); m.cyl(f, 0, HB, 1.06, -20.6, -20.15, 'gun', 16); m.cyl(f, 0, HB, .52, MUZ-.02, MUZ+.05, 'dark', 12)
    for g in (60, 90, 120, 240, 270, 300):
        for z in (-21.9, -21.2): m.box(f, (-.14, HB+.93, z-.02), (.14, HB+1.0, z+.42), 'dark', rot=(0, 0, g), pivot=(0, HB, 0))
    # ======== KE module: the 5.56 mm rifle hanging below
    m.box(b, (-1.05, 5.6, -10.6), (1.05, 8.3, 2.6), 'poly'); m.box(b, (-.95, 7.4, 2.4), (.95, 8.55, 4.6), 'poly'); both(m, b, 1.04, 1.12, (7.55, -10.3), (7.85, 2.2), 'poly2'); both(m, b, 1.04, 1.12, (5.75, -10.3), (6.0, -4.5), 'poly2')
    m.box(b, (-1.12, 6.45, -8.6), (-1.02, 7.45, -5.0), 'dark'); m.bone('bolt', 'gun', (0, KB, -6)); m.box('bolt', (-1.15, 6.52, -8.5), (-1.0, 7.4, -5.1), 'bright'); m.box(b, (-1.24, 6.3, -4.95), (-1.02, 7.4, -4.4), 'poly2')
    m.box('bolt', (-1.6, 6.75, -8.4), (-1.05, 7.1, -8.0), 'black'); m.box(b, (-1.1, 6.72, -8.4), (-1.03, 6.8, -2.8), 'dark'); label(m, b, 1.05, (6.05, -10.2), (6.6, -8.8), 'ke')
    m.box(b, (1.04, 6.75, -8.4), (1.1, 7.12, -3.6), 'dark'); m.box('bolt', (1.05, 6.78, -8.3), (1.75, 7.08, -7.8), 'steel'); m.box('bolt', (1.6, 6.6, -8.4), (1.95, 7.26, -7.7), 'black')                    # cocking handle
    # magazine well
    m.box(b, (-.95, 4.5, -8.5), (.95, 5.8, -4.9), 'poly'); m.box(b, (-1.04, 4.35, -8.7), (1.04, 4.75, -4.7), 'poly2')
    # handguard, reaching up to the shell above, and the 5.56 mm barrel
    m.box(b, (-1.25, 5.3, -16.6), (1.25, 8.4, -10.4), 'poly'); m.box(b, (-1.0, 4.95, -16.3), (1.0, 5.5, -10.7), 'poly'); chamfer(m, b, 1.08, 5.32, .5, -16.4, -10.6, 'poly2'); m.box(b, (-1.1, 5.5, -17.0), (1.1, 8.2, -16.5), 'poly2')
    for i in range(6): both(m, b, 1.24, 1.32, (5.8, -16.1+i*.92), (7.9, -15.75+i*.92), 'dark'); m.box(b, (-.8, 4.86, -15.9+i*.88), (.8, 5.0, -15.5+i*.88), 'poly2')
    k = 'barrel_ke'; m.bone(k, 'gun', (0, KB, -16)); m.cyl(k, 0, KB, .62, -17.6, -16.9, 'gun', 12); m.cyl(k, 0, KB, .36, KMUZ+.6, -17, 'gun', 12); m.box(k, (-.3, KB, -17.9), (.3, HB-.7, -17.3), 'gun')
    # pistol grip, trigger with its guard, selector and the switch between the two barrels
    bar(m, b, (5.8, -.55), (.4, 1.5), 1.5, 2.0, 'poly'); bar(m, b, (5.0, -.25), (.8, 1.35), 1.66, 1.5, 'poly2'); bar(m, b, (.75, 1.35), (.25, 1.55), 1.7, 2.2, 'black')
    for i in range(6): t = i/5; y, z = 4.4-3.1*t, -1.1+1.2*t; m.box(b, (-.7, y-.14, z-.16), (.7, y+.14, z+.2), 'rubber', rot=(-20, 0, 0), pivot=(0, y, z))
    m.box(b, (-.5, 3.5, -4.9), (.5, 3.85, -1.0), 'poly'); bar(m, b, (3.65, -4.7), (5.7, -5.0), 1.0, .4, 'poly')
    m.bone('trigger', 'gun', (0, 5.7, -2.5)); bar(m, 'trigger', (5.8, -2.4), (4.9, -2.7), .42, .3, 'gun'); bar(m, 'trigger', (4.9, -2.7), (4.25, -2.35), .42, .26, 'gun')
    m.bone('selector', 'gun', (0, 6.6, -.4))
    for s in (-1, 1): m.box('selector', (s*1.03, 6.35, -.65), (s*1.2, 6.85, -.15), 'steel'); m.box('selector', (s*1.16, 6.48, -1.5), (s*1.3, 6.72, -.3), 'steel'); m.box(b, (s*1.03, 6.95, -1.5), (s*1.08, 7.1, -1.35), 'red'); m.box(b, (s*1.03, 6.1, -1.7), (s*1.08, 6.25, -1.55), 'white')
    # rail for a laser on the right of the handguard
    m.box(b, (-1.52, 6.3, -15.4), (-1.24, 7.3, -11.4), 'gun')
    for i in range(7): m.box(b, (-1.68, 6.25, -15.3+i*.56), (-1.5, 7.35, -15.0+i*.56), 'gun')
    # sling loops
    m.box(b, (1.4, 8.8, -13.2), (1.75, 9.2, -12.7), 'steel'); m.box(b, (1.18, 4.9, 9.9), (1.5, 5.6, 10.4), 'steel')
    # ======== magazines
    m.bone('mag_he', 'gun', (0, *HM)); m.bone('mag_he_round', 'mag_he', (0, *HM)); mag_he(m, 'mag_he', 'mag_he_round')
    m.bone('magazine', 'gun', (0, *KM)); m.bone('mag_rounds', 'magazine', (0, *KM)); mag_ke(m, 'magazine', 'mag_rounds')
    if full: fcs(m, b, TOP, SZ)
    # ======== positions TaCZ looks for
    m.bone('scope_pos', 'gun', (0, TOP, SZ)); m.bone('laser_pos', 'gun', (-1.68, 6.8, -13.6), (0, 0, -90))
    m.bone('muzzle_pos', k, (0, KB, KMUZ+1.0)); m.bone('muzzle_default', k, (0, KB, KMUZ)); m.cyl('muzzle_default', 0, KB, .5, KMUZ, KMUZ+1.7, 'black', 12); m.cyl('muzzle_default', 0, KB, .24, KMUZ-.02, KMUZ+.05, 'dark', 8)
    for g in range(0, 360, 60): m.box('muzzle_default', (-.09, KB+.44, KMUZ+.3), (.09, KB+.52, KMUZ+1.2), 'dark', rot=(0, 0, g), pivot=(0, KB, 0))
    m.bone('muzzle_flash', 'gun', (0, HB, MUZ-.2) if he else (0, KB, KMUZ-.2)); m.bone('shell', 'gun', (-1.6, HB, 2.7) if he else (-1.3, KB, -6.6))
    m.bone('lefthand', 'root', (-6, 19, 0)); m.bone('lefthand_pos', 'lefthand', (0, 8, 0)); m.bone('righthand', 'root', (6, 19, 0)); m.bone('righthand_pos', 'righthand', (0, 8, 0)); m.bone('constraint', 'root', (0, 9.6, -2))
    m.bone('positioning'); m.bone('fixed', 'positioning', (1.0, 7.0, -5.0), (0, 90, 0)); m.bone('ground', 'positioning', (0, 3.4, -3)); m.bone('thirdperson_hand', 'positioning', (0, 3.2, .6))
    m.bone('view'); m.bone('iron_view', 'view', (0, TOP+SY, 14)); m.bone('idle_view', 'view', IDLE)
    for n, p_, ro in (('refit_view', (40, 8, -5), (0,89.9,0)), ('refit_scope_view', (15,20,12), (0,40,0)), ('refit_muzzle_view', (24,8,-20), (0,90,0)), ('refit_laser_view', (-19,9,-26), (5,-125,0))): m.bone(n, 'view', p_, ro)
    m.bone('camera', None, IDLE)
    return m
IDLE = (5.6, 17.6, 21.5)

def sight():
    """The fire control as the built-in scope: the box, its lens and what is written in it. The origin is on top of the rifle."""
    M = dict(MATS); M['ret'] = dict(c=(120,255,120), n=0, edge=0); M['post'] = dict(c=(12,12,13), n=0, edge=0)
    m = Model('xm29_fcs', M, 512); b = 'scope_body'; m.bone(b, None, (0, 0, 0)); m.bone('ocular_ring', None, (0, SY, 5.6)); fcs(m, b, 0, 0, 'ocular_ring')
    m.bone('ocular', None, (0, SY, 5.4)); m.cyl('ocular', 0, SY, .96, 5.38, 5.4, 'dark', 16, jitter=0)
    D = -45.0; m.bone('division', None, (0, SY, D)); d = 'division_illuminated'; m.bone(d, 'division', (0, SY, D))
    def line(x0, y0, x1, y1): m.box(d, (x0, SY+y0, D), (x1, SY+y1, D+.01), 'ret', skip=('east', 'west', 'up', 'down', 'north'))
    t = .03
    for s in (-1, 1):                                # brackets around the aim point, a cross with a gap and marks for the drop
        line(s*.5, -t, s*1.9, t)
        for v in (-1, 1): line(s*3.2-t, v*1.4, s*3.2+t, v*2.4); line(s*2.2, v*2.4-t, s*3.2+t, v*2.4+t)
    line(-t, .5, t, 1.3); line(-t, -1.9, t, -.5); line(-.05, -.05, .05, .05)
    for i in range(1, 4): line(-.5+.1*i, -.5*i-.5-t, .5-.1*i, -.5*i-.5+t)
    for n, x_, y_ in (('rangefinder_text_show_pos', .4, 4.4), ('vision_text_show_pos', -.4, 4.4), ('fuze_text_show_pos', 0, -4.6), ('module_text_show_pos', 0, -5.6), ('rangefinder_impact_prediction_pos', 0, 0)): m.bone(n, 'division', (x_, SY+y_, D+.2))
    m.bone('scope_view', None, (0, SY, 12.0))
    return m
def ammo(kind=''): m = Model('xm29_20mm'+kind, dict(MATS), 256); m.bone('root'); m.bone('round', 'root', (0, 0, 0)); heab(m, 'round', (0, 0, 0), kind == '_case', kind == '_flying'); return m

if __name__ == '__main__':
    import os; os.makedirs('out', exist_ok=True); from view import Scene
    from concurrent.futures import ProcessPoolExecutor
    m = xm29(True); m.save('out/xm29.geo.json', 'out/xm29.png'); print(sum(len(b['cubes']) for b in m.bones.values()), 'cubes, atlas row', m.atlas.y, 'of', m.atlas.size)
    S = Scene('out/xm29.geo.json', 'out/xm29.png'); bg = (120,130,150)
    def one(k): return S.render([], hands=False, bg=bg, **k)
    J = [dict(eye=((0, 8, -5), (0, 90, 0)), size=(1200, 600), ortho=32), dict(eye=((0, 8, -5), (0, -90, 0)), size=(1200, 600), ortho=32), dict(eye=((22, 20, -34), (17, 143, 0)), size=(800, 600), fov=52), dict(eye=((-20, 16, 22), (12, -42, 0)), size=(800, 600), fov=52), dict(view='idle_view', size=(800, 600))]
    with ProcessPoolExecutor(4) as ex: I = list(ex.map(one, J))
    o = Image.new('RGB', (2400, 1200), bg); o.paste(I[0], (0, 0)); o.paste(I[1], (1200, 0)); [o.paste(I[2+i], (800*i, 600)) for i in range(3)]; o.save('out/sheet.png')
