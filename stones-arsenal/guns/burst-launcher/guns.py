"""The burst grenade launcher: a magazine-fed 40 mm launcher, its 12-round box and its 24-round drum.
One unit is about 23 mm. -z is forward, +x is the shooter's left."""
import math, numpy as np
from geo import *

FONT.update({'0': '111101101101111', '2': '111001111100111', '3': '111001111001111', '6': '111100111101111', 'X': '101101010101101', '-': '000000111000000', 'S': '011100010001110', 'E': '111100110100111', 'H': '101101111101101'})
TXT = lambda t, fg, bg: dict(art=text_art(t, fg, bg))
SAND, GUNM = (150, 132, 98), (62, 65, 70)
MATS = {
 'sand': dict(c=SAND, n=.03, edge=.14), 'sand2': dict(c=(126,110,80), n=.035, edge=.14), 'metal': dict(c=GUNM, n=.03, brush=.02, edge=.18), 'black': dict(c=(36,37,40), n=.05, edge=.22), 'poly': dict(c=(48,49,52), n=.05, edge=.18),
 'rubber': dict(c=(24,24,25), n=.07, edge=.12), 'dark': dict(c=(12,12,13), n=.05, edge=0), 'steel': dict(c=(98,101,108), n=.02, brush=.03, edge=.17), 'bright': dict(c=(166,169,174), n=.015, brush=.03, edge=.15), 'orange': dict(c=(224,98,24), n=.03, edge=.12),
 'case': dict(c=(146,150,146), n=.02, brush=.03, edge=.14), 'body': dict(c=(74,86,56), n=.03, edge=.12), 'band': dict(c=(186,128,66), n=.03, edge=.12), 'nose': dict(c=(208,168,52), n=.03, edge=.14),
 'logo': TXT('BGL-3', (44,38,26), SAND), 'cal': TXT('40MM', (222,196,60), GUNM), 'n12': TXT('12', (222,196,60), (36,37,40)), 'n24': TXT('24', (222,196,60), (36,37,40)),
}
B = 10.0                                            # height of the bore
MUZ = -20.0                                         # muzzle of the bare barrel
RAIL = 12.55                                        # top of the rail
SY = RAIL+1.75                                      # line of sight
MZ0, MZ1 = -3.4, 1.7                                # the magazine well
MX, MY, MZ = 0, 7.4, (MZ0+MZ1)/2                    # where a magazine is seated
FORE = (0, 7.4, -10.2)                              # the grip below the handguard
GRIP = 5.3
DR, DY = 5.35, 1.55                                 # drum: radius and height of its middle
IDLE = (5.0, 15.6, 18.6)

def grenade(m, bone, x, y, z, n=8, case=True):
    """40 mm round, nose at z, 4.4 long."""
    c = lambda r, a, b, mat: m.cyl(bone, x, y, r, z+a, z+b, mat, n)
    c(.34, 0, .3, 'nose'); c(.58, .25, .7, 'nose'); c(.76, .65, 1.4, 'nose'); c(.84, 1.35, 1.6, 'black'); c(.82, 1.55, 2.3, 'body'); c(.88, 2.25, 2.45, 'band')
    if case: c(.86, 2.4, 4.25, 'case'); c(.93, 4.2, 4.4, 'case'); c(.3, 4.38, 4.42, 'band')
def bar(m, bone, a, b, w, t, mat, cap=.05, x=0):
    (y0, z0), (y1, z1) = a, b; L = math.hypot(y1-y0, z1-z0); g = math.degrees(math.atan2(z1-z0, y0-y1)); cy, cz = (y0+y1)/2, (z0+z1)/2
    m.box(bone, (x-w/2, cy-L/2-cap, cz-t/2), (x+w/2, cy+L/2+cap, cz+t/2), mat, rot=(g, 0, 0), pivot=(x, cy, cz))
def ring(m, b, cx, cy, r, t, z0, z1, mat, n=12):
    h = r*math.tan(math.pi/n)+.01
    for i in range(n): m.box(b, (cx-h, cy+r-t, z0), (cx+h, cy+r, z1), mat, rot=(0, 0, 360/n*i), pivot=(cx, cy, 0))

def box_mag(m, b):
    """12 rounds in two staggered rows, seen through slots in the walls."""
    lo, hi, w = MY-9.4, MY+.35, 1.78; z0, z1 = MZ0+.2, MZ1-.2
    for s in (-1, 1):
        x0, x1 = sorted((s*w, s*(w-.16)))
        m.box(b, (x0, lo, z0), (x1, hi, z0+1.1), 'black'); m.box(b, (x0, lo, z1-1.1), (x1, hi, z1), 'black')
        for y in (lo, lo+2.7, lo+5.4): m.box(b, (x0, y, z0+1), (x1, y+.75, z1-1), 'black')
        m.box(b, (x0, hi-1.5, z0+1), (x1, hi, z1-1), 'black')
        for y in (lo+1.6, lo+4.3): m.box(b, (min(x0, s*(w+.09)), y, z0-.04), (max(x1, s*(w+.09)), y+.3, z1+.04), 'metal')
    m.box(b, (-w+.02, lo, z0-.02), (w-.02, hi-.3, z0+.16), 'black'); m.box(b, (-w+.02, lo, z1-.16), (w-.02, hi-.3, z1+.02), 'black')
    for x in (-.8, .8): m.box(b, (x-.18, lo+1, z0-.12), (x+.18, hi-2.6, z0+.02), 'metal'); m.box(b, (x-.18, lo+1, z1-.02), (x+.18, hi-2.6, z1+.12), 'metal')
    m.box(b, (-w-.16, lo-.5, z0-.18), (w+.16, lo+.2, z1+.18), 'rubber'); m.box(b, (-w-.05, lo+.1, z0-.1), (w+.05, lo+.35, z1+.1), 'orange')
    f = {'west': 'n12', 'east': 'n12'}; m.box(b, (-w-.03, lo+2.35, z0+1.45), (w+.03, lo+3.8, z1-1.45), 'black', faces=f)
    return lo
def drum_mag(m, b):
    """24 rounds: 15 around the outside and 9 inside. The front has windows on the outer ring."""
    z0, z1 = MZ0+.1, MZ1-.1
    m.cyl(b, 0, DY, DR, z0+.5, z1-.5, 'sand2', 16); m.cyl(b, 0, DY, DR+.14, z0+.35, z0+1.0, 'black', 16); m.cyl(b, 0, DY, DR+.14, z1-1.0, z1-.35, 'black', 16); m.cyl(b, 0, DY, DR+.06, -1.1, -.6, 'black', 16)
    for z in (z0, z1-.5): m.cyl(b, 0, DY, DR-.25, z, z+.5, 'metal', 16)
    for a, z in ((-.09, z0), (0, z1)):
        m.cyl(b, 0, DY, 1.7, z+a, z+a+.09, 'black', 12); m.cyl(b, 0, DY, .7, z+a*2, z+a*2+.18, 'steel', 8); m.cyl(b, 0, DY, 3.05, z+a*.5, z+a*.5+.045, 'poly', 16)
        for i in range(15): g = math.radians(24*i+12); r = 4.05; m.cyl(b, r*math.sin(g), DY+r*math.cos(g), .62, z+a*.8, z+a*.8+.07, 'nose' if a else 'case', 6)
        for i in range(6): m.box(b, (-.17, DY+1.6, z+a*1.2), (.17, DY+3.2, z+a*1.2+.1), 'metal', rot=(0, 0, 60*i+30), pivot=(0, DY, 0))
    m.box(b, (-1.78, DY+DR-1.2, MZ0+.2), (1.78, MY+.35, MZ1-.2), 'black'); m.box(b, (-2.1, DY+DR-1.4, MZ0-.02), (2.1, DY+DR-.2, MZ1+.02), 'black')
    for s in (-1, 1): x = s*(DR+.13); f = {'west': 'n24', 'east': 'n24'}; m.box(b, (x-.05, DY-.85, -1.95), (x+.05, DY+.85, .25), 'black', faces=f)
    m.box(b, (-.55, DY-DR-.4, z0+.9), (.55, DY-DR+.1, z1-.9), 'orange')

def launcher():
    m = Model('burstgl', dict(MATS), 2048); m.bone('root', None, (0, 7, 5)); m.bone('gun', 'root', (0, 7, 5)); s_ = lambda s, a, c: (min(s*a, s*c), max(s*a, s*c))
    # ---- receiver
    r = 'receiver'; m.bone(r, 'gun', (0, B, 2)); W = 1.72
    m.box(r, (-W, 7.5, -4.4), (W, 11.5, 7.6), 'sand'); m.box(r, (-W+.3, 11.4, -4.4), (W-.3, 12.0, 7.4), 'sand')
    for s in (-1, 1): m.box(r, (s*(W-.62), 11.28, -4.38), (s*(W-.04), 11.7, 7.42), 'sand', rot=(0, 0, s*42), pivot=(s*(W-.33), 11.5, 0))
    m.box(r, (-W-.06, 8.55, -4.3), (W+.06, 8.8, 7.5), 'sand2'); m.box(r, (-W+.1, 7.2, 7.3), (W-.1, 11.4, 8.4), 'metal')
    m.box(r, (-2.12, 5.9, MZ0-.3), (2.12, 7.75, MZ1+.3), 'metal'); m.box(r, (-2.26, 5.6, MZ0-.45), (2.26, 6.1, MZ1+.45), 'black'); m.box(r, (-1.8, 5.58, MZ0+.18), (1.8, 5.62, MZ1-.18), 'dark')
    for y, z in ((8.0, 6.7), (8.0, 3.0), (11.0, 6.8), (11.0, -3.8), (8.0, -4.0)): m.cyl(r, 0, 0, .001, 0, .001, 'dark', 4) if 0 else m.box(r, (-W-.05, y-.15, z-.15), (W+.05, y+.15, z+.15), 'steel')
    f = lambda t: {'west': t, 'east': t}
    m.box(r, (W, 9.35, .4), (W+.02, 10.75, 5.9), 'sand', faces=f('logo')); m.box(r, (-W-.02, 9.5, 3.2), (-W, 10.8, 6.6), 'sand', faces=f('logo'))
    for s in (-1, 1): a, c = s_(s, 2.12, 2.14); m.box(r, (a, 6.35, -2.5), (c, 7.55, .8), 'metal', faces=f('cal'))
    # ejection port on the right, big enough for a 40 mm case, with the bolt in it
    m.box(r, (-W-.03, 9.0, -3.7), (-W+.02, 11.1, 2.4), 'dark')
    for y0, y1, z0, z1 in ((11.0, 11.25, -3.9, 2.6), (8.85, 9.08, -3.9, 2.6), (8.85, 11.25, -3.95, -3.65), (8.85, 11.25, 2.35, 2.65)): m.box(r, (-W-.16, y0, z0), (-W+.02, y1, z1), 'metal')
    m.box(r, (-W-.5, 8.9, 2.6), (-W, 10.9, 3.1), 'sand2')                                                        # keeps the cases out of the face
    m.bone('bolt', 'gun', (-W, B, -.6)); m.box('bolt', (-W-.08, 9.15, -3.6), (-W-.02, 10.95, 2.3), 'bright'); m.box('bolt', (-W-.11, 9.7, -3.2), (-W-.05, 10.3, .6), 'steel')
    m.box(r, (W-.01, 11.0, -3.6), (W+.05, 11.32, 3.6), 'dark')                                                    # charging handle on the left
    m.bone('charge', 'gun', (W, 11.16, -2.8)); m.box('charge', (W-.05, 11.02, -3.4), (W+.3, 11.3, -2.2), 'steel'); m.box('charge', (W+.2, 10.95, -3.1), (W+1.35, 11.37, -2.6), 'black'); m.box('charge', (W+1.0, 10.85, -3.25), (W+1.45, 11.47, -2.45), 'rubber')
    m.bone('catch', 'gun', (0, 7.0, 2.2)); m.box('catch', (-.5, 5.4, 2.05), (.5, 7.2, 2.35), 'steel'); m.box('catch', (-.6, 5.1, 2.0), (.6, 5.6, 2.6), 'orange')
    # ---- barrel with a brake as wide as a fist
    b = 'barrel'; m.bone(b, 'gun', (0, B, -12))
    m.cyl(b, 0, B, 1.28, MUZ, -4.2, 'metal', 12); m.cyl(b, 0, B, 1.5, -13.6, -12.6, 'black', 12); m.cyl(b, 0, B, 1.42, -17.0, -16.3, 'black', 12)
    z = MUZ; m.cyl(b, 0, B, 1.62, z, z+.7, 'black', 12)
    for i in range(3): m.cyl(b, 0, B, 1.34, z-1.0-i*1.1, z-i*1.1, 'dark' if 0 else 'poly', 12); m.cyl(b, 0, B, 1.62, z-1.1-i*1.1, z-.6-i*1.1, 'black', 12)
    m.cyl(b, 0, B, 1.02, z-3.36, z-3.2, 'dark', 12); ring(m, b, 0, B, 1.62, .5, z-3.45, z-3.0, 'black', 12)
    m.bone('muzzle_flash', b, (0, B, z-3.8))
    # ---- handguard with slots that show the barrel, front grip below
    h = 'handguard'; m.bone(h, 'gun', (0, B, -8))
    for s in (-1, 1):
        a, c = s_(s, 1.45, 1.75); m.box(h, (a, 8.4, -13.0), (c, 9.2, -4.3), 'sand'); m.box(h, (a, 10.7, -13.0), (c, 11.5, -4.3), 'sand')
        for z in (-13.0, -10.4, -7.8, -5.2): m.box(h, (a, 9.1, z), (c, 10.8, z+.95), 'sand')
    m.box(h, (-1.5, 7.9, -13.0), (1.5, 8.6, -4.3), 'sand'); m.box(h, (-1.5, 11.3, -13.0), (1.5, 12.0, -4.3), 'sand'); m.box(h, (-1.76, 8.0, -13.3), (1.76, 11.9, -12.95), 'metal')
    g = 'foregrip'; m.bone(g, 'gun', FORE); x, y, z = FORE
    m.box(g, (-1.0, 7.3, z-1.5), (1.0, 7.95, z+1.5), 'black'); m.box(g, (-.68, 3.0, z-.78), (.68, 7.4, z+.78), 'poly'); m.box(g, (-.82, 2.6, z-.92), (.82, 3.1, z+.92), 'black')
    for i in range(6): m.box(g, (-.76, 6.7-i*.62, z-.86), (.76, 7.0-i*.62, z+.86), 'rubber')
    # ---- pistol grip and trigger
    q = 'grip'; m.bone(q, 'gun', (0, 7.4, GRIP)); G = [(7.0, 2.35), (5.6, 2.45), (4.95, 3.0), (4.85, 4.2), (5.2, 5.2)]
    m.box(q, (-1.2, 7.0, 2.4), (1.2, 7.6, 7.2), 'metal')
    for a, c in zip(G, G[1:]): bar(m, q, a, c, .5, .24, 'black', .06)
    m.bone('trigger', 'gun', (0, 7.0, 4.0)); bar(m, 'trigger', (7.0, 4.0), (6.2, 3.8), .32, .28, 'orange'); bar(m, 'trigger', (6.2, 3.8), (5.55, 3.4), .32, .24, 'orange')
    for y1, y0, z, d, w in ((7.1,6.0,5.7,2.2,.66),(6.1,5.0,5.95,2.05,.72),(5.1,3.9,6.25,2.1,.74),(4.0,2.8,6.55,2.2,.74),(2.9,2.3,6.75,2.45,.8)): m.box(q, (-w, y0, z-d/2), (w, y1, z+d/2), 'poly', rot=(14, 0, 0), pivot=(0, (y0+y1)/2, z))
    for i in range(5): m.box(q, (-.8, 5.75-i*.66, 5.35+i*.17), (.8, 6.02-i*.66, 6.65+i*.17), 'rubber', rot=(14, 0, 0))
    m.box(q, (W-.02, 7.65, 5.2), (W+.16, 7.95, 6.1), 'black', rot=(24, 0, 0)); m.box(q, (W, 7.55, 5.0), (W+.2, 8.05, 5.4), 'orange')
    # ---- stock on a recoil tube
    k = 'stock'; m.bone(k, 'gun', (0, 9.6, 8.4)); m.cyl(k, 0, 9.8, .78, 8.2, 13.6, 'steel', 8)
    for i in range(6): m.cyl(k, 0, 9.8, .98, 8.5+i*.55, 8.75+i*.55, 'black', 8)                                    # spring
    m.box(k, (-1.0, 8.7, 11.9), (1.0, 10.9, 17.6), 'sand'); m.box(k, (-1.12, 10.7, 12.3), (1.12, 11.3, 17.0), 'rubber'); m.box(k, (-.85, 5.2, 15.2), (.85, 8.8, 17.6), 'sand'); bar(m, k, (8.6, 12.6), (5.7, 15.8), 1.3, .8, 'sand2')
    m.box(k, (-1.06, 4.8, 17.5), (1.06, 11.1, 18.4), 'rubber')
    for i in range(7): m.box(k, (-1.1, 5.2+i*.8, 18.35), (1.1, 5.6+i*.8, 18.52), 'black')
    # ---- rail and sights, which go away under a scope
    m.bone('rail', 'gun', (0, 12, 0)); m.box('rail', (-.5, 11.9, -13.0), (.5, 12.25, 7.2), 'black'); z = -12.95
    while z < 6.95: m.box('rail', (-.58, 12.2, z), (.58, RAIL, z+.3), 'black'); z += .56
    i_ = 'sight'; m.bone(i_, 'gun', (0, RAIL, 0))
    m.box(i_, (-.55, RAIL-.05, 5.4), (.55, RAIL+.3, 6.5), 'black'); m.box(i_, (-.55, RAIL-.05, -12.6), (.55, RAIL+.3, -11.5), 'black')
    for s in (-1, 1): a, c = s_(s, .42, .58); m.box(i_, (a, RAIL+.2, 5.8), (c, SY+.5, 6.05), 'black'); a, c = s_(s, .72, .88); m.box(i_, (a, RAIL+.2, -12.2), (c, SY+.75, -11.95), 'black')
    m.box(i_, (-.58, SY+.42, 5.8), (.58, SY+.56, 6.05), 'black'); m.box(i_, (-.58, SY-.62, 5.8), (.58, SY-.45, 6.05), 'black'); m.box(i_, (-.88, SY+.7, -12.2), (.88, SY+.84, -11.95), 'black')
    m.box(i_, (-.88, RAIL+.2, -12.2), (.88, RAIL+.5, -11.95), 'black'); m.box(i_, (-.06, RAIL+.4, -12.12), (.06, SY, -12.02), 'bright'); m.box(i_, (-.08, SY-.1, -12.13), (.08, SY+.04, -12.01), 'orange')
    m.bone('scope_pos', 'gun', (0, RAIL, 1.6))
    # ---- magazines: TaCZ shows the one that is fitted
    m.bone('magazine', 'gun', (MX, MY, MZ)); m.bone('mag_standard', 'magazine', (MX, MY, MZ)); lo = box_mag(m, 'mag_standard'); m.bone('mag_extended_1', 'magazine', (MX, MY, MZ)); drum_mag(m, 'mag_extended_1')
    m.bone('box_rounds', 'mag_standard', (MX, MY, MZ))
    for i in range(12): grenade(m, 'box_rounds', .72 if i % 2 else -.72, lo+1.05+i*.71, MZ0+.45, 6)
    m.bone('top_round', 'magazine', (MX, MY, MZ)); grenade(m, 'top_round', 0, MY+.1, MZ0+.4)
    m.bone('shell', 'gun', (-W-.3, B, -.8))
    # ---- hands, cameras and mount points
    m.bone('lefthand', 'root', (-6, 19, 0)); m.bone('lefthand_pos', 'lefthand', (0, 8, 0)); m.bone('righthand', 'root', (6, 19, 0)); m.bone('righthand_pos', 'righthand', (0, 8, 0)); m.bone('constraint', 'root', (0, 10, 2))
    m.bone('positioning'); m.bone('fixed', 'positioning', (.7, 7.6, -1.5), (0, 90, 0)); m.bone('ground', 'positioning', (0, 3.4, -2)); m.bone('thirdperson_hand', 'positioning', (0, 5.0, 5.9))
    m.bone('view'); m.bone('iron_view', 'view', (0, SY, 16.0)); m.bone('idle_view', 'view', IDLE)
    for n, p, ro in (('refit_view', (40, 8.5, -2), (0, 89.9, 0)), ('refit_scope_view', (11, 16, 12), (0, 50, 0)), ('refit_extended_mag_view', (21, 4, 6), (0, 68, 0))): m.bone(n, 'view', p, ro)
    m.bone('camera', None, IDLE)
    return m

if __name__ == '__main__':
    import os; os.makedirs('out', exist_ok=True); m = launcher(); m.save('out/burstgl.geo.json', 'out/burstgl.png'); print(sum(len(b['cubes']) for b in m.bones.values()), 'cubes, atlas row', m.atlas.y, 'of', m.atlas.size)
    from view import Scene
    import anims; A = anims.launcher(); I = [(A['static_idle'], 0, False)]
    S = Scene('out/burstgl.geo.json', 'out/burstgl.png'); bg = (120, 130, 150); box = lambda n: n != 'mag_extended_1'; drum = lambda n: n not in ('mag_standard', 'box_rounds')
    J = [(box, dict(eye=((0, 6, -2), (0, 90, 0)), size=(1000, 560), ortho=21)), (drum, dict(eye=((0, 6, -2), (0, -90, 0)), size=(1000, 560), ortho=21)), (drum, dict(eye=((18, 18, -40), (15, 155, 0)), size=(700, 480))), (box, dict(eye=((14, 17, 34), (15, 25, 0)), size=(700, 480))), (box, dict(size=(960, 540), hands=True)), (drum, dict(view='iron_view', size=(960, 540), hands=True, fov=50))]
    ims = [S.render(I, only=o, **{'hands': False, 'bg': bg, **k}) for o, k in J]; o = Image.new('RGB', (2000, 1580)); [o.paste(i, p) for i, p in zip(ims, ((0, 0), (1000, 0), (0, 560), (700, 560), (0, 1040), (1000, 1040)))]; o.save('out/sheet.png')
