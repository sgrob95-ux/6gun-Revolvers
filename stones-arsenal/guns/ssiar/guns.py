"""The SSIAR, Stone's Standard Issue Automatic Rifle: an energy rifle of our own design.
A bullpup of dark grey shell plates on a charcoal frame. Two flat tines stand at the front like a tuning fork with a blue beam line between them,
a storm chamber with a spinning rotor sits in the open middle, and the cell goes into the stock behind the grip.
One unit is about 26 mm. -z is forward, +x is the shooter's left."""
import math, numpy as np
from geo import *

FONT.update({k: v for k, v in {'S': '011100010001110', '0': '111101101101111', '9': '111101111001111', '6': '111100111101111', 'X': '101101010101101', '-': '000000111000000'}.items() if k not in FONT})
SHELL, FRAME = (78, 82, 89), (44, 46, 52)
MATS = {
 'shell': dict(c=SHELL, n=.022, edge=.14), 'shell2': dict(c=(66,69,76), n=.026, edge=.16), 'shell3': dict(c=(92,96,104), n=.02, edge=.13),
 'frame': dict(c=FRAME, n=.035, edge=.2), 'frame2': dict(c=(32,34,39), n=.04, edge=.22), 'frame3': dict(c=(60,63,70), n=.03, edge=.18), 'dark': dict(c=(12,13,16), n=.05, edge=0), 'rubber': dict(c=(25,26,30), n=.07, edge=.14),
 'steel': dict(c=(126,130,138), n=.02, brush=.03, edge=.16), 'copper': dict(c=(202,122,74), n=.025, brush=.03, edge=.16), 'copper2': dict(c=(160,92,56), n=.03, brush=.03, edge=.16),
 'glow': dict(c=(48,140,255), n=.04, edge=0), 'core': dict(c=(200,232,255), n=.02, edge=0),
 'red': dict(c=(255,38,26), n=.03, edge=0), 'red_low': dict(c=(120,14,12), n=.04, edge=0), 'red_core': dict(c=(255,62,44), n=.03, edge=0), 'red_ray': dict(c=(255,168,140), n=.02, edge=0),
 'white': dict(c=(214,232,255), n=.015, edge=0), 'white_ray': dict(c=(255,255,255), n=0, edge=0),
 'logo': dict(art=text_art('SSIAR', (168, 206, 240), SHELL)),
}
B = 9.6                                             # beam line
TIP = -20.5                                         # ends of the tines
REAR = 12.0
TOP = 13.35                                         # top of the rail
CH = (-6.2, -.6)                                    # storm chamber, front and rear
CELL = np.array([0, 6.6, 6.9]); LEAN = 12           # mouth of the cell well; the cell leans back this much
SHADES = 11                                         # with the surge grip the red orb goes through these, from dark over its usual red in the middle to light, see charge_red(True) in anims.py
def shades():
    mix = lambda a, b, k: tuple(round(x+(y-x)*k) for x, y in zip(a, b)); out = []
    for i in range(SHADES):
        k = 2*i/(SHADES-1)-1; far = ((74, 4, 8), (128, 22, 22)) if k < 0 else ((255, 146, 128), (255, 226, 214)); out.append((mix((255, 62, 44), far[0], abs(k)), mix((255, 168, 140), far[1], abs(k))))
    return out
for i, (c, r) in enumerate(shades()): MATS[f'shade_core_{i}'] = dict(c=c, n=.03, edge=0); MATS[f'shade_ray_{i}'] = dict(c=r, n=.02, edge=0)
ORB = np.array([0, B, TIP-1.9])
NEST, SPECK = np.array([0, B, -9.5]), .1             # where the orb waits, and its size there
IDLE = (6.0, 17.2, 17.5)

# the warning of the overcharge: red copies of the glowing parts and of the shell plates, a hair larger than what they cover. At rest they are DOT times as large
# and hidden inside the gun, for the same reason as the orb. The bones are named kind_part_illuminated
DOT = .02
# what is hidden like that hangs on a bone of its own that is always STEP times as large, because mods that copy the animations to other views of the player skip a bone that grows more than 16 times
STEP = 10
def stepped(m, n, parent, pivot): m.bone(f'grow_{n}', parent, pivot); m.bone(n, f'grow_{n}', pivot)
ALARM = {'lit': (('glow', 'core'), 'red', .03), 'low': (('shell', 'shell2', 'shell3'), 'red_low', .015), 'high': (('shell', 'shell2', 'shell3'), 'red', .02),
         'wlit': (('glow', 'core'), 'white_ray', .04), 'whigh': (('shell', 'shell2', 'shell3'), 'white', .025)}       # and white ones for the white charge
PARTS = {'body': ('body', 'body_illuminated'), 'tine_top': ('tine_top', 'tine_top_illuminated'), 'tine_low': ('tine_low', 'tine_low_illuminated'), 'rotor': ('rotor_illuminated',), 'cell': ('cell', 'cell_illuminated'), 'sight': ('sight_illuminated',)}
class Gun(Model):
    """Remembers its boxes, so that they can be copied."""
    def __init__(s, *a): super().__init__(*a); s.boxes = []
    def box(s, bone, lo, hi, mat, rot=None, pivot=None, faces=None, skip=()):
        if not faces: s.boxes.append((bone, np.minimum(lo, hi).astype(float), np.maximum(lo, hi).astype(float), mat, rot, pivot))
        return super().box(bone, lo, hi, mat, rot, pivot, faces, skip)
def alarm(m):
    names = {k: [] for k in ALARM}; boxes = list(m.boxes)
    for part, bones in PARTS.items():
        P = np.array(m.bones[part]['pivot'])-(0, .3 if part == 'sight' else 0, 0); small = lambda q: P+(np.array(q, float)-P)*DOT
        for kind, (mats, red, more) in ALARM.items():
            mine = [b for b in boxes if b[0] in bones and b[3] in mats]
            if not mine: continue
            n = f'{kind}_{part}_illuminated'; stepped(m, n, part, P); names[kind].append(n)
            for _, lo, hi, _, rot, pivot in mine: m.box(n, small(lo-more), small(hi+more), red, rot=rot, pivot=None if rot is None else small((lo+hi)/2 if pivot is None else pivot))
    return names

def bar(m, bone, a, b, w, t, mat, cap=.05, x=0):
    (y0, z0), (y1, z1) = a, b; L = math.hypot(y1-y0, z1-z0); g = math.degrees(math.atan2(z1-z0, y0-y1)); cy, cz = (y0+y1)/2, (z0+z1)/2
    m.box(bone, (x-w/2, cy-L/2-cap, cz-t/2), (x+w/2, cy+L/2+cap, cz+t/2), mat, rot=(g, 0, 0), pivot=(x, cy, cz))
def ring(m, b, cx, cy, r, t, z0, z1, mat, n=12):
    h = r*math.tan(math.pi/n)+.01
    for i in range(n): m.box(b, (cx-h, cy+r-t, z0), (cx+h, cy+r, z1), mat, rot=(0, 0, 360/n*i), pivot=(cx, cy, 0))
def rail(m, b, y, z0, z1, w=.62, mat='frame2', pitch=.55):
    m.box(b, (-w+.12, y-.45, z0), (w-.12, y-.2, z1), mat); z = z0+.04
    while z+.3 <= z1: m.box(b, (-w, y-.24, z), (w, y, z+.3), mat); z += pitch
def both(m, bone, x0, x1, lo, hi, mat, **k):
    for s in (-1, 1): m.box(bone, (s*x0, *lo), (s*x1, *hi), mat, **k)
def chamfer(m, bone, x, y, w, z0, z1, mat, up=1):
    for s in (-1, 1): m.box(bone, (s*x-w/2, y-.09, z0), (s*x+w/2, y+.09, z1), mat, rot=(0, 0, -s*45*up), pivot=(s*x, y, 0))

def cell(m, b, o):
    """The cage that every cell has, top at o, standing upright."""
    x, y, z = o
    m.box(b, (x-.85, y-.5, z-1.5), (x+.85, y+.3, z+1.5), 'frame2'); m.box(b, (x-.6, y+.28, z-1.1), (x+.6, y+.5, z+1.1), 'copper')
    m.box(b, (x-1.0, y-5.6, z-1.7), (x+1.0, y-4.6, z+1.7), 'shell'); m.box(b, (x-.85, y-5.85, z-1.5), (x+.85, y-5.55, z+1.5), 'frame3'); m.box(b, (x-1.06, y-4.85, z-1.76), (x+1.06, y-4.6, z+1.76), 'copper2')
    for dz in (-1.62, 1.36): m.box(b, (x-.8, y-4.7, z+dz), (x+.8, y-.4, z+dz+.26), 'frame')
def pulse_core(m, b, lit, o):
    """The rifle's own: three glass columns."""
    x, y, z = o; m.box(b, (x-.22, y-4.7, z-1.4), (x+.22, y-.4, z+1.4), 'frame2')
    for dz in (-.88, 0, .88): m.box(lit, (x-.62, y-4.6, z+dz-.3), (x+.62, y-.5, z+dz+.3), 'glow'); m.box(lit, (x-.66, y-4.5, z+dz-.1), (x+.66, y-.6, z+dz+.1), 'core')
    for dy in (-1.8, -3.2): m.box(b, (x-.74, y+dy-.14, z-1.6), (x+.74, y+dy+.14, z+1.6), 'copper2')
def scatter_core(m, b, lit, o):
    """Shotgun: ten beads that leave together."""
    x, y, z = o; m.box(b, (x-.3, y-4.7, z-1.4), (x+.3, y-.4, z+1.4), 'dark')
    for i in range(10):
        r, c = divmod(i, 2); cy, cz = y-.95-r*.8, z+(-.62 if c else .62)+(.12 if r % 2 else -.12)
        for g in (0, 45): m.box(lit, (x-.68-.01*(g > 0), cy-.27, cz-.27), (x+.68+.01*(g > 0), cy+.27, cz+.27), 'glow', rot=(g, 0, 0), pivot=(x, cy, cz))
        m.box(lit, (x-.74, cy-.13, cz-.13), (x+.74, cy+.13, cz+.13), 'core')
    both(m, b, x+.7, x+1.12, (y-1.2, z-1.8), (y-.6, z+1.8), 'copper2'); both(m, b, x+.7, x+1.12, (y-4.6, z-1.8), (y-4.2, z+1.8), 'copper')
def lance_core(m, b, lit, o):
    """Sniper: a single rod that sticks out below."""
    x, y, z = o; m.box(b, (x-.3, y-4.7, z-1.4), (x+.3, y-.4, z-.62), 'steel'); m.box(b, (x-.3, y-4.7, z+.62), (x+.3, y-.4, z+1.4), 'steel')
    m.box(lit, (x-.6, y-4.7, z-.42), (x+.6, y-.4, z+.42), 'glow'); m.box(lit, (x-.66, y-4.7, z-.16), (x+.66, y-.4, z+.16), 'core')
    for i in range(5): m.box(b, (x-.8, y-1.2-i*.72, z-.75), (x+.8, y-.98-i*.72, z+.75), 'copper')
    for s in (0, 45): m.box(b, (x-.62, y-6.5, z-.62), (x+.62, y-5.8, z+.62), 'copper2', rot=(0, s, 0), pivot=(x, y, z)); m.box(lit, (x-.34, y-7.1, z-.34), (x+.34, y-6.45, z+.34), 'glow', rot=(0, s, 0), pivot=(x, y, z)); m.box(b, (x-.46, y-7.4, z-.46), (x+.46, y-7.0, z+.46), 'copper', rot=(0, s, 0), pivot=(x, y, z))
def thrower_core(m, b, lit, o):
    """Lightning thrower: a caged bolt above a drum with twice the charge."""
    x, y, z = o; m.box(b, (x-.45, y-4.7, z-1.4), (x+.45, y-.4, z+1.4), 'dark')
    P = [(-.5, .5), (-1.3, -.75), (-1.75, .35), (-2.7, -.6), (-3.1, .7), (-4.5, -.2)]
    for (y0, z0), (y1, z1) in zip(P, P[1:]): bar(m, lit, (y+y0, z+z0), (y+y1, z+z1), 1.3, .34, 'glow', x=x); bar(m, lit, (y+y0, z+z0), (y+y1, z+z1), 1.38, .14, 'core', x=x)
    cy = y-6.9; n = 10; h = lambda r: r*math.tan(math.pi/n)
    for r, w, mat, bone in ((1.75, 1.5, 'shell2', b), (1.9, .35, 'copper', b), (1.1, 1.62, 'frame2', b), (.62, 1.7, 'glow', lit), (.3, 1.74, 'core', lit)):
        for i in range(n//2): j = .004*i; m.box(bone, (x-w+j, cy-h(r), z-r), (x+w-j, cy+h(r), z+r), mat, rot=(360/n*i, 0, 0), pivot=(x, cy, z))
    for s in (-1, 1):
        for i in range(n//2): m.box(b, (x+min(s*1.2, s*1.45), cy-h(1.86), z-1.86), (x+max(s*1.2, s*1.45), cy+h(1.86), z+1.86), 'copper2', rot=(360/n*i, 0, 0), pivot=(x, cy, z))
def drum_core(m, b, lit, o):
    """More of the same: the rifle's own columns above a wide drum with a ring of charges behind glass."""
    pulse_core(m, b, lit, o); x, y, z = o; cy, cz, n = y-8.35, z+.35, 16; h = lambda r: r*math.tan(math.pi/n)
    def wheel(bone, r, x0, x1, mat):
        for i in range(n//2): j = .003*i; m.box(bone, (x0+j, cy-h(r), cz-r), (x1-j, cy+h(r), cz+r), mat, rot=(360/n*i, 0, 0), pivot=(x, cy, cz))
    m.box(b, (x-1.1, y-6.6, z-1.5), (x+1.1, y-5.5, z+1.5), 'frame')
    wheel(b, 3.1, x-1.7, x+1.7, 'shell2'); wheel(b, 3.24, x-1.0, x-.6, 'copper'); wheel(b, 3.24, x+.6, x+1.0, 'copper'); wheel(b, 3.18, x-.3, x+.3, 'frame2')
    for s in (-1, 1):
        a = lambda u, v: (min(x+s*u, x+s*v), max(x+s*u, x+s*v))
        wheel(b, 2.72, *a(1.6, 1.78), 'frame2'); wheel(b, 1.3, *a(1.6, 1.98), 'shell'); wheel(b, .8, *a(1.6, 2.1), 'copper'); wheel(lit, .5, *a(1.6, 2.16), 'glow'); wheel(lit, .24, *a(1.6, 2.2), 'core')
        for i in range(12):
            g = math.radians(30*i); py, pz = cy+2.0*math.cos(g), cz+2.0*math.sin(g); u, v = a(1.6, 1.9)
            m.box(lit, (u, py-.42, pz-.27), (v, py+.42, pz+.27), 'glow', rot=(30*i, 0, 0), pivot=(x, py, pz)); u, v = a(1.6, 1.94); m.box(lit, (u, py-.36, pz-.1), (v, py+.36, pz+.1), 'core', rot=(30*i, 0, 0), pivot=(x, py, pz))
# the bones that TaCZ shows for the attachment in the ammo slot, by its extended_mag_level
CORES = {'mag_standard': ('cell_illuminated', pulse_core), 'mag_extended_1': ('cell_scatter_illuminated', scatter_core), 'mag_extended_2': ('cell_lance_illuminated', lance_core), 'mag_extended_3': ('cell_thrower_illuminated', thrower_core),
         'mag_drum': ('cell_drum_illuminated', drum_core)}         # TaCZ has no fourth level, client/DrumModel shows this one
def core(m, n, parent): lit, f = CORES[n]; m.bone(n, parent, CELL); m.bone(lit, n, CELL); f(m, n, lit, CELL)

STOCK = np.array([0, 7.6, REAR+.45])                # where the precision stock is put on
def precision_stock():
    """Reaches farther back, with a cheek rest and two gyros that spin in a ring below. Its front is z = 0."""
    m = Model('precision_stock', dict(MATS), 512); b = 'stock'; m.bone(b); G = 'stock_illuminated'; m.bone(G, b)
    m.box(b, (-1.3, -4.4, -.35), (1.3, 4.2, .35), 'frame'); m.box(b, (-1.36, 2.2, -.4), (1.36, 2.6, .4), 'copper2'); m.box(b, (-1.36, -2.9, -.4), (1.36, -2.5, .4), 'copper2')
    m.box(b, (-.95, 1.6, .2), (.95, 3.6, 4.6), 'shell'); m.box(b, (-1.1, 3.4, -2.2), (1.1, 4.35, 4.0), 'rubber'); chamfer(m, b, .95, 4.3, .6, -2.1, 3.9, 'rubber')
    bar(m, b, (-3.6, .2), (-2.2, 4.6), 1.5, .95, 'shell2'); m.box(b, (-1.0, -4.6, 4.3), (1.0, 4.0, 5.1), 'frame3'); m.box(b, (-1.15, -4.9, 5.0), (1.15, 4.2, 5.75), 'rubber')
    for i in range(7): m.box(b, (-1.19, -4.5+i*1.2, 5.7), (1.19, -3.9+i*1.2, 5.85), 'frame2')
    cy, cz, n = -.55, 2.45, 12
    for r, w, mat, bone in ((1.75, .62, 'copper', b), (1.5, .7, 'dark', b), (1.12, .76, 'glow', G), (.86, .8, 'frame2', b), (.4, .92, 'steel', b), (.2, .97, 'core', G)):
        h = r*math.tan(math.pi/n)
        for i in range(n//2): j = .004*i; m.box(bone, (-w+j, cy-h, cz-r), (w-j, cy+h, cz+r), mat, rot=(360/n*i, 0, 0), pivot=(0, cy, cz))
    both(m, G, .95, 1.0, (2.5, .7), (2.7, 4.0), 'glow'); return m

def tine(m, b, lit, s):
    """One prong of the fork, s = 1 above and -1 below the beam line."""
    Y = lambda a, c: (B+min(s*a, s*c), B+max(s*a, s*c))
    def bx(x, y0, y1, z0, z1, mat): lo, hi = Y(y0, y1); m.box(b, (-x, lo, z0), (x, hi, z1), mat)
    bx(1.15, 1.25, 2.55, -17.4, -8.8, 'shell'); bx(.9, 1.35, 2.35, TIP+.9, -17.2, 'shell2'); bx(.62, 1.45, 2.15, TIP, TIP+1.0, 'copper'); bx(.95, 2.5, 2.8, -16.2, -9.4, 'shell3'); bx(.8, 1.0, 1.3, -18.4, -8.8, 'frame2')
    for z in (-16.6, -14.2, -11.8): bx(1.24, 1.16, 2.62, z-.28, z+.28, 'copper2')
    for x in (-1, 1): lo, hi = Y(1.7, 1.95); m.box(lit, (x*1.12, lo, -16.1), (x*1.18, hi, -12.4), 'glow')
    lo, hi = Y(.92, 1.02); m.box(lit, (-.3, lo, TIP+1.2), (.3, hi, -8.9), 'glow')

ARCS, WHITE_ARCS = 18, 28
def arcs(m, kind='arc', count=ARCS, mats=('red', 'red_ray'), seed=12, off=10, big=1):
    """Jagged bolts that jump off the rifle and the orb while it is overcharged, hidden at rest like the rest of the warning."""
    rng = np.random.default_rng(seed); names = []; P = np.array([0, B, 1.])
    for i in range(count):
        n = f'{kind}_{i}_illuminated'; stepped(m, n, 'gun', P); names.append(n); s = 1 if i % 2 else -1; far = i % 3 == 2
        if far: way = rng.normal(0, 1, 3)+(0, 0, .5); way /= np.linalg.norm(way); at = ORB+way*off; size = 2.1*big       # off the orb, which is about this large by then
        else: way = np.array([s*rng.uniform(.6, 1), rng.uniform(-.7, 1), rng.uniform(-.8, .8)]); way /= np.linalg.norm(way); at = np.array([s*1.5, rng.uniform(6.5, 12), rng.uniform(-6, 10)]); size = big
        for k in range(7):          # out, and bent back at the end
            d = way*(1-.1*k)+rng.normal(0, .42, 3); d /= np.linalg.norm(d); L = rng.uniform(1.3, 2.6)*size; to = at+d*L; mid = (at+to)/2; x, y, z = d*(1, -1, 1); w = (.17-.015*k)*size
            rot = (math.degrees(math.asin(z)), 0, math.degrees(math.atan2(-x, y))); h = np.array([w, L/2+w*.7, w])*DOT; c = P+(mid-P)*DOT
            m.box(n, c-h, c+h, mats[k % 2], rot=rot, pivot=c); at = to
            if k in (2, 4):         # a side branch
                q = d+rng.normal(0, .9, 3); q /= np.linalg.norm(q); l = L*.8; c = P+(at+q*l/2-P)*DOT; x, y, z = q*(1, -1, 1); h = np.array([w*.7, l/2, w*.7])*DOT
                m.box(n, c-h, c+h, mats[1], rot=(math.degrees(math.asin(z)), 0, math.degrees(math.atan2(-x, y))), pivot=c)
    return names

LEGS = np.array([0, 5.55, -13.2]); FOLD = 89             # the bipod in front of the hand guard. Ssiar.LEGS turns the legs down by as much
LASER = np.array([0, 4.6, -10.4])                    # below the front of the hand guard
def guidance_laser():
    """A dish that watches over the storm orb, with the laser in its middle. Its top is y = 0."""
    m = Model('guidance_laser', dict(MATS), 512); b = 'laser'; m.bone(b); G = 'laser_illuminated'; m.bone(G, b); c = -1.35
    m.box(b, (-.7, -.4, -1.3), (.7, .1, 1.3), 'frame2'); m.box(b, (-.95, -2.0, -1.1), (.95, -.35, 1.5), 'shell'); m.box(b, (-1.02, -1.6, -.6), (1.02, -1.45, 1.2), 'copper2'); m.box(b, (-.7, -2.2, -.8), (.7, -1.95, 1.2), 'frame3')
    m.cyl(b, 0, c, 1.0, -1.9, -1.05, 'copper', 12); m.cyl(b, 0, c, .84, -1.98, -1.85, 'dark', 12); m.cyl(b, 0, c, .3, -2.5, -1.9, 'steel', 8); m.cyl(G, 0, c, .17, -2.56, -2.45, 'core', 8)
    for a in range(0, 360, 60): m.box(G, (-.07, c+.48, -2.0), (.07, c+.74, -1.95), 'glow', rot=(0, 0, a), pivot=(0, c, 0))
    both(m, G, .93, .99, (-1.2, -.3), (-.95, 1.1), 'glow'); m.bone('laser_beam', None, (0, c, -2.6)); return m

GRIP = np.array([0, 4.6, -6.6])                      # below the hand guard, between the laser and the hand stop
def surge_grip():
    """An angled fore grip made of capacitors: three glowing coils in a cage that feed the storm chamber. Its top is y = 0."""
    m = Model('surge_grip', dict(MATS), 512); b = 'grip'; m.bone(b); G = 'grip_illuminated'; m.bone(G, b)
    m.box(b, (-.75, -.35, -2.0), (.75, .1, 2.0), 'frame2'); m.box(b, (-1.0, -.75, -1.9), (1.0, -.3, 1.9), 'shell'); both(m, b, .95, 1.06, (-.65, -1.5), (-.45, 1.5), 'copper2')
    def column(bone, z, r, y0, y1, mat):
        h = r*math.tan(math.pi/8)
        for i in range(4): e = .004*i; m.box(bone, (-r, y0+e, z-h), (r, y1-e, z+h), mat, rot=(0, 45*i, 0), pivot=(0, 0, z))
    for z, y in ((-1.2, -3.4), (0, -2.9), (1.2, -2.4)):  # longer towards the front, like an angled grip
        column(b, z, .5, y, -.7, 'frame'); k = -.95
        while k-.3 > y+.2: column(G, z, .6, k-.28, k, 'glow'); column(b, z, .66, k-.5, k-.3, 'copper'); k -= .55
    bar(m, b, (-3.5, -1.55), (-2.35, 1.6), 1.5, .42, 'shell2'); bar(m, b, (-3.72, -1.6), (-2.57, 1.65), 1.2, .16, 'rubber')
    m.box(b, (-.7, -3.6, -2.0), (.7, -.5, -1.72), 'shell2'); m.box(G, (-.12, -3.0, -2.04), (.12, -.9, -1.98), 'core'); return m

def quiet_storm():
    """The silencer: a clamp that closes the fork, and an eight-sided barrel of coils in front of it that swallows the noise and feeds it back into the charge. Its origin is on the beam line at the tips of the tines."""
    m = Model('quiet_storm', dict(MATS), 512); b = 'muzzle'; m.bone(b); G = 'muzzle_illuminated'; m.bone(G, b); tube = lambda r, t, z0, z1, mat, n=8, bone=b: ring(m, bone, 0, 0, r, t, z0, z1, mat, n)
    for s in (-1, 1):                               # jaws around both tips
        lo, hi = sorted((s*1.2, s*2.55)); m.box(b, (-1.0, lo, -.5), (1.0, hi, 1.7), 'frame'); m.box(b, (-1.08, lo+.2, .2), (1.08, hi-.2, .55), 'copper2'); m.box(b, (-.7, min(s*2.45, s*2.75), -.3), (.7, max(s*2.45, s*2.75), 1.5), 'shell3')
        bar(m, b, (s*2.35, -.3), (s*1.6, -1.7), 1.3, .5, 'shell2')
        m.box(b, (s*.78, -1.4, -.7), (s*1.3, 1.4, .1), 'frame3')
    tube(1.75, .45, -1.5, -.6, 'shell'); tube(1.62, .3, -8.4, -1.4, 'frame', 8); tube(1.86, .3, -1.9, -1.5, 'copper')
    for i in range(4):                              # coils with the charge showing between them
        z = -2.6-i*1.35; tube(1.7, .12, z-.38, z+.12, 'glow', 8, G); tube(1.88, .34, z-.86, z-.38, 'copper' if i % 2 else 'copper2')
    for a in range(45, 360, 90): m.box(b, (-.42, 1.72, -7.6), (.42, 2.08, -1.7), 'shell', rot=(0, 0, a), pivot=(0, 0, 0)); m.box(b, (-.3, 2.02, -7.0), (.3, 2.16, -2.3), 'shell3', rot=(0, 0, a), pivot=(0, 0, 0))
    tube(1.95, .7, -8.5, -7.6, 'shell'); tube(1.6, .5, -8.9, -8.4, 'copper'); tube(1.12, .2, -8.95, -8.3, 'dark', 8); tube(.98, .08, -8.86, -8.7, 'core', 8, G)
    m.bone('muzzle_flash', None, (0, 0, -9.4)); return m

SY = 2.35                                           # line of sight of the scope over the rail, as on the M150's, so that the eye comes to the same place
def storm_scope():
    """1-96x scope with thermal, a range finder and a fire control computer. Eight-sided shell plates on a hollow tube, a short fork in front like the rifle's own, a coil around the middle.
    The origin sits on top of the rail. Nothing may stand in the line of sight, so everything keeps the tube of the M150's scope free."""
    M = dict(MATS); M['lens'] = dict(c=(34, 78, 150), n=.05, edge=.3); M['line'] = dict(c=(40, 170, 255), n=0, edge=0); M['back'] = dict(c=(6, 10, 18), n=0, edge=0); M['label'] = dict(art=text_art('1-96X', (168, 206, 240), FRAME))
    m = Model('storm_scope', M, 512); b = 'scope_body'; m.bone(b, None, (0, 0, 0)); G = 'scope_illuminated'; m.bone(G, b)
    tube = lambda r, t, z0, z1, mat, n=8, bone=b: ring(m, bone, 0, SY, r, t, z0, z1, mat, n)
    tube(1.04, .18, -4.4, 3.0, 'frame', 16); tube(1.22, .26, 2.9, 5.0, 'shell'); tube(1.3, .2, 3.5, 4.3, 'copper2'); tube(1.26, .18, 4.9, 5.5, 'rubber', 16)
    tube(1.3, .3, -5.2, -4.2, 'frame3'); tube(1.52, .28, -8.0, -5.0, 'shell'); tube(1.6, .24, -5.6, -5.2, 'copper'); tube(1.56, .2, -8.4, -7.9, 'copper2'); m.cyl(b, 0, SY, 1.26, -7.75, -7.7, 'lens', 16)
    for s in (-1, 1):                               # the fork
        lo, hi = sorted((SY+s*1.35, SY+s*1.85)); m.box(b, (-.6, lo, -9.6), (.6, hi, -5.8), 'shell2'); m.box(b, (-.42, lo+.06, -10.1), (.42, hi-.06, -9.5), 'copper')
        m.box(G, (-.14, min(SY+s*1.84, SY+s*1.88), -9.2), (.14, max(SY+s*1.84, SY+s*1.88), -6.2), 'glow')
    for z in (-3.7, -2.9, .9, 1.7): tube(1.14, .14, z, z+.34, 'copper', 16)                                    # the coil, with its charge showing in between
    for z in (-3.3, 1.3): tube(1.1, .1, z, z+.36, 'glow', 16, G)
    for z in (-3.4, 1.1): m.box(b, (-.7, 0, z), (.7, SY-.95, z+1.1), 'frame'); m.box(b, (-.72, -.42, z-.1), (.72, .08, z+1.2), 'frame2'); m.box(b, (-1.05, -.3, z+.3), (-.62, .1, z+.8), 'copper')
    m.box(b, (-.7, SY+.85, -2.2), (.7, SY+1.45, .5), 'shell'); m.box(b, (-.5, SY+1.4, -1.9), (.5, SY+1.6, .2), 'frame2'); m.box(G, (-.32, SY+1.58, -1.6), (.32, SY+1.64, -.1), 'glow')
    # the fire control computer on the left, with a window in front and a screen for the shooter; a cooling block on the right
    m.box(b, (1.0, SY-.95, -5.6), (2.3, SY+1.0, .4), 'frame'); m.box(b, (1.1, SY+.95, -5.2), (2.2, SY+1.12, 0), 'shell3'); m.box(b, (2.25, SY-.75, -5.2), (2.4, SY+.8, 0), 'shell'); m.box(b, (2.39, SY-.32, -4.6), (2.42, SY+.42, -.6), 'frame', faces={'west': 'label', 'east': 'label'})
    m.box(b, (1.2, SY-.7, -5.72), (2.1, SY+.75, -5.55), 'copper2'); m.box(b, (1.32, SY-.55, -5.76), (1.98, SY+.6, -5.7), 'lens'); m.box(b, (1.15, SY-.75, .35), (2.15, SY+.75, .5), 'frame2'); m.box(G, (1.28, SY-.6, .46), (2.02, SY+.6, .53), 'glow')
    for i in range(3): m.box(G, (1.38, SY-.4+i*.36, .5), (1.62+.14*i, SY-.28+i*.36, .55), 'core')
    m.box(b, (-1.7, SY-.6, -2.4), (-.95, SY+.6, .6), 'frame3')
    for i in range(5): m.box(b, (-1.86, SY-.66, -2.3+i*.6), (-1.0, SY+.66, -2.02+i*.6), 'shell2')
    m.bone('ocular_ring', None, (0, SY, 5))
    for i in range(16): m.box('ocular_ring', (-.21, SY+.86, 5.3), (.21, SY+1.1, 5.55), 'frame2', rot=(0, 0, 22.5*i), pivot=(0, SY, 0))
    m.bone('ocular', None, (0, SY, 5.1)); m.cyl('ocular', 0, SY, .92, 5.08, 5.1, 'dark', 16, jitter=0)
    # ---- reticle, far out so that it lies over the target. e: half height of the visible circle there. Every line has a dark edge, as blue alone gets lost before the sky
    D = -45.0; e = 9.0; m.bone('division', None, (0, SY, D)); m.bone('posts', 'division', (0, SY, D)); d = 'division_illuminated'; m.bone(d, 'division', (0, SY, D)); flat = ('east', 'west', 'up', 'down', 'north')      # drawn in this order
    def line(x0, y0, x1, y1, rot=0, edge=.022):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); k = dict(rot=(0, 0, rot), pivot=(0, SY, D)) if rot else {}
        m.box('posts', (x0-edge, SY+y0-edge, D-.03), (x1+edge, SY+y1+edge, D-.02), 'back', skip=flat, **k); m.box(d, (x0, SY+y0, D), (x1, SY+y1, D+.01), 'line', skip=flat, **k)
    t = .022; line(-.03, -.03, .03, .03)
    for g in (0, 90, 180): line(.45, -t, 3.0, t, g)                                                              # open at the top, like the fork
    for s in (-1, 1): line(s*.3, .5, s*.3+t*2, 1.9); line(s*.3, .5, s*.14, .5+t*2)
    for i in range(1, 5):
        h = .26 if i % 2 == 0 else .13; k = .45+i*.62
        for g in (0, 90, 180): line(k-t, -h, k+t, h, g)
    for g in range(0, 360, 90):                     # a broken ring
        for j in range(-3, 4): line(3.6-t, -.24, 3.6+t, .24, g+45+j*7.4)
    for s in (0, 180): line(5.4, -.08, 8.6, .08, s)
    for n, x_, y_ in (('zoom_text_show_pos', -.7, 5.0), ('rangefinder_text_show_pos', .7, 5.0), ('vision_text_show_pos', -.7, -4.6), ('ammo_text_show_pos', .7, -4.6), ('fire_text_show_pos', 0, -6.1), ('rangefinder_impact_prediction_pos', 0, 0)): m.bone(n, 'division', (x_, SY+y_, D+.2))
    m.bone('scope_view', None, (0, SY, 11.4)); return m

def ssiar():
    m = Gun('ssiar', dict(MATS), 2048); m.bone('root', None, (0, 7, 1)); m.bone('gun', 'root', (0, 7, 1)); b = 'body'; m.bone(b, 'gun', (0, B, 0)); G = 'body_illuminated'; m.bone(G, b, (0, B, 0))
    # ---- fork
    for n, s in (('tine_top', 1), ('tine_low', -1)): m.bone(n, 'gun', (0, B+s*1.8, -8.8)); m.bone(n+'_illuminated', n, (0, B, -8.8)); tine(m, n, n+'_illuminated', s)
    m.box(b, (-1.55, 6.3, -9.2), (1.55, 12.6, -6.2), 'frame'); m.box(b, (-1.7, 6.7, -8.7), (1.7, 12.25, -7.9), 'frame3'); m.cyl(b, 0, B, .95, -10.0, -9.1, 'copper', 12); m.cyl(b, 0, B, .55, -10.3, -9.9, 'frame2', 8); m.cyl(G, 0, B, .3, -10.4, -10.25, 'core', 8)
    # ---- storm chamber: open cage with the rotor turning inside
    z0, z1 = CH
    m.box(b, (-1.5, 11.45, z0-.1), (1.5, 12.7, z1+.1), 'frame'); m.box(b, (-1.5, 6.4, z0-.1), (1.5, 7.7, z1+.1), 'frame'); m.box(b, (-.12, 7.6, z0), (.12, 11.5, z1), 'dark')
    for z in (-4.9, -3.4, -1.9): both(m, b, 1.42, 1.66, (7.4, z-.16), (11.8, z+.16), 'shell2'); both(m, b, 1.6, 1.78, (11.2, z-.24), (11.9, z+.24), 'copper'); both(m, b, 1.6, 1.78, (7.3, z-.24), (8.0, z+.24), 'copper')
    ring(m, b, 0, B, 1.62, .3, z0-.05, z0+.45, 'copper2', 12); ring(m, b, 0, B, 1.62, .3, z1-.45, z1+.05, 'copper2', 12)
    m.bone('rotor', 'gun', (0, B, -3.4)); r = 'rotor_illuminated'; m.bone(r, 'rotor', (0, B, -3.4)); m.cyl(r, 0, B, .42, z0+.2, z1-.2, 'core', 8)
    for g in range(0, 360, 60):
        for k in range(4): m.box(r, (-.13, B+.4, z0+.6+k*1.15), (.13, B+1.22, z0+1.35+k*1.15), 'glow', rot=(0, 0, g+k*15), pivot=(0, B, 0))
    # ---- lower front: hand guard under the chamber, sloping down to a pointed keel
    m.box(b, (-1.3, 5.0, -12.2), (1.3, 6.75, -1.2), 'shell'); chamfer(m, b, 1.2, 5.05, .7, -12.0, -1.4, 'shell2', -1); m.box(b, (-1.0, 4.55, -11.2), (1.0, 5.1, -2.2), 'frame'); m.box(b, (-1.1, 5.3, -12.7), (1.1, 6.5, -12.1), 'copper2')
    for i in range(7): m.box(b, (-1.38, 5.35, -10.9+i*1.15), (1.38, 6.3, -10.4+i*1.15), 'frame2')
    m.box(b, (-1.35, 6.6, -12.0), (1.35, 7.1, -8.8), 'frame2')
    bar(m, b, (4.8, -3.3), (2.7, -3.9), 1.3, .8, 'frame'); m.box(b, (-.8, 2.55, -4.5), (.8, 3.1, -3.2), 'frame3')          # hand stop
    # ---- middle: grip, guard, trigger
    m.box(b, (-1.4, 6.2, -1.0), (1.4, 7.9, 5.2), 'frame'); m.box(b, (-1.55, 7.6, -.8), (1.55, 11.6, 4.6), 'shell'); chamfer(m, b, 1.35, 11.75, .8, -.7, 4.5, 'shell3'); m.box(b, (-1.2, 11.5, -.8), (1.2, 12.5, 9.2), 'shell')
    bar(m, b, (6.6, 2.2), (.9, 3.9), 1.55, 1.95, 'frame2'); bar(m, b, (5.9, 2.4), (1.4, 3.75), 1.74, 1.35, 'rubber'); m.box(b, (-.9, .55, 2.95), (.9, 1.15, 5.0), 'copper2', rot=(-14, 0, 0), pivot=(0, .8, 4))
    m.box(b, (-.5, 3.7, -1.6), (.5, 4.15, 2.0), 'frame3'); bar(m, b, (4.0, -1.5), (6.4, -2.0), 1.0, .4, 'frame3')
    m.bone('trigger', 'gun', (0, 6.2, .5)); bar(m, 'trigger', (6.3, .5), (5.4, .2), .46, .32, 'copper'); bar(m, 'trigger', (5.4, .2), (4.75, .45), .46, .28, 'copper')
    # ---- stock: a deep shell that swallows the cell
    m.box(b, (-1.5, 7.2, 4.4), (1.5, 11.6, REAR-.5), 'shell'); chamfer(m, b, 1.3, 11.7, .8, 4.5, REAR-.7, 'shell3'); m.box(b, (-1.2, 11.5, 9.0), (1.2, 12.05, REAR-.6), 'shell')
    bar(m, b, (7.4, 9.4), (3.2, 10.6), 2.4, 1.6, 'shell'); bar(m, b, (6.9, 9.0), (3.9, 9.85), 2.0, 1.0, 'frame'); m.box(b, (-1.28, 5.2, 9.6), (1.28, 7.4, REAR-.7), 'shell2')
    m.box(b, (-1.35, 3.0, REAR-.8), (1.35, 11.8, REAR-.1), 'frame'); m.box(b, (-1.25, 2.8, REAR-.15), (1.25, 11.9, REAR+.4), 'rubber')
    for i in range(6): m.box(b, (-1.29, 3.4+i*1.4, REAR+.38), (1.29, 4.1+i*1.4, REAR+.52), 'frame2')
    m.box(b, (-1.3, 5.9, 4.7), (1.3, 7.4, 5.3), 'frame2', rot=(LEAN, 0, 0), pivot=(0, 6.6, 6.9)); m.box(b, (-1.3, 5.9, 8.5), (1.3, 7.4, 9.1), 'frame2', rot=(LEAN, 0, 0), pivot=(0, 6.6, 6.9)); both(m, b, 1.1, 1.36, (5.9, 4.7), (7.4, 9.1), 'frame2', rot=(LEAN, 0, 0), pivot=(0, 6.6, 6.9))
    # side details: name plate, bars that glow, vents
    for s in (-1, 1): m.box(b, (s*1.5, 9.0, 5.4), (s*1.56, 10.6, 9.8), 'shell', faces={'east': 'logo', 'west': 'logo'})
    both(m, b, 1.52, 1.62, (8.0, .0), (8.5, 10.4), 'frame'); both(m, G, 1.6, 1.66, (8.15, .3), (8.35, 4.0), 'glow'); both(m, G, .98, 1.06, (12.3, 5.7), (12.5, 9.1), 'glow'); both(m, G, .78, .86, (12.62, -7.2), (12.8, 5.2), 'glow'); m.box(G, (-.5, 12.05, 9.6), (.5, 12.11, 11.0), 'glow')
    for i in range(4): both(m, b, 1.52, 1.6, (9.2, .1+i*1.05), (11.0, .55+i*1.05), 'frame2')
    # housing of the counter that faces the shooter
    both(m, b, 1.5, 1.62, (9.2, 10.4), (10.6, 11.0), 'copper2'); m.box(b, (-1.0, 12.0, 5.4), (1.0, 12.9, 9.4), 'frame'); m.box(b, (-.85, 12.2, 9.35), (.85, 12.85, 9.5), 'dark')
    # ---- the cell
    m.bone('cell', 'gun', CELL, (LEAN, 0, 0)); cell(m, 'cell', CELL)
    for n in CORES: core(m, n, 'cell')
    # ---- bipod: modelled straight down, its rest rotation folds it forward under the fork
    x_, y, z = LEGS; p = 'bipod'; m.bone(p, 'gun', LEGS); m.box(p, (-.75, y-.35, z-.45), (.75, 6.75, z+.7), 'frame'); m.box(p, (-.6, 6.1, z-.75), (.6, 6.6, z-.4), 'frame3'); m.box(p, (-1.3, y-.2, z-.2), (1.3, y+.2, z+.2), 'copper')
    for n, s in (('l', 1), ('r', -1)):
        X = s*.98; L = f'leg_{n}'; m.bone(L, p, (X, y, z), (-FOLD, 0, 0)); g = f'{L}_illuminated'; m.bone(g, L, (X, y, z)); c = lambda w, y0, y1, d, mat, bone=L: m.box(bone, (X-w, y-y1, z-d), (X+w, y-y0, z+d), mat)
        c(.24, -.35, 1.2, .38, 'frame3'); c(.2, 1.1, 4.4, .32, 'shell'); c(.25, 1.0, 1.25, .37, 'copper2'); c(.25, 4.15, 4.5, .37, 'copper'); c(.13, 4.4, 6.6, .22, 'steel'); c(.26, 6.5, 7.15, .42, 'rubber'); c(.215, 1.6, 3.8, .07, 'glow', g)
    m.bone('stock_pos', 'gun', STOCK); m.bone('laser_pos', 'gun', LASER); m.bone('grip_pos', 'gun', GRIP)
    # ---- rail and sights
    m.box(b, (-.8, 12.4, -7.6), (.8, TOP-.3, 5.6), 'frame'); rail(m, b, TOP, -7.4, 5.4)
    y = TOP; i_ = 'sight'; m.bone(i_, 'gun', (0, y, 0)); m.box(i_, (-.5, y-.1, 3.9), (.5, y+.25, 4.8), 'frame2'); m.box(i_, (-.5, y-.1, -7.2), (.5, y+.25, -6.3), 'frame2')
    for s in (-1, 1): m.box(i_, (s*.34, y+.2, 4.2), (s*.56, y+1.5, 4.5), 'frame2'); m.box(i_, (s*.5, y+.2, -6.9), (s*.66, y+1.35, -6.6), 'frame2', rot=(0, 0, s*8), pivot=(s*.58, y+.2, 0))
    m.box(i_, (-.56, y+.2, 4.2), (.56, y+.6, 4.5), 'frame2'); m.bone('sight_illuminated', i_, (0, y, 0)); m.box('sight_illuminated', (-.06, y+.2, -6.8), (.06, y+1.08, -6.68), 'glow'); both(m, 'sight_illuminated', .4, .5, (y+.95, 4.5), (y+1.08, 4.52), 'glow')
    # ---- the charged shot. At rest it is a speck inside the emitter, so that nothing has to hide it in third person; the animation brings it to the tips and makes it 1/SPECK times as large
    o = 'orb_illuminated'; stepped(m, o, 'gun', NEST); k = SPECK
    for g in ((0, 0, 0), (45, 0, 0), (0, 45, 0), (0, 0, 45)): m.box(o, NEST-k, NEST+k, 'core', rot=g, pivot=NEST)
    for g in ((20, 0, 30), (70, 0, 100), (110, 40, 60), (150, 10, 10), (40, 0, 150)): m.box(o, NEST-np.array([.09, 2.1, .09])*k, NEST+np.array([.09, 2.1, .09])*k, 'glow', rot=g, pivot=NEST)
    for o, mat, ray in (('orb_red_illuminated', 'red_core', 'red_ray'), ('orb_white_illuminated', 'white_ray', 'white'), *((f'orb_shade_{i}_illuminated', f'shade_core_{i}', f'shade_ray_{i}') for i in range(SHADES))):
        stepped(m, o, 'gun', NEST)
        for g in ((0, 0, 0), (45, 0, 0), (0, 45, 0), (0, 0, 45)): m.box(o, NEST-k, NEST+k, mat, rot=g, pivot=NEST)
        for g in ((20, 0, 30), (70, 0, 100), (110, 40, 60), (150, 10, 10), (40, 0, 150), (80, 20, 20), (10, 60, 75)): m.box(o, NEST-np.array([.07, 1.9, .07])*k, NEST+np.array([.07, 1.9, .07])*k, ray, rot=g, pivot=NEST)
    m.alarm = {**alarm(m), 'arc': arcs(m), 'warc': arcs(m, 'warc', WHITE_ARCS, ('white', 'white_ray'), 31, 12, 1.5)}
    m.bone('scope_pos', 'gun', (0, TOP, .4)); m.bone('muzzle_pos', 'gun', (0, B, TIP)); m.bone('muzzle_flash', 'gun', (0, B, TIP-.8)); m.bone('ammo_text', 'gun', (0, 12.5, 9.52))
    m.bone('lefthand', 'root', (-6, 19, 0)); m.bone('lefthand_pos', 'lefthand', (0, 8, 0)); m.bone('righthand', 'root', (6, 19, 0)); m.bone('righthand_pos', 'righthand', (0, 8, 0)); m.bone('constraint', 'root', (0, 9.6, -2))
    m.bone('positioning'); m.bone('fixed', 'positioning', (1.0, 7.0, -4.0), (0, 90, 0)); m.bone('ground', 'positioning', (0, 3.4, -3)); m.bone('thirdperson_hand', 'positioning', (0, 3.6, 3.2))
    m.bone('view'); m.bone('iron_view', 'view', (0, TOP+1.02, 16)); m.bone('idle_view', 'view', IDLE)
    for n, p_, ro in (('refit_view', (38, 7, -4), (0,89.9,0)), ('refit_scope_view', (13,19,13), (0,40,0)), ('refit_muzzle_view', (24,10,-20), (0,90,0)), ('refit_extended_mag_view', (17,3.5,2), (-8,65,0)), ('refit_stock_view', (18,10,18), (8,60,0)), ('refit_laser_view', (15,3,-17), (-6,120,0)), ('refit_grip_view', (17,1,-13), (-8,110,0))): m.bone(n, 'view', p_, ro)
    m.bone('camera', None, IDLE); return m

if __name__ == '__main__':
    import os; os.makedirs('out', exist_ok=True); m = ssiar(); m.save('out/ssiar.geo.json', 'out/ssiar.png'); print(sum(len(b['cubes']) for b in m.bones.values()), 'cubes, atlas row', m.atlas.y, 'of', m.atlas.size)
    from view import Scene
    S = Scene('out/ssiar.geo.json', 'out/ssiar.png'); bg = (120,130,150); on = lambda n: not n.startswith('orb')
    J = [dict(eye=((0, 7, -4), (0, s*90, 0)), size=(1000, 480), ortho=25) for s in (1, -1)]+[dict(eye=((20, 17, -28), (14, 142, 0)), size=(1000, 560)), dict(eye=((14, 20, 22), (25, 33, 0)), size=(1000, 560))]
    o = Image.new('RGB', (2000, 1040))
    for k, p in zip(J, ((0, 0), (1000, 0), (0, 480), (1000, 480))): o.paste(S.render([], hands=False, bg=bg, only=on, **k), p)
    o.save('out/sheet.png')
