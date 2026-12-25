"""Mossberg 590 pump-action. One unit is about 26 mm. -z is forward, +x is the shooter's left, so the ejection port is at -x."""
import math, numpy as np
from geo import *

FONT.update({'9': '111101111001111', '0': '111101101101111', 'S': '011100010001110', 'E': '111100110100111'})
MATS = {
 'blue': dict(c=(52,56,66), n=.03, edge=.2, brush=.02), 'blued': dict(c=(38,41,49), n=.03, edge=.2), 'recv': dict(c=(46,49,57), n=.03, edge=.13, brush=.015), 'shield': dict(c=(43,46,54), n=.035, edge=.16),
 'steel': dict(c=(150,153,159), n=.015, brush=.03, edge=.16), 'steel2': dict(c=(104,107,114), n=.02, brush=.03, edge=.14), 'dark': dict(c=(13,13,15), n=.05, edge=0), 'poly': dict(c=(30,31,34), n=.05, edge=.18),
 'wood': dict(c=(126,72,38), n=.03, grain=.15, edge=.05, world=1), 'woodd': dict(c=(92,50,26), n=.04, grain=.12, edge=.05), 'rubber': dict(c=(26,24,24), n=.07, edge=.1), 'brass': dict(c=(206,164,74), n=.03, edge=.15),
 'hull': dict(c=(166,36,36), n=.04, edge=.1), 'crimp': dict(c=(186,58,54), n=.05, edge=.2), 'roll': dict(art=text_art('MOSSBERG 590', (112,116,126), (46,49,57))), 'white': dict(c=(214,212,204), n=.03, edge=0), 'red': dict(c=(196,40,34), n=.03, edge=0),
}
B, M = 9.55, 8.22                                   # barrel and magazine axes
SL, SR = 2.6, .4
SH = np.array([0, B, -3.45])                        # shell centre when chambered (inside the barrel)
FACE = -2.12                                        # bolt face when shut
PUMP = 3.35                                         # full stroke of the forend
PORT = (-1.85, 1.35, B-.52, B+.42)                  # ejection port z0 z1 y0 y1
W = .66                                             # half width of the receiver
Z = -21.0                                           # muzzle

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

def stock(m):
    """Walnut stock out of tilted slabs whose outer edges follow the top and the bottom line exactly."""
    b = 'stock'                                     # z, top, bottom, half width
    S = smooth([(5.5, 9.92, 7.55, .60), (6.6, 9.45, 7.3, .58), (7.8, 9.0, 6.75, .58), (8.9, 8.98, 6.0, .60), (9.8, 9.12, 5.75, .64), (11.2, 9.1, 5.55, .70), (14.0, 8.95, 4.95, .76), (18.3, 8.72, 4.12, .78)], 21)
    for j, (k, q) in enumerate(((1.0, .66), (.88, .88), (.7, 1.0))):
        for (z0, t0, b0, w0), (z1, t1, b1, w1) in zip(S, S[1:]):
            w = (w0+w1)*q; ins = lambda t, o: ((t+o)/2+(t-o)/2*k, (t+o)/2-(t-o)/2*k); (T0, B0), (T1, B1) = ins(t0, b0), ins(t1, b1); h = (T0-B0+T1-B1)/2*.56
            bar(m, b, (T0-h/2, z0), (T1-h/2, z1), w, h, 'wood', .07); bar(m, b, (B0+h/2, z0), (B1+h/2, z1), w-.012, h, 'wood', .07)
    z1, t, o, w = S[-1]
    for k, q in ((1.0, .66), (.88, .88), (.7, 1.0)): m.box(b, (-w*q, (t+o)/2-(t-o)/2*k, z1-.02), (w*q, (t+o)/2+(t-o)/2*k, z1+.42), 'poly'); m.box(b, (-w*q+.01, (t+o)/2-(t-o)/2*k+.01, z1+.4), (w*q-.01, (t+o)/2+(t-o)/2*k-.01, z1+1.1), 'rubber')
    m.box(b, (-.12, 4.3, 16.6), (.12, 4.75, 17.1), 'steel2')                                # sling stud

def mossberg():
    m = Model('mb590', dict(MATS), 1024)
    m.bone('root', None, (0, 8, 3)); m.bone('gun', 'root', (0, 8, 3))
    for n in ('barrel', 'receiver', 'stock'): m.bone(n, 'gun', (0, B, 0))
    b = 'barrel'
    m.cyl(b, 0, B, .62, -4.3, -2.1, 'blue', 16); m.cyl(b, 0, B, .52, Z, -4.25, 'blue', 16); m.cyl(b, 0, B, .525, Z-.015, Z+.12, 'steel2', 16); m.cyl(b, 0, B, .41, Z-.03, Z+.1, 'dark', 16)
    m.cyl(b, 0, M, .5, -19.2, -2.1, 'blued', 16); m.cyl(b, 0, M, .56, -19.95, -19.0, 'blue', 16); m.cyl(b, 0, M, .44, -20.15, -19.9, 'blue', 16); m.cyl(b, 0, M, .16, -20.22, -20.1, 'steel2', 8)
    for i in range(10): a = math.radians(36*i); m.box(b, (.56*math.sin(a)-.05, M+.56*math.cos(a)-.05, -19.9), (.56*math.sin(a)+.05, M+.56*math.cos(a)+.05, -19.35), 'blued', rot=(0, 0, 0))
    m.box(b, (-.2, M+.35, -19.0), (.2, B-.35, -18.2), 'blue'); m.cyl(b, 0, M, .55, -18.95, -18.25, 'blue', 16)       # barrel lug around the tube
    m.box(b, (-.16, M-.95, -18.9), (.16, M-.45, -17.6), 'blue'); m.box(b, (-.26, M-1.0, -18.7), (.26, M-.8, -17.7), 'blue')     # bayonet lug
    m.box(b, (-.09, B+.45, -20.6), (.09, B+.9, -20.0), 'blue'); m.cyl(b, 0, B+.98, .12, -20.55, -20.2, 'brass', 8)
    # heat shield: seven slats around the upper barrel with rows of slots
    R0, z0, z1 = .74, -15.2, -5.6
    for i, g in enumerate((-105, -70, -35, 0, 35, 70, 105)):
        w = .236; rot = (0, 0, g); pv = (0, B, 0); slot = i % 2 == 1 or i in (0, 6)
        if not slot: m.box(b, (-w, B+R0-.07, z0), (w, B+R0, z1), 'shield', rot=rot, pivot=pv); continue
        n = 8; p = (z1-z0)/n
        for s in (-1, 1): m.box(b, (s*w, B+R0-.07, z0), (s*w*.5, B+R0, z1), 'shield', rot=rot, pivot=pv)
        for k in range(n+1):
            c = z0+p*k; m.box(b, (-w*.52, B+R0-.068, max(z0, c-.27)), (w*.52, B+R0-.002, min(z1, c+.27)), 'shield', rot=rot, pivot=pv)
    for z in (-14.9, -6.0): m.cyl(b, 0, B, .69, z-.18, z+.18, 'blued', 16)
    # receiver: walls with an open port on the right and an open loading gate underneath
    r = 'receiver'; F, E = -2.2, 5.6; lo, hi = 7.42, B+.42; zp0, zp1, yp0, yp1 = PORT; x = lambda s, a, c: (min(s*a, s*c), max(s*a, s*c))
    a, c = x(1, W-.2, W); m.box(r, (a, lo, F), (c, hi, E), 'recv')
    a, c = x(-1, W-.2, W); m.box(r, (a, lo, F), (c, yp0, E), 'recv'); m.box(r, (a, yp0, F), (c, hi, zp0), 'recv'); m.box(r, (a, yp0, zp1), (c, hi, E), 'recv')
    for h, w in ((hi, W), (hi+.13, W-.09), (hi+.24, W-.21), (hi+.31, W-.38)): m.box(r, (-w, h-.02, F+.001), (w, h+.12, E-.001), 'recv')                      # rounded top
    for s in (-1, 1): a, c = x(s, W-.14, W-.02); m.box(r, (a, lo-.13, F), (c, lo+.02, E), 'recv')
    m.cyl(r, 0, B, .72, F-.22, F+.05, 'blued', 16); m.cyl(r, 0, M, .58, F-.15, F+.05, 'blued', 16); m.box(r, (-W+.02, lo, F), (W-.02, B-.7, F+.02), 'recv')
    m.box(r, (-.46, B-.62, 1.9), (.46, hi, E-.05), 'dark'); m.box(r, (-.455, hi-.05, F+.05), (.455, hi, 2), 'dark'); m.box(r, (-.45, lo+.02, 1.75), (.45, B-.62, E-.05), 'dark')
    m.box(r, (.45, lo, F+.05), (.462, hi, 1.9), 'dark')                                                                      # inside of the far wall
    m.box(r, (-.62, lo-.02, E-.6), (.62, hi, E+.1), 'recv')
    m.box(r, (W, B-.38, -.5), (W+.012, B+.32, 4.8), 'recv', faces={'west': 'roll', 'east': 'roll'})
    for s in (-1, 1):
        for y, z in ((7.95, 2.3), (7.95, 4.6)): a, c = x(s, W, W+.03); m.box(r, (a, y-.12, z-.12), (c, y+.12, z+.12), 'steel2')
    m.box(r, (-.16, hi+.38, 4.35), (.16, hi+.45, 5.15), 'poly'); m.box(r, (-.1, hi+.42, 4.45), (.1, hi+.49, 4.7), 'red')          # tang safety, set to fire
    # trigger group
    m.box(r, (-.5, lo-.32, 1.75), (.5, lo+.05, 5.7), 'poly')
    G = smooth([(7.3, 2.2), (6.55, 2.35), (6.05, 2.95), (5.92, 3.8), (6.1, 4.65), (6.65, 5.2), (7.3, 5.4)], 12)
    for p, q in zip(G, G[1:]): bar(m, r, p, q, .34, .16, 'poly', .04)
    m.bone('trigger', 'gun', (0, 7.2, 3.9)); bar(m, 'trigger', (7.3, 3.9), (6.75, 3.72), .18, .2, 'steel2'); bar(m, 'trigger', (6.75, 3.72), (6.35, 3.4), .18, .16, 'steel2')
    stock(m)
    # bolt and forend run back together on two action bars
    m.bone('bolt', 'gun', (0, B, 0)); m.cyl('bolt', 0, B, .43, FACE, 1.75, 'steel', 8); m.box('bolt', (-.47, B-.12, -1.9), (-.4, B+.12, -.7), 'steel2')
    m.bone('lifter', 'gun', (0, 8.8, 1.8)); m.box('lifter', (-.36, 8.74, -1.6), (.36, 8.84, 1.8), 'steel2')     # rests up, clear of the loading gate
    m.bone('pump', 'gun', (0, M, -9)); f = 'pump'; f0, f1 = -12.6, -6.4
    for s in (-1, 1): a, c = x(s, .42, .5); m.box(f, (a, M-.05, f1-.4), (c, M+.33, 1.6), 'steel2')
    n = 11; d = (f1-f0)/n
    for w, h in ((.98, .5), (.86, .74), (.62, .9)):
        m.box(f, (-w, M-h+.02, f0+.06), (w, M+h*.62, f1-.06), 'woodd')
        for i in range(n): m.box(f, (-w-.07, M-h-.05, f0+d*i+.09), (w+.07, M+h*.62+.05, f0+d*(i+1)-.09), 'wood')
    m.cyl(f, 0, M, .6, f0-.14, f0+.1, 'blued', 12); m.cyl(f, 0, M, .6, f1-.1, f1+.14, 'blued', 12)
    # shells: every one looks the same. chamber: moves with the bolt; next: comes out of the tube; loose: in the hand
    m.bone('chamber_shell', 'gun', SH); shell(m, 'chamber_shell', SH); m.bone('next_shell', 'gun', SH); shell(m, 'next_shell', SH); m.bone('loose_shell', 'root', SH); shell(m, 'loose_shell', SH)
    m.bone('shell', 'gun', (-.5, B, -.3)); m.bone('muzzle_flash', 'gun', (0, B, Z-.2))
    m.bone('lefthand', 'root', (-6, 19, 0)); m.bone('lefthand_pos', 'lefthand', (0, 8, 0)); m.bone('righthand', 'root', (6, 19, 0)); m.bone('righthand_pos', 'righthand', (0, 8, 0))
    m.bone('constraint', 'root', (0, 9, -8))
    m.bone('positioning'); m.bone('fixed', 'positioning', (.8, 7.4, -1), (0, 90, 0)); m.bone('ground', 'positioning', (0, 1, 0)); m.bone('thirdperson_hand', 'positioning', (0, 7.0, 6.6))
    m.bone('view'); m.bone('iron_view', 'view', (0, B+1.12, 12.5)); m.bone('idle_view', 'view', (2.8, 11.9, 12.5)); m.bone('refit_view', 'view', (30, 8.4, -1), (0, 89.9, 0))
    m.bone('camera', None, (2.8, 11.9, 12.5))
    return m

if __name__ == '__main__':
    import os; os.makedirs('out', exist_ok=True); m = mossberg(); m.save('out/mb590.geo.json', 'out/mb590.png'); print(sum(len(b['cubes']) for b in m.bones.values()), 'cubes, atlas row', m.atlas.y)
    from view import Scene
    from concurrent.futures import ProcessPoolExecutor
    s = Scene('out/mb590.geo.json', 'out/mb590.png'); hide = lambda n: n not in ('loose_shell', 'next_shell'); bg = (120,130,150)
    op = {'bones': {'bolt': {'position': [0, 0, PUMP]}, 'pump': {'position': [0, 0, PUMP]}, 'chamber_shell': {'position': [0, 0, PUMP]}}}
    J = [([], dict(eye=((0, 7.5, -1), (0, 90, 0)), size=(1600, 420), ortho=38)), ([], dict(eye=((0, 7.5, -1), (0, -90, 0)), size=(1600, 420), ortho=38)), ([(op, 0, False)], dict(eye=((-7, 17, 8), (35, -32, 0)), size=(800, 560))), ([(op, 0, False)], dict(eye=((6, -2, 8), (-32, 32, 0)), size=(800, 560)))]
    ims = [s.render(l, hands=False, only=hide, bg=bg, **k) for l, k in J]
    o = Image.new('RGB', (1600, 1400)); [o.paste(i, p) for i, p in zip(ims, ((0, 0), (0, 420), (0, 840), (800, 840)))]; o.save('out/look.png')
