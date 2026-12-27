"""The MG3, the German 7.62 mm machine gun: a pressed steel housing, a square barrel jacket with long slots that is open on the right,
a cover that opens towards the muzzle and a belt drum on the left. One unit is about 23 mm. -z is forward, +x is the shooter's left."""
import math, numpy as np
from geo import *

FONT.update({'G': '011100101101011', '3': '111001011001111', '7': '111001010010010', 'X': '101101010101101', '6': '111100111101111', '2': '111001111100111', '5': '111100110001110', '1': '010110010010111'})
TXT = lambda t, fg, bg: dict(art=text_art(t, fg, bg))
STEEL = (72, 75, 79)
def logo(fg, bg):                                   # the font's M is too narrow to tell it from an H
    a = text_art('  G3', fg, bg)[:, 1:]
    for k, b in enumerate('1000111011101011000110001'): a[1+k//5, 1+k%5, :3] = fg if b == '1' else bg
    return dict(art=a)
LOGO = logo((196, 198, 194), STEEL)
MATS = {
 'steel': dict(c=STEEL, n=.022, edge=.17, brush=.014), 'steel2': dict(c=(60,62,66), n=.025, edge=.18), 'worn': dict(c=(82,85,90), n=.025, edge=.16, brush=.02), 'black': dict(c=(33,34,37), n=.04, edge=.22), 'dark': dict(c=(11,11,13), n=.05, edge=0),
 'poly': dict(c=(40,43,38), n=.045, edge=.16), 'poly2': dict(c=(31,33,30), n=.05, edge=.18), 'rubber': dict(c=(22,22,23), n=.07, edge=.12), 'barrel': dict(c=(92,95,101), n=.02, edge=.12, brush=.03), 'bright': dict(c=(166,169,174), n=.015, brush=.03, edge=.15),
 'brass': dict(c=(204,162,74), n=.03, edge=.14), 'copper': dict(c=(186,110,70), n=.03, edge=.12), 'link': dict(c=(58,60,62), n=.04, edge=.2), 'olive': dict(c=(74,80,54), n=.035, edge=.17), 'olive2': dict(c=(60,65,44), n=.04, edge=.18), 'white': dict(c=(214,212,200), n=.02, edge=0),
 'h1': dict(c=(78,22,16), n=.05, edge=0), 'h2': dict(c=(138,30,12), n=.05, edge=0), 'h3': dict(c=(204,58,16), n=.05, edge=0), 'h4': dict(c=(244,112,28), n=.05, edge=0), 'h5': dict(c=(255,190,96), n=.05, edge=0),
 'logo': LOGO, 'cal': TXT('7.62X51', (178,180,176), STEEL), 'num': TXT('7.62MM', (214,206,160), (74,80,54)),
}
B = 9.4                                             # bore axis
FRONT, BACK = -28.4, -8.6                           # barrel jacket
MUZ = -33.4                                         # end of the booster
SIGHT = 12.7                                        # line of sight
HINGE = np.array([0, 10.25, -6.0])                  # of the cover: it opens towards the muzzle
LATCH = np.array([0, 10.7, 8.4])
LEG = np.array([0, 7.35, -25.6])
CATCH = np.array([-1.35, 9.4, -9.6])                # barrel catch, on the right
KNOB = np.array([-2.0, 8.7, -2.6])                  # cocking handle
BASE = np.array([4.35, 7.55, -2.9])                 # middle of the belt drum
SEAT = np.array([0, B, -27.6])                      # the barrel swings around its front bearing
IDLE = (4.1, 13.5, 18.4)
NB = 8

def belt_path(n, step=.56):
    """Centres of the linked rounds, from the tray over the lip on the left into the drum."""
    P = np.array([(.1,10.12),(.75,10.14),(1.35,10.1),(1.85,9.88),(2.3,9.5),(2.7,9.05),(3.1,8.6),(3.5,8.2)]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    return [np.array([float(np.interp(i*step, d, P[:, k])) for k in (0, 1)]) for i in range(n)]

def cartridge(m, b, x, y, z0=-4.5):
    """7.62x51 along z; the base is towards the shooter."""
    m.cyl(b, x, y, .235, z0+.95, z0+3.05, 'brass', 6); m.cyl(b, x, y, .16, z0+.3, z0+1.0, 'copper', 6); m.cyl(b, x, y, .08, z0, z0+.35, 'copper', 4); m.box(b, (x-.27, y-.25, z0+1.5), (x+.27, y+.25, z0+2.35), 'link')

def tube(m, b, dz=0., k=0.):
    """The barrel: thin in front, thicker towards the chamber."""
    m.cyl(b, 0, B, .4-k, FRONT-.6, -14, 'barrel', 8); m.cyl(b, 0, B, .5-k, -14.1, -10.2, 'barrel', 8); m.cyl(b, 0, B, .62-k, -10.3, -7.2, 'bright', 8); m.cyl(b, 0, B, .54-k, -27.9, -26.7, 'bright', 8)

def drum(m, bone, r, z0, z1, parent='magazine'):
    """Belt drum of clear and green plastic, hung on the left of the housing."""
    m.bone(bone, parent, BASE); x, y = BASE[0], BASE[1]; x += r-2.6
    m.cyl(bone, x, y, r, z0, z1-.3, 'poly', 16); m.cyl(bone, x, y, r+.12, z0-.08, z0+.35, 'poly2', 16); m.cyl(bone, x, y, r+.12, z1-.75, z1-.28, 'poly2', 16)
    m.cyl(bone, x, y, r-.25, z1-.32, z1-.24, 'dark', 16)
    coil = 'coil'+bone[-2:] if parent == 'magazine' and bone[-2] == '_' else 'coil'; m.bone(coil, bone, BASE)      # the coiled belt behind the clear rear wall, not drawn when the gun is empty
    for R_, k in ((r-.6, int((r-.6)*2*math.pi/.62)), (r-1.25, int((r-1.25)*2*math.pi/.62)), (r-1.9, max(3, int((r-1.9)*2*math.pi/.62)))):
        for i in range(k): a = 2*math.pi*i/k; px, py = x+R_*math.cos(a), y+R_*math.sin(a); m.box(coil, (px-.21, py-.21, z1-.3), (px+.21, py+.21, z1-.14), 'brass', rot=(0, 0, math.degrees(a)), pivot=(px, py, 0))
    for a in (0, 60, 120): m.box(bone, (x-r+.05, y-.09, z1-.14), (x+r-.05, y+.09, z1-.04), 'poly2', rot=(0, 0, a+20), pivot=(x, y, 0))
    m.cyl(bone, x, y, .42, z1-.2, z1+.1, 'poly2', 8)
    m.box(bone, (1.02, 8.5, z0+.35), (2.1, 9.35, z1-.5), 'poly2'); m.box(bone, (1.5, 8.9, z0+.1), (3.3, 10.0, z0+.5), 'poly2'); m.box(bone, (1.5, 8.9, z1-.75), (3.3, 10.0, z1-.4), 'poly2')            # hook and mouth

def crate(m, bone, x1, y0, z0, z1, mat, parent='magazine'):
    """Steel box that hangs in the same hook."""
    m.bone(bone, parent, BASE); m.box(bone, (1.45, y0, z0), (x1, 8.75, z1), mat); m.box(bone, (1.37, y0-.12, z0-.08), (x1+.08, y0+.4, z1+.08), mat+'2'); m.box(bone, (1.37, 8.1, z0-.08), (x1+.08, 8.5, z1+.08), mat+'2')
    m.box(bone, (3.4, 8.7, z0+.05), (x1-.05, 9.0, z1-.05), mat+'2'); m.box(bone, (1.02, 8.45, z0+.5), (1.6, 9.35, z1-.5), 'black'); zc = (z0+z1)/2
    for z in (z0+.4, z1-.7): m.box(bone, (x1+.02, y0+.5, z), (x1+.14, 8.0, z+.3), mat+'2')
    m.box(bone, (x1+.03, 6.2, zc-1.1), (x1+.07, 7.0, zc+1.1), mat, faces={'west': 'num', 'east': 'num'}); m.box(bone, (2.2, 6.2, z1+.01), (x1-.6, 7.0, z1+.05), mat, faces={'south': 'num'}); m.box(bone, ((x1+1.4)/2-.9, 9.0, zc-.2), ((x1+1.4)/2+1.7, 9.25, zc+.2), 'black')

def mg3():
    m = Model('mg3', dict(MATS), 2048); m.bone('root', None, (0, 7.5, 6)); m.bone('gun', 'root', (0, 7.5, 6)); X = lambda s, a, c: (min(s*a, s*c), max(s*a, s*c))
    # ---- housing: a long folded box, open at the bottom of the front for the empties
    r = 'receiver'; m.bone(r, 'gun', (0, 8, 0))
    m.box(r, (-1.0, 7.5, BACK), (1.0, 9.6, 9.0), 'steel'); m.box(r, (-.86, 9.55, BACK), (.86, 9.86, 9.0), 'steel')
    for s in (-1, 1):
        m.box(r, (s*.7, 9.45, BACK+.01), (s*1.0, 9.75, 8.99), 'steel', rot=(0, 0, -s*45), pivot=(s*.84, 9.6, 0))
        a, c = X(s, .98, 1.08); m.box(r, (a, 7.42, BACK+.1), (c, 7.75, 8.9), 'steel2'); m.box(r, (a, 9.05, -.4), (c, 9.25, 8.6), 'steel2')
        for z in (-7.9, -5.6, 1.2, 5.6, 8.3): m.box(r, (a, 8.0, z-.13), (X(s, .98, 1.12)[1] if s > 0 else c, 8.26, z+.13), 'bright')
    m.box(r, (-1.05, 7.3, 8.1), (1.05, 9.95, 9.3), 'steel2'); m.cyl(r, 0, 8.75, 1.18, 9.2, 10.3, 'black', 12); m.cyl(r, 0, 8.75, 1.26, 9.5, 9.95, 'worn', 12)
    m.box(r, (-1.03, 8.5, -3.4), (-.98, 8.92, 5.6), 'dark'); m.box(r, (-1.1, 8.94, -3.6), (-.96, 9.05, 5.8), 'steel2'); m.box(r, (-1.1, 8.38, -3.6), (-.96, 8.49, 5.8), 'steel2')          # slot of the cocking handle
    m.box(r, (-.62, 7.44, -5.0), (.62, 7.52, -1.2), 'dark')                                                                                                                    # the empties fall out here
    m.box(r, (1.0, 8.05, 1.9), (1.02, 9.0, 4.4), 'steel', faces={'east': 'logo', 'west': 'logo'}); m.box(r, (1.0, 8.32, 5.3), (1.02, 9.02, 8.2), 'steel', faces={'east': 'cal', 'west': 'cal'})
    # feed tray with its lip
    m.box(r, (-1.35, 9.6, -5.2), (1.5, 9.84, -.8), 'steel2'); m.box(r, (1.3, 9.3, -5.1), (1.95, 9.62, -.9), 'steel2', rot=(0, 0, -28), pivot=(1.35, 9.6, 0)); m.box(r, (-1.0, 9.84, -5.2), (-.9, 10.3, -4.9), 'worn')
    m.box(r, (-.32, 9.82, -.9), (.32, 9.9, 7.6), 'dark')                                                                                                                      # the bolt's way, seen with the cover open
    m.bone('bolt', 'gun', (0, 9.8, 3)); m.box('bolt', (-.3, 9.6, 1.2), (.3, 9.95, 6.6), 'bright'); m.box('bolt', (-.12, 9.9, 2.0), (.12, 10.12, 2.5), 'worn')
    m.bone('charge', 'gun', KNOB); m.box('charge', (-1.5, 8.55, -3.0), (-.98, 8.87, -2.0), 'black'); m.box('charge', (-2.5, 8.52, -2.85), (-1.45, 8.9, -2.35), 'black'); m.box('charge', (-2.6, 8.05, -2.95), (-2.15, 9.35, -2.25), 'steel2')
    # ---- the cover. Its pivot is in front; the belt feed bulges out over the tray
    c = 'cover'; m.bone(c, 'gun', HINGE); m.box(c, (-1.2, 9.98, -5.9), (1.45, 11.05, -.5), 'steel2'); m.box(c, (-.95, 11.0, -5.6), (1.1, 11.3, -.7), 'steel2')
    m.box(c, (-.9, 9.9, -.6), (.9, 10.75, 8.5), 'steel'); m.box(c, (-.6, 10.7, -.8), (.6, 11.02, 8.2), 'steel')
    for s in (-1, 1): m.box(c, (s*.58, 10.6, -.55), (s*.92, 10.8, 8.4), 'steel', rot=(0, 0, -s*40), pivot=(s*.74, 10.74, 0))
    for z in (-5.0, -3.9, -2.8, -1.7): m.box(c, (-1.0, 11.26, z), (1.14, 11.38, z+.5), 'worn')
    m.box(c, (-.3, 10.98, .2), (.3, 11.1, 6.8), 'steel2'); m.box(c, (-.75, 10.3, 8.3), (.75, 10.95, 8.95), 'black'); m.box(c, (-1.12, 10.35, 7.9), (1.12, 10.65, 8.35), 'worn')                    # latch
    m.box(c, (-.55, 9.86, -5.2), (.55, 10.0, -1.0), 'bright'); m.cyl_x(c, 10.25, -6.0, .32, 1.3, 'worn')
    # ---- barrel jacket: four walls with long slots. The right wall is one long opening through which the barrel comes out
    j = 'jacket'; m.bone(j, 'gun', (0, B, -18)); L = BACK-FRONT; W, H0, H1 = 1.22, 7.95, 10.75; n = 5; P = (L-1.6)/n
    for s in (-1, 1):
        for y, dy in ((H0, 1), (H1, -1)):           # rounded edges
            m.box(j, (s*(W-.42), min(y, y+dy*.14), FRONT), (s*(W-.95), max(y, y+dy*.14), BACK), 'steel'); a, e = X(s, W-.14, W); m.box(j, (a, min(y+dy*.4, y+dy*.78), FRONT), (e, max(y+dy*.4, y+dy*.78), BACK), 'steel')
            m.box(j, (s*(W-.24)-.31, y+dy*.24-.07, FRONT+.01), (s*(W-.24)+.31, y+dy*.24+.07, BACK-.01), 'steel', rot=(0, 0, -s*dy*45), pivot=(s*(W-.24), y+dy*.24, 0))
    for i in range(n+1):
        z = FRONT+.0+i*P; w = .8 if i else .9; w = 1.6 if i == n else w; z = min(z, BACK-w)
        m.box(j, (W-.13, H0+.7, z), (W-.01, H1-.7, z+w), 'steel')
        for y, dy in ((H0, 1), (H1, -1)): m.box(j, (-W+.8, min(y+dy*.01, y+dy*.13), z), (W-.8, max(y+dy*.01, y+dy*.13), z+w), 'steel')
        if i in (0, n): m.box(j, (-W+.01, H0+.7, z), (-W+.13, H1-.7, z+w), 'steel')
    for i in range(n):                              # corners that make ovals of the slots
        for z in (FRONT+i*P+(.8 if i else .9), min(FRONT+(i+1)*P, BACK-1.6)):
            for y in (H0+.82, H1-.82): m.box(j, (W-.12, y-.2, z-.2), (W-.02, y+.2, z+.2), 'steel', rot=(45, 0, 0))
    m.box(j, (-1.32, 7.7, BACK-1.9), (1.32, 11.0, BACK+.35), 'steel2'); m.box(j, (-1.34, 8.6, BACK-1.7), (-1.28, 10.2, BACK+.1), 'dark')
    m.box(j, (-1.3, 7.8, FRONT-.5), (1.3, 10.9, FRONT+.55), 'steel2'); m.cyl(j, 0, B, 1.18, FRONT-1.0, FRONT-.4, 'black', 12)
    # catch that holds the breech end of the barrel
    k = 'catch'; m.bone(k, 'gun', (-1.35, 9.4, -10.6)); m.box(k, (-1.52, 8.7, -10.7), (-1.3, 10.1, -8.7), 'worn'); m.box(k, (-1.85, 9.0, -9.2), (-1.48, 9.8, -8.75), 'black')
    # ---- barrel. "barrel_new_mg3" is the cold one that the hand brings while the hot one is changed
    m.bone('barrel', 'gun', SEAT); tube(m, 'barrel'); m.bone('barrel_new_mg3', 'gun', SEAT); tube(m, 'barrel_new_mg3', k=.012)
    for i, (z0, z1, q) in enumerate(((-21, -14.2, .012), (-24, -14.2, .014), (-26.6, -14.2, .016), (-26.6, -14.2, .018), (-26.6, -14.2, .02))):
        h = f'heat{i+1}_illuminated'; m.bone(h, 'barrel', SEAT); m.cyl(h, 0, B, .4+q, z0, z1, f'h{i+1}', 8, jitter=.001)
        if i: m.cyl(h, 0, B, .5+q, -14.12, -10.25, f'h{i}', 8, jitter=.001)
    # ---- booster and flash hider
    q = 'booster'; m.bone(q, 'gun', (0, B, FRONT)); m.cyl(q, 0, B, .86, -31.0, -29.3, 'black', 12); m.cyl(q, 0, B, .98, -30.0, -29.6, 'worn', 12); m.cyl(q, 0, B, .74, -31.8, -30.9, 'black', 12)
    for i in range(4): m.cyl(q, 0, B, .8+i*.11, -32.2-i*.4, -31.75-i*.4, 'black', 12)
    m.cyl(q, 0, B, .92, MUZ-.12, MUZ+.05, 'dark', 12); m.bone('muzzle_flash', 'gun', (0, B, MUZ-.3))
    # ---- sights: both fold, and make way for a scope
    m.box(j, (-.3, 10.8, -27.6), (.3, 11.15, -26.6), 'black'); m.box(j, (-.5, 10.8, -8.9), (.5, 11.05, -6.7), 'black')
    s_ = 'sight'; m.bone(s_, 'gun', (0, 11, 0)); m.box(s_, (-.2, 11.1, -27.3), (.2, 11.9, -26.9), 'black'); m.box(s_, (-.075, 11.8, -27.2), (.075, SIGHT, -27.0), 'worn')
    m.box(s_, (-.42, 11.0, -8.6), (.42, 11.25, -6.8), 'steel2', rot=(16, 0, 0), pivot=(0, 11.0, -8.6)); m.box(s_, (-.5, 11.35, -7.25), (.5, 12.3, -7.0), 'black')
    for s in (-1, 1): a, e = X(s, .17, .5); m.box(s_, (a, 12.28, -7.25), (e, SIGHT+.02, -7.0), 'black'); a, e = X(s, .5, .72); m.box(s_, (a, 11.5, -7.35), (e, 11.95, -6.9), 'worn')
    f = 'sight_folded'; m.bone(f, c, (0, 11, 3)); m.box(f, (-.62, 11.0, -.3), (.62, 11.25, 6.4), 'black'); rail(m, f, 11.22, -.4, 6.5, .52)                                        # only there with a scope
    m.box(f, (-.18, 11.08, -8.6), (.18, 11.2, -6.9), 'steel2'); m.bone('scope_pos', c, (0, 11.64, 2.9))
    # ---- trigger group and pistol grip
    m.box(r, (-.8, 6.7, .2), (.8, 7.55, 7.2), 'poly2'); G = [(6.75, .6), (5.75, .75), (5.15, 1.25), (4.95, 2.1), (5.0, 3.1), (5.5, 3.9)]
    for a, b in zip(G, G[1:]): bar(m, r, a, b, .5, .22, 'poly2', .05)
    m.bone('trigger', 'gun', (0, 6.7, 2.6)); bar(m, 'trigger', (6.9, 2.55), (6.1, 2.35), .28, .3, 'worn'); bar(m, 'trigger', (6.1, 2.35), (5.5, 2.0), .28, .26, 'worn'); m.box(r, (-.95, 6.85, 4.2), (.95, 7.15, 4.55), 'worn')
    g = 'grip'; m.bone(g, 'gun', (0, 6.8, 4.8))
    for y1, y0, z, d, w in ((6.9,5.9,4.65,2.2,.6),(6.0,4.9,4.9,2.0,.66),(5.0,3.8,5.22,2.0,.7),(3.9,2.7,5.58,2.1,.7),(2.8,2.0,5.9,2.3,.74)): m.box(g, (-w, y0, z-d/2), (w, y1, z+d/2), 'poly', rot=(16,0,0), pivot=(0,(y0+y1)/2,z))
    for i in range(5): m.box(g, (-.76, 5.5-i*.66, 4.35+i*.19), (.76, 5.75-i*.66, 5.5+i*.19), 'poly2', rot=(16,0,0))
    # ---- stock: slim behind the buffer, then the fishtail
    s_ = 'stock'; m.bone(s_, 'gun', (0, 8.7, 10.2)); E = [(10.2, 9.95, 7.55, .78), (12.2, 9.9, 7.35, .8), (14.0, 9.8, 6.9, .82), (15.4, 9.75, 6.2, .84), (16.6, 9.8, 5.5, .86), (17.8, 9.95, 4.95, .88), (19.4, 10.0, 4.7, .88)]
    for (z0, t0, b0, w), (z1, t1, b1, _) in zip(E, E[1:]):
        m.box(s_, (-w, max(b0, b1), z0), (w, min(t0, t1), z1+.02), 'poly'); m.box(s_, (-w+.16, min(b0, b1)+.12, z0+.05), (w-.16, max(t0, t1)+.12, z1), 'poly')
        g_ = math.degrees(math.atan2(b1-b0, z1-z0)); l = math.hypot(z1-z0, b1-b0); m.box(s_, (-w+.02, (b0+b1)/2, (z0+z1)/2-l/2-.05), (w-.02, (b0+b1)/2+.5, (z0+z1)/2+l/2+.05), 'poly', rot=(g_, 0, 0), pivot=(0, (b0+b1)/2, (z0+z1)/2))
    m.box(s_, (-.92, 4.6, 19.4), (.92, 10.15, 19.75), 'black'); m.box(s_, (-.9, 4.7, 19.7), (.9, 10.05, 20.15), 'rubber'); m.box(s_, (-.86, 7.9, 11.4), (.86, 8.2, 14.6), 'poly2')
    for i in range(6): m.box(s_, (-.91, 5.0+i*.85, 20.1), (.91, 5.4+i*.85, 20.24), 'poly2')
    # ---- bipod: modelled straight down, folded back under the jacket at rest
    y = LEG[1]; z = LEG[2]; p = 'bipod'; m.bone(p, 'gun', LEG); m.box(p, (-.7, y-.15, z-.5), (.7, 8.0, z+.5), 'black'); m.cyl_x(p, y, z, .34, 1.0, 'worn')
    for s, n_ in ((1, 'l'), (-1, 'r')):
        x = s*.72; l = f'leg_{n_}'; m.bone(l, p, (x, y, z), (FOLD, 0, 0)); m.box(l, (x-.3, y-1.6, z-.4), (x+.3, y+.35, z+.4), 'black'); m.box(l, (x-.2, y-9.2, z-.34), (x+.2, y-1.4, z+.34), 'steel2'); m.box(l, (x+s*.12-.14, y-8.8, z-.2), (x+s*.12+.14, y-1.8, z+.2), 'worn')
        m.bone(f'foot_{n_}', l, (x, y-9.2, z)); m.box(f'foot_{n_}', (x-.42, y-9.9, z-.6), (x+.42, y-9.1, z+.6), 'black'); m.box(f'foot_{n_}', (x-.1, y-10.7, z-.35), (x+.1, y-9.8, z+.35), 'worn')
    # ---- ammunition
    m.bone('magazine', 'gun', BASE); drum(m, 'extended_mag_default', 2.6, -4.9, -.9); drum(m, 'mag_extended_1', 3.0, -5.0, -.8); crate(m, 'mag_extended_2', 6.4, 4.0, -5.0, -.7, 'olive'); crate(m, 'mag_extended_3', 7.4, 2.6, -5.3, .1, 'olive')
    m.bone('bullet_chain', 'gun', (1.3, 10, -2.9))
    for i, (x, y) in enumerate(belt_path(NB)): m.bone(f'rd{i}', 'bullet_chain', (x, y, -3)); cartridge(m, f'rd{i}', x, y)
    for i, (x, y) in enumerate(((-1.3, 10.02), (-1.75, 9.7), (-1.95, 9.2), (-2.0, 8.66), (-1.98, 8.1))): m.box('bullet_chain', (x-.2, y-.2, -3.0), (x+.2, y+.2, -2.15), 'link'); m.box('bullet_chain', (x-.13, y-.13, -3.02), (x+.13, y+.13, -2.13), 'dark')      # emptied belt
    m.bone('shell', 'gun', (0, 7.2, -2.8))
    # ---- hands, cameras and mount points
    m.bone('lefthand', 'root', (-6, 19, 0)); m.bone('lefthand_pos', 'lefthand', (0, 8, 0)); m.bone('righthand', 'root', (6, 19, 0)); m.bone('righthand_pos', 'righthand', (0, 8, 0)); m.bone('constraint', 'root', (0, 9.5, 2))
    m.bone('positioning'); m.bone('fixed', 'positioning', (1.0, 7.4, -6.6), (0, 90, 0)); m.bone('ground', 'positioning', (0, 3.4, -5)); m.bone('thirdperson_hand', 'positioning', (0, 5.0, 5.2))
    m.bone('view'); m.bone('iron_view', 'view', (0, SIGHT, 15.0)); m.bone('idle_view', 'view', IDLE)
    for n_, p_, ro in (('refit_view', (40, 8.2, -6.5), (0,89.9,0)), ('refit_scope_view', (12,16,14), (0,42,0)), ('refit_extended_mag_view', (19,8,8), (0,60,0))): m.bone(n_, 'view', p_, ro)
    m.bone('camera', None, IDLE)
    return m
FOLD = 88                                           # Mg3.LEGS has to turn the legs back by as much

def cyl_x(m, bone, y, z, r, half, mat, n=8):
    t = r*math.tan(math.pi/n)
    for i in range(n//2): j = .003*i; m.box(bone, (-half+j, y-t, z-r), (half-j, y+t, z+r), mat, rot=(360/n*i, 0, 0), pivot=(0, y, z))
Model.cyl_x = cyl_x
def bar(m, bone, a, b, w, t, mat, cap=.05, x=0):
    (y0, z0), (y1, z1) = a, b; L = math.hypot(y1-y0, z1-z0); g = math.degrees(math.atan2(z1-z0, y0-y1)); cy, cz = (y0+y1)/2, (z0+z1)/2
    m.box(bone, (x-w/2, cy-L/2-cap, cz-t/2), (x+w/2, cy+L/2+cap, cz+t/2), mat, rot=(g, 0, 0), pivot=(0, cy, cz))
def rail(m, b, y, z0, z1, w=.5, mat='black', pitch=.5):
    m.box(b, (-w+.1, y, z0), (w-.1, y+.2, z1), mat); z = z0+.03
    while z+.27 <= z1: m.box(b, (-w, y+.16, z), (w, y+.42, z+.27), mat); z += pitch

def plain(n): return not n.startswith(('mag_ext', 'heat', 'sight_folded', 'barrel_new_mg3'))
if __name__ == '__main__':
    import os; os.makedirs('out', exist_ok=True); m = mg3(); m.save('out/mg3.geo.json', 'out/mg3.png'); print(sum(len(b['cubes']) for b in m.bones.values()), 'cubes, atlas row', m.atlas.y, 'of', m.atlas.size)
    from view import Scene
    from concurrent.futures import ProcessPoolExecutor
    S = Scene('out/mg3.geo.json', 'out/mg3.png'); bg = (120,130,150); dn = {'bones': {'leg_l': {'rotation': [-FOLD, 0, 14]}, 'leg_r': {'rotation': [-FOLD, 0, -14]}}}
    op = {'bones': {'cover': {'rotation': [70, 0, 0]}}}
    J = [([], dict(eye=((0, 7, -6.5), (0, 90, 0)), size=(1500, 420), ortho=27, only=plain)), ([(dn, 0, False)], dict(eye=((0, 5, -6.5), (0, -90, 0)), size=(1500, 420), ortho=27, only=plain)),
         ([(op, 0, False)], dict(eye=((14, 19, 14), (28, 45, 0)), size=(750, 560), only=plain)), ([(dn, 0, False)], dict(eye=((20, 14, -44), (-12, 146, 0)), size=(750, 560), only=plain))]
    with ProcessPoolExecutor(4) as ex: F_ = [f.result() for f in [ex.submit(S.render, l, hands=False, bg=bg, **k) for l, k in J]]
    o = Image.new('RGB', (1500, 1400)); o.paste(F_[0], (0, 0)); o.paste(F_[1], (0, 420)); o.paste(F_[2], (0, 840)); o.paste(F_[3], (750, 840)); o.save('out/sheet.png')
