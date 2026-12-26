"""The M150: a single-shot bolt action for a 1.50 inch round, and the scope that goes on it.
One unit is about 26 mm. -z is forward, +x is the shooter's left, so the loading port and the bolt handle are at -x."""
import math, numpy as np
from geo import *

FONT.update({'0': '111101101101111', '9': '111101111001111', '6': '111100111101111', '2': '111001111100111', '3': '111001011001111', 'X': '101101010101101', '-': '000000111000000', 'E': '111100110100111', 'S': '011100010001110', 'P': '110101110100100', 'H': '101101111101101', 'V': '101101101101010'})
TXT = lambda t, fg, bg: dict(art=text_art(t, fg, bg))
MATS = {
 'green': dict(c=(74,80,62), n=.03, edge=.15), 'green2': dict(c=(62,68,52), n=.035, edge=.15), 'recv': dict(c=(50,53,57), n=.025, edge=.17, brush=.014), 'black': dict(c=(33,34,37), n=.04, edge=.22), 'barrel': dict(c=(44,46,51), n=.02, edge=.12, brush=.02),
 'rubber': dict(c=(22,22,23), n=.07, edge=.12), 'dark': dict(c=(11,11,13), n=.05, edge=0), 'steel': dict(c=(98,101,108), n=.02, brush=.03, edge=.17), 'bright': dict(c=(166,169,174), n=.015, brush=.03, edge=.15),
 'brass': dict(c=(204,162,74), n=.03, edge=.14), 'brassd': dict(c=(150,114,48), n=.03, edge=.1), 'copper': dict(c=(184,108,66), n=.03, edge=.12), 'tip': dict(c=(196,44,30), n=.03, edge=.1), 'primer': dict(c=(188,176,150), n=.02, edge=.1), 'orange': dict(c=(206,96,28), n=.04, edge=.12),
 'mag': TXT('8X150', (214,206,180), (33,34,37)), 'logo': TXT('M150', (214,206,180), (50,53,57)), 'cal': TXT('1.50 CAL', (196,112,40), (50,53,57)),
}
B = 9.6                                             # bore axis
MUZ = -33.4                                         # end of the bare barrel
W, LO, HI = 1.5, 7.55, 11.1                         # receiver: half width, bottom, top
SL, SR = 7.4, .92                                   # the round: overall length, radius of the case
FACE = -4.75                                        # bolt face when shut, and base of a chambered round
SH = np.array([0, B, FACE-SL/2])                    # centre of a chambered round
STROKE = 8.4
PORT = (-4.6, 3.75, B-1.04, B+1.04)                 # z0 z1 y0 y1
HZ = 4.35                                           # bolt handle when shut
SHUT = -52                                          # turn of the bolt when it is locked; the model has the handle level
RAIL = 11.75
LEGZ = -17.0
MZ = -.35                                           # middle of the sideways magazine, over a round lying in the open action
MX = 11.9                                           # its outer end

def smooth(path, n):
    p = np.array(path, float); t = np.linspace(0, len(p)-1, n+1); i = np.minimum(t.astype(int), len(p)-2); u = (t-i)[:, None]
    a, b, c, d = p[np.maximum(i-1, 0)], p[i], p[i+1], p[np.minimum(i+2, len(p)-1)]
    return ((2*b) + (c-a)*u + (2*a-5*b+4*c-d)*u**2 + (3*b-a-3*c+d)*u**3) / 2
def bar(m, bone, a, b, w, t, mat, cap=.05, x=0):
    (y0, z0), (y1, z1) = a, b; L = math.hypot(y1-y0, z1-z0); g = math.degrees(math.atan2(z1-z0, y0-y1)); cy, cz = (y0+y1)/2, (z0+z1)/2
    m.box(bone, (x-w/2, cy-L/2-cap, cz-t/2), (x+w/2, cy+L/2+cap, cz+t/2), mat, rot=(g, 0, 0), pivot=(0, cy, cz))
def rail(m, b, y, z0, z1, w=.5, mat='black', pitch=.5):
    m.box(b, (-w+.1, y, z0), (w-.1, y+.2, z1), mat); z = z0+.03
    while z+.27 <= z1: m.box(b, (-w, y+.16, z), (w, y+.42, z+.27), mat); z += pitch

def cartridge(m, bone, c, head=None, spent=False):
    """1.50 inch round lying along z. The bullet sits in a bone of its own so that a fired case can be shown without it."""
    x, y, z = c; a, b = z-SL/2, z+SL/2; neck = a+2.75
    m.cyl(bone, x, y, SR, neck+.75, b-.32, 'brass', 12); m.cyl(bone, x, y, SR*.9, neck+.42, neck+.8, 'brass', 12); m.cyl(bone, x, y, SR*.8, neck, neck+.5, 'brass', 12)
    m.cyl(bone, x, y, SR*.86, b-.36, b-.16, 'brassd', 12); m.cyl(bone, x, y, SR*1.04, b-.18, b, 'brass', 12); m.cyl(bone, x, y, SR*.34, b, b+.012, 'primer', 8); m.cyl(bone, x, y, SR*.66, neck-.01, neck+.05, 'dark', 12)
    if spent: return
    h = head or bone
    m.cyl(h, x, y, SR*.7, a+1.35, neck+.1, 'copper', 12); m.cyl(h, x, y, SR*.725, neck-.42, neck-.22, 'brassd', 12); m.cyl(h, x, y, SR*.6, a+.8, a+1.4, 'copper', 12); m.cyl(h, x, y, SR*.45, a+.35, a+.85, 'tip', 8); m.cyl(h, x, y, SR*.24, a, a+.4, 'tip', 8)

def m150():
    m = Model('m150', dict(MATS), 2048); m.bone('root', None, (0, 7.5, 8)); m.bone('gun', 'root', (0, 7.5, 8))
    x = lambda s, a, c: (min(s*a, s*c), max(s*a, s*c)); zp0, zp1, yp0, yp1 = PORT
    # ---- receiver: thick walls, a loading port on the right that is as long as the round, a slot behind it for the bolt handle
    r = 'receiver'; m.bone(r, 'gun', (0, B, 0)); F, E = -5.6, 10.6
    m.box(r, (1.2, LO, F), (W, HI, E), 'recv')
    m.box(r, (-W, LO, F), (-1.2, yp0, E), 'recv'); m.box(r, (-W, yp1, F), (-1.2, HI, E), 'recv'); m.box(r, (-W, yp0, F), (-1.2, yp1, zp0), 'recv')
    m.box(r, (-W, yp0-.02, zp1), (-1.2, B-.42, E), 'recv'); m.box(r, (-W, B+.42, zp1), (-1.2, yp1+.02, E), 'recv')
    m.box(r, (-W+.02, HI-.3, F), (W-.02, HI+.02, E), 'recv'); m.box(r, (-W+.32, HI, F+.02), (W-.32, HI+.32, E-.02), 'recv')
    m.box(r, (-W+.02, LO, F+.01), (W-.02, B-1.1, E-.01), 'recv'); m.box(r, (-1.2, B+1.1, F+.01), (1.2, HI, E-.01), 'dark')
    m.box(r, (1.18, B-1.12, F), (1.205, B+1.12, E), 'dark'); m.box(r, (-1.2, B-1.12, F), (1.2, B-1.09, E), 'steel')                      # feed tray
    for s in (-1, 1):
        a, c = x(s, W-.02, W+.14); m.box(r, (a, LO+.25, F+.3), (c, LO+.62, E-.4), 'black')                                             # chassis line
        for z in (-4.6, -1.2, 2.4, 6.2, 9.4): a, c = x(s, W+.1, W+.2); m.box(r, (a, LO+.28, z-.16), (c, LO+.6, z+.16), 'bright')
    m.box(r, (-W-.12, yp0-.2, zp0-.2), (-W+.02, yp0, zp1+.2), 'black'); m.box(r, (-W-.12, yp1, zp0-.2), (-W+.02, yp1+.2, zp1+.2), 'black'); m.box(r, (-W-.12, yp0-.2, zp0-.25), (-W+.02, yp1+.2, zp0), 'black')
    m.box(r, (W, B-.2, -3.6), (W+.012, B+.95, 1.0), 'recv', faces={'west': 'logo', 'east': 'logo'}); m.box(r, (W, B-1.0, 4.4), (W+.012, B-.3, 9.0), 'recv', faces={'west': 'cal', 'east': 'cal'})
    m.cyl(r, 0, B, 1.42, E-.05, E+.35, 'black', 12, skip=()) if 0 else None
    for z in (F-.35,): m.cyl(r, 0, B, 1.72, z, z+.5, 'black', 16)
    m.box(r, (-1.62, LO-.25, F-.1), (1.62, LO+.3, 1.2), 'green2'); m.box(r, (-1.2, LO-.42, F+.2), (1.2, LO-.2, .9), 'green2')               # belly plate
    # ---- trigger group and grip
    m.box(r, (-.75, 6.75, 3.2), (.75, LO+.05, 10.4), 'green2'); m.box(r, (-.62, 6.6, 3.5), (.62, 6.8, 9.9), 'black')
    G = smooth([(6.7, 3.9), (5.75, 4.05), (5.2, 4.6), (5.08, 5.5), (5.25, 6.5), (5.8, 7.1)], 10)
    for p, q in zip(G, G[1:]): bar(m, r, p, q, .42, .2, 'black', .05)
    m.bone('trigger', 'gun', (0, 6.7, 6.0)); bar(m, 'trigger', (6.8, 6.05), (6.15, 5.85), .24, .24, 'bright'); bar(m, 'trigger', (6.15, 5.85), (5.6, 5.45), .24, .2, 'bright')
    g = 'grip'; m.bone(g, 'gun', (0, 6.6, 8.2))
    for y1, y0, z, d, w in ((6.8,5.7,8.0,2.1,.62),(5.8,4.7,8.3,1.95,.68),(4.8,3.6,8.62,2.0,.7),(3.7,2.5,8.98,2.15,.7),(2.6,1.8,9.3,2.35,.75)): m.box(g, (-w, y0, z-d/2), (w, y1, z+d/2), 'black', rot=(16,0,0), pivot=(0,(y0+y1)/2,z))
    for i in range(5): m.box(g, (-.76, 5.35-i*.66, 7.75+i*.19), (.76, 5.62-i*.66, 9.0+i*.19), 'rubber', rot=(16,0,0))
    # ---- stock: two rods in a sprung sleeve under the path of the bolt, a cheek rest behind it, a thick pad
    s_ = 'stock'; m.bone(s_, 'gun', (0, 8, 11))
    m.box(s_, (-1.3, 6.9, E-.05), (1.3, 8.35, E+.9), 'black')
    for sx in (-.72, .72): m.cyl(s_, sx, 7.6, .4, E+.8, 17.2, 'bright', 8)
    for i in range(8): m.box(s_, (-1.16, 7.12, 11.75+i*.42), (1.16, 8.08, 11.93+i*.42), 'steel')                                        # recoil springs
    m.box(s_, (-1.2, 5.0, 15.1), (1.2, 8.5, 20.6), 'green'); m.box(s_, (-1.05, 4.8, 15.4), (1.05, 5.05, 20.4), 'green2'); m.box(s_, (-.9, 4.0, 18.2), (.9, 5.0, 20.5), 'green')
    m.box(s_, (-.95, 8.45, 15.3), (.95, 9.35, 19.8), 'rubber'); m.box(s_, (-.72, 9.3, 15.45), (.72, 9.6, 19.65), 'rubber')
    for sx in (-1, 1): a, c = x(sx, 1.19, 1.24); m.box(s_, (a, 5.7, 16.2), (c, 7.5, 19.2), 'dark'); a, c = x(sx, 1.2, 1.3); m.box(s_, (a, 7.75, 15.6), (c, 8.05, 20.2), 'green2')
    m.box(s_, (-1.1, 3.7, 20.5), (1.1, 9.2, 21.0), 'black')
    for i in range(3): m.box(s_, (-1.22+i*.06, 3.5+i*.06, 20.95+i*.4), (1.22-i*.06, 9.4-i*.06, 21.28+i*.4), 'rubber'); m.box(s_, (-1.05, 3.7, 21.25+i*.4), (1.05, 9.2, 21.38+i*.4), 'dark')
    # ---- barrel in a slotted shroud, flutes in front of it, a brake the size of a brick
    b = 'barrel'; m.bone(b, 'gun', (0, B, -10)); m.cyl(b, 0, B, 1.22, -20.5, F, 'barrel', 16)
    S0, S1 = -18.6, F-.3
    for i, gd in enumerate(range(0, 360, 45)):
        t = 1.72*math.tan(math.pi/8); rot, pv = (0, 0, gd), (0, B, 0); mt = 'green'
        for sx in (-1, 1): m.box(b, (sx*t, B+1.58, S0), (sx*t*.48, B+1.72, S1), mt, rot=rot, pivot=pv)
        n = 6 if i % 2 else 4; p = (S1-S0)/n
        for k in range(n+1): c = S0+p*k; m.box(b, (-t*.5, B+1.582, max(S0, c-.42)), (t*.5, B+1.718, min(S1, c+.42)), mt, rot=rot, pivot=pv)
    m.cyl(b, 0, B, 1.8, S0-.35, S0+.25, 'black', 16); m.cyl(b, 0, B, 1.36, S0-1.1, S0-.3, 'black', 16)
    m.cyl(b, 0, B, 1.02, MUZ, -20.4, 'barrel', 16)
    for gd in range(0, 360, 45): m.box(b, (-.17, B+.98, -31.4), (.17, B+1.12, -20.9), 'barrel', rot=(0, 0, gd), pivot=(0, B, 0))
    m.cyl(b, 0, B, 1.3, MUZ-.1, MUZ+.9, 'black', 16); m.cyl(b, 0, B, 1.18, MUZ+.95, MUZ+1.3, 'orange', 16)
    k = 'muzzle_brake_150'; m.bone(k, b, (0, B, MUZ)); z0 = MUZ-5.6                                                                    # the mod's code finds the model by this bone
    for q in range(4):
        z = z0+q*1.45; w = 2.3 if q < 3 else 2.05
        for sx in (-1, 1): m.box(k, (sx*.78, B-1.05, z), (sx*w, B+1.05, z+.34), 'black', rot=(0, -sx*24, 0), pivot=(sx*.8, B, z)); m.box(k, (sx*(w-.12), B-1.08, z+.1), (sx*(w+.06), B+1.08, z+.5), 'steel', rot=(0, -sx*24, 0), pivot=(sx*.8, B, z))
    for s in (-1, 1): m.box(k, (-1.0, B+s*1.0-.2, z0-.25), (1.0, B+s*1.0+.2, MUZ+.05), 'black'); m.box(k, (-.7, B+s*1.2-.12, z0+.2), (.7, B+s*1.2+.12, MUZ-.3), 'black')
    m.box(k, (-.98, B-1.0, z0-.24), (-.68, B+1.0, z0+.2), 'black'); m.box(k, (.68, B-1.0, z0-.24), (.98, B+1.0, z0+.2), 'black')
    for s in (-1, 1): m.box(k, (-.98, B+s*.84-.16, z0-.24), (.98, B+s*.84+.16, z0+.2), 'black')
    m.box(k, (-.7, B-.7, z0-.1), (.7, B+.7, z0+.05), 'dark'); m.box(k, (-1.3, B-1.15, MUZ-.45), (1.3, B+1.15, MUZ-.02), 'black')
    m.bone('muzzle_flash', b, (0, B, z0-.4))
    m.bone('rail', 'gun', (0, HI, 0)); m.box('rail', (-.62, HI+.28, S0+.4), (.62, RAIL-.38, E-.3), 'black'); m.box('rail', (-.5, B+1.6, S0+.4), (.5, HI+.4, F), 'black'); rail(m, 'rail', RAIL-.42, S0+.4, E-.3)
    # ---- bolt: slides on its own, the handle turns
    m.bone('bolt', 'gun', (0, B, 0)); m.bone('bolt_body', 'bolt', (0, B, 0)); o = 'bolt_body'
    m.cyl(o, 0, B, .98, FACE+.7, HZ+.55, 'bright', 12); m.cyl(o, 0, B, .82, FACE, FACE+.75, 'steel', 12); m.cyl(o, 0, B, .3, FACE-.02, FACE+.02, 'dark', 8)
    for gd in range(0, 180, 60): m.box(o, (-1.03, B-.26, FACE+.12), (1.03, B+.26, FACE+.6), 'bright', rot=(0, 0, gd+15), pivot=(0, B, 0))      # locking lugs
    for gd in range(0, 180, 45): m.box(o, (-.995, B-.09, FACE+1.3), (.995, B+.09, HZ-.9), 'steel', rot=(0, 0, gd+22), pivot=(0, B, 0))
    m.cyl(o, 0, B, 1.02, HZ-.4, HZ+.6, 'black', 12); m.cyl(o, 0, B, .72, HZ+.55, HZ+1.25, 'black', 12); m.cyl(o, 0, B, .3, HZ+1.2, HZ+1.45, 'tip', 8)
    m.box(o, (-2.55, B-.24, HZ-.24), (-.9, B+.24, HZ+.24), 'steel'); m.box(o, (-4.1, B-.2, HZ-.2), (-2.4, B+.2, HZ+.2), 'steel', rot=(0, 14, 0), pivot=(-2.5, B, HZ))
    KX, KZ = -4.35, HZ+.46
    for r_, h in ((.62, .34), (.5, .56), (.3, .66)): m.box(o, (KX-r_, B-h, KZ-r_), (KX+r_, B+h, KZ+r_), 'black'); m.box(o, (KX-h, B-r_, KZ-r_), (KX+h, B+r_, KZ+r_), 'black')
    m.bone('flap', 'gun', (0, B-1.14, E)); m.box('flap', (-1.2, B-1.12, E-.3), (1.2, B+1.12, E-.02), 'black'); m.box('flap', (-.8, B-.7, E-.04), (.8, B+.7, E+.03), 'steel')   # closes the tunnel behind the bolt
    # ---- bipod: modelled straight down, its rest rotation folds it forward under the barrel
    m.bone('bipod', 'gun', (0, 7.3, LEGZ)); p = 'bipod'; m.box(p, (-.6, 7.1, LEGZ-.7), (.6, 8.2, LEGZ+.7), 'black'); m.box(p, (-1.35, 6.75, LEGZ-.5), (1.35, 7.45, LEGZ+.5), 'black'); m.box(p, (-1.9, B-.35, LEGZ-.55), (1.9, B+.35, LEGZ+.55), 'black'); m.box(p, (-1.0, 7.7, LEGZ-.55), (1.0, 8.4, LEGZ+.55), 'black')
    for s, n in ((1, 'l'), (-1, 'r')):
        X = s*1.35; L = f'leg_{n}'; m.bone(L, p, (X, 7.05, LEGZ), (-84, 0, 0)); m.box(L, (X-.42, 6.1, LEGZ-.45), (X+.42, 7.45, LEGZ+.45), 'steel'); m.box(L, (X-.32, 1.4, LEGZ-.32), (X+.32, 6.3, LEGZ+.32), 'green')
        for i in range(6): m.box(L, (X-.36, 1.9+i*.7, LEGZ-.36), (X+.36, 2.1+i*.7, LEGZ+.36), 'black')
        m.box(L, (X-.42, 1.2, LEGZ-.42), (X+.42, 1.75, LEGZ+.42), 'black'); m.bone(f'foot_{n}', L, (X, 1.4, LEGZ)); f = f'foot_{n}'; m.box(f, (X-.2, -1.5, LEGZ-.2), (X+.2, 1.4, LEGZ+.2), 'bright'); m.box(f, (X-.5, -2.1, LEGZ-.62), (X+.5, -1.4, LEGZ+.62), 'rubber')
    # ---- iron sights, gone as soon as a scope is fitted
    y = RAIL; m.bone('sight', 'gun', (0, y, 0)); q = 'sight'
    m.box(q, (-.5, y-.05, 7.6), (.5, y+.25, 8.7), 'black')
    for s in (-1, 1): a, c = x(s, .34, .55); m.box(q, (a, y+.2, 8.0), (c, y+1.55, 8.3), 'black'); a, c = x(s, .4, .58); m.box(q, (a, y+.2, -17.6), (c, y+1.6, -17.2), 'black')
    m.box(q, (-.55, y+.2, 8.0), (.55, y+.62, 8.3), 'black'); m.box(q, (-.55, y+1.45, 8.0), (.55, y+1.62, 8.3), 'black'); m.box(q, (-.55, y-.05, -17.9), (.55, y+.25, -16.9), 'black'); m.box(q, (-.07, y+.2, -17.5), (.07, y+1.03, -17.3), 'orange')
    m.bone('scope_pos', 'gun', (0, y, 2.4))
    # ---- rounds. chamber: rides in front of the bolt; loose: in the hand
    m.bone('chamber_shell', 'gun', SH); m.bone('chamber_bullet', 'chamber_shell', SH); cartridge(m, 'chamber_shell', SH, 'chamber_bullet'); m.bone('loose_shell', 'root', SH); cartridge(m, 'loose_shell', SH)
    m.bone('shell', 'gun', (-1.0, B, -.6))
    # ---- sideways magazine on the left. TaCZ shows mag_extended_1 only while it is fitted; the well stays on the gun, mag_body comes out
    k = 'mag_extended_1'; m.bone(k, 'gun', (W, B, MZ)); q = 'magwell'; m.bone(q, k, (W, B, MZ)); z0, z1 = MZ-4.3, MZ+4.3
    m.box(q, (W-.02, B+1.75, z0), (2.9, B+2.1, z1), 'green2'); m.box(q, (W-.02, B-2.1, z0), (2.9, B-1.75, z1), 'green2'); m.box(q, (W-.02, B-2.1, z0-.3), (2.9, B+2.1, z0+.02), 'green2'); m.box(q, (W-.02, B-2.1, z1-.02), (2.9, B+2.1, z1+.3), 'green2')
    m.box(q, (2.7, B+2.02, z0-.2), (3.0, B+2.2, z1+.2), 'black'); m.box(q, (2.7, B-2.2, z0-.2), (3.0, B-2.02, z1+.2), 'black'); m.box(q, (W-.01, B-1.76, z0), (W+.015, B+1.76, z1), 'dark')
    m.box(q, (1.9, B-.5, z1+.25), (3.5, B+.5, z1+.55), 'black'); m.box(q, (3.1, B-.4, z1+.5), (3.45, B+.4, z1+.75), 'orange')                          # release catch
    for z in (z0+.6, z1-.6): m.box(q, (2.0, B+2.05, z-.18), (2.36, B+2.16, z+.18), 'bright')
    g = 'mag_body'; m.bone(g, k, (W, B, MZ)); a, c = MZ-4.15, MZ+4.15
    m.box(g, (2.1, B+1.5, a), (MX, B+1.7, c), 'black'); m.box(g, (2.1, B-1.7, a), (MX, B-1.5, c), 'black'); m.box(g, (2.1, B-1.7, a), (MX, B+1.7, a+.2), 'black'); m.box(g, (2.1, B-1.7, c-.2), (MX, B+1.7, c), 'black')
    for i in range(4):                                # pressed ribs
        z = a+1.0+i*2.05; m.box(g, (3.4, B+1.66, z), (MX-.5, B+1.8, z+.5), 'recv'); m.box(g, (3.4, B-1.8, z), (MX-.5, B-1.66, z+.5), 'recv')
    for s in (-1, 1): m.box(g, (3.4, B+s*.8-.22, c-.04), (MX-.5, B+s*.8+.22, c+.1), 'recv')
    m.box(g, (4.2, B-.42, c-.01), (8.2, B+.42, c+.02), 'black', faces={'south': 'mag'})
    m.box(g, (MX-.05, B-1.85, a-.12), (MX+.5, B+1.85, c+.12), 'green'); m.box(g, (MX+.45, B-1.3, a+.6), (MX+.75, B+1.3, c-.6), 'rubber'); m.box(g, (MX-.3, B-1.95, a-.2), (MX, B+1.95, c+.2), 'green2')
    m.box(g, (3.0, B-1.52, a+.1), (3.2, B+1.52, c-.1), 'dark')                                                                                       # follower
    q = 'mag_rounds'; m.bone(q, g, (2.2, B, MZ))
    for y, x_ in ((B+.62, 2.05), (B-.72, 3.0)):
        m.cyl(q, x_, y, .86, MZ-.15, MZ+3.7, 'brass', 8); m.cyl(q, x_, y, .74, MZ-.95, MZ-.1, 'brass', 8); m.cyl(q, x_, y, .62, MZ-2.5, MZ-.9, 'copper', 8); m.cyl(q, x_, y, .36, MZ-3.6, MZ-2.45, 'tip', 8)
    m.bone('lefthand', 'root', (-6, 19, 0)); m.bone('lefthand_pos', 'lefthand', (0, 8, 0)); m.bone('righthand', 'root', (6, 19, 0)); m.bone('righthand_pos', 'righthand', (0, 8, 0)); m.bone('constraint', 'root', (0, 9.6, 4))
    m.bone('positioning'); m.bone('fixed', 'positioning', (1.0, 7.6, -8.5), (0, 90, 0)); m.bone('ground', 'positioning', (0, 3.4, -5)); m.bone('thirdperson_hand', 'positioning', (0, 5.0, 8.4))
    m.bone('view'); m.bone('iron_view', 'view', (0, RAIL+1.03, 17.5)); m.bone('idle_view', 'view', (4.0, 13.6, 20.5))
    for n, p_, ro in (('refit_view', (44, 8.5, -8), (0,89.9,0)), ('refit_scope_view', (11,15,13), (0,50,0)), ('refit_extended_mag_view', (21,16,17), (18,46,0))): m.bone(n, 'view', p_, ro)
    m.bone('camera', None, (4.0, 13.6, 20.5))
    return m

SY = 2.35                                           # optical axis above the rail
def scope():
    """1-48x scope with a thermal channel and a laser range finder. The origin sits on top of the rail."""
    M = dict(MATS); M['lens'] = dict(c=(60,38,96), n=.05, edge=.25); M['glass'] = dict(c=(120,30,34), n=.05, edge=.2); M['ret'] = dict(c=(255,58,40), n=0, edge=0); M['post'] = dict(c=(12,12,13), n=0, edge=0); M['label'] = TXT('1-48X', (214,206,180), (33,34,37)); M['th'] = TXT('THERMAL', (206,96,28), (33,34,37)); M['led'] = dict(c=(70,235,110), n=0, edge=0)
    m = Model('scope_1_48x', M, 512); m.bone('scope_body', None, (0, 0, 0)); b = 'scope_body'
    ring = lambda r, t, z0, z1, mat, n=16: [m.box(b, (-r*math.tan(math.pi/n)-.01, SY+r-t, z0), (r*math.tan(math.pi/n)+.01, SY+r, z1), mat, rot=(0, 0, 360/n*i), pivot=(0, SY, 0)) for i in range(n)]
    # hollow all the way along so that nothing stands between the eye and the target
    ring(1.0, .16, -4.2, 2.6, 'black'); ring(1.12, .2, 2.5, 5.0, 'black'); ring(1.2, .14, 3.1, 4.3, 'rubber'); ring(1.2, .16, -5.0, -4.1, 'black'); ring(1.4, .18, -8.2, -4.9, 'black'); ring(1.52, .2, -8.8, -8.0, 'black'); ring(1.24, .14, 4.9, 5.5, 'rubber')
    m.cyl(b, 0, SY, 1.24, -8.05, -8.0, 'lens', 16)
    for i in range(16): m.box(b, (-.07, SY+1.18, 3.2), (.07, SY+1.27, 4.2), 'black', rot=(0, 0, 22.5*i), pivot=(0, SY, 0))                # grip of the zoom ring
    for z in (-3.6, 1.2): m.box(b, (-.75, 0, z), (.75, SY-.9, z+1.0), 'black'); m.box(b, (-1.15, SY-.2, z), (1.15, SY+.2, z+1.0), 'black'); m.box(b, (-.68, -.42, z-.1), (.68, .06, z+1.1), 'black'); m.box(b, (.6, -.3, z+.25), (1.05, .1, z+.75), 'steel')
    # turrets
    m.box(b, (-.62, SY+.8, -1.55), (.62, SY+1.35, -.25), 'black'); m.box(b, (-.5, SY+1.3, -1.4), (.5, SY+1.95, -.4), 'steel')
    for i in range(5): m.box(b, (-.53, SY+1.38, -1.36+i*.2), (.53, SY+1.9, -1.28+i*.2), 'black')
    m.box(b, (-1.75, SY-.5, -1.4), (-.9, SY+.5, -.4), 'steel')
    # range finder and thermal core: a box on the left with two windows, screens towards the shooter
    m.box(b, (.95, SY-1.0, -6.4), (2.45, SY+1.15, .6), 'black'); m.box(b, (1.05, SY+1.1, -5.9), (2.35, SY+1.3, .2), 'recv'); m.box(b, (2.4, SY-.75, -5.6), (2.52, SY+.9, -.3), 'recv')
    m.box(b, (2.5, SY-.25, -5.0), (2.53, SY+.5, -.9), 'black', faces={'west': 'label', 'east': 'label'}); m.box(b, (1.2, SY+.22, -6.5), (2.2, SY+.98, -6.35), 'lens'); m.box(b, (1.2, SY-.82, -6.5), (2.2, SY+.04, -6.35), 'glass')
    m.box(b, (1.15, SY-.55, .55), (2.25, SY+.45, .72), 'recv'); m.bone('led_illuminated', b, (0, 0, 0)); m.box('led_illuminated', (1.3, SY+.6, .58), (1.55, SY+.85, .66), 'led'); m.box('led_illuminated', (1.7, SY+.6, .58), (1.95, SY+.85, .66), 'ret')
    m.bone('ocular_ring', None, (0, SY, 5)); 
    for i in range(16): m.box('ocular_ring', (-.21, SY+.86, 5.3), (.21, SY+1.1, 5.55), 'black', rot=(0, 0, 22.5*i), pivot=(0, SY, 0))
    m.bone('ocular', None, (0, SY, 5.1)); m.cyl('ocular', 0, SY, .92, 5.08, 5.1, 'dark', 16, jitter=0)
    # ---- reticle, far out so that it lies over the target. e: half height of the visible circle there
    D = -45.0; e = 9.0; m.bone('division', None, (0, SY, D)); d = 'division_illuminated'; m.bone(d, 'division', (0, SY, D))
    def line(x0, y0, x1, y1, mat='ret', bone=d): m.box(bone, (x0, SY+y0, D), (x1, SY+y1, D+.01), mat, skip=('east', 'west', 'up', 'down', 'north'))
    t = .022; gap = .28
    for s in (-1, 1): line(s*gap, -t, s*3.4, t); line(-t, s*gap, t, s*3.4) if s < 0 else line(-t, gap, t, 2.2)
    line(-.035, -.035, .035, .035)
    for i in range(1, 5):
        h = .3 if i % 2 == 0 else .16; k = i*.75
        for s in (-1, 1): line(s*k-t, -h, s*k+t, h)
        w = .75 if i % 2 == 0 else .4; line(-w, -k-t, w, -k+t)
    q = 'posts'; m.bone(q, 'division', (0, SY, D))
    for s in (-1, 1): line(s*3.4, -.13, s*e*1.1, .13, 'post', q)
    line(-.13, -e*1.1, .13, -3.4, 'post', q)
    for n, x_, y_ in (('rangefinder_text_show_pos', .7, 5.0), ('zoom_text_show_pos', -.7, 5.0), ('vision_text_show_pos', 0, -4.9), ('rangefinder_impact_prediction_pos', 0, 0)): m.bone(n, 'division', (x_, SY+y_, D+.2))
    m.bone('scope_view', None, (0, SY, 11.4))
    return m

if __name__ == '__main__':
    import os; os.makedirs('out', exist_ok=True); m = m150(); m.save('out/m150.geo.json', 'out/m150.png'); s = scope(); s.save('out/scope.geo.json', 'out/scope.png')
    for k in (m, s): print(k.name, sum(len(b['cubes']) for b in k.bones.values()), 'cubes, atlas row', k.atlas.y, 'of', k.atlas.size)
    from view import Scene
    from concurrent.futures import ProcessPoolExecutor
    S = Scene('out/m150.geo.json', 'out/m150.png'); C = Scene('out/scope.geo.json', 'out/scope.png'); hide = lambda n: n not in ('loose_shell',); bg = (120,130,150)
    op = {'bones': {'bolt': {'position': [0, 0, STROKE]}, 'bolt_body': {'rotation': [0, 0, -10]}}}; shut = {'bones': {'bolt_body': {'rotation': [0, 0, SHUT]}}}; op['bones']['flap'] = {'rotation': [91, 0, 0]}; dn = {'bones': {'leg_l': {'rotation': [84, 0, 12]}, 'leg_r': {'rotation': [84, 0, -12]}}}
    J = [(S, [(shut, 0, False)], dict(eye=((0, 7, -8.5), (0, 90, 0)), size=(1600, 420), ortho=24, only=hide)), (S, [(shut, 0, False), (dn, 0, False)], dict(eye=((0, 7, -8.5), (0, -90, 0)), size=(1600, 420), ortho=24, only=hide)),
         (S, [(op, 0, False)], dict(eye=((-14, 19, 14), (30, -42, 0)), size=(800, 560), only=hide)), (S, [(shut, 0, False)], dict(eye=((14, 14, -46), (8, 155, 0)), size=(800, 560), only=hide)),
         (C, [], dict(eye=((9, 6, 11), (18, 40, 0)), size=(800, 560), only=lambda n: not n.startswith(('div', 'posts')))), (C, [], dict(eye=((0, SY, 11.4), (0, 0, 0)), size=(800, 560), fov=20, only=lambda n: n.startswith(('div', 'posts')) or n == 'ocular_ring'))]
    ims = [s_.render(l, hands=False, bg=bg, **k) for s_, l, k in J]
    o = Image.new('RGB', (1600, 1960)); [o.paste(i, p) for i, p in zip(ims, ((0, 0), (0, 420), (0, 840), (800, 840), (0, 1400), (800, 1400)))]; o.save('out/sheet.png')
