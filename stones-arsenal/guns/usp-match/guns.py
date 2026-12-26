"""USP Match, 9x19 mm, with the compensator built into its barrel weight. One unit is about 20 mm. -z is forward, +x is the shooter's left, so the ejection port is at -x."""
import math, numpy as np
from geo import *

FONT.update({'9': '111101111001111', 'S': '011100010001110', 'P': '110101110100100', 'H': '101101111101101', 'X': '101101010101101'})
SLIDE = (54, 57, 64)
MATS = {
 'slide': dict(c=SLIDE, n=.03, edge=.2, brush=.015), 'groove': dict(c=(19,20,23), n=.05, edge=0), 'rib': dict(c=(66,69,77), n=.03, edge=.22),
 'comp': dict(c=(104,107,113), n=.02, brush=.035, edge=.2), 'comp2': dict(c=(78,81,87), n=.02, brush=.03, edge=.16), 'steel': dict(c=(150,153,159), n=.015, brush=.03, edge=.16),
 'ctrl': dict(c=(34,35,38), n=.04, edge=.3), 'poly': dict(c=(36,37,39), n=.05, edge=.16), 'grip': dict(c=(33,34,36), n=.16, edge=.08), 'dark': dict(c=(11,11,13), n=.05, edge=0),
 'mag': dict(c=(58,60,66), n=.02, brush=.03, edge=.18), 'brass': dict(c=(206,164,74), n=.03, edge=.15), 'copper': dict(c=(186,110,70), n=.03, edge=.12),
 'white': dict(c=(236,236,230), n=.01, edge=0), 'red': dict(c=(196,40,34), n=.03, edge=0), 'fire': dict(c=(255,196,92), n=.05, edge=-.2), 'fire2': dict(c=(255,240,190), n=.03, edge=0),
 'name': dict(art=text_art('USP MATCH', (176,179,186), SLIDE)), 'cal': dict(art=text_art('9X19', (176,179,186), SLIDE)),
}
B = 9.5                                             # bore axis
MZ = -7.35                                          # muzzle
WB = -4.68                                          # back of the barrel weight, just ahead of the closed slide
BACK = 2.2                                          # slide travel
PORT = (-.3, 1.5)                                   # ejection port, front and back
TOP, BOT = np.array([0, 8.75, 2.5]), np.array([0, 2.95, 4.15])            # middle line of the magazine
AX = (BOT-TOP)/np.linalg.norm(BOT-TOP)              # the way a magazine drops out
RND = np.array([0, 8.93, 2.1])                      # uppermost round in the magazine
EXT = (0, .9, 1.7, 2.5)                             # how much longer the magazines are

def bar(m, bone, a, b, w, t, mat, cap=.05, x=0):
    (y0, z0), (y1, z1) = a, b; L = math.hypot(y1-y0, z1-z0); g = math.degrees(math.atan2(z1-z0, y0-y1)); cy, cz = (y0+y1)/2, (z0+z1)/2
    m.box(bone, (x-w/2, cy-L/2-cap, cz-t/2), (x+w/2, cy+L/2+cap, cz+t/2), mat, rot=(g, 0, 0), pivot=(0, cy, cz))
def smooth(path, n):
    p = np.array(path, float); t = np.linspace(0, len(p)-1, n+1); i = np.minimum(t.astype(int), len(p)-2); u = (t-i)[:, None]
    a, b, c, d = p[np.maximum(i-1, 0)], p[i], p[i+1], p[np.minimum(i+2, len(p)-1)]
    return ((2*b) + (c-a)*u + (2*a-5*b+4*c-d)*u**2 + (3*b-a-3*c+d)*u**3) / 2
def cartridge(m, bone, c, case=True):
    x, y, z = c; r = .2
    if case: m.cyl(bone, x, y, r, z-.35, z+.5, 'brass', 8); m.cyl(bone, x, y, r*1.1, z+.48, z+.56, 'brass', 8)
    m.cyl(bone, x, y, r*.9, z-.58, z-.33, 'copper', 8); m.cyl(bone, x, y, r*.58, z-.75, z-.56, 'copper', 8)

PROFILE = ((.68, 8.9, 9.8), (.6, 9.78, 9.97), (.49, 9.95, 10.1), (.38, 10.08, 10.17))       # half width, bottom, top: slide and weight share it

def weight(m):
    """The barrel weight with the compensator cut into it: three slots across the top and two vents on each side."""
    b = 'weight'; m.bone(b, 'gun', (0, B, WB)); F, E = MZ, WB
    slots = [(-6.95, -6.63), (-6.35, -6.03), (-5.75, -5.43)]; solid = [(F, slots[0][0])] + [(p[1], q[0]) for p, q in zip(slots, slots[1:])] + [(slots[-1][1], E)]
    m.box(b, (-.7, 7.6, F+.1), (.7, 8.95, E), 'comp'); m.box(b, (-.6, 7.45, F+.22), (.6, 7.62, E), 'comp2')
    m.box(b, (-.62, 8.0, F), (.62, 9.8, F+.2), 'comp2')                                         # stepped front
    m.box(b, (-.5, 8.9, F+.12), (.5, 9.62, E-.05), 'dark')                                      # what shows through the ports
    for z0, z1 in solid:
        for w, y0, y1 in PROFILE: w += .02; m.box(b, (-w, max(y0, 8.93), max(z0, F+.1)), (w, y1, z1), 'comp')
    for z0, z1 in slots:                                                                         # below a slot the walls stay, with a vent through each
        for s in (-1, 1): m.box(b, (s*.5, 8.93, z0-.01), (s*.7, 9.2, z1+.01), 'comp'); m.box(b, (s*.38, 9.18, z0+.02), (s*.52, 9.5, z1-.02), 'groove')
    for s in (-1, 1):                                                                            # long groove and clamping screws on the flanks
        m.box(b, (s*.69, 8.42, F+.35), (s*.706, 8.56, E-.2), 'groove')
        for z in (-6.7, -5.2): m.box(b, (s*.69, 7.86, z-.14), (s*.725, 8.14, z+.14), 'steel', rot=(45, 0, 0), pivot=(0, 8.0, z)); m.box(b, (s*.7, 7.97, z-.1), (s*.735, 8.03, z+.1), 'dark')
    m.cyl(b, 0, B, .4, F-.06, F+.1, 'steel', 16); m.cyl(b, 0, B, .23, F-.07, F+.1, 'dark', 12)   # crown of the barrel
    # the arm that grips the rail under the dust cover
    m.box(b, (-.7, 7.52, E-.02), (.7, 7.96, -2.55), 'comp'); m.box(b, (-.58, 7.4, E-.02), (.58, 7.54, -2.75), 'comp2')
    for s in (-1, 1): m.box(b, (s*.62, 7.9, E-.02), (s*.72, 8.3, -2.9), 'comp')
    # flames wait inside the solid weight; the shot pushes them up through the slots for two frames
    m.bone('port_flash_illuminated', b, (0, B, -6.2)); f = 'port_flash_illuminated'
    for i, (z0, z1) in enumerate(slots):
        k = 1-.13*i; c = (z0+z1)/2; m.box(f, (-.42*k, 7.72, c-.1), (.42*k, 8.3, c+.1), 'fire'); m.box(f, (-.28*k, 8.28, c-.07), (.28*k, 8.62, c+.07), 'fire'); m.box(f, (-.13, 8.6, c-.05), (.13, 8.92-.08*i, c+.05), 'fire2')

def slide(m):
    b = 'slide'; m.bone(b, 'gun', (0, B, 0)); F, E = -4.6, 4.75; p0, p1 = PORT
    for w, y0, y1 in PROFILE:
        m.box(b, (-w, y0, F), (w, y1, p0), 'slide'); m.box(b, (-w, y0, p1), (w, y1, E), 'slide'); m.box(b, (.2, y0, p0), (w, y1, p1), 'slide')
    m.box(b, (-.68, 8.9, p0), (-.5, 9.22, p1), 'slide'); m.box(b, (.18, 8.95, p0+.01), (.21, 10.0, p1-.01), 'groove')
    m.box(b, (-.5, 9.0, p1-.02), (.2, 10.0, p1+.01), 'comp2')                                      # breech face
    m.box(b, (-.7, 9.55, p1+.05), (-.66, 9.78, 2.75), 'steel')                                     # extractor
    m.cyl(b, 0, B, .47, F-.02, F+.05, 'groove', 16)
    for s in (-1, 1):
        for i in range(9): z = 2.98+i*.19; m.box(b, (s*.66, 8.98, z), (s*.715, 9.76, z+.095), 'rib', rot=(-8, 0, 0), pivot=(0, 9.37, z)); 
        m.box(b, (s*.672, 8.96, 2.9), (s*.688, 9.78, 4.62), 'groove')
        m.box(b, (s*.6, 8.88, F-.001), (s*.69, 9.1, F+.9), 'groove')                               # relief cut at the front corner
    for x, z0, z1, t, out, back in ((1, -4.05, -.35, 'name', 'west', 'east'), (-1, -2.9, -1.2, 'cal', 'east', 'west')): m.box(b, (x*.679, 9.08, z0), (x*.69, 9.78, z1), 'slide', faces={out: t}, skip=(back, 'up', 'down', 'north', 'south'))
    m.box(b, (-.44, 9.05, E-.02), (.44, 9.95, E+.03), 'ctrl')
    # match sights: tall blade in front, micrometer sight at the back. They make room for a red dot
    q = 'sight'; m.bone(q, b, (0, 10.15, 4.2))
    m.box(q, (-.5, 10.12, 3.6), (.5, 10.3, 4.7), 'ctrl'); m.box(q, (-.5, 10.28, 4.2), (.5, 10.45, 4.68), 'ctrl')
    for s in (-1, 1): m.box(q, (s*.13, 10.43, 4.25), (s*.5, 10.72, 4.62), 'ctrl'); m.box(q, (s*.24, 10.5, 4.62), (s*.36, 10.62, 4.632), 'white')
    m.box(q, (-.62, 10.3, 4.3), (-.5, 10.5, 4.5), 'steel'); m.box(q, (-.08, 10.29, 3.72), (.08, 10.33, 3.98), 'steel')
    m.box(b, (-.12, 10.14, -4.35), (.12, 10.3, -3.55), 'ctrl'); m.box(b, (-.085, 10.28, -4.2), (.085, 10.72, -3.82), 'ctrl'); m.box(b, (-.055, 10.5, -3.82), (.055, 10.61, -3.808), 'white')

def magazine(m):
    """Standard and extended magazines. TaCZ shows the one that is fitted, and draws the same again at additional_magazine."""
    m.bone('magazine', 'gun', TOP); L = float(np.linalg.norm(BOT-TOP)); at = lambda d: TOP + AX*d; g = math.degrees(math.atan2(AX[2], -AX[1]))
    rot = dict(rot=(g, 0, 0), pivot=tuple(TOP))
    def box(n, x0, x1, d0, d1, z0, z1, mat): m.box(n, (x0, TOP[1]-d1, TOP[2]+z0), (x1, TOP[1]-d0, TOP[2]+z1), mat, **rot)
    for i, e in enumerate(EXT):
        n = f'mag_extended_{i}' if i else 'mag_standard'; m.bone(n, 'magazine', TOP); D = L+.12+e
        box(n, -.42, .42, .25, D, -.95, .95, 'mag'); box(n, -.34, .34, .05, .3, -.86, .9, 'mag')
        for k in range(int((D-1)/.62)): box(n, -.425, .425, 1+k*.62, 1.12+k*.62, .3, .42, 'brass')       # witness holes
        if i: box(n, -.6, .6, L+.02, L+e+.12, -1.16, 1.2, 'poly'); [box(n, -.615, .615, L+.25+k*.3, L+.37+k*.3, -1.0, 1.05, 'groove') for k in range(int(e/.3)-1)]
        box(n, -.66, .66, D, D+.3, -1.3, 1.32, 'poly'); box(n, -.56, .56, D+.28, D+.42, -1.15, 1.2, 'ctrl')
    m.bone('bullet_in_mag', 'magazine', RND); cartridge(m, 'bullet_in_mag', RND)
    m.bone('fresh_round', 'magazine', RND); cartridge(m, 'fresh_round', RND)       # top round of a new magazine while TaCZ still counts none
    m.bone('additional_magazine', 'root', TOP)

def frame(m):
    f = 'frame'; m.bone(f, 'gun', (0, 8, 2))
    m.box(f, (-.64, 7.96, -4.55), (.64, 8.895, 1.3), 'poly'); m.box(f, (-.54, 7.8, -2.5), (.54, 7.98, 1.3), 'poly')
    for s in (-1, 1): m.box(f, (s*.632, 8.52, -4.5), (s*.648, 8.64, -1.6), 'groove')                      # rail
    m.box(f, (-.66, 7.7, 1.2), (.66, 8.91, 4.75), 'poly'); m.box(f, (-.45, 8.8, 1.45), (.45, 8.93, 3.3), 'dark')
    m.box(f, (-.5, 8.05, 4.6), (.5, 8.6, 5.05), 'poly'); m.box(f, (-.4, 8.0, 4.95), (.4, 8.3, 5.4), 'poly', rot=(-14, 0, 0), pivot=(0, 8.1, 5.0))
    # barrel: the chamber block fills the port, the rest shows when the slide is back
    m.bone('barrel', 'gun', (0, B, -4)); m.cyl('barrel', 0, B, .36, -7.0, -.2, 'steel', 12); m.box('barrel', (-.6, 9.0, PORT[0]-.02), (.18, 9.95, PORT[1]-.04), 'steel'); m.box('barrel', (-.48, 9.93, PORT[0]-.02), (.18, 10.08, PORT[1]-.04), 'steel')
    m.box('barrel', (-.3, 9.2, 1.4), (.1, 9.8, 1.465), 'dark'); m.bone('bullet_in_barrel', 'slide', (0, B, 1.0)); cartridge(m, 'bullet_in_barrel', (0, B, .95))
    # grip: straight inside, a swell at the back outside, stippled
    P = smooth([(8.0, 2.75, 2.75), (6.9, 3.08, 2.6), (5.8, 3.42, 2.78), (4.7, 3.72, 2.86), (3.6, 4.02, 2.74), (3.05, 4.18, 2.72)], 9)
    for w, k, mat in ((1.42, .74, 'grip'), (1.3, .87, 'grip'), (1.08, .97, 'poly'), (.78, 1.02, 'poly')):
        for (y0, z0, d0), (y1, z1, d1) in zip(P, P[1:]): bar(m, f, (y0, z0), (y1, z1), w, (d0+d1)/2*k, mat, .1)
    for i in range(11):                                                                                  # ridges front and back
        y = 6.1-i*.27; c = float(np.interp(-y, -P[:, 0], P[:, 1])); d = float(np.interp(-y, -P[:, 0], P[:, 2]))*.51+.02
        for s in (-1, 1): m.box(f, (-.34, y-.05, c+s*d-.05), (.34, y+.06, c+s*d+.05), 'ctrl', rot=(16, 0, 0), pivot=(0, y, c+s*d))
    m.box(f, (-.72, 2.85, 2.9), (.72, 3.2, 5.45), 'poly', rot=(16, 0, 0), pivot=(0, 3.0, 4.18)); m.box(f, (-.46, 2.83, 3.2), (.46, 2.9, 5.15), 'dark', rot=(16, 0, 0), pivot=(0, 3.0, 4.18))
    # big squared trigger guard, ribbed at the front
    for p, q in zip(*(lambda G: (G, G[1:]))([(7.95, -1.95), (6.7, -2.12), (6.12, -2.0), (5.95, -1.55), (5.92, .7), (6.15, 1.35), (6.6, 1.72)])): bar(m, f, p, q, .56, .24, 'poly', .08)
    for i in range(5): m.box(f, (-.24, 6.45+i*.24, -2.27-.0*i), (.24, 6.55+i*.24, -2.15), 'ctrl')
    m.bone('trigger', 'gun', (0, 7.9, .35))
    for p, q in zip(*(lambda G: (G, G[1:]))([(7.95, .3), (7.4, .1), (6.95, .08), (6.5, -.08)])): bar(m, 'trigger', p, q, .3, .22, 'ctrl', .05)
    m.bone('hammer', 'gun', (0, 8.75, 4.55)); m.box('hammer', (-.17, 8.6, 4.42), (.17, 9.75, 4.8), 'ctrl'); m.box('hammer', (-.17, 9.55, 4.5), (.17, 9.92, 5.15), 'ctrl'); m.box('hammer', (-.19, 9.86, 4.72), (.19, 9.95, 5.12), 'rib')
    # controls
    m.bone('slide_release', 'gun', (.7, 8.5, 1.0)); q = 'slide_release'; m.box(q, (.64, 8.36, .75), (.76, 8.62, 2.75), 'ctrl'); m.box(q, (.72, 8.46, 2.0), (.88, 8.7, 2.8), 'ctrl'); m.box(f, (-.72, 8.38, .85), (-.62, 8.62, 1.1), 'steel')
    m.bone('lever', 'gun', (.7, 8.35, 3.95)); q = 'lever'; m.box(q, (.64, 8.16, 3.76), (.78, 8.54, 4.14), 'ctrl'); m.box(q, (.7, 8.26, 3.05), (.86, 8.46, 3.95), 'ctrl')
    m.box(f, (.655, 8.66, 3.25), (.668, 8.76, 3.35), 'white'); m.box(f, (.655, 8.0, 3.25), (.668, 8.1, 3.35), 'red')
    m.bone('mag_release', 'gun', (0, 7.3, 1.35)); m.box('mag_release', (-.74, 7.2, 1.2), (.74, 7.42, 1.62), 'ctrl')

def usp():
    m = Model('usp', dict(MATS), 1024)
    m.bone('root', None, (0, 7.4, 2.6)); m.bone('gun', 'root', (0, 7.6, 1.6))
    slide(m); frame(m); weight(m); magazine(m)
    m.bone('scope_pos', 'slide', (0, 10.17, 3.6)); m.bone('shell', 'slide', (-.4, 9.75, .6)); m.bone('muzzle_flash', 'gun', (0, B, MZ-.12))
    m.bone('lefthand', 'root', (-6, 19, 0)); m.bone('lefthand_pos', 'lefthand', (0, 8, 0)); m.bone('righthand', 'root', (6, 19, 0)); m.bone('righthand_pos', 'righthand', (0, 8, 0))
    m.bone('constraint', 'gun', (0, 10.3, 3))
    m.bone('positioning'); m.bone('fixed', 'positioning', (.7, 7.2, -1.2), (0, 90, 0)); m.bone('ground', 'positioning', (0, -2, 0)); m.bone('thirdperson_hand', 'positioning', (0, 7.4, 2.4))
    m.bone('view'); m.bone('iron_view', 'view', (0, 10.72, 16)); m.bone('idle_view', 'view', (2.85, 12.2, 15.6))
    for n, p, r in (('refit_view', (17, 7.4, -1.2), (0, 89.9, 0)), ('refit_scope_view', (7.5, 13, 8), (10, 55, 0)), ('refit_extended_mag_view', (9, 2.4, 4), (0, 90, 8))): m.bone(n, 'view', p, r)
    m.bone('camera', None, (2.85, 12.2, 15.6))
    return m

if __name__ == '__main__':
    import os; os.makedirs('out', exist_ok=True); m = usp(); m.save('out/usp.geo.json', 'out/usp.png'); print(sum(len(b['cubes']) for b in m.bones.values()), 'cubes, atlas row', m.atlas.y)
    from view import Scene
    from concurrent.futures import ProcessPoolExecutor
    s = Scene('out/usp.geo.json', 'out/usp.png'); hide = lambda n: not n.startswith('mag_ext'); bg = (120, 130, 150)
    op = {'bones': {'slide': {'position': [0, 0, BACK]}, 'port_flash_illuminated': {'position': [0, 1.9, 0]}}}
    J = [([], dict(eye=((0, 6.5, -1), (0, 90, 0)), size=(800, 560), ortho=55)), ([], dict(eye=((0, 6.5, -1), (0, -90, 0)), size=(800, 560), ortho=55)), ([(op, 0, False)], dict(eye=((-9, 14, 7), (30, -45, 0)), size=(800, 560))), ([], dict(eye=((8, 13, -15), (25, 145, 0)), size=(800, 560))), ([], dict(view='iron_view', size=(800, 560), fov=45)), ([], dict(size=(800, 560)))]
    def one(a): return s.render(a[0], hands=False, only=hide, bg=bg, **a[1]).convert('RGB')
    import builtins; builtins._one = one
    ims = list(map(one, J)); o = Image.new('RGB', (1600, 1680)); [o.paste(i, (800*(k % 2), 560*(k//2))) for k, i in enumerate(ims)]; o.save('out/sheet.png')
