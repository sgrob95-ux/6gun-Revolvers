"""Winchester 1887, cut down to an 18 inch barrel and a pistol stock. One unit is about 26 mm. -z is forward, +x is the shooter's left."""
import math, numpy as np
from geo import *

MATS = {
 'blue': dict(c=(50,54,66), n=.03, edge=.2, brush=.02), 'blued': dict(c=(37,40,49), n=.03, edge=.2), 'case': dict(c=(110,110,116), n=.03, edge=.05, case=1, world=1),
 'steel': dict(c=(146,149,155), n=.015, brush=.03, edge=.16), 'steel2': dict(c=(108,111,118), n=.02, brush=.03, edge=.14), 'dark': dict(c=(15,15,17), n=.05, edge=0),
 'wood': dict(c=(122,68,35), n=.03, along=.16, edge=0), 'woodx': dict(c=(122,68,35), n=.03, grain=.16, edge=.05, world=1), 'woodend': dict(c=(150,98,58), n=.05, grain=.1, edge=.05), 'brass': dict(c=(206,164,74), n=.03, edge=.15),
 'hull': dict(c=(168,30,28), n=.04, edge=.1), 'crimp': dict(c=(196,60,52), n=.05, edge=.2), 'roll': dict(art=text_art('MOD.1887', (30,32,40), (56,60,72))),
}
B, M = 11.0, 9.83                                   # barrel and magazine axes
P = np.array([0, 9.05, .55])                        # lever and breechblock pivot
H = np.array([0, 7.1, 4.0])                         # where the hand holds the lever loop: the gun spins about this point
HUMP, HR = (10.12, 1.72), 1.62                      # receiver hump: centre (y, z) and radius
SH = np.array([0, 11.0, -.35])                      # shell centre when chambered
SL, SR = 2.6, .4

def cylx(m, bone, x0, x1, y, z, r, mat, n=12, span=None):
    """n-gon prism across the gun."""
    t = r * math.tan(math.pi / n)
    for i in range(n // 2): j = .002*i; m.box(bone, (x0+j, y-r, z-t), (x1-j, y+r, z+t), mat, rot=(360/n*i, 0, 0), pivot=(0, y, z))
def bar(m, bone, a, b, w, t, mat, cap=.05, x=0):
    (y0, z0), (y1, z1) = a, b; L = math.hypot(y1-y0, z1-z0); g = math.degrees(math.atan2(z1-z0, y0-y1)); cy, cz = (y0+y1)/2, (z0+z1)/2
    m.box(bone, (x-w/2, cy-L/2-cap, cz-t/2), (x+w/2, cy+L/2+cap, cz+t/2), mat, rot=(g, 0, 0), pivot=(0, cy, cz))
def smooth(path, n):
    p = np.array(path, float); t = np.linspace(0, len(p)-1, n+1); i = np.minimum(t.astype(int), len(p)-2); u = (t-i)[:, None]
    a, b, c, d = p[np.maximum(i-1, 0)], p[i], p[i+1], p[np.minimum(i+2, len(p)-1)]
    return ((2*b) + (c-a)*u + (2*a-5*b+4*c-d)*u**2 + (3*b-a-3*c+d)*u**3) / 2
def shell(m, bone, c):
    x, y, z = c; a, b = z-SL/2, z+SL/2
    m.cyl(bone, x, y, SR*.96, a, b-.7, 'hull', 8); m.cyl(bone, x, y, SR*.7, a-.012, a+.02, 'crimp', 8); m.cyl(bone, x, y, SR, b-.72, b-.02, 'brass', 8)
    m.cyl(bone, x, y, SR*1.13, b-.1, b, 'brass', 8); m.cyl(bone, x, y, SR*.32, b, b+.008, 'steel2', 4)

def winchester():
    m = Model('m1887', dict(MATS), 1024)
    m.bone('root', None, (0, 8, 3)); m.bone('gun', 'root', H)
    for n in ('barrel', 'receiver', 'stock', 'forend'): m.bone(n, 'gun', (0, B, 0))
    b = 'barrel'; Z = -17.0
    m.cyl(b, 0, B, .60, -4.2, -2.1, 'blue', 16); m.cyl(b, 0, B, .54, -9.5, -4.15, 'blue', 16); m.cyl(b, 0, B, .50, Z, -9.45, 'blue', 16)
    m.cyl(b, 0, B, .505, Z-.015, Z+.12, 'steel2', 16); m.cyl(b, 0, B, .40, Z-.03, Z+.1, 'dark', 16)
    m.box(b, (.612, B-.2, -4.1), (.62, B+.2, -2.5), 'blue', faces={'west': 'roll', 'east': 'roll'})
    m.cyl(b, 0, M, .47, -15.6, -2.1, 'blued', 16); m.cyl(b, 0, M, .5, -15.75, -15.3, 'blue', 16); m.cyl(b, 0, M, .2, -15.82, -15.7, 'steel2', 8)
    m.box(b, (-.2, M+.35, -14.9), (.2, B-.35, -14.3), 'blue'); m.cyl(b, 0, M, .54, -14.85, -14.35, 'blue', 16); m.cyl(b, 0, B, .56, -14.85, -14.35, 'blue', 16)
    m.box(b, (-.07, B+.44, -16.8), (.07, B+1.0, -16.2), 'blue'); m.cyl(b, 0, B+1.08, .12, -16.66, -16.4, 'brass', 8)
    # split forend: a walnut panel on each side, tube showing underneath
    f = 'forend'
    for s in (-1, 1):
        x = lambda a, b_: (min(s*a, s*b_), max(s*a, s*b_))
        for (x0, x1, y0, y1, z0, z1) in ((.42, .84, 9.55, 10.95, -10.4, -2.55), (.40, .96, 9.75, 10.72, -10.0, -2.7), (.3, .66, 9.36, 9.8, -10.2, -2.6)):
            a, c = x(x0, x1); m.box(f, (a, y0, z0), (c, y1, z1), 'woodx')
        a, c = x(.9, .985); m.box(f, (a, 10.12, -6.6), (c, 10.36, -6.36), 'steel2')
    # receiver: two side plates with a rounded hump, breech open on top between them
    r = 'receiver'; cy, cz = HUMP
    for s in (-1, 1):
        a, c = min(s*.44, s*.74), max(s*.44, s*.74)
        m.box(r, (a, 8.62, -2.3), (c, 11.62, 1.75), 'case'); m.box(r, (a+.004, 8.42, -1.3), (c-.004, 9.4, 3.1), 'case'); cylx(m, r, a+.008, c-.008, cy, cz, HR, 'case', 20)
        for y, z in ((9.0, -1.8), (9.05, .55), (8.85, 2.6), (10.9, -1.8)): m.box(r, (s*.74, y-.13, z-.13), (s*.77, y+.13, z+.13), 'steel2')
        m.box(r, (s*.60, 11.55, -2.25), (s*.44, 11.72, 1.4), 'case')
    m.box(r, (-.45, 8.62, -2.29), (.45, 10.2, -1.5), 'case'); m.box(r, (-.45, 8.62, -1.6), (.45, 9.35, -.6), 'dark')
    m.box(r, (-.45, 10.2, -2.3), (.45, 11.6, -2.12), 'dark'); m.cyl(r, 0, B, .74, -2.5, -2.12, 'case', 16); m.cyl(r, 0, M, .62, -2.5, -2.2, 'case', 16)
    m.box(r, (-.46, 8.9, 2.75), (.46, 10.3, 3.35), 'case'); m.box(r, (-.38, 9.9, 3.0), (.38, 10.32, 4.6), 'case', rot=(-11, 0, 0), pivot=(0, 10.1, 3.0))
    m.bone('trigger', 'gun', (0, 8.5, 2.2)); bar(m, 'trigger', (8.6, 2.2), (7.95, 2.12), .2, .2, 'steel2'); bar(m, 'trigger', (7.95, 2.12), (7.5, 1.95), .2, .17, 'steel2')
    # cut-down pistol stock
    S = smooth([(9.62, 3.1, 1.62), (9.3, 4.6, 1.5), (8.72, 6.2, 1.55), (7.85, 7.7, 1.75), (6.75, 9.0, 2.0), (5.75, 9.95, 2.15)], 12)
    for w, k in ((.86, 1.0), (1.2, .8), (1.36, .5)):
        for (y0, z0, d0), (y1, z1, d1) in zip(S, S[1:]): bar(m, 'stock', (y0, z0), (y1, z1), w, (d0+d1)/2*k, 'wood', .10-.02*w)
    (y0, z0, _), (y1, z1, d) = S[-2], S[-1]; g = math.degrees(math.atan2(z1-z0, y0-y1))
    m.box('stock', (-.6, y1-.13, z1-d*.42), (.6, y1-.09, z1+d*.42), 'woodend', rot=(g, 0, 0), pivot=(0, y1, z1))
    # lever and breechblock are one casting that rolls back about P
    l = 'lever'; m.bone(l, 'gun', P)
    loop = smooth([(8.35, 1.0), (7.55, 1.15), (6.85, 1.7), (6.3, 2.75), (6.12, 3.9), (6.32, 5.0), (6.95, 5.75), (7.62, 5.72), (7.95, 5.1), (8.05, 4.2), (8.12, 3.3)], 20)
    for p, q in zip(loop, loop[1:]): bar(m, l, p, q, .46, .3, 'steel2', .06)
    bar(m, l, (8.05, 3.3), (6.32, 2.75), .4, .22, 'steel2', .04)                         # web between trigger bow and finger loop
    m.box(l, (-.3, 8.15, .3), (.3, 9.3, 1.3), 'steel2')
    for i, g in enumerate(range(-24, 81, 8)):                                           # block: fan of slabs that follows the hump
        a = math.radians(g); u = np.array([math.cos(a), math.sin(a)]); d = P[1:] - np.array([cy, cz]); q = d @ u
        R0 = -q + math.sqrt(max(0, q*q - d @ d + (HR-.03)**2)); top = (11.60-P[1])/max(.2, math.cos(a))
        rad = min(R0 if P[2] + R0*math.sin(a) > cz - .2 else top, 2.6); t = rad*math.tan(math.radians(4.4))
        m.box(l, (-.42+.001*i, P[1], P[2]-t), (.42-.001*i, P[1]+rad, P[2]+t), 'steel', rot=(g, 0, 0), pivot=(0, P[1], P[2]))
    m.bone('hammer', 'gun', (0, 10.0, 2.6)); bar(m, 'hammer', (10.6, 2.7), (11.35, 3.35), .3, .34, 'steel2'); bar(m, 'hammer', (11.3, 3.3), (11.42, 3.75), .34, .2, 'steel2')
    # shells: in the chamber (moves with the gun), and a loose one that the hand and the air can carry
    m.bone('chamber_shell', 'gun', SH); shell(m, 'chamber_shell', SH); m.bone('loose_shell', 'root', SH); shell(m, 'loose_shell', SH)
    m.bone('shell', 'gun', (0, 11.4, .2)); m.bone('muzzle_flash', 'gun', (0, B, Z-.2))
    m.bone('lefthand', 'root', (-6, 19, 0)); m.bone('lefthand_pos', 'lefthand', (0, 8, 0)); m.bone('righthand', 'root', (6, 19, 0)); m.bone('righthand_pos', 'righthand', (0, 8, 0))
    m.bone('constraint', 'root', (0, 10, -6))
    m.bone('positioning'); m.bone('fixed', 'positioning', (.8, 9.4, -3.6), (0, 90, 0)); m.bone('ground', 'positioning', (0, 3, 0)); m.bone('thirdperson_hand', 'positioning', (0, 8.2, 4.6))
    m.bone('view'); m.bone('iron_view', 'view', (0, 12.12, 14.5)); m.bone('idle_view', 'view', (3.0, 13.5, 13.0)); m.bone('refit_view', 'view', (24, 9.5, -4), (0, 89.9, 0))
    m.bone('camera', None, (3.0, 13.5, 13.0))
    return m

if __name__ == '__main__':
    import os; os.makedirs('out', exist_ok=True); m = winchester(); m.save('out/m1887.geo.json', 'out/m1887.png'); print(sum(len(b['cubes']) for b in m.bones.values()), 'cubes, atlas row', m.atlas.y)
    from view import Scene
    s = Scene('out/m1887.geo.json', 'out/m1887.png'); hide = lambda n: n != 'loose_shell'
    A = s.render([], eye=((0, 9, -4), (0, 90, 0)), size=(1500, 560), hands=False, only=hide, bg=(120,130,150), ortho=52)
    op = {'bones': {'lever': {'rotation': [-52, 0, 0]}}}; C = s.render([(op, 0, False)], eye=((0, 9, -1), (0, 90, 0)), size=(750, 560), hands=False, only=hide, bg=(120,130,150), ortho=60)
    D = s.render([(op, 0, False)], eye=((8, 22, 14), (38, 30, 0)), size=(750, 560), hands=False, only=hide, bg=(120,130,150))
    o = Image.new('RGB', (1500, 1120)); o.paste(A, (0, 0)); o.paste(C, (0, 560)); o.paste(D, (750, 560)); o.save('out/look.png')
