"""The M202: four tubes in a box, two rockets nose to tail in each, and the 66 mm rocket.
One unit is about 26 mm. -z is forward, +x is the shooter's left. The box lies on the right shoulder, so sight and eye are at +x."""
import math, numpy as np
from geo import *

FONT.update({'X': '101101010101101', '0': '111101101101111', '2': '111001111100111', '6': '111100111101111', 'K': '101101110101101', 'F': '111100110100100', 'E': '111100110100111', 'S': '011100010001110', 'P': '110101110100100', 'H': '101101111101101', 'V': '101101101101010', '-': '000000111000000'})
TXT = lambda t, fg, bg: dict(art=text_art(t, fg, bg))
def stripes(n=9):
    a = np.zeros((6, n*4, 4), np.uint8); a[..., 3] = 255; yy, xx = np.mgrid[0:6, 0:n*4]; a[..., :3] = np.where(((xx+yy)//3 % 2 == 0)[..., None], (214, 168, 34), (28, 28, 28)); return a
OLIVE = (78, 84, 58)
MATS = {
 'green': dict(c=OLIVE, n=.035, edge=.15), 'green2': dict(c=(64,69,48), n=.04, edge=.16), 'rib': dict(c=(88,95,66), n=.035, edge=.18), 'black': dict(c=(33,34,37), n=.04, edge=.22), 'rubber': dict(c=(23,23,24), n=.07, edge=.12), 'dark': dict(c=(12,12,13), n=.05, edge=0),
 'liner': dict(c=(46,48,50), n=.03, edge=.05), 'steel': dict(c=(98,101,108), n=.02, brush=.03, edge=.17), 'bright': dict(c=(166,169,174), n=.015, brush=.03, edge=.15), 'orange': dict(c=(224,98,24), n=.03, edge=.12),
 'body': dict(c=(92,98,70), n=.03, edge=.1), 'motor': dict(c=(58,60,62), n=.03, edge=.12), 'yellow': dict(c=(222,180,40), n=.03, edge=.08), 'nose': dict(c=(170,46,32), n=.03, edge=.1), 'fuze': dict(c=(188,186,178), n=.02, edge=.12), 'nozzle': dict(c=(176,112,62), n=.03, edge=.14),
 'logo': TXT('M202', (222,214,186), OLIVE), 'label': TXT('66MM X 8', (222,196,60), OLIVE), 'rear': TXT('BACKBLAST', (222,196,60), (64,69,48)), 'warn': dict(art=stripes()),
}
B = 9.6                                             # middle of the four tubes
P = 1.78                                            # tubes lie this far from the middle
TUBES = [(P, B+P), (-P, B-P), (-P, B+P), (P, B-P)]  # firing order, crosswise so that the launcher does not walk to one side
HW = 3.62                                           # half the width of the box
Z0, Z1 = -28.0, 12.0                                # muzzle and rear end
RL = 17.6                                           # length of a rocket
FRONT, BACK = Z0+1.0, Z0+1.0+RL+.8                  # nose of the front and of the rear rocket
SX, SY = 5.7, B+3.9                                 # line of sight above the bracket on the left
RAIL = SY-1.55
GRIPZ, FOREZ = 3.4, -13.2

def rocket(m, bone, x, y, z, fins=False, n=8):
    """66 mm rocket, nose at z."""
    c = lambda r, a, b, mat: m.cyl(bone, x, y, r, z+a, z+b, mat, n)
    c(.2, 0, .5, 'fuze'); c(.42, .35, .95, 'fuze'); c(.66, .85, 1.7, 'nose'); c(.9, 1.6, 2.7, 'nose'); c(1.08, 2.6, 4.0, 'body'); c(1.17, 3.9, 8.6, 'body'); c(1.19, 5.0, 5.5, 'yellow'); c(1.19, 8.2, 8.7, 'black')
    c(1.02, 8.6, 15.7, 'motor'); c(1.1, 12.0, 12.4, 'yellow'); c(1.12, 15.4, 16.3, 'steel'); c(.7, 16.2, 16.8, 'steel'); c(.88, 16.7, 17.3, 'nozzle'); c(1.0, 17.2, RL, 'nozzle'); c(.66, RL-.05, RL+.012, 'dark')
    if fins:
        for g in range(0, 360, 60): m.box(bone, (x-.07, y+.9, z+14.9), (x+.07, y+3.4, z+16.2), 'steel', rot=(0, 0, g), pivot=(x, y, z+15.4))

def ring(m, b, cx, cy, r, t, z0, z1, mat, n=12):
    h = r*math.tan(math.pi/n)+.01
    for i in range(n): m.box(b, (cx-h, cy+r-t, z0), (cx+h, cy+r, z1), mat, rot=(0, 0, 360/n*i), pivot=(cx, cy, 0))
def holed(m, b, z0, z1, half, r, mat):
    """Square plate with the four tube openings in it."""
    h = r*math.tan(math.pi/8)+.02
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = (sx*P, B+sy*P); a = P+.002
            for g in range(0, 360, 90): m.box(b, (c[0]-a, c[1]+r, z0), (c[0]+a, c[1]+a, z1), mat, rot=(0, 0, g), pivot=(*c, 0))
            for g in range(45, 360, 90): d = a*math.sqrt(2); m.box(b, (c[0]-h, c[1]+r, z0+.01), (c[0]+h, c[1]+d-h, z1-.01), mat, rot=(0, 0, g), pivot=(*c, 0)); m.box(b, (c[0]-h/2, c[1]+d-h-.02, z0+.02), (c[0]+h/2, c[1]+d-h/2, z1-.02), mat, rot=(0, 0, g), pivot=(*c, 0))
    for g in range(0, 360, 90): m.box(b, (-half, B+2*P-.01, z0), (half, B+half, z1), mat, rot=(0, 0, g), pivot=(0, B, 0))
def bar(m, bone, a, b, w, t, mat, cap=.05, x=0):
    (y0, z0), (y1, z1) = a, b; L = math.hypot(y1-y0, z1-z0); g = math.degrees(math.atan2(z1-z0, y0-y1)); cy, cz = (y0+y1)/2, (z0+z1)/2
    m.box(bone, (x-w/2, cy-L/2-cap, cz-t/2), (x+w/2, cy+L/2+cap, cz+t/2), mat, rot=(g, 0, 0), pivot=(0, cy, cz))

def m202():
    m = Model('m202', dict(MATS), 2048); m.bone('root', None, (0, 7.5, 6)); m.bone('gun', 'root', (0, 7.5, 6)); s_ = lambda s, a, c: (min(s*a, s*c), max(s*a, s*c))
    # ---- box: four walls, ribs around it, a frame with four openings at both ends
    b = 'box'; m.bone(b, 'gun', (0, B, 0))
    for g in range(0, 360, 90): m.box(b, (-HW, B+HW-.16, Z0+.4), (HW, B+HW, Z1-.4), 'green', rot=(0, 0, g), pivot=(0, B, 0)); m.box(b, (-HW+.16, B+HW-.2, Z0+.42), (HW-.16, B+HW-.162, Z1-.42), 'dark', rot=(0, 0, g), pivot=(0, B, 0))
    holed(m, b, Z0+.1, Z0+.45, HW, 1.5, 'green2'); holed(m, b, Z1-.45, Z1-.1, HW, 1.66, 'green2')
    for z, h, o in ((Z0, 1.5, .24), (-19.5, .7, .14), (-10.5, .7, .14), (-1.5, .7, .14), (6.3, .7, .14), (Z1-1.3, 1.3, .24)):
        for g in range(0, 360, 90): m.box(b, (-HW-o, B+HW-.02, z), (HW+o, B+HW+o, z+h), 'rib', rot=(0, 0, g), pivot=(0, B, 0))
    for g in range(45, 360, 90): m.box(b, (-.32, B+(HW-.04)*math.sqrt(2)-.42, Z0+.3), (.32, B+(HW-.04)*math.sqrt(2)+.02, Z1-.3), 'rib', rot=(0, 0, g), pivot=(0, B, 0))   # rolled corners
    for s in (-1, 1):
        a, c = s_(s, HW, HW+.09)
        for y0, y1 in ((B-2.9, B-.5), (B+.5, B+2.9)):
            for z0, z1 in ((-18.4, -10.9), (-9.4, -1.9)): m.box(b, (a, y0, z0), (c, y1, z1), 'green')
        a, c = s_(s, HW+.08, HW+.1); f = lambda t: {'west': t, 'east': t}
        m.box(b, (a, B+.65, -17.6), (c, B+2.75, -12.5), 'green', faces=f('logo')); m.box(b, (a, B-2.4, -8.95), (c, B-1.0, -2.35), 'green', faces=f('label'))
        a, c = s_(s, HW-.02, HW+.03); m.box(b, (a, B-.45, -26.0), (c, B+.45, -20.0), 'green', faces=f('warn')); m.box(b, (a, B-.45, 7.4), (c, B+.45, 10.4), 'green', faces=f('warn'))
    m.box(b, (-2.9, B-2.6, Z1-.12), (-2.88, B-2.0, Z1-.1), 'dark')
    # ---- shoulder pad and cheek plate, carrying handle on top
    m.box(b, (-3.3, B-HW-.75, 5.6), (3.3, B-HW, 11.2), 'rubber'); m.box(b, (-3.0, B-HW-1.0, 6.2), (3.0, B-HW-.7, 10.6), 'rubber'); m.box(b, (HW, B-2.6, 1.0), (HW+.3, B+1.6, 6.1), 'rubber')
    h = 'handle'; m.bone(h, 'gun', (0, B+HW, -7)); T = B+HW
    for z in (-11.2, -3.8): m.box(h, (-.45, T, z), (.45, T+1.55, z+.7), 'black')
    m.box(h, (-.5, T+1.45, -11.3), (.5, T+2.05, -3.0), 'black')
    for i in range(6): m.box(h, (-.56, T+1.4, -10.2+i*1.1), (.56, T+2.1, -9.7+i*1.1), 'rubber')
    # ---- fire control and the two grips under the box
    q = 'fire'; m.bone(q, 'gun', (0, B-HW, 2)); U = B-HW
    m.box(q, (-.95, U-1.0, -3.4), (.95, U+.02, 5.0), 'black'); m.box(q, (-1.02, U-.7, -2.6), (1.02, U-.3, 4.2), 'steel'); m.box(q, (.95, U-.75, 2.6), (1.15, U-.25, 3.2), 'orange')
    G = [(U-1.0, -1.2), (U-2.2, -1.1), (U-2.9, -.4), (U-3.0, .8), (U-2.7, 2.0)]
    for a, c in zip(G, G[1:]): bar(m, q, a, c, .4, .2, 'black', .05)
    m.bone('trigger', 'gun', (0, U-.9, 1.2)); bar(m, 'trigger', (U-.9, 1.2), (U-1.7, .95), .26, .26, 'orange'); bar(m, 'trigger', (U-1.7, .95), (U-2.35, .5), .26, .22, 'orange')
    for y1, y0, z, d, w in ((-.9,-2.0,3.2,2.0,.62),(-1.9,-3.0,3.5,1.9,.68),(-2.9,-4.1,3.8,1.95,.7),(-4.0,-5.2,4.1,2.05,.7),(-5.1,-5.7,4.3,2.3,.76)): m.box(q, (-w, U+y0, z-d/2), (w, U+y1, z+d/2), 'black', rot=(14,0,0), pivot=(0,U+(y0+y1)/2,z))
    for i in range(5): m.box(q, (-.76, U-2.35-i*.66, 2.95+i*.18), (.76, U-2.08-i*.66, 4.2+i*.18), 'rubber', rot=(14,0,0))
    f = 'foregrip'; m.bone(f, 'gun', (0, U, FOREZ)); m.box(f, (-.9, U-.7, FOREZ-1.4), (.9, U+.02, FOREZ+1.4), 'black'); m.box(f, (-.66, U-5.0, FOREZ-.75), (.66, U-.6, FOREZ+.75), 'black'); m.box(f, (-.8, U-5.4, FOREZ-.9), (.8, U-4.9, FOREZ+.9), 'black')
    for i in range(6): m.box(f, (-.74, U-1.3-i*.62, FOREZ-.83), (.74, U-1.0-i*.62, FOREZ+.83), 'rubber')
    # ---- bracket on the left: rail for a scope, folding sight on it
    k = 'bracket'; m.bone(k, 'gun', (SX, RAIL, -5))
    for z in (-10.6, -4.6): m.box(k, (HW-.05, B+1.2, z), (HW+.45, B+2.9, z+1.4), 'black'); m.box(k, (HW+.2, RAIL-1.05, z+.1), (SX+.5, RAIL-.45, z+1.3), 'black'); m.box(k, (HW+.1, B+2.0, z+.2), (HW+.7, RAIL-.5, z+1.2), 'black')
    m.box(k, (SX-.45, RAIL-.6, -12.0), (SX+.45, RAIL-.24, -1.6), 'black'); z = -11.95
    while z < -1.9: m.box(k, (SX-.5, RAIL-.26, z), (SX+.5, RAIL, z+.27), 'black'); z += .5
    i_ = 'sight'; m.bone(i_, 'gun', (SX, RAIL, -5))
    m.box(i_, (SX-.45, RAIL-.05, -3.4), (SX+.45, RAIL+.25, -2.4), 'black'); m.box(i_, (SX-.45, RAIL-.05, -11.6), (SX+.45, RAIL+.25, -10.6), 'black')
    for s in (-1, 1): a, c = s_(s, .32, .44); m.box(i_, (SX+a, RAIL+.2, -3.0), (SX+c, SY+.4, -2.8), 'black'); a, c = s_(s, .92, 1.08); m.box(i_, (SX+a, SY-1.0, -11.2), (SX+c, SY+1.0, -11.0), 'black')
    m.box(i_, (SX-.44, SY+.3, -3.0), (SX+.44, SY+.42, -2.8), 'black'); m.box(i_, (SX-.44, SY-.42, -3.0), (SX+.44, SY-.3, -2.8), 'black')
    m.box(i_, (SX-1.08, SY+.95, -11.2), (SX+1.08, SY+1.1, -11.0), 'black'); m.box(i_, (SX-1.08, SY-1.12, -11.2), (SX+1.08, SY-.96, -11.0), 'black'); m.box(i_, (SX-.3, RAIL+.2, -11.2), (SX+.3, SY-1.0, -11.0), 'black')
    for s in (-1, 1): a, c = s_(s, .22, .95); m.box(i_, (SX+a, SY-.025, -11.12), (SX+c, SY+.025, -11.08), 'orange'); m.box(i_, (SX-.025, SY+a, -11.12), (SX+.025, SY+c, -11.08), 'orange')
    m.box(i_, (SX-.05, SY-.05, -11.14), (SX+.05, SY+.05, -11.06), 'orange')
    m.bone('scope_pos', 'gun', (SX, RAIL, -5.6))
    # ---- latch that holds the rocket pack in, on the left at the rear
    l = 'latch'; m.bone(l, 'gun', (HW+.3, B+2.3, 8.6)); m.box(l, (HW+.05, B+1.9, 8.2), (HW+.55, B+2.7, 9.0), 'steel'); m.box(l, (HW+.24, B+2.0, 8.6), (HW+.5, B+2.6, 12.5), 'steel'); m.box(l, (HW-.4, B+1.95, 12.3), (HW+.5, B+2.65, 12.6), 'steel'); m.box(l, (HW+.2, B+1.95, 9.6), (HW+.62, B+2.65, 10.9), 'orange')
    # ---- the pack: four liners held by plates, eight rockets, comes out at the rear
    p = 'pack'; m.bone(p, 'gun', (0, B, Z1))
    for x, y in TUBES: ring(m, p, x, y, 1.48, .1, Z0+.7, Z1+.25, 'liner')
    holed(m, p, Z1+.02, Z1+.4, HW-.05, 1.38, 'green2')
    for y in (B+2.6, B-2.6): m.box(p, (-.3, y-.35, Z1+.35), (.3, y+.35, Z1+1.7), 'black')
    m.box(p, (-.36, B-3.0, Z1+1.6), (.36, B+3.0, Z1+2.2), 'black')
    for i in range(6): m.box(p, (-.42, B-1.9+i*.68, Z1+1.55), (.42, B-1.55+i*.68, Z1+2.26), 'rubber')
    m.box(p, (-3.2, B-3.5, Z1+.39), (3.2, B-3.28, Z1+.42), 'green2')
    for i, z in enumerate((FRONT, BACK)):
        for j, (x, y) in enumerate(TUBES): n = f'rocket_{i*4+j+1}'; m.bone(n, p, (x, y, z+RL/2)); rocket(m, n, x, y, z)
    m.bone('muzzle_flash', 'gun', (0, B, Z0-1.0))
    m.bone('lefthand', 'root', (-6, 19, 0)); m.bone('lefthand_pos', 'lefthand', (0, 8, 0)); m.bone('righthand', 'root', (6, 19, 0)); m.bone('righthand_pos', 'righthand', (0, 8, 0)); m.bone('constraint', 'root', (SX, SY, -2))
    m.bone('positioning'); m.bone('fixed', 'positioning', (1.0, 8.0, -8.0), (0, 90, 0)); m.bone('ground', 'positioning', (0, 3.4, -5)); m.bone('thirdperson_hand', 'positioning', (0, U-3.2, 3.8))
    m.bone('view'); m.bone('iron_view', 'view', (SX, SY, 9.5)); m.bone('idle_view', 'view', IDLE)
    for n, p_, ro in (('refit_view', (46, 8.5, -8), (0,89.9,0)), ('refit_scope_view', (17,17,8), (0,50,0)), ('refit_extended_mag_view', (17,14,30), (12,38,0))): m.bone(n, 'view', p_, ro)
    m.bone('camera', None, IDLE)
    return m
IDLE = (9.6, 15.6, 15.5)

if __name__ == '__main__':
    import os; os.makedirs('out', exist_ok=True); m = m202(); m.save('out/m202.geo.json', 'out/m202.png'); print(sum(len(b['cubes']) for b in m.bones.values()), 'cubes, atlas row', m.atlas.y, 'of', m.atlas.size)
    from view import Scene
    import anims; A = anims.m202(); I = [(A['static_idle'], 0, False)]
    from concurrent.futures import ThreadPoolExecutor
    S = Scene('out/m202.geo.json', 'out/m202.png'); bg = (120,130,150)
    J = [(I, dict(eye=((0, 7, -8), (0, 90, 0)), size=(1000, 420), ortho=21)), (I, dict(eye=((0, 7, -8), (0, -90, 0)), size=(1000, 420), ortho=21)), (I, dict(eye=((18, 18, -46), (15, 155, 0)), size=(700, 480))), (I, dict(eye=((14, 17, 34), (15, 25, 0)), size=(700, 480))), (I, dict(size=(960, 540), hands=True)), (I, dict(view='iron_view', size=(960, 540), hands=True, fov=50))]
    ims = [S.render(l, **{'hands': False, 'bg': bg, **k}) for l, k in J]; o = Image.new('RGB', (2000, 1440)); [o.paste(i, p) for i, p in zip(ims, ((0, 0), (1000, 0), (0, 420), (700, 420), (0, 900), (1000, 900)))]; o.save('out/sheet.png')
