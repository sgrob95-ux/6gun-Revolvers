"""The modular rifle: magazine and handle stick out sideways, everything else is attached. Also its two under-barrel weapons, flashlight and suppressor.
One unit is about 26 mm. -z is forward, +x is the shooter's left, so the magazine is at +x and the ejection port at -x."""
import math, numpy as np
from geo import *

FONT.update({k: v for k, v in {'6': '111100111101111', '2': '111001111100111', 'E': '111100110100111'}.items() if k not in FONT})
TXT = lambda t, fg, bg: dict(art=text_art(t, fg, bg))
GREEN, GREY = (72, 104, 62), (126, 130, 136)
MATS = {
 'green': dict(c=GREEN, n=.03, edge=.15), 'green2': dict(c=(58,86,50), n=.035, edge=.16), 'green3': dict(c=(88,122,76), n=.03, edge=.16), 'grey': dict(c=GREY, n=.025, edge=.15), 'grey2': dict(c=(94,98,104), n=.03, edge=.17), 'dgrey': dict(c=(58,61,66), n=.035, edge=.2),
 'black': dict(c=(33,34,37), n=.04, edge=.22), 'rubber': dict(c=(24,24,26), n=.07, edge=.12), 'dark': dict(c=(12,12,14), n=.05, edge=0), 'steel': dict(c=(98,101,108), n=.02, brush=.03, edge=.17), 'bright': dict(c=(166,169,174), n=.015, brush=.03, edge=.15),
 'brass': dict(c=(204,162,74), n=.03, edge=.14), 'copper': dict(c=(184,108,66), n=.03, edge=.12), 'red': dict(c=(176,44,34), n=.03, edge=.12), 'gold': dict(c=(206,164,60), n=.03, edge=.14), 'lens': dict(c=(150,156,160), n=.12, edge=.2), 'lit': dict(c=(255,250,225), n=.02, edge=0),
 'logo': TXT('MODULAR', GREY, GREEN),
}
B = 9.6                                             # bore axis
FRONT, REAR = -15.0, 7.3                            # ends of the body
EXT = 9.0                                           # the front gets this much longer with an under-barrel weapon
RAIL = 12.75                                        # top of the rail
MUZ = -18.4                                         # end of the bare barrel
MX, MY, MZ = 5.2, 10.0, -6.4                        # mouth of the magazine well: outer end, height and middle of the magazine
HY, HZ = 5.5, -10.9                                 # the sideways handle
UZ = -19.7                                          # middle of the under-barrel weapon

def bar(m, bone, a, b, w, t, mat, cap=.05, x=0):
    (y0, z0), (y1, z1) = a, b; L = math.hypot(y1-y0, z1-z0); g = math.degrees(math.atan2(z1-z0, y0-y1)); cy, cz = (y0+y1)/2, (z0+z1)/2
    m.box(bone, (x-w/2, cy-L/2-cap, cz-t/2), (x+w/2, cy+L/2+cap, cz+t/2), mat, rot=(g, 0, 0), pivot=(0, cy, cz))
def cylx(m, bone, cy, cz, r, x0, x1, mat, n=12, jitter=.003):
    """n-gon prism along x."""
    t = r*math.tan(math.pi/n)
    for i in range(n//2): j = jitter*i; m.box(bone, (x0+j, cy-t, cz-r), (x1-j, cy+t, cz+r), mat, rot=(360/n*i, 0, 0), pivot=(0, cy, cz))
def ring(m, b, cx, cy, r, t, z0, z1, mat, n=12):
    h = r*math.tan(math.pi/n)+.01
    for i in range(n): m.box(b, (cx-h, cy+r-t, z0), (cx+h, cy+r, z1), mat, rot=(0, 0, 360/n*i), pivot=(cx, cy, 0))
def rail(m, b, y, z0, z1, w=.62, mat='dgrey', pitch=.55):
    m.box(b, (-w+.12, y-.45, z0), (w-.12, y-.2, z1), mat); z = z0+.04
    while z+.3 <= z1: m.box(b, (-w, y-.24, z), (w, y, z+.3), mat); z += pitch
def both(m, bone, x0, x1, lo, hi, mat, **k):
    for s in (-1, 1): m.box(bone, (s*x0, *lo), (s*x1, *hi), mat, **k)
def chamfer(m, bone, x, y, w, z0, z1, mat):
    """Slanted edge strips along z on both sides, centred on (+-x, y)."""
    for s in (-1, 1): m.box(bone, (s*x-w/2, y-.09, z0), (s*x+w/2, y+.09, z1), mat, rot=(0, 0, -s*45), pivot=(s*x, y, 0))

def shotgun(m, b, pump, y, z, shells=None):
    """Pump shotgun hanging under a rail at height y, middle at z. Muzzle towards -z."""
    by, ty = y-1.35, y-2.55
    m.box(b, (-.55, y-.5, z-2.6), (.55, y+.02, z+3.4), 'grey2'); m.box(b, (-.72, y-.32, z-2.2), (.72, y-.1, z+3.0), 'dgrey')                    # clamp
    m.box(b, (-1.0, ty-.62, z+.7), (1.0, by+.72, z+4.2), 'green2'); m.box(b, (-.88, ty-.8, z+1.0), (.88, ty-.5, z+3.9), 'dgrey'); m.box(b, (-1.03, by-.35, z+1.4), (-.98, by+.35, z+3.4), 'dark')
    m.cyl(b, 0, by, .52, z-5.3, z+.8, 'grey', 12); m.cyl(b, 0, by, .62, z-5.35, z-4.7, 'dgrey', 12); m.cyl(b, 0, by, .4, z-5.37, z-5.3, 'dark', 12)
    m.cyl(b, 0, ty, .46, z-4.3, z+.8, 'dgrey', 12); m.cyl(b, 0, ty, .55, z-4.5, z-4.0, 'grey2', 12); m.box(b, (-.4, ty, z-4.4), (.4, by, z-4.05), 'dgrey')
    m.box(pump, (-.84, ty-.72, z-3.4), (.84, ty+.42, z-.1), 'green'); m.box(pump, (-.66, ty-.86, z-3.2), (.66, ty+.3, z-.3), 'green2')
    for i in range(6): m.box(pump, (-.9, ty-.66, z-3.15+i*.5), (.9, ty+.36, z-2.93+i*.5), 'dgrey')
def shell(m, b, c, r=.4, L=1.9):
    x, y, z = c; m.cyl(b, x, y, r, z-L/2, z+L/2-.45, 'red', 8); m.cyl(b, x, y, r*1.05, z+L/2-.5, z+L/2, 'gold', 8); m.cyl(b, x, y, r*.35, z+L/2, z+L/2+.012, 'copper', 8)

def launcher(m, b, tube, y, z):
    """Single-shot 40 mm launcher whose barrel slides forward to load."""
    by = y-1.95
    m.box(b, (-.55, y-.5, z-3.6), (.55, y+.02, z+3.6), 'grey2'); m.box(b, (-.72, y-.32, z-3.2), (.72, y-.1, z+3.2), 'dgrey')
    m.box(b, (-1.15, by-1.15, z+1.9), (1.15, y-.4, z+4.4), 'green2'); m.box(b, (-.9, by-1.3, z+2.2), (.9, by-1.0, z+4.2), 'dgrey'); m.cyl(b, 0, by, .95, z+1.75, z+1.95, 'steel', 12); m.box(b, (-.5, y-.85, z-3.6), (.5, y-.45, z+2), 'dgrey')
    m.box(b, (1.1, by-.3, z+2.5), (1.35, by+.3, z+3.1), 'grey')
    ring(m, tube, 0, by, 1.2, .22, z-4.6, z+1.74, 'green', 12); ring(m, tube, 0, by, 1.34, .2, z-4.75, z-4.1, 'grey', 12); ring(m, tube, 0, by, 1.32, .16, z+1.2, z+1.72, 'dgrey', 12); m.cyl(tube, 0, by, 1.0, z-1.6, z-1.5, 'dark', 12)
    for i in range(6): ring(m, tube, 0, by, 1.3, .14, z-3.3+i*.68, z-2.95+i*.68, 'dgrey', 12)
def grenade(m, b, c, r=.86):
    x, y, z = c; m.cyl(b, x, y, r, z-.5, z+1.4, 'bright', 12); m.cyl(b, x, y, r*1.06, z+1.3, z+1.5, 'steel', 12); m.cyl(b, x, y, r*.98, z-1.0, z-.45, 'green2', 12); m.cyl(b, x, y, r*.82, z-1.5, z-.95, 'gold', 12); m.cyl(b, x, y, r*.5, z-1.8, z-1.45, 'gold', 8)

def flashlight(m, b, y, z, lit=None):
    """Hangs under the lower rail; the lens looks towards -z. lit: bone of the glowing lens."""
    cy = y-1.55; m.box(b, (-.5, y-.6, z-.9), (.5, y+.02, z+.9), 'black'); ring(m, b, 0, cy, 1.02, .2, z-.8, z+.8, 'black', 12)
    m.cyl(b, 0, cy, .82, z-2.2, z+2.9, 'grey', 12); ring(m, b, 0, cy, 1.05, .22, z-3.4, z-1.3, 'grey', 12); m.cyl(b, 0, cy, .92, z-1.55, z-1.3, 'grey2', 12); m.cyl(b, 0, cy, .95, z+1.5, z+3.0, 'grey', 12); m.cyl(b, 0, cy, .5, z+2.95, z+3.2, 'dgrey', 8)
    for g in range(0, 360, 30): m.box(b, (-.07, cy+.98, z-3.0), (.07, cy+1.1, z-1.6), 'grey2', rot=(0, 0, g), pivot=(0, cy, z)); m.box(b, (-.07, cy+.9, z+1.7), (.07, cy+1.0, z+2.8), 'grey2', rot=(0, 0, g), pivot=(0, cy, z))
    m.cyl(b, 0, cy, .86, z-3.18, z-3.1, 'lens', 12)
    if lit:
        m.cyl(lit, 0, cy, .84, z-3.24, z-3.16, 'lit', 12)

def suppressor(m, b, z=0., y=0.):
    """The long barrel of the photos, z is where it meets the muzzle."""
    c = lambda r, a, e, mat, n=16: m.cyl(b, 0, y, r, z-e, z-a, mat, n)
    c(.95, -.05, .9, 'grey2'); c(1.34, .5, 3.0, 'green2', 8); c(1.2, 2.9, 4.0, 'green'); c(1.36, 3.9, 7.4, 'green3', 8); c(1.2, 7.3, 9.6, 'green'); c(1.34, 9.4, 10.3, 'grey')
    for g in range(0, 360, 45):
        m.box(b, (-.2, y+1.3, z-7.1), (.2, y+1.44, z-4.2), 'green2', rot=(0, 0, g), pivot=(0, y, 0)); m.box(b, (-.12, y+1.15, z-9.3), (.12, y+1.26, z-7.6), 'green2', rot=(0, 0, g), pivot=(0, y, 0))
    c(.5, 10.28, 10.33, 'dark', 12)

def cartridge(m, b, c):
    x, y, z = c; m.cyl(b, x, y, .24, z-.55, z+1.05, 'brass', 8); m.cyl(b, x, y, .17, z-.85, z-.5, 'brass', 8); m.cyl(b, x, y, .14, z-1.4, z-.8, 'copper', 8)

def modular():
    m = Model('modular_rifle', dict(MATS), 2048); m.bone('root', None, (0, 7, 1)); m.bone('gun', 'root', (0, 7, 1)); b = 'body'; m.bone(b, 'gun', (0, B, 0)); F_, E = FRONT, REAR
    # ---- upper body: a long box with a slanted roof, sloping down at both ends
    m.box(b, (-2.0, 7.9, F_), (2.0, 11.3, E), 'green'); m.box(b, (-1.45, 11.2, F_+1.2), (1.45, 12.3, 3.2), 'green'); chamfer(m, b, 1.72, 11.55, .85, F_+1.3, 3.1, 'green3')
    m.box(b, (-1.45, 11.2, 3.0), (1.45, 11.75, E-.5), 'green')
    bar(m, b, (11.25, F_+.15), (12.2, F_+1.35), 2.9, .2, 'green3'); bar(m, b, (12.2, 3.1), (11.35, E-.15), 2.9, .2, 'green3')
    both(m, b, 1.98, 2.1, (8.0, F_+.3), (8.35, E-.2), 'green2'); m.box(b, (-1.85, 8.1, E-.05), (1.85, 11.1, E+.15), 'green2')
    for z in (-13.6, -11.2, 1.2, 4.0, 6.4): both(m, b, 1.98, 2.08, (10.75, z-.16), (11.05, z+.16), 'steel')
    rail(m, b, RAIL, F_+1.6, 3.4)
    m.box(b, (-1.35, 8.35, E), (1.35, 10.9, E+1.7), 'green'); m.box(b, (-1.05, 8.05, E), (1.05, 11.2, E+1.65), 'green'); m.box(b, (-1.1, 8.6, E+1.68), (1.1, 10.65, E+1.8), 'rubber')     # butt
    # ---- left: battery box behind the grille, priming lever window. right: name and ejection port
    m.box(b, (1.98, 8.55, .5), (2.2, 10.75, 6.7), 'green2'); m.box(b, (2.18, 8.8, .75), (2.24, 10.5, 6.45), 'dark')
    for i in range(2): m.box(b, (2.2, 9.0+i*.82, .85), (2.3, 9.62+i*.82, 6.35), 'grey2')
    for i in range(6): m.box(b, (2.2, 8.75, 1.25+i*.94), (2.36, 10.55, 1.37+i*.94), 'green3')
    m.box(b, (2.2, 9.6, .7), (2.36, 9.72, 6.5), 'green3')
    m.box(b, (1.98, 8.45, -2.4), (2.05, 10.9, .3), 'dark'); m.box(b, (2.0, 9.2, -2.4), (2.12, 9.6, .3), 'grey'); m.bone('lever', 'gun', (2, 9.5, -1.0)); m.box('lever', (2.02, 8.6, -1.25), (2.2, 10.75, -.8), 'grey', rot=(28, 0, 0), pivot=(0, 9.5, -1.0)); m.box('lever', (2.1, 9.32, -1.25), (2.28, 9.72, -.85), 'bright'); m.box('lever', (2.05, 10.4, -.75), (2.75, 10.8, -.3), 'grey')
    m.box(b, (-2.02, 8.75, 1.0), (-2.0, 10.05, 6.6), 'green', faces={'east': 'logo', 'west': 'logo'}); m.box(b, (-2.06, 8.55, .7), (-1.98, 8.72, 6.8), 'grey'); m.box(b, (-2.06, 10.1, .7), (-1.98, 10.27, 6.8), 'grey')
    m.box(b, (-2.03, 9.0, -8.9), (-1.95, 10.7, -4.0), 'dark')
    for y in (8.8, 10.68): m.box(b, (-2.12, y, -9.1), (-1.96, y+.22, -3.8), 'grey2')
    for z in (-9.1, -4.0): m.box(b, (-2.12, 8.8, z), (-1.96, 10.9, z+.22), 'grey2')
    m.bone('bolt', 'gun', (0, B, -6)); m.box('bolt', (-2.06, 9.1, -8.8), (-1.9, 10.6, -4.1), 'bright'); m.box('bolt', (-2.55, 9.85, -8.6), (-1.95, 10.25, -8.1), 'grey'); m.box('bolt', (-2.08, 9.3, -6.2), (-2.03, 10.4, -5.9), 'steel')
    # ---- lower body with the trigger
    m.box(b, (-1.6, 6.1, F_), (1.6, 7.95, -8.3), 'green'); m.box(b, (-1.68, 6.4, F_+.3), (1.68, 7.5, -9.2), 'green2'); m.box(b, (-1.35, 6.4, F_-.08), (1.35, 7.7, F_+.1), 'green2')
    m.box(b, (-1.25, 5.3, -8.6), (1.25, 7.95, -5.4), 'green'); m.box(b, (-1.0, 7.35, -5.5), (1.0, 7.95, 2.6), 'green'); m.box(b, (-1.0, 5.3, -5.5), (1.0, 5.75, -1.5), 'green'); m.box(b, (-1.0, 5.3, -2.1), (1.0, 7.4, .4), 'green'); bar(m, b, (6.0, .3), (7.6, 2.3), 2.0, .7, 'green')
    both(m, b, 1.24, 1.34, (5.7, -8.2), (7.5, -5.8), 'green3'); both(m, b, .98, 1.06, (5.4, -8.0), (5.65, .2), 'grey2')
    m.bone('trigger', 'gun', (0, 7.3, -2.6)); bar(m, 'trigger', (7.4, -2.5), (6.6, -2.75), .5, .3, 'grey'); bar(m, 'trigger', (6.6, -2.75), (5.95, -2.45), .5, .26, 'grey'); m.box('trigger', (-.24, 6.0, -2.6), (.24, 7.4, -2.1), 'grey2')
    # rail for a laser, low on the right
    m.box(b, (-1.95, 6.55, -14.3), (-1.66, 7.35, -9.0), 'grey2')
    for i in range(9): m.box(b, (-2.1, 6.45, -14.2+i*.58), (-1.93, 7.45, -13.9+i*.58), 'grey')
    # ---- grips, joined by the frame below that the flashlight hangs on, and the strut that is the stock
    bar(m, b, (5.5, -.7), (-.2, 1.45), 1.7, 2.0, 'green'); bar(m, b, (5.0, -.5), (.3, 1.3), 1.86, 1.5, 'green2'); bar(m, b, (5.2, -1.45), (.4, .4), 1.5, .5, 'grey2')
    for i in range(6): t = i/5; y, z = 4.3-3.3*t, -.35+1.25*t; m.box(b, (-.96, y-.12, z-.6), (.96, y+.12, z+.6), 'dgrey', rot=(-20, 0, 0), pivot=(0, y, z))
    bar(m, b, (6.2, -9.75), (-.4, -9.55), 1.9, 2.9, 'green', 0); bar(m, b, (4.0, -9.6), (.4, -9.5), 2.06, 1.7, 'dgrey', 0)
    for i in range(6):
        both(m, b, 1.02, 1.1, (.7+i*.55, -10.3), (.82+i*.55, -8.75), 'green3')
    for i in range(4): m.box(b, (-.8, .5+i*.95, -11.55), (.8, 1.05+i*.95, -11.1), 'green2')
    m.box(b, (-.8, -1.2, -11.4), (.8, -.2, -2.0), 'green'); m.box(b, (-.9, -.95, -11.2), (.9, -.5, -2.2), 'green3'); bar(m, b, (-.35, -11.0), (-1.05, -10.4), 1.5, .5, 'green2')
    bar(m, b, (-.7, -2.2), (.45, 4.5), 1.6, 1.0, 'green'); bar(m, b, (.45, 4.5), (3.4, 5.4), 1.5, .95, 'green'); bar(m, b, (3.4, 5.4), (8.1, 6.75), 1.5, .95, 'green')
    for y, z in ((1.6, 4.85), (3.4, 5.4), (5.2, 5.9), (6.6, 6.35)): m.box(b, (-.82, y-.13, z-.62), (.82, y+.13, z+.62), 'green3', rot=(-15, 0, 0), pivot=(0, y, z))
    for i in range(9): m.box(b, (-.5, -1.42, -9.6+i*.8), (.5, -1.15, -9.2+i*.8), 'dgrey')                                                      # lower rail
    # sling loops
    for P in ([(12.4, -12.6), (13.0, -13.1), (13.0, -14.6), (11.4, -15.1)], [(12.4, 2.6), (12.95, 3.2), (12.75, 6.3), (11.2, 6.5)], [(-1.25, -1.6), (-1.35, 3.6), (1.0, 1.7)]):
        if P[0][0] > 0 and P[0][1] < 0: continue                                                                                             # the front loop would stand in the sights
        for p, q in zip(P, P[1:]): bar(m, b, p, q, .3, .3, 'grey', .1)
    # ---- sideways handle through the front grip
    h = 'handle'; m.bone(h, 'gun', (0, HY, HZ)); cylx(m, h, HY, HZ, 1.02, -4.0, 6.9, 'green', 16); cylx(m, h, HY, HZ, 1.3, -1.35, 1.35, 'green2', 16); cylx(m, h, HY, HZ, 1.12, -5.0, -3.9, 'grey', 16); cylx(m, h, HY, HZ, .6, -5.05, -4.95, 'grey2', 8)
    for i in range(7): cylx(m, h, HY, HZ, 1.07, 1.8+i*.7, 2.1+i*.7, 'green3', 16)
    m.box(h, (6.7, HY-1.05, HZ-1.35), (7.9, HY+1.05, HZ+1.35), 'grey', rot=(-35, 0, 0), pivot=(0, HY, HZ)); m.box(h, (6.85, HY-1.3, HZ-.9), (7.8, HY+1.3, HZ+.9), 'grey', rot=(-35, 0, 0), pivot=(0, HY, HZ)); cylx(m, h, HY, HZ, .62, 7.85, 8.05, 'grey2', 12)
    # ---- magazine well on the left and the magazine lying in it
    w = 'well'; m.bone(w, 'gun', (3, MY, MZ))
    for y0, y1 in ((MY-1.55, MY-1.12), (MY+1.12, MY+1.55)): m.box(w, (1.9, y0, -10.0), (MX, y1, -2.8), 'green')
    m.box(w, (1.9, MY-1.5, -10.2), (MX-.3, MY+1.5, -9.05), 'green'); m.box(w, (1.9, MY-1.5, -3.75), (MX-.3, MY+1.5, -2.6), 'green'); m.box(w, (MX-.35, MY-1.62, -10.1), (MX+.05, MY-1.05, -2.7), 'green3'); m.box(w, (MX-.35, MY+1.05, -10.1), (MX+.05, MY+1.62, -2.7), 'green3'); m.box(w, (1.95, MY-1.1, -9.1), (2.05, MY+1.1, -3.7), 'dark')
    for i in range(5):
        for y in (MY-1.6, MY+1.5): m.box(w, (2.4+i*.5, y, -9.4), (2.6+i*.5, y+.1, -3.4), 'green2')
    m.bone('mag_catch', w, (3.6, MY, -2.6)); m.box('mag_catch', (3.0, MY-.75, -2.65), (4.5, MY+.75, -2.35), 'grey')
    for i in range(5): m.box('mag_catch', (3.15+i*.27, MY-.6, -2.4), (3.28+i*.27, MY+.6, -2.25), 'grey2')
    g = 'magazine'; m.bone(g, 'gun', (MX, MY, MZ)); m.box(g, (2.2, MY-.92, -8.9), (9.3, MY+.92, -3.9), 'grey2'); m.box(g, (2.6, MY-1.0, -8.0), (9.0, MY+1.0, -4.8), 'dgrey'); m.box(g, (9.0, MY-1.12, -9.1), (9.8, MY+1.12, -3.7), 'grey'); m.box(g, (5.5, MY-1.05, -9.05), (5.9, MY+1.05, -3.75), 'grey')
    for i in range(5): m.box(g, (6.3+i*.5, MY-1.04, -8.6), (6.52+i*.5, MY+1.04, -4.2), 'grey')
    m.box(g, (2.15, MY-.7, -8.7), (2.22, MY+.7, -4.1), 'dark'); m.bone('mag_rounds', g, (2.2, MY, MZ)); cartridge(m, 'mag_rounds', (2.2, MY+.32, -6.1)); cartridge(m, 'mag_rounds', (2.5, MY-.3, -6.1))
    # ---- flip-up sights, gone as soon as a scope is fitted
    i_ = 'sight'; m.bone(i_, 'gun', (0, RAIL, 0)); y = RAIL
    m.box(i_, (-.55, y-.1, 1.7), (.55, y+.25, 2.8), 'black'); m.box(i_, (-.55, y-.1, -12.9), (.55, y+.25, -11.9), 'black')
    for s in (-1, 1): m.box(i_, (s*.32, y+.2, 2.1), (s*.55, y+1.6, 2.4), 'black'); m.box(i_, (s*.42, y+.2, -12.5), (s*.58, y+1.6, -12.2), 'black')
    m.box(i_, (-.55, y+.2, 2.1), (.55, y+.7, 2.4), 'black'); m.box(i_, (-.55, y+1.45, 2.1), (.55, y+1.62, 2.4), 'black'); m.box(i_, (-.06, y+.2, -12.4), (.06, y+1.08, -12.25), 'bright')
    m.bone('scope_pos', 'gun', (0, RAIL, -1.0)); m.bone('laser_pos', 'gun', (-2.1, 6.95, -11.6), (0, 0, -90)); m.bone('flashlight', 'gun', (0, -1.42, -6)); m.bone('flashlight_illuminated', 'flashlight', (0, -1.42, -6)); flashlight(m, 'flashlight', -1.42, -6, 'flashlight_illuminated')
    # ---- the longer front: only there with an under-barrel weapon, together with the shift of everything on 'front'. The mod's code finds the model by these bones
    x = 'front_long'; m.bone(x, 'gun', (0, B, F_)); Z = F_-EXT
    for s in (-1, 1): m.box(x, (s*1.35, 8.3, Z), (s*1.62, 8.95, F_+.1), 'grey2'); m.box(x, (s*1.35, 10.3, Z), (s*1.62, 10.95, F_+.1), 'grey2')
    for k in range(5): c = F_-.35-k*(EXT-.7)/4; m.box(x, (-1.62, 8.4, c-.45), (1.62, 10.9, c+.45), 'green')
    m.box(x, (-1.35, 8.0, Z), (1.35, 8.5, F_+.1), 'green'); m.box(x, (-1.35, 10.8, Z), (1.35, 11.4, F_+.1), 'green'); m.cyl(x, 0, B, .85, Z, F_+.1, 'dgrey', 12); m.box(x, (-1.7, 8.0, Z-.15), (1.7, 11.45, Z+.55), 'green3')
    m.bone('front_rail', x, (0, 8, F_)); z = Z+.6
    while z < F_-.3: m.box('front_rail', (-.62, 7.72, z), (.62, 8.02, z+.3), 'dgrey'); m.box('front_rail', (-.6, 11.38, z), (.6, 11.6, z+.3), 'dgrey'); z += .55
    f = 'front'; m.bone(f, 'gun', (0, B, F_)); m.cyl(f, 0, B, 1.05, F_-1.0, F_+.1, 'grey', 16); m.cyl(f, 0, B, 1.2, F_-.45, F_+.05, 'grey2', 16); m.cyl(f, 0, B, .55, MUZ, F_, 'dgrey', 12); m.cyl(f, 0, B, .3, MUZ-.02, MUZ+.05, 'dark', 8)
    for g_ in (0, 120, 240): m.box(f, (-.35, B+.95, F_-.95), (.35, B+1.22, F_-.1), 'grey', rot=(0, 0, g_), pivot=(0, B, 0))
    m.bone('muzzle_pos', f, (0, B, MUZ+.9)); m.bone('muzzle_default', f, (0, B, MUZ)); m.cyl('muzzle_default', 0, B, .72, MUZ-.9, MUZ+.8, 'grey2', 12); m.cyl('muzzle_default', 0, B, .4, MUZ-.93, MUZ-.8, 'dark', 8); both(m, 'muzzle_default', .68, .74, (B-.22, MUZ-.6), (B+.22, MUZ+.3), 'dark')
    m.bone('muzzle_flash', f, (0, B, MUZ-1.0))
    # ---- the under-barrel weapons themselves, on the lower rail of the longer front
    y = 7.75; m.bone('ub_shotgun', 'gun', (0, y, UZ)); m.bone('ub_pump', 'ub_shotgun', (0, y, UZ)); shotgun(m, 'ub_shotgun', 'ub_pump', y, UZ)
    m.bone('ub_launcher', 'gun', (0, y, UZ)); m.bone('ub_tube', 'ub_launcher', (0, y, UZ)); launcher(m, 'ub_launcher', 'ub_tube', y, UZ)
    m.bone('ub_shell_1', 'root', SHELL); shell(m, 'ub_shell_1', SHELL); m.bone('ub_shell_2', 'root', SHELL); shell(m, 'ub_shell_2', SHELL+np.array([0, 0, 2.0])); m.bone('ub_grenade', 'root', NADE); grenade(m, 'ub_grenade', NADE)
    m.bone('ub_flash', 'gun', (0, y-1.6, UZ-6))
    m.bone('shell', 'gun', (-2.2, B+.3, -6.0))
    m.bone('lefthand', 'root', (-6, 19, 0)); m.bone('lefthand_pos', 'lefthand', (0, 8, 0)); m.bone('righthand', 'root', (6, 19, 0)); m.bone('righthand_pos', 'righthand', (0, 8, 0)); m.bone('constraint', 'root', (0, 9.6, -2))
    m.bone('positioning'); m.bone('fixed', 'positioning', (1.0, 6.0, -5.0), (0, 90, 0)); m.bone('ground', 'positioning', (0, 3.4, -3)); m.bone('thirdperson_hand', 'positioning', (0, 3.2, .6))
    m.bone('view'); m.bone('iron_view', 'view', (0, RAIL+1.08, 15.5)); m.bone('idle_view', 'view', IDLE)
    for n, p_, ro in (('refit_view', (38, 7, -5), (0,89.9,0)), ('refit_scope_view', (13,18,12), (0,40,0)), ('refit_muzzle_view', (24,10,-22), (0,90,0)), ('refit_grip_view', (24,6,-19), (0,90,0)), ('refit_stock_view', (22,-1,-16), (0,118,0)), ('refit_laser_view', (-17,9,-24), (5,-125,0))): m.bone(n, 'view', p_, ro)
    m.bone('camera', None, IDLE)
    return m
IDLE = (4.4, 15.2, 16.5)
SHELL = np.array([0, 5.2, UZ+2.2]); NADE = np.array([0, 5.8, UZ+.3])

def part(kind):
    """An attachment on its own, for the hand, the ground and item frames; suppressor: also on the gun, origin where it meets the muzzle."""
    m = Model(kind, dict(MATS), 512); m.bone(kind)
    if kind == 'suppressor': suppressor(m, kind)
    if kind == 'flashlight': flashlight(m, kind, 1.5, 0)
    if kind == 'shotgun': shotgun(m, kind, kind, 2, 0)
    if kind == 'launcher': launcher(m, kind, kind, 2, 0)
    return m

if __name__ == '__main__':
    import os; os.makedirs('out', exist_ok=True); m = modular(); m.save('out/modular.geo.json', 'out/modular.png'); print(sum(len(b['cubes']) for b in m.bones.values()), 'cubes, atlas row', m.atlas.y, 'of', m.atlas.size)
    from view import Scene
    S = Scene('out/modular.geo.json', 'out/modular.png'); bg = (120,130,150); LOOSE = ('ub_shell', 'ub_grenade'); UB = LOOSE+('ub_', 'front_long', 'front_rail', 'flash')
    long = {'bones': {'front': {'position': [0, 0, -EXT]}}}; bare = lambda n: not n.startswith(UB); sg = lambda n: not n.startswith(LOOSE+('ub_l', 'ub_t')); gl = lambda n: not n.startswith(LOOSE+('ub_s', 'ub_p'))
    side = lambda s, o=26: dict(eye=((0, 6, -6 if o > 24 else -9), (0, s*90, 0)), size=(1000, 480), ortho=o)
    J = [([], dict(only=bare, **side(1))), ([], dict(only=bare, **side(-1))), ([long], dict(only=sg, **side(1, 24))), ([long], dict(only=gl, **side(-1, 24))), ([], dict(only=bare, eye=((22, 17, -30), (14, 142, 0)), size=(1000, 560))), ([], dict(only=bare, eye=((16, 20, 20), (28, 35, 0)), size=(1000, 560)))]
    o = Image.new('RGB', (2000, 1520))
    for (l, k), p in zip(J, ((0, 0), (1000, 0), (0, 480), (1000, 480), (0, 960), (1000, 960))): o.paste(S.render([(x, 0, False) for x in l], hands=False, bg=bg, **k), p)
    o.save('out/sheet.png')
