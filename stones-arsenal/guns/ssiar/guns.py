"""The SSIAR, Stone's Standard Issue Automatic Rifle: an energy rifle of our own design.
A bullpup of ivory shell plates on a plum frame. Two flat tines stand at the front like a tuning fork with a violet beam line between them,
a storm chamber with a spinning rotor sits in the open middle, and the cell goes into the stock behind the grip.
One unit is about 26 mm. -z is forward, +x is the shooter's left."""
import math, numpy as np
from geo import *

FONT.update({k: v for k, v in {'S': '011100010001110', '0': '111101101101111'}.items() if k not in FONT})
IVORY, PLUM = (222, 214, 196), (58, 48, 72)
MATS = {
 'ivory': dict(c=IVORY, n=.018, edge=.1), 'ivory2': dict(c=(198,188,168), n=.022, edge=.12), 'ivory3': dict(c=(238,232,218), n=.014, edge=.08),
 'plum': dict(c=PLUM, n=.035, edge=.2), 'plum2': dict(c=(42,35,53), n=.04, edge=.22), 'plum3': dict(c=(84,70,104), n=.03, edge=.18), 'dark': dict(c=(15,12,20), n=.05, edge=0), 'rubber': dict(c=(30,27,36), n=.07, edge=.14),
 'steel': dict(c=(128,126,140), n=.02, brush=.03, edge=.16), 'copper': dict(c=(202,122,74), n=.025, brush=.03, edge=.16), 'copper2': dict(c=(160,92,56), n=.03, brush=.03, edge=.16),
 'glow': dict(c=(206,112,255), n=.04, edge=0), 'core': dict(c=(244,218,255), n=.02, edge=0), 'dim': dict(c=(96,58,128), n=.05, edge=.1),
 'logo': dict(art=text_art('SSIAR', PLUM, IVORY)),
}
B = 9.6                                             # beam line
TIP = -20.5                                         # ends of the tines
REAR = 12.0
TOP = 13.35                                         # top of the rail
CH = (-6.2, -.6)                                    # storm chamber, front and rear
CELL = np.array([0, 6.6, 6.9]); LEAN = 12           # mouth of the cell well; the cell leans back this much
ORB = np.array([0, B, TIP-1.9])
NEST, SPECK = np.array([0, B, -9.5]), .1             # where the orb waits, and its size there
IDLE = (6.0, 17.2, 17.5)

def bar(m, bone, a, b, w, t, mat, cap=.05, x=0):
    (y0, z0), (y1, z1) = a, b; L = math.hypot(y1-y0, z1-z0); g = math.degrees(math.atan2(z1-z0, y0-y1)); cy, cz = (y0+y1)/2, (z0+z1)/2
    m.box(bone, (x-w/2, cy-L/2-cap, cz-t/2), (x+w/2, cy+L/2+cap, cz+t/2), mat, rot=(g, 0, 0), pivot=(x, cy, cz))
def ring(m, b, cx, cy, r, t, z0, z1, mat, n=12):
    h = r*math.tan(math.pi/n)+.01
    for i in range(n): m.box(b, (cx-h, cy+r-t, z0), (cx+h, cy+r, z1), mat, rot=(0, 0, 360/n*i), pivot=(cx, cy, 0))
def rail(m, b, y, z0, z1, w=.62, mat='plum2', pitch=.55):
    m.box(b, (-w+.12, y-.45, z0), (w-.12, y-.2, z1), mat); z = z0+.04
    while z+.3 <= z1: m.box(b, (-w, y-.24, z), (w, y, z+.3), mat); z += pitch
def both(m, bone, x0, x1, lo, hi, mat, **k):
    for s in (-1, 1): m.box(bone, (s*x0, *lo), (s*x1, *hi), mat, **k)
def chamfer(m, bone, x, y, w, z0, z1, mat, up=1):
    for s in (-1, 1): m.box(bone, (s*x-w/2, y-.09, z0), (s*x+w/2, y+.09, z1), mat, rot=(0, 0, -s*45*up), pivot=(s*x, y, 0))

def cell(m, b, lit, o):
    """A power cell, top at o, standing upright: three glass columns in a copper-capped cage."""
    x, y, z = o
    m.box(b, (x-.85, y-.5, z-1.5), (x+.85, y+.3, z+1.5), 'plum2'); m.box(b, (x-.6, y+.28, z-1.1), (x+.6, y+.5, z+1.1), 'copper')
    m.box(b, (x-1.0, y-5.6, z-1.7), (x+1.0, y-4.6, z+1.7), 'ivory'); m.box(b, (x-.85, y-5.85, z-1.5), (x+.85, y-5.55, z+1.5), 'plum3'); m.box(b, (x-1.06, y-4.85, z-1.76), (x+1.06, y-4.6, z+1.76), 'copper2')
    m.box(b, (x-.22, y-4.7, z-1.4), (x+.22, y-.4, z+1.4), 'plum2')
    for dz in (-1.62, 1.36): m.box(b, (x-.8, y-4.7, z+dz), (x+.8, y-.4, z+dz+.26), 'plum')
    for dz in (-.88, 0, .88): m.box(lit, (x-.62, y-4.6, z+dz-.3), (x+.62, y-.5, z+dz+.3), 'glow'); m.box(lit, (x-.66, y-4.5, z+dz-.1), (x+.66, y-.6, z+dz+.1), 'core')
    for dy in (-1.8, -3.2): m.box(b, (x-.74, y+dy-.14, z-1.6), (x+.74, y+dy+.14, z+1.6), 'copper2')

def tine(m, b, lit, s):
    """One prong of the fork, s = 1 above and -1 below the beam line."""
    Y = lambda a, c: (B+min(s*a, s*c), B+max(s*a, s*c))
    def bx(x, y0, y1, z0, z1, mat): lo, hi = Y(y0, y1); m.box(b, (-x, lo, z0), (x, hi, z1), mat)
    bx(1.15, 1.25, 2.55, -17.4, -8.8, 'ivory'); bx(.9, 1.35, 2.35, TIP+.9, -17.2, 'ivory2'); bx(.62, 1.45, 2.15, TIP, TIP+1.0, 'copper'); bx(.95, 2.5, 2.8, -16.2, -9.4, 'ivory3'); bx(.8, 1.0, 1.3, -18.4, -8.8, 'plum2')
    for z in (-16.6, -14.2, -11.8): bx(1.24, 1.16, 2.62, z-.28, z+.28, 'copper2')
    for x in (-1, 1): lo, hi = Y(1.7, 1.95); m.box(lit, (x*1.12, lo, -16.1), (x*1.18, hi, -12.4), 'glow')
    lo, hi = Y(.92, 1.02); m.box(lit, (-.3, lo, TIP+1.2), (.3, hi, -8.9), 'glow')

def ssiar():
    m = Model('ssiar', dict(MATS), 1024); m.bone('root', None, (0, 7, 1)); m.bone('gun', 'root', (0, 7, 1)); b = 'body'; m.bone(b, 'gun', (0, B, 0)); G = 'body_illuminated'; m.bone(G, b, (0, B, 0))
    # ---- fork
    for n, s in (('tine_top', 1), ('tine_low', -1)): m.bone(n, 'gun', (0, B+s*1.8, -8.8)); m.bone(n+'_illuminated', n, (0, B, -8.8)); tine(m, n, n+'_illuminated', s)
    m.box(b, (-1.55, 6.3, -9.2), (1.55, 12.6, -6.2), 'plum'); m.box(b, (-1.7, 6.7, -8.7), (1.7, 12.25, -7.9), 'plum3'); m.cyl(b, 0, B, .95, -10.0, -9.1, 'copper', 12); m.cyl(b, 0, B, .55, -10.3, -9.9, 'plum2', 8); m.cyl(G, 0, B, .3, -10.4, -10.25, 'core', 8)
    # ---- storm chamber: open cage with the rotor turning inside
    z0, z1 = CH
    m.box(b, (-1.5, 11.45, z0-.1), (1.5, 12.7, z1+.1), 'plum'); m.box(b, (-1.5, 6.4, z0-.1), (1.5, 7.7, z1+.1), 'plum'); m.box(b, (-.12, 7.6, z0), (.12, 11.5, z1), 'dark')
    for z in (-4.9, -3.4, -1.9): both(m, b, 1.42, 1.66, (7.4, z-.16), (11.8, z+.16), 'ivory2'); both(m, b, 1.6, 1.78, (11.2, z-.24), (11.9, z+.24), 'copper'); both(m, b, 1.6, 1.78, (7.3, z-.24), (8.0, z+.24), 'copper')
    ring(m, b, 0, B, 1.62, .3, z0-.05, z0+.45, 'copper2', 12); ring(m, b, 0, B, 1.62, .3, z1-.45, z1+.05, 'copper2', 12)
    m.bone('rotor', 'gun', (0, B, -3.4)); r = 'rotor_illuminated'; m.bone(r, 'rotor', (0, B, -3.4)); m.cyl(r, 0, B, .42, z0+.2, z1-.2, 'core', 8)
    for g in range(0, 360, 60):
        for k in range(4): m.box(r, (-.13, B+.4, z0+.6+k*1.15), (.13, B+1.22, z0+1.35+k*1.15), 'glow', rot=(0, 0, g+k*15), pivot=(0, B, 0))
    # ---- lower front: hand guard under the chamber, sloping down to a pointed keel
    m.box(b, (-1.3, 5.0, -12.2), (1.3, 6.75, -1.2), 'ivory'); chamfer(m, b, 1.2, 5.05, .7, -12.0, -1.4, 'ivory2', -1); m.box(b, (-1.0, 4.55, -11.2), (1.0, 5.1, -2.2), 'plum'); m.box(b, (-1.1, 5.3, -12.7), (1.1, 6.5, -12.1), 'copper2')
    for i in range(7): m.box(b, (-1.38, 5.35, -10.9+i*1.15), (1.38, 6.3, -10.4+i*1.15), 'plum2')
    m.box(b, (-1.35, 6.6, -12.0), (1.35, 7.1, -8.8), 'plum2')
    bar(m, b, (4.8, -3.3), (2.7, -3.9), 1.3, .8, 'plum'); m.box(b, (-.8, 2.55, -4.5), (.8, 3.1, -3.2), 'plum3')          # hand stop
    # ---- middle: grip, guard, trigger
    m.box(b, (-1.4, 6.2, -1.0), (1.4, 7.9, 5.2), 'plum'); m.box(b, (-1.55, 7.6, -.8), (1.55, 11.6, 4.6), 'ivory'); chamfer(m, b, 1.35, 11.75, .8, -.7, 4.5, 'ivory3'); m.box(b, (-1.2, 11.5, -.8), (1.2, 12.5, 9.2), 'ivory')
    bar(m, b, (6.6, 2.2), (.9, 3.9), 1.55, 1.95, 'plum2'); bar(m, b, (5.9, 2.4), (1.4, 3.75), 1.74, 1.35, 'rubber'); m.box(b, (-.9, .55, 2.95), (.9, 1.15, 5.0), 'copper2', rot=(-14, 0, 0), pivot=(0, .8, 4))
    m.box(b, (-.5, 3.7, -1.6), (.5, 4.15, 2.0), 'plum3'); bar(m, b, (4.0, -1.5), (6.4, -2.0), 1.0, .4, 'plum3')
    m.bone('trigger', 'gun', (0, 6.2, .5)); bar(m, 'trigger', (6.3, .5), (5.4, .2), .46, .32, 'copper'); bar(m, 'trigger', (5.4, .2), (4.75, .45), .46, .28, 'copper')
    # ---- stock: a deep ivory shell that swallows the cell
    m.box(b, (-1.5, 7.2, 4.4), (1.5, 11.6, REAR-.5), 'ivory'); chamfer(m, b, 1.3, 11.7, .8, 4.5, REAR-.7, 'ivory3'); m.box(b, (-1.2, 11.5, 9.0), (1.2, 12.05, REAR-.6), 'ivory')
    bar(m, b, (7.4, 9.4), (3.2, 10.6), 2.4, 1.6, 'ivory'); bar(m, b, (6.9, 9.0), (3.9, 9.85), 2.0, 1.0, 'plum'); m.box(b, (-1.28, 5.2, 9.6), (1.28, 7.4, REAR-.7), 'ivory2')
    m.box(b, (-1.35, 3.0, REAR-.8), (1.35, 11.8, REAR-.1), 'plum'); m.box(b, (-1.25, 2.8, REAR-.15), (1.25, 11.9, REAR+.4), 'rubber')
    for i in range(6): m.box(b, (-1.29, 3.4+i*1.4, REAR+.38), (1.29, 4.1+i*1.4, REAR+.52), 'plum2')
    m.box(b, (-1.3, 5.9, 4.7), (1.3, 7.4, 5.3), 'plum2', rot=(LEAN, 0, 0), pivot=(0, 6.6, 6.9)); m.box(b, (-1.3, 5.9, 8.5), (1.3, 7.4, 9.1), 'plum2', rot=(LEAN, 0, 0), pivot=(0, 6.6, 6.9)); both(m, b, 1.1, 1.36, (5.9, 4.7), (7.4, 9.1), 'plum2', rot=(LEAN, 0, 0), pivot=(0, 6.6, 6.9))
    # side details: name plate, bars that glow, vents
    for s in (-1, 1): m.box(b, (s*1.5, 9.0, 5.4), (s*1.56, 10.6, 9.8), 'ivory', faces={'east': 'logo', 'west': 'logo'})
    both(m, b, 1.52, 1.62, (8.0, .0), (8.5, 10.4), 'plum'); both(m, G, 1.6, 1.66, (8.15, .3), (8.35, 4.0), 'glow'); both(m, G, .98, 1.06, (12.3, 5.7), (12.5, 9.1), 'glow'); both(m, G, .78, .86, (12.62, -7.2), (12.8, 5.2), 'glow'); m.box(G, (-.5, 12.05, 9.6), (.5, 12.11, 11.0), 'glow')
    for i in range(4): both(m, b, 1.52, 1.6, (9.2, .1+i*1.05), (11.0, .55+i*1.05), 'plum2')
    # housing of the counter that faces the shooter
    both(m, b, 1.5, 1.62, (9.2, 10.4), (10.6, 11.0), 'copper2'); m.box(b, (-1.0, 12.0, 5.4), (1.0, 12.9, 9.4), 'plum'); m.box(b, (-.85, 12.2, 9.35), (.85, 12.85, 9.5), 'dark')
    # ---- the cell
    m.bone('cell', 'gun', CELL, (LEAN, 0, 0)); m.bone('cell_illuminated', 'cell', CELL); cell(m, 'cell', 'cell_illuminated', CELL)
    # ---- rail and sights
    m.box(b, (-.8, 12.4, -7.6), (.8, TOP-.3, 5.6), 'plum'); rail(m, b, TOP, -7.4, 5.4)
    y = TOP; i_ = 'sight'; m.bone(i_, 'gun', (0, y, 0)); m.box(i_, (-.5, y-.1, 3.9), (.5, y+.25, 4.8), 'plum2'); m.box(i_, (-.5, y-.1, -7.2), (.5, y+.25, -6.3), 'plum2')
    for s in (-1, 1): m.box(i_, (s*.34, y+.2, 4.2), (s*.56, y+1.5, 4.5), 'plum2'); m.box(i_, (s*.5, y+.2, -6.9), (s*.66, y+1.35, -6.6), 'plum2', rot=(0, 0, s*8), pivot=(s*.58, y+.2, 0))
    m.box(i_, (-.56, y+.2, 4.2), (.56, y+.6, 4.5), 'plum2'); m.bone('sight_illuminated', i_, (0, y, 0)); m.box('sight_illuminated', (-.06, y+.2, -6.8), (.06, y+1.08, -6.68), 'glow'); both(m, 'sight_illuminated', .4, .5, (y+.95, 4.5), (y+1.08, 4.52), 'glow')
    # ---- the charged shot. At rest it is a speck inside the emitter, so that nothing has to hide it in third person; the animation brings it to the tips and makes it 1/SPECK times as large
    o = 'orb_illuminated'; m.bone(o, 'gun', NEST); k = SPECK
    for g in ((0, 0, 0), (45, 0, 0), (0, 45, 0), (0, 0, 45)): m.box(o, NEST-k, NEST+k, 'core', rot=g, pivot=NEST)
    for g in ((20, 0, 30), (70, 0, 100), (110, 40, 60), (150, 10, 10), (40, 0, 150)): m.box(o, NEST-np.array([.09, 2.1, .09])*k, NEST+np.array([.09, 2.1, .09])*k, 'glow', rot=g, pivot=NEST)
    m.bone('scope_pos', 'gun', (0, TOP, .4)); m.bone('muzzle_pos', 'gun', (0, B, TIP)); m.bone('muzzle_flash', 'gun', (0, B, TIP-.8)); m.bone('ammo_text', 'gun', (0, 12.32, 9.52))
    m.bone('lefthand', 'root', (-6, 19, 0)); m.bone('lefthand_pos', 'lefthand', (0, 8, 0)); m.bone('righthand', 'root', (6, 19, 0)); m.bone('righthand_pos', 'righthand', (0, 8, 0)); m.bone('constraint', 'root', (0, 9.6, -2))
    m.bone('positioning'); m.bone('fixed', 'positioning', (1.0, 7.0, -4.0), (0, 90, 0)); m.bone('ground', 'positioning', (0, 3.4, -3)); m.bone('thirdperson_hand', 'positioning', (0, 3.6, 3.2))
    m.bone('view'); m.bone('iron_view', 'view', (0, TOP+1.02, 16)); m.bone('idle_view', 'view', IDLE)
    for n, p_, ro in (('refit_view', (38, 7, -4), (0,89.9,0)), ('refit_scope_view', (13,19,13), (0,40,0)), ('refit_muzzle_view', (24,10,-20), (0,90,0))): m.bone(n, 'view', p_, ro)
    m.bone('camera', None, IDLE); return m

if __name__ == '__main__':
    import os; os.makedirs('out', exist_ok=True); m = ssiar(); m.save('out/ssiar.geo.json', 'out/ssiar.png'); print(sum(len(b['cubes']) for b in m.bones.values()), 'cubes, atlas row', m.atlas.y, 'of', m.atlas.size)
    from view import Scene
    S = Scene('out/ssiar.geo.json', 'out/ssiar.png'); bg = (120,130,150); on = lambda n: not n.startswith('orb')
    J = [dict(eye=((0, 7, -4), (0, s*90, 0)), size=(1000, 480), ortho=25) for s in (1, -1)]+[dict(eye=((20, 17, -28), (14, 142, 0)), size=(1000, 560)), dict(eye=((14, 20, 22), (25, 33, 0)), size=(1000, 560))]
    o = Image.new('RGB', (2000, 1040))
    for k, p in zip(J, ((0, 0), (1000, 0), (0, 480), (1000, 480))): o.paste(S.render([], hands=False, bg=bg, only=on, **k), p)
    o.save('out/sheet.png')
