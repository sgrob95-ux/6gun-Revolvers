"""The Swarm-32: 32 small tubes in a box, eight across and four high, with one missile in each.
One unit is about 26 mm. -z is forward, +x is the shooter's left. The box lies on the right shoulder, so sight and eye are at +x.
Its left wall and its floor are where those of the M202 are, so both launchers are held the same way."""
import math, numpy as np
from geo import *

FONT.update({'S': '011100010001110', 'W': '101101101111101', '-': '000000111000000', '3': '111001011001111', '2': '111001111100111', '0': '111101101101111', 'P': '110101110100100', 'K': '101101110101101', 'E': '111100110100111', 'X': '101101010101101', '7': '111001010010010', '6': '111100111101111'})
TXT = lambda t, fg, bg: dict(art=text_art(t, fg, bg))
def stripes(n=9):
    a = np.zeros((6, n*4, 4), np.uint8); a[..., 3] = 255; yy, xx = np.mgrid[0:6, 0:n*4]; a[..., :3] = np.where(((xx+yy)//3 % 2 == 0)[..., None], (214, 168, 34), (28, 28, 28)); return a
GREY = (74, 80, 86)
MATS = {
 'grey': dict(c=GREY, n=.03, edge=.14), 'grey2': dict(c=(56,61,67), n=.04, edge=.16), 'rib': dict(c=(92,99,106), n=.03, edge=.18), 'black': dict(c=(33,34,37), n=.04, edge=.22), 'rubber': dict(c=(23,23,24), n=.07, edge=.12), 'dark': dict(c=(13,13,14), n=.05, edge=0),
 'liner': dict(c=(44,47,51), n=.03, edge=.12), 'steel': dict(c=(98,101,108), n=.02, brush=.03, edge=.17), 'orange': dict(c=(224,98,24), n=.03, edge=.12), 'glass': dict(c=(40,120,170), n=.03, edge=.25),
 'body': dict(c=(206,208,204), n=.02, edge=.1), 'nose': dict(c=(58,62,66), n=.03, edge=.12), 'tip': dict(c=(188,186,178), n=.02, edge=.12), 'he': dict(c=(206,46,30), n=.03, edge=.1), 'hetip': dict(c=(236,190,40), n=.03, edge=.1), 'seek': dict(c=(60,170,220), n=.03, edge=.2), 'nozzle': dict(c=(176,112,62), n=.03, edge=.14),
 'logo': TXT('SWARM-32', (226,228,222), GREY), 'label': TXT('8 X 4 MISSILES', (222,196,60), GREY), 'warn': dict(art=stripes()),
}
COLS, ROWS, P = 8, 4, 1.3
HW, U = 3.62, 5.98                                  # left wall and floor of the box
HX, HY = COLS*P/2+.35, ROWS*P/2+.35                 # half its width and height
CX, B = HW-HX, U+HY                                 # its middle
Z0, Z1 = -17.0, 9.0                                 # muzzle and rear end
ORDER = [0, 7, 2, 5, 1, 6, 3, 4]                    # columns in the order in which a burst empties them; SwarmLauncher.java has the same
SX, SY = 5.7, 13.5                                  # line of sight above the bracket on the left
RAIL = SY-1.55
GRIPZ, FOREZ = 3.4, -11.6
RL = 12.0                                           # length of a missile
def tube(i):
    """Missile i of 1..32. The top row goes first, and it is the one with the highest numbers, so that i is also the count at which it is the next to go."""
    k = 32-i; c, r = ORDER[k % 8], k//8; return CX+HX-.35-P*(c+.5), B+HY-.35-P*(r+.5)

def missile(m, bone, x, y, z, whole=True, n=6, he=False, seek=False):
    """Guided missile, nose at z. In its tube only both ends can be seen."""
    c = lambda r, a, b, mat: m.cyl(bone, x, y, r, z+a, z+b, mat, n)
    c(.17, 0, .4, 'seek' if seek else 'hetip' if he else 'tip'); c(.33, .3, .8, 'he' if he else 'nose'); c(.45, .7, 1.7, 'he' if he else 'nose')
    c(.52, 1.6, 10.6 if whole else 2.4, 'body')
    if whole: c(.54, 3.2, 3.6, 'orange')
    for g in range(0, 180, 90) if whole else (): m.box(bone, (x-1.15, y-.05, z+9.3), (x+1.15, y+.05, z+10.6), 'steel', rot=(0, 0, g+45), pivot=(x, y, z)); m.box(bone, (x-.85, y-.05, z+2.2), (x+.85, y+.05, z+2.9), 'steel', rot=(0, 0, g), pivot=(x, y, z))
    c(.44, 10.5 if whole else 10.9, RL-.35, 'nozzle'); c(.3, RL-.4, RL-.33, 'dark')

def bar(m, bone, a, b, w, t, mat, cap=.05, x=0):
    (y0, z0), (y1, z1) = a, b; L = math.hypot(y1-y0, z1-z0); g = math.degrees(math.atan2(z1-z0, y0-y1)); cy, cz = (y0+y1)/2, (z0+z1)/2
    m.box(bone, (x-w/2, cy-L/2-cap, cz-t/2), (x+w/2, cy+L/2+cap, cz+t/2), mat, rot=(g, 0, 0), pivot=(0, cy, cz))

def swarm32():
    m = Model('swarm32', dict(MATS), 2048); m.bone('root', None, (0, 7.5, 6)); m.bone('gun', 'root', (0, 7.5, 6)); s_ = lambda s, a, c: (min(s*a, s*c), max(s*a, s*c))
    # ---- box: walls, ribs around it, a frame at both ends
    b = 'box'; m.bone(b, 'gun', (CX, B, 0)); X0, X1, Y0, Y1 = CX-HX, CX+HX, B-HY, B+HY
    def hoop(o, z0, z1, mat, i=.02):
        m.box(b, (X0-o, Y1-i, z0), (X1+o, Y1+o, z1), mat); m.box(b, (X0-o, Y0-o, z0), (X1+o, Y0+i, z1), mat); m.box(b, (X0-o, Y0-o+.01, z0+.01), (X0+i, Y1+o-.01, z1-.01), mat); m.box(b, (X1-i, Y0-o+.01, z0+.01), (X1+o, Y1+o-.01, z1-.01), mat)
    m.box(b, (X0, Y1-.2, Z0+.3), (X1, Y1, Z1-.3), 'grey'); m.box(b, (X0, Y0, Z0+.3), (X1, Y0+.2, Z1-.3), 'grey'); m.box(b, (X0, Y0+.01, Z0+.3), (X0+.2, Y1-.01, Z1-.3), 'grey'); m.box(b, (X1-.2, Y0+.01, Z0+.3), (X1, Y1-.01, Z1-.3), 'grey')
    hoop(.24, Z0, Z0+1.3, 'rib', .3); hoop(.24, Z1-1.2, Z1, 'rib', .3)
    for z in (-10.6, -4.2, 2.2): hoop(.14, z, z+.7, 'rib')
    f = lambda t: {'west': t, 'east': t}
    for x0, x1, s in ((X1, X1+.09, 1), (X0-.09, X0, -1)):
        for z0, z1 in ((-15.4, -10.9), (-3.2, 1.9)): m.box(b, (x0, Y0+.8, z0), (x1, Y1-.8, z1), 'grey2')
        o = (.02 if s > 0 else -.02)
        m.box(b, (x0+o, B+.3, -9.05), (x1+o, B+1.6, -4.7), 'grey', faces=f('logo')); m.box(b, (x0+o, B-1.5, -9.05), (x1+o, B-.6, -4.7), 'grey', faces=f('label'))
        if s < 0: m.box(b, (x0+o, B-.4, 3.3), (x1+o, B+.4, 6.9), 'grey', faces=f('warn'))
    for z0, z1 in ((-15.2, -11.2), (-3.0, 1.6)):
        for k in (-1, 1): m.box(b, (CX+k*2.6-2.0, Y1-.01, z0), (CX+k*2.6+2.0, Y1+.09, z1), 'grey2')
    # ---- shoulder pad and cheek plate, carrying handle on top
    m.box(b, (-3.3, U-.75, 4.4), (3.0, U, 8.6), 'rubber'); m.box(b, (-3.0, U-1.0, 5.0), (2.7, U-.7, 8.0), 'rubber'); m.box(b, (HW, B-2.0, 2.95), (HW+.3, B+1.6, 6.4), 'rubber')
    h = 'handle'; m.bone(h, 'gun', (CX, Y1, -7))
    for z in (-9.6, -4.0): m.box(h, (CX-.45, Y1, z), (CX+.45, Y1+1.45, z+.7), 'black')
    m.box(h, (CX-.5, Y1+1.35, -9.7), (CX+.5, Y1+1.95, -3.2), 'black')
    for i in range(5): m.box(h, (CX-.56, Y1+1.3, -8.8+i*1.05), (CX+.56, Y1+2.0, -8.3+i*1.05), 'rubber')
    # ---- fire control and the two grips under the box
    q = 'fire'; m.bone(q, 'gun', (0, U, 2))
    m.box(q, (-.95, U-1.0, -3.4), (.95, U+.02, 4.3), 'black'); m.box(q, (-1.02, U-.7, -2.6), (1.02, U-.3, 4.0), 'steel'); m.box(q, (.95, U-.75, 2.6), (1.15, U-.25, 3.2), 'orange')
    G = [(U-1.0, -1.2), (U-2.2, -1.1), (U-2.9, -.4), (U-3.0, .8), (U-2.7, 2.0)]
    for a, c in zip(G, G[1:]): bar(m, q, a, c, .4, .2, 'black', .05)
    m.bone('trigger', q, (0, U-.9, 1.2)); bar(m, 'trigger', (U-.9, 1.2), (U-1.7, .95), .26, .26, 'orange'); bar(m, 'trigger', (U-1.7, .95), (U-2.35, .5), .26, .22, 'orange')
    for y1, y0, z, d, w in ((-.9,-2.0,3.2,2.0,.62),(-1.9,-3.0,3.5,1.9,.68),(-2.9,-4.1,3.8,1.95,.7),(-4.0,-5.2,4.1,2.05,.7),(-5.1,-5.7,4.3,2.3,.76)): m.box(q, (-w, U+y0, z-d/2), (w, U+y1, z+d/2), 'black', rot=(14,0,0), pivot=(0,U+(y0+y1)/2,z))
    for i in range(5): m.box(q, (-.76, U-2.35-i*.66, 2.95+i*.18), (.76, U-2.08-i*.66, 4.2+i*.18), 'rubber', rot=(14,0,0))
    f = 'foregrip'; m.bone(f, 'gun', (0, U, FOREZ)); m.box(f, (-.9, U-.7, FOREZ-1.4), (.9, U+.02, FOREZ+1.4), 'black'); m.box(f, (-.66, U-5.0, FOREZ-.75), (.66, U-.6, FOREZ+.75), 'black'); m.box(f, (-.8, U-5.4, FOREZ-.9), (.8, U-4.9, FOREZ+.9), 'black')
    for i in range(6): m.box(f, (-.74, U-1.3-i*.62, FOREZ-.83), (.74, U-1.0-i*.62, FOREZ+.83), 'rubber')
    # ---- bracket on the left: rail for a scope, folding sight on it
    k = 'bracket'; m.bone(k, 'gun', (SX, RAIL, -5))
    for z in (-10.6, -4.6): m.box(k, (HW-.05, B+.4, z), (HW+.45, B+2.3, z+1.4), 'black'); m.box(k, (HW+.2, RAIL-1.05, z+.1), (SX+.5, RAIL-.45, z+1.3), 'black'); m.box(k, (HW+.1, B+1.4, z+.2), (HW+.7, RAIL-.5, z+1.2), 'black')
    m.box(k, (SX-.45, RAIL-.6, -12.0), (SX+.45, RAIL-.24, -1.6), 'black'); z = -11.95
    while z < -1.9: m.box(k, (SX-.5, RAIL-.26, z), (SX+.5, RAIL, z+.27), 'black'); z += .5
    i_ = 'sight'; m.bone(i_, k, (SX, RAIL, -5))
    m.box(i_, (SX-.45, RAIL-.05, -3.4), (SX+.45, RAIL+.25, -2.4), 'black'); m.box(i_, (SX-.45, RAIL-.05, -11.6), (SX+.45, RAIL+.25, -10.6), 'black')
    for s in (-1, 1): a, c = s_(s, .32, .44); m.box(i_, (SX+a, RAIL+.2, -3.0), (SX+c, SY+.4, -2.8), 'black'); a, c = s_(s, .92, 1.08); m.box(i_, (SX+a, SY-1.0, -11.2), (SX+c, SY+1.0, -11.0), 'black')
    m.box(i_, (SX-.44, SY+.3, -3.0), (SX+.44, SY+.42, -2.8), 'black'); m.box(i_, (SX-.44, SY-.42, -3.0), (SX+.44, SY-.3, -2.8), 'black')
    m.box(i_, (SX-1.08, SY+.95, -11.2), (SX+1.08, SY+1.1, -11.0), 'black'); m.box(i_, (SX-1.08, SY-1.12, -11.2), (SX+1.08, SY-.96, -11.0), 'black'); m.box(i_, (SX-.3, RAIL+.2, -11.2), (SX+.3, SY-1.0, -11.0), 'black')
    for s in (-1, 1): a, c = s_(s, .22, .95); m.box(i_, (SX+a, SY-.025, -11.12), (SX+c, SY+.025, -11.08), 'orange'); m.box(i_, (SX-.025, SY+a, -11.12), (SX+.025, SY+c, -11.08), 'orange')
    m.box(i_, (SX-.05, SY-.05, -11.14), (SX+.05, SY+.05, -11.06), 'orange')
    m.bone('scope_pos', k, (SX, RAIL, -5.6))
    # ---- the seeker's camera, only there when it is fitted: on top of the box at the front, so it is seen on the harness too
    e = 'seeker'; m.bone(e, 'gun', (CX, Y1, -14.5)); m.box(e, (CX-1.5, Y1, -15.6), (CX+1.5, Y1+1.3, -12.2), 'black'); m.box(e, (CX-1.6, Y1+1.2, -15.8), (CX+1.6, Y1+1.45, -12.0), 'steel')
    for s in (-1, 1): m.cyl(e, CX+s*.75, Y1+.66, .5, -16.0, -15.5, 'steel', 8); m.cyl(e, CX+s*.75, Y1+.66, .36, -16.06, -15.9, 'glass', 8)
    # ---- latch that holds the missile pack in, on the left at the rear
    l = 'latch'; m.bone(l, 'gun', (HW+.3, B+1.6, 5.6)); m.box(l, (HW+.05, B+1.2, 5.2), (HW+.55, B+2.0, 6.0), 'steel'); m.box(l, (HW+.24, B+1.3, 5.6), (HW+.5, B+1.9, 9.5), 'steel'); m.box(l, (HW-.4, B+1.25, 9.3), (HW+.5, B+1.95, 9.6), 'steel'); m.box(l, (HW+.2, B+1.25, 6.6), (HW+.62, B+1.95, 7.9), 'orange')
    # ---- the pack: a grid of thin plates with 32 missiles, comes out at the rear
    p = 'pack'; m.bone(p, 'gun', (CX, B, Z1)); gx, gy = HX-.33, HY-.33
    for i in range(COLS+1): x = CX-COLS*P/2+i*P; m.box(p, (x-.07, B-gy, Z0+.5), (x+.07, B+gy, Z1+.1), 'liner')
    for i in range(ROWS+1): y = B-ROWS*P/2+i*P; m.box(p, (CX-gx, y-.07, Z0+.52), (CX+gx, y+.07, Z1+.08), 'liner')
    for y in (B+1.5, B-1.5): m.box(p, (CX-.35, y-.35, Z1), (CX+.35, y+.35, Z1+1.7), 'black')
    m.box(p, (CX-.38, B-1.9, Z1+1.6), (CX+.38, B+1.9, Z1+2.2), 'black')
    for i in range(5): m.box(p, (CX-.44, B-1.35+i*.56, Z1+1.55), (CX+.44, B-1.05+i*.56, Z1+2.26), 'rubber')
    m.box(p, (CX-gx, B-gy, -4.0), (CX+gx, B+gy, -3.8), 'dark')                  # nothing to see through an empty tube
    for i in range(1, 33):
        x, y = tube(i); n = f'swarm_missile_{i}'; m.bone(n, p, (x, y, 0)); z = Z0+.9; c = lambda bn, r, a, d, mat: m.cyl(bn, x, y, r, a, d, mat, 6)
        for bn, tip, nose in ((f'swarm_plain_{i}', 'tip', 'nose'), (f'swarm_breach_{i}', 'hetip', 'he')): m.bone(bn, n, (x, y, 0)); c(bn, .17, z, z+.4, tip); c(bn, .33, z+.3, z+.8, nose); c(bn, .45, z+.7, z+1.7, nose)
        c(n, .54, z+1.6, z+2.6, 'body'); c(n, .5, Z1-1.0, Z1-.2, 'nozzle'); c(n, .3, Z1-.3, Z1-.18, 'dark')
    m.bone('muzzle_flash', 'gun', (CX, B, Z0-1.0))
    m.bone('lefthand', 'root', (-6, 19, 0)); m.bone('lefthand_pos', 'lefthand', (0, 8, 0)); m.bone('righthand', 'root', (6, 19, 0)); m.bone('righthand_pos', 'righthand', (0, 8, 0)); m.bone('constraint', 'root', (SX, SY, -2))
    m.bone('positioning'); m.bone('fixed', 'positioning', (1.0, 8.0, -4.0), (0, 90, 0)); m.bone('ground', 'positioning', (0, 3.4, -4)); m.bone('thirdperson_hand', 'positioning', (0, U-3.2, 3.8))
    m.bone('view'); m.bone('iron_view', 'view', (SX, SY, 9.5)); m.bone('idle_view', 'view', IDLE)
    for n, p_, ro in (('refit_view', (38, 8.5, -4), (0,89.9,0)), ('refit_scope_view', (17,17,8), (0,50,0)), ('refit_extended_mag_view', (14,14,-38), (12,157,0)), ('refit_laser_view', (12,19,-34), (22,155,0))): m.bone(n, 'view', p_, ro)
    m.bone('camera', None, IDLE)
    return m
IDLE = (9.6, 15.6, 15.5)

if __name__ == '__main__':
    import os; os.makedirs('out', exist_ok=True); m = swarm32(); m.save('out/swarm32.geo.json', 'out/swarm32.png'); print(sum(len(b['cubes']) for b in m.bones.values()), 'cubes, atlas row', m.atlas.y, 'of', m.atlas.size)
    from view import Scene
    import anims; A = anims.swarm32(); I = [(A['static_idle'], 0, False)]
    from concurrent.futures import ThreadPoolExecutor
    S = Scene('out/swarm32.geo.json', 'out/swarm32.png'); bg = (120,130,150); no = lambda n: not n.startswith('swarm_breach')
    J = [(I, dict(eye=((0, 7, -4), (0, 90, 0)), size=(1000, 420), ortho=26)), (I, dict(eye=((0, 7, -4), (0, -90, 0)), size=(1000, 420), ortho=26)), (I, dict(eye=((14, 18, -38), (17, 157, 0)), size=(700, 480))), (I, dict(eye=((12, 17, 32), (15, 22, 0)), size=(700, 480))), (I, dict(size=(960, 540), hands=True)), (I, dict(view='iron_view', size=(960, 540), hands=True, fov=50))]
    ims = [S.render(l, **{'hands': False, 'bg': bg, 'only': no, **k}) for l, k in J]; o = Image.new('RGB', (2000, 1440)); [o.paste(i, p) for i, p in zip(ims, ((0, 0), (1000, 0), (0, 420), (700, 420), (0, 900), (1000, 900)))]; o.save('out/sheet.png')
