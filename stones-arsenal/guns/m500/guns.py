"""The M500: a single-shot rifle for a 5.00 inch shell. It is built like a field gun: a sliding breech block, a loading tray behind it
and a barrel that recoils in its jacket. One unit is about 26 mm. -z is forward, +x is the shooter's left."""
import math, numpy as np
from geo import *

FONT.update({'0': '111101101101111', '9': '111101111001111', '6': '111100111101111', '2': '111001111100111', '3': '111001011001111', 'E': '111100110100111', 'S': '011100010001110', 'P': '110101110100100', 'H': '101101111101101', 'V': '101101101101010', 'K': '101101110101101', '-': '000000111000000'})
TXT = lambda t, fg, bg: dict(art=text_art(t, fg, bg))
def stripes(a, b, n=6):                             # hazard stripes
    y, x = np.mgrid[0:12, 0:12*n]; o = np.zeros((12, 12*n, 4), np.uint8); o[..., 3] = 255; o[..., :3] = np.where((((x+y)//6) % 2)[..., None], a, b); return dict(art=o)
MATS = {
 'tan': dict(c=(142,120,88), n=.03, edge=.13), 'tan2': dict(c=(116,97,70), n=.035, edge=.13), 'recv': dict(c=(58,60,64), n=.025, edge=.17, brush=.014), 'black': dict(c=(34,35,38), n=.04, edge=.22), 'barrel': dict(c=(48,50,55), n=.02, edge=.12, brush=.02),
 'rubber': dict(c=(22,22,23), n=.07, edge=.12), 'dark': dict(c=(11,11,13), n=.05, edge=0), 'steel': dict(c=(98,101,108), n=.02, brush=.03, edge=.17), 'bright': dict(c=(168,171,176), n=.015, brush=.03, edge=.15),
 'brass': dict(c=(204,162,74), n=.03, edge=.14), 'brassd': dict(c=(150,114,48), n=.03, edge=.1), 'shell': dict(c=(70,78,56), n=.03, edge=.12), 'band': dict(c=(184,108,66), n=.03, edge=.12), 'tip': dict(c=(208,160,34), n=.03, edge=.1), 'primer': dict(c=(188,176,150), n=.02, edge=.1), 'red': dict(c=(186,44,32), n=.04, edge=.12),
 'haz': stripes((206,162,36), (28,28,30)), 'logo': TXT('M500', (226,216,186), (58,60,64)), 'cal': TXT('5.00 CAL', (214,164,40), (58,60,64)),
}
B = 8.5                                             # bore axis
SL, SR = 12.5, 2.4                                  # the shell: overall length, radius of the case
SH = np.array([0, B, -SL/2])                        # centre of a chambered shell; its base is at z = 0
TRAY = np.array([0, B, 9.4])                        # centre of a shell lying in the tray
OPEN = -5.6                                         # how far the breech block slides out to the right
TUBE = 3.6                                          # how far the barrel recoils
MUZ, BRK = -43.0, 8.4                               # end of the bare barrel, length of the brake
RAIL = 12.75
LEGZ = -23.0
KNOB = np.array([-6.3, B+.2, 2.6])                  # grip of the breech block

def bar(m, bone, a, b, w, t, mat, cap=.05, x=0):
    (y0, z0), (y1, z1) = a, b; L = math.hypot(y1-y0, z1-z0); g = math.degrees(math.atan2(z1-z0, y0-y1)); cy, cz = (y0+y1)/2, (z0+z1)/2
    m.box(bone, (x-w/2, cy-L/2-cap, cz-t/2), (x+w/2, cy+L/2+cap, cz+t/2), mat, rot=(g, 0, 0), pivot=(0, cy, cz))
def rail(m, b, y, z0, z1, w=.5, mat='black', pitch=.5):
    m.box(b, (-w+.1, y, z0), (w-.1, y+.2, z1), mat); z = z0+.03
    while z+.27 <= z1: m.box(b, (-w, y+.16, z), (w, y+.42, z+.27), mat); z += pitch
def ring(m, b, r, t, z0, z1, mat, n=16, y=B):       # a hollow tube
    for i in range(n): m.box(b, (-r*math.tan(math.pi/n)-.01, y+r-t, z0), (r*math.tan(math.pi/n)+.01, y+r, z1), mat, rot=(0, 0, 360/n*i), pivot=(0, y, 0))

def cartridge(m, bone, c, head=None, spent=False):
    """5.00 inch shell lying along z. The projectile sits in a bone of its own so that a fired case can be shown without it."""
    x, y, z = c; a, b = z-SL/2, z+SL/2; neck = a+5.6
    m.cyl(bone, x, y, SR*.97, neck, b-.4, 'brass', 16); m.cyl(bone, x, y, SR*.99, neck+.3, neck+.55, 'brassd', 16); m.cyl(bone, x, y, SR*.9, b-.45, b-.2, 'brassd', 16); m.cyl(bone, x, y, SR*1.03, b-.24, b, 'brass', 16)
    m.cyl(bone, x, y, .62, b, b+.015, 'primer', 12); m.cyl(bone, x, y, .28, b+.01, b+.03, 'dark', 8); m.cyl(bone, x, y, SR*.86, neck-.012, neck+.05, 'dark', 16)
    if spent: return
    h = head or bone
    m.cyl(h, x, y, SR*.92, a+3.1, neck+.1, 'shell', 16); m.cyl(h, x, y, SR*.945, neck-.75, neck-.35, 'band', 16); m.cyl(h, x, y, SR*.925, a+3.5, a+3.8, 'tip', 16)
    for r, z0, z1, mt in ((.84, 2.3, 3.15, 'shell'), (.7, 1.5, 2.35, 'shell'), (.52, .85, 1.55, 'shell'), (.34, .3, .9, 'red'), (.18, 0, .35, 'bright')): m.cyl(h, x, y, SR*r, a+z0, a+z1, mt, 12)

def m500():
    m = Model('m500', dict(MATS), 2048); m.bone('root', None, (0, 7.5, 8)); m.bone('gun', 'root', (0, 7.5, 8))
    x = lambda s, a, c: (min(s*a, s*c), max(s*a, s*c))
    # ---- breech: a hollow frame. The block slides through it from the right
    r = 'receiver'; m.bone(r, 'gun', (0, B, 0)); W = 3.5; H = 3.55
    ring(m, r, 3.3, .85, -5.0, 0, 'recv'); m.box(r, (-W, B+2.45, -4.6), (W, B+H, 0), 'recv'); m.box(r, (-W, B-H, -4.6), (W, B-2.45, 0), 'recv')
    for s in (-1, 1): a, c = x(s, 2.45, W); m.box(r, (a, B-H+.02, -4.58), (c, B+H-.02, 0), 'recv')
    m.box(r, (-W, B+2.6, -.02), (W, B+H, 3.0), 'recv'); m.box(r, (-W, B-H, -.02), (W, B-2.6, 3.0), 'recv'); m.box(r, (2.75, B-H+.01, -.02), (W, B+H-.01, 3.0), 'recv')      # guides of the block, shut on the left
    ring(m, r, 3.45, .95, 2.75, 3.5, 'black'); 
    for sy in (-1, 1): a, c = x(sy, 2.52, 3.62); m.box(r, (-W-.12, B+a, 2.72), (W+.12, B+c, 3.4), 'black'); m.box(r, (-W-.3, B+min(sy*2.45, sy*2.95), .1), (-W+.05, B+max(sy*2.45, sy*2.95), 2.7), 'steel')
    for s in (-1, 1):
        a, c = x(s, W-.02, W+.12)
        for z in (-3.9, -.7): 
            for y in (B-2.9, B+2.9): m.box(r, (a, y-.22, z-.22), (c, y+.22, z+.22), 'bright')
    m.box(r, (W, B-1.0, -4.2), (W+.014, B+1.2, 2.6), 'recv', faces={'west': 'logo', 'east': 'logo'}); m.box(r, (W, B-2.3, -3.0), (W+.014, B-1.4, 2.4), 'recv', faces={'west': 'cal', 'east': 'cal'})
    # ---- jacket over the chamber, then the sleeve the barrel recoils into
    b = 'jacket'; m.bone(b, 'gun', (0, B, -10)); ring(m, b, 3.35, .85, -14.2, -4.9, 'tan'); ring(m, b, 3.5, .5, -14.6, -13.6, 'black'); ring(m, b, 3.5, .5, -5.6, -4.9, 'black')
    for i in range(5):
        for g in (45, 135, 225, 315): m.box(b, (-.75, B+3.3, -12.9+i*1.45), (.75, B+3.46, -12.1+i*1.45), 'tan2', rot=(0, 0, g), pivot=(0, B, 0))
    ring(m, b, 3.05, .5, -26.4, -14.4, 'recv'); ring(m, b, 3.25, .55, -26.8, -25.8, 'black'); ring(m, b, 3.2, .45, -20.6, -19.8, 'black')
    for s in (-1, 1):
        m.cyl(b, s*2.6, B+2.15, .42, -25.8, -14.4, 'bright', 8)
        for i in range(12): m.cyl(b, s*2.6, B+2.15, .52, -25.4+i*.92, -25.05+i*.92, 'steel', 8)
    m.box(b, (-1.0, B-4.0, -13.0), (1.0, B-3.2, -5.0), 'tan2')                                                                         # foregrip
    for y1, y0, w in ((B-3.9, B-5.2, .72), (B-5.1, B-6.6, .8), (B-6.5, B-8.0, .74)): m.box(b, (-w, y0, -10.4-w), (w, y1, -9.0+w-.5), 'black', rot=(-6, 0, 0), pivot=(0, B-3.9, -9.8))
    for i in range(5): m.box(b, (-.86, B-5.0-i*.55, -11.2), (.86, B-4.72-i*.55, -8.7), 'rubber', rot=(-6, 0, 0), pivot=(0, B-3.9, -9.8))
    # ---- barrel and its brake: they slide back when it fires
    t = 'barrel'; m.bone(t, 'gun', (0, B, -20)); m.cyl(t, 0, B, 2.62, MUZ, -15.0, 'barrel', 16)
    for z in (-29.6, -33.4, -37.2): m.cyl(t, 0, B, 2.72, z-.3, z+.3, 'steel', 16)
    m.cyl(t, 0, B, 2.95, MUZ-.1, MUZ+1.4, 'black', 16); m.cyl(t, 0, B, 2.8, MUZ+1.35, MUZ+1.9, 'tip', 16)
    k = 'muzzle_brake_500'; m.bone(k, t, (0, B, MUZ)); z0 = MUZ-BRK                                                                    # the mod's code finds the model by this bone
    for s in (-1, 1): m.box(k, (-2.3, B+s*2.75-.4, z0), (2.3, B+s*2.75+.4, MUZ+.05), 'black'); m.box(k, (-1.5, B+s*3.2-.18, z0+.5), (1.5, B+s*3.2+.18, MUZ-.4), 'recv')
    for q in range(3):
        z = z0+q*2.75; w = 4.9 if q < 2 else 4.4
        for s in (-1, 1): m.box(k, (s*2.0, B-2.6, z), (s*w, B+2.6, z+.7), 'black', rot=(0, -s*24, 0), pivot=(s*2.0, B, z)); m.box(k, (s*(w-.3), B-2.68, z+.2), (s*(w+.1), B+2.68, z+.95), 'steel', rot=(0, -s*24, 0), pivot=(s*2.0, B, z))
    ring(m, k, 2.72, .5, z0-.35, z0+.5, 'steel'); m.cyl(k, 0, B, 2.3, z0+.3, z0+.4, 'dark', 16); m.box(k, (-2.9, B-2.7, MUZ-.9), (2.9, B+2.7, MUZ-.02), 'black')
    m.bone('muzzle_flash', t, (0, B, z0-.6))
    # ---- rail and sights
    m.bone('rail', 'gun', (0, B, 0)); m.box('rail', (-.9, B+3.2, -13.0), (.9, RAIL-.38, 2.6), 'black'); rail(m, 'rail', RAIL-.42, -13.0, 2.6, .62)
    y = RAIL; m.bone('sight', 'gun', (0, y, 0)); q = 'sight'; m.box(q, (-.6, y-.05, .6), (.6, y+.25, 2.0), 'black')
    for s in (-1, 1): a, c = x(s, .36, .6); m.box(q, (a, y+.2, 1.1), (c, y+1.6, 1.5), 'black'); a, c = x(s, .5, .74); m.box(q, (a, B+3.3, -26.6), (c, y+1.7, -26.1), 'black')
    m.box(q, (-.6, y+.2, 1.1), (.6, y+.62, 1.5), 'black'); m.box(q, (-.6, y+1.46, 1.1), (.6, y+1.66, 1.5), 'black'); m.box(q, (-.9, B+3.0, -26.8), (.9, B+3.6, -25.9), 'black'); m.box(q, (-.09, B+3.5, -26.45), (.09, y+1.03, -26.25), 'red')
    m.bone('scope_pos', 'gun', (0, y, -2.4))
    # ---- breech block: a slab as wide as the shell, its handle on the right
    o = 'block'; m.bone(o, 'gun', (0, B, 1.4)); m.box(o, (-3.55, B-2.5, .15), (2.7, B+2.5, 2.65), 'bright'); m.box(o, (-3.6, B-1.6, .1), (-3.3, B+1.6, 2.7), 'steel')
    for s in (-1, 1): m.box(o, (-3.5, B+s*1.75-.2, .1), (2.6, B+s*1.75+.2, 2.72), 'steel')
    m.cyl(o, -.2, B, .9, 2.6, 3.0, 'black', 12); m.cyl(o, -.2, B, .42, 2.95, 3.25, 'red', 8)                                            # firing pin housing
    m.box(o, (-4.4, B-2.2, .5), (-3.5, B+2.2, 2.3), 'steel', faces={'east': 'haz', 'west': 'haz'}); m.box(o, (-5.7, B-.55, 1.1), (-4.3, B+.55, 2.0), 'steel')
    KX, KY, KZ = KNOB; m.box(o, (-6.8, B-1.75, 1.0), (-5.6, B+1.75, 2.1), 'black')
    for i in range(5): m.box(o, (-6.88, B-1.5+i*.66, .92), (-5.52, B-1.2+i*.66, 2.18), 'rubber')
    # ---- loading tray, open at the top, with the trigger group below it
    n = 'tray'; m.bone(n, 'gun', (0, B, 9)); z0, z1 = 3.3, 16.6; f = B-2.62
    m.box(n, (-2.0, f-.45, z0), (2.0, f, z1), 'steel')
    for s in (-1, 1):
        a, c = x(s, 1.75, 2.1); m.box(n, (s*1.55, f-.42, z0), (s*3.1, f+.05, z1), 'recv', rot=(0, 0, s*38), pivot=(s*1.7, f-.1, 0))
        a, c = x(s, 2.66, 3.12); m.box(n, (a, B-1.9, z0), (c, B-.25, z1), 'recv'); a, c = x(s, 2.56, 3.24); m.box(n, (a, B-.35, z0), (c, B-.02, z1), 'black')
        for z in (4.6, 8.2, 11.8, 15.4): a, c = x(s, 3.1, 3.24); m.box(n, (a, B-1.6, z-.24), (c, B-.6, z+.24), 'bright')
    m.box(n, (-1.5, f-1.5, z0-.2), (1.5, f-.4, z1-1.0), 'tan2'); m.box(n, (-1.1, f-1.8, z0+.6), (1.1, f-1.45, z1-2.4), 'black')
    G = [(3.75, 5.6), (2.75, 5.75), (2.25, 6.3), (2.1, 7.2), (2.3, 8.3), (2.9, 9.0)]
    for p, q in zip(G, G[1:]): bar(m, n, p, q, .5, .24, 'black', .05)
    m.bone('trigger', 'gun', (0, 3.8, 7.9)); bar(m, 'trigger', (4.0, 7.95), (3.3, 7.75), .28, .28, 'red'); bar(m, 'trigger', (3.3, 7.75), (2.7, 7.35), .28, .24, 'red')
    g = 'grip'; m.bone(g, 'gun', (0, 4.2, 10.4))
    for y1, y0, z, d, w in ((4.3,3.2,10.1,2.2,.68),(3.3,2.2,10.4,2.05,.74),(2.3,1.1,10.72,2.1,.76),(1.2,0,11.08,2.25,.76),(.1,-.7,11.4,2.45,.8)): m.box(g, (-w, y0, z-d/2), (w, y1, z+d/2), 'black', rot=(16,0,0), pivot=(0,(y0+y1)/2,z))
    for i in range(5): m.box(g, (-.82, 2.85-i*.66, 9.85+i*.19), (.82, 3.12-i*.66, 11.1+i*.19), 'rubber', rot=(16,0,0))
    # ---- stock: two thick recoil cylinders and a pad
    s_ = 'stock'; m.bone(s_, 'gun', (0, 7, 17)); m.box(s_, (-3.0, f-1.2, 16.5), (3.0, B-.2, 17.4), 'black'); m.box(s_, (-2.2, B-.3, 16.5), (2.2, B+.3, 17.3), 'black')
    for sx in (-1.25, 1.25):
        m.cyl(s_, sx, 5.7, .72, 17.3, 23.0, 'bright', 12)
        for i in range(8): m.cyl(s_, sx, 5.7, .92, 17.6+i*.56, 17.86+i*.56, 'steel', 10)
    m.box(s_, (-2.1, 2.9, 22.0), (2.1, 8.0, 26.4), 'tan'); m.box(s_, (-1.8, 2.5, 22.4), (1.8, 3.0, 26.2), 'tan2'); m.box(s_, (-1.5, 7.95, 21.6), (1.5, 8.9, 26.2), 'rubber')
    for sx in (-1, 1): a, c = x(sx, 2.08, 2.16); m.box(s_, (a, 3.8, 22.8), (c, 6.8, 25.8), 'tan2')
    m.box(s_, (-1.9, 1.2, 26.3), (1.9, 8.6, 26.9), 'black')
    for i in range(3): m.box(s_, (-2.05+i*.08, 1.0+i*.08, 26.85+i*.45), (2.05-i*.08, 8.8-i*.08, 27.2+i*.45), 'rubber'); m.box(s_, (-1.85, 1.2, 27.15+i*.45), (1.85, 8.6, 27.32+i*.45), 'dark')
    # ---- bipod: modelled straight down, its rest rotation folds it forward under the barrel
    PY = B-3.9; m.bone('bipod', 'gun', (0, PY, LEGZ)); p = 'bipod'; m.box(p, (-1.1, B-3.7, LEGZ-1.0), (1.1, B-2.8, LEGZ+1.0), 'black'); m.box(p, (-2.5, PY-.4, LEGZ-.6), (2.5, PY+.45, LEGZ+.6), 'black')
    for s, n_ in ((1, 'l'), (-1, 'r')):
        X = s*2.2; L = f'leg_{n_}'; y = PY-.05; m.bone(L, p, (X, y, LEGZ), (-84, 0, 0)); m.box(L, (X-.6, y-1.3, LEGZ-.6), (X+.6, y+.5, LEGZ+.6), 'steel'); m.box(L, (X-.45, y-6.6, LEGZ-.45), (X+.45, y-1.1, LEGZ+.45), 'tan')
        for i in range(6): m.box(L, (X-.5, y-6.2+i*.8, LEGZ-.5), (X+.5, y-5.95+i*.8, LEGZ+.5), 'black')
        m.box(L, (X-.58, y-6.9, LEGZ-.58), (X+.58, y-6.3, LEGZ+.58), 'black'); f_ = f'foot_{n_}'; m.bone(f_, L, (X, y-6.6, LEGZ)); m.box(f_, (X-.28, y-9.4, LEGZ-.28), (X+.28, y-6.6, LEGZ+.28), 'bright'); m.box(f_, (X-.75, y-10.1, LEGZ-.95), (X+.75, y-9.3, LEGZ+.95), 'rubber')
    # ---- shells. chamber: in the breech; loose: in the hand and on the tray
    m.bone('chamber_shell', 'gun', SH); m.bone('chamber_bullet', 'chamber_shell', SH); cartridge(m, 'chamber_shell', SH, 'chamber_bullet'); m.bone('loose_shell', 'gun', TRAY); cartridge(m, 'loose_shell', TRAY)
    m.bone('lefthand', 'root', (-6, 19, 0)); m.bone('lefthand_pos', 'lefthand', (0, 8, 0)); m.bone('righthand', 'root', (6, 19, 0)); m.bone('righthand_pos', 'righthand', (0, 8, 0)); m.bone('constraint', 'root', (0, 9.6, 4))
    m.bone('positioning'); m.bone('fixed', 'positioning', (1.0, 7.0, -12), (0, 90, 0)); m.bone('ground', 'positioning', (0, 3.4, -9)); m.bone('thirdperson_hand', 'positioning', (0, 3.2, 10.2))
    m.bone('view'); m.bone('iron_view', 'view', (0, RAIL+1.03, 21)); m.bone('idle_view', 'view', IDLE)
    for n, p_, ro in (('refit_view', (62, 7.0, -12), (0,89.9,0)), ('refit_scope_view', (15,18,14), (0,48,0))): m.bone(n, 'view', p_, ro)
    m.bone('camera', None, IDLE)
    return m
IDLE = (6.6, 15.6, 25.5)

def hide(n): return n != 'loose_shell'
if __name__ == '__main__':
    import os; os.makedirs('out', exist_ok=True); m = m500(); m.save('out/m500.geo.json', 'out/m500.png'); print(sum(len(b['cubes']) for b in m.bones.values()), 'cubes, atlas row', m.atlas.y, 'of', m.atlas.size)
    from view import Scene
    from concurrent.futures import ProcessPoolExecutor
    S = Scene('out/m500.geo.json', 'out/m500.png'); bg = (120,130,150); op = {'bones': {'block': {'position': [OPEN, 0, 0]}}}; dn = {'bones': {'leg_l': {'rotation': [84, 0, 12]}, 'leg_r': {'rotation': [84, 0, -12]}}}
    J = [([], dict(eye=((0, 5, -12), (0, 90, 0)), size=(1500, 400), ortho=18, only=hide)), ([(dn, 0, False)], dict(eye=((0, 5, -12), (0, -90, 0)), size=(1500, 400), ortho=18, only=hide)),
         ([(op, 0, False)], dict(eye=((-22, 24, 30), (-28, -36, 0)), size=(750, 560), only=None)), ([(dn, 0, False)], dict(eye=((30, 16, -62), (-10, 146, 0)), size=(750, 560), only=hide))]
    with ProcessPoolExecutor(4) as ex: F_ = [f.result() for f in [ex.submit(S.render, l, hands=False, bg=bg, **k) for l, k in J]]
    o = Image.new('RGB', (1500, 1360)); o.paste(F_[0], (0, 0)); o.paste(F_[1], (0, 400)); o.paste(F_[2], (0, 800)); o.paste(F_[3], (750, 800)); o.save('out/sheet.png')
