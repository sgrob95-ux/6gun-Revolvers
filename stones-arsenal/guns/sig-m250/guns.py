"""The M250: original low-poly model. Barrel points to -z, the shooter's right is -x, 1 unit is about 2.3 cm."""
import math
from geo import *

MATS = {
 'fde': dict(c=(128,108,74), n=.022, edge=.16, brush=.012), 'fde2': dict(c=(112,94,64), n=.025, edge=.14), 'tan': dict(c=(152,133,104), n=.03, edge=.13),
 'tan2': dict(c=(132,114,88), n=.03, edge=.12), 'brown': dict(c=(122,80,52), n=.05, edge=.13), 'black': dict(c=(40,40,43), n=.05, edge=.22), 'poly': dict(c=(52,52,54), n=.05, edge=.18),
 'dark': dict(c=(15,15,17), n=.05, edge=0), 'steel': dict(c=(74,76,82), n=.02, brush=.03, edge=.2), 'bright': dict(c=(168,168,172), n=.02, brush=.03, edge=.15),
 'brass': dict(c=(206,164,74), n=.03, edge=.15), 'copper': dict(c=(186,110,70), n=.03, edge=.12), 'cloth': dict(c=(138,120,90), n=.07, edge=.10, grain=.05), 'strap': dict(c=(108,92,66), n=.08, edge=.08),
 'olive': dict(c=(66,72,50), n=.04, edge=.2), 'yellow': dict(c=(214,166,32), n=.05, edge=.08), 'purple': dict(c=(118,70,168), n=.03, edge=.25),
 'h1': dict(c=(78,22,16), n=.05, edge=0), 'h2': dict(c=(138,30,12), n=.05, edge=0), 'h3': dict(c=(204,58,16), n=.05, edge=0), 'h4': dict(c=(244,112,28), n=.05, edge=0), 'h5': dict(c=(255,190,96), n=.05, edge=0),
}
TXT = lambda t, fg, bg: dict(art=text_art(t, fg, bg))
BORE = 9.4
MUZ = -25.4                      # end of the bare barrel, where muzzle devices screw on

def belt_path(n, step=.40):
    """Centres (x, y, roll) of the linked rounds, from the feed tray down the left side to the box."""
    P = np.array([(.75,8.72),(1.25,8.78),(1.68,8.58),(1.95,8.2),(2.06,7.75),(2.08,7.2),(2.04,6.6),(1.96,6.0),(1.9,5.4),(1.9,4.6)]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    return [(float(np.interp(i*step, d, P[:,0])), float(np.interp(i*step, d, P[:,1]))) for i in range(n)]
NB = 9

def rail(m, b, y, z0, z1, w=.44, mat='fde2', pitch=.44):
    m.box(b, (-w+.08, y, z0), (w-.08, y+.2, z1), mat)
    z = z0+.02
    while z + .24 <= z1: m.box(b, (-w, y+.16, z), (w, y+.4, z+.24), mat); z += pitch

def m250(creative=False):
    M = dict(MATS); M['logo'] = TXT('SIG M250', (52,42,28), (128,108,74)); M['cal'] = TXT('6.8X51', (52,42,28), (128,108,74))
    if creative: M['fde'] = dict(c=(64,60,78), n=.02, edge=.2, brush=.012); M['fde2'] = dict(c=(96,66,140), n=.025, edge=.2); M['logo'] = TXT('SIG M250', (190,140,255), (64,60,78)); M['cal'] = TXT('6.8X51', (190,140,255), (64,60,78)); M['brown'] = dict(c=(70,48,104), n=.05, edge=.13); M['tan'] = dict(c=(54,52,62), n=.03, edge=.16); M['tan2'] = dict(c=(44,42,52), n=.03, edge=.16)
    m = Model('m250', M, 1024); B = BORE
    m.bone('root', None, (0, 7, 5.4)); m.bone('gun', 'root', (0, 7, 5.4))
    r = 'receiver'; m.bone(r, 'gun', (0, 8, 4))
    # receiver
    m.box(r, (-1.0, 8.05, -3), (1.0, 10.0, 8.2), 'fde'); m.box(r, (-.82, 9.95, -3), (.82, 10.42, 8.0), 'fde'); m.box(r, (-.94, 6.55, -3), (.94, 8.1, 7.7), 'fde')
    for s in (-1, 1): m.box(r, (s*.62, 9.84, -3), (s*1.02, 10.2, 7.9), 'fde', rot=(0,0,s*38), pivot=(s*.86, 10.02, 0))
    m.box(r, (-.9, 6.62, 7.4), (.9, 9.9, 8.55), 'fde2'); m.box(r, (-.7, 7.0, 8.4), (.7, 10.1, 8.75), 'fde')
    m.box(r, (-.94, 6.5, 6.9), (.94, 7.2, 8.0), 'fde', rot=(-30,0,0), pivot=(0,6.6,7.0))
    m.box(r, (-1.015, 7.5, .3), (-.9, 7.72, 7.6), 'dark'); m.box(r, (-1.04, 7.72, -2.9), (1.04, 7.9, 8.0), 'fde2')      # charging handle slot and joint line
    m.box(r, (-1.02, 8.9, 2.6), (-1.0, 9.6, 5.9), 'fde', faces={'east':'logo'}); m.box(r, (1.0, 8.9, 2.8), (1.02, 9.6, 5.3), 'fde', faces={'west':'cal'})
    # ejection port on the right with the bolt running behind it
    m.box(r, (-1.03, 8.95, -2.2), (-.99, 9.85, 1.5), 'dark'); m.box(r, (-1.12, 9.82, -2.4), (-.96, 9.98, 1.7), 'fde2'); m.box(r, (-1.12, 8.8, -2.4), (-.96, 8.96, 1.7), 'fde2'); m.box(r, (-1.12, 8.8, 1.5), (-.96, 9.98, 1.7), 'fde2')
    m.bone('bolt', 'gun', (0, 9.4, 0)); m.box('bolt', (-1.07, 9.08, -2.1), (-1.03, 9.72, -.3), 'bright'); m.box('bolt', (-1.09, 9.2, -.75), (-1.05, 9.6, -.5), 'steel')
    m.bone('charge', 'gun', (-1.1, 7.6, .2)); m.box('charge', (-1.3, 7.42, -.6), (-1.0, 7.8, 1.2), 'black'); m.box('charge', (-1.95, 7.45, -.35), (-1.25, 7.78, .1), 'black'); m.box('charge', (-2.0, 7.38, -.42), (-1.75, 7.85, .16), 'poly')
    # pins, selector, magazine release
    for y, z in ((7.1,6.7),(7.3,5.2),(7.05,2.0),(6.9,-1.9),(9.85,7.2),(8.4,-2.7),(8.4,7.4)):
        m.box(r, (-1.0-.03, y-.11, z-.11), (1.0+.03, y+.11, z+.11), 'steel')
    for s in (-1, 1): m.cyl(r, 0, 0, .01, 0, .01, 'dark', 4) if 0 else m.box(r, (s*.94, 6.82, 4.1), (s*1.12, 7.08, 5.0), 'black', rot=(18,0,0))
    # trigger group
    m.box(r, (-.32, 5.05, 1.7), (.32, 5.22, 4.0), 'fde2'); m.box(r, (-.32, 5.1, 1.55), (.32, 6.7, 1.75), 'fde2', rot=(-14,0,0), pivot=(0,6.6,1.6)); m.box(r, (-.32, 5.05, 3.8), (.32, 5.5, 4.6), 'fde2', rot=(30,0,0), pivot=(0,5.2,3.9))
    m.bone('trigger', 'gun', (0, 6.6, 3.1)); m.box('trigger', (-.16, 5.9, 2.95), (.16, 6.7, 3.25), 'black'); m.box('trigger', (-.16, 5.35, 2.92), (.16, 5.98, 3.15), 'black', rot=(-16,0,0), pivot=(0,5.95,3.05))
    # pistol grip
    g = 'grip'; m.bone(g, 'gun', (0, 6.6, 5.0))
    for i, (y1, y0, z, d, w) in enumerate(((6.7,5.7,5.05,2.0,.62),(5.8,4.7,5.3,1.85,.66),(4.8,3.6,5.62,1.9,.68),(3.7,2.5,5.98,2.05,.68),(2.6,1.9,6.28,2.2,.72))): m.box(g, (-w, y0, z-d/2), (w, y1, z+d/2), 'brown', rot=(16,0,0), pivot=(0,(y0+y1)/2,z))
    for i in range(4): m.box(g, (-.73, 5.3-i*.72, 4.7+i*.21), (.73, 5.55-i*.72, 5.9+i*.21), 'brown', rot=(16,0,0))
    # stock: tube plus a skeleton butt; hidden when a TaCZ stock is fitted
    s_ = 'stock_default'; m.cyl(r, 0, 9.0, .62, 8.6, 9.2, 'black', 8); m.bone(s_, 'gun', (0, 9.0, 8.7)); m.cyl(s_, 0, 9.0, .5, 8.7, 13.8, 'tan2', 8)
    m.box(s_, (-.62, 8.35, 10.9), (.62, 9.85, 16.7), 'tan'); m.box(s_, (-.66, 9.75, 11.5), (.66, 10.05, 16.6), 'tan2'); m.box(s_, (-.5, 4.9, 15.1), (.5, 8.5, 16.8), 'tan'); m.box(s_, (-.5, 5.0, 12.4), (.5, 5.9, 15.6), 'tan', rot=(-14,0,0), pivot=(0,5.2,15.4))
    m.box(s_, (-.48, 5.6, 12.0), (.48, 8.6, 12.9), 'tan', rot=(-12,0,0), pivot=(0,8.4,12.4)); m.box(s_, (-.68, 4.7, 16.7), (.68, 9.95, 17.25), 'black'); m.box(s_, (-.7, 7.6, 11.4), (.7, 8.2, 11.9), 'black')
    for i in range(6): m.box(s_, (-.69, 5.1+i*.8, 17.2), (.69, 5.45+i*.8, 17.32), 'poly')
    m.bone('stock_pos', 'gun', (0, 9.2, 8.7))
    # handguard with slots
    h = 'handguard'; m.bone(h, 'gun', (0, 8.5, -9))
    m.box(h, (-1.1, 6.7, -15.0), (1.1, 9.7, -3), 'fde'); m.box(h, (-.82, 9.6, -15.4), (.82, 10.42, -3), 'fde'); m.box(h, (-.86, 6.35, -14.6), (.86, 6.75, -3), 'fde2')
    for s in (-1, 1): m.box(h, (s*.66, 9.55, -15.0), (s*1.1, 9.95, -3), 'fde', rot=(0,0,s*40), pivot=(s*.9, 9.75, 0))
    m.box(h, (-1.0, 7.2, -15.9), (1.0, 9.5, -14.9), 'fde2'); m.box(h, (-.7, 9.4, -16.2), (.7, 10.2, -15.0), 'fde2', rot=(18,0,0), pivot=(0,10.0,-15.2))
    for z in (-13.9, -11.2, -8.5, -5.8):
        for x in (-1.12, 1.07): m.box(h, (x, 8.65, z), (x+.05, 9.05, z+1.9), 'dark'); m.box(h, (x, 7.35, z), (x+.05, 7.75, z+1.9), 'dark')
        m.box(h, (-.3, 6.32, z), (.3, 6.37, z+1.9), 'dark')
    for z in (-14.5, -10.1, -7.4, -4.6, -3.4):
        for y in (8.2,): m.box(h, (-1.13, y-.1, z-.1), (1.13, y+.1, z+.1), 'bright')
    m.bone('rail', 'gun', (0, 10.4, 0)); rail(m, 'rail', 10.38, -15.2, 8.0)
    # barrel, gas system, muzzle device
    b = 'barrel'; m.bone(b, 'gun', (0, B, -10)); m.cyl(b, 0, B, .46, -19.0, -14.8, 'steel', 8); m.cyl(b, 0, B, .38, MUZ, -18.9, 'steel', 8); m.cyl(b, 0, 8.05, .3, -20.6, -14.8, 'black', 8); m.cyl(b, 0, 8.05, .42, -20.4, -18.9, 'black', 8)
    m.box(b, (-.42, 7.9, -20.1), (.42, 9.8, -18.8), 'black'); m.cyl(b, 0, B, .56, -20.3, -18.6, 'black', 8); m.cyl(b, 0, B, .22, MUZ-.02, MUZ+.1, 'dark', 6)
    md = 'muzzle_default'; m.bone(md, b, (0, B, MUZ)); m.cyl(md, 0, B, .52, MUZ-.7, MUZ+.3, 'black', 8); m.cyl(md, 0, B, .44, MUZ-2.0, MUZ-.6, 'black', 8); m.cyl(md, 0, B, .26, MUZ-2.03, MUZ-1.9, 'dark', 6)
    for a in (0, 90): m.box(md, (-.47, B-.1, MUZ-1.8), (.47, B+.1, MUZ-.9), 'dark', rot=(0,0,a+45), pivot=(0,B,0))
    m.bone('muzzle_pos', b, (0, B, MUZ)); m.bone('muzzle_flash', b, (0, B, MUZ-2.2))
    for i, (z0, z1, k) in enumerate(((-21.5,-20.3,.012),(-23.0,-16.2,.014),(-25.3,-16.2,.016),(-25.3,-16.2,.018),(-25.3,-16.2,.02))):
        n = f'heat{i+1}_illuminated'; m.bone(n, b, (0, B, -20)); m.cyl(n, 0, B, .38+k, z0, min(z1, -20.32), f'h{i+1}', 8, jitter=.001)
        if i: m.cyl(n, 0, B, .46+k, -18.58, z1, f'h{i+1}', 8, jitter=.001)
        if i > 1:                                       # the heat shows through the slots of the handguard as well
            for z in (-13.9, -11.2, -8.5, -5.8)[:i-1 if i < 4 else 4]:
                for x in (-1.13, 1.08): m.box(n, (x, 8.65, z), (x+.05, 9.05, z+1.9), f'h{i}'); m.box(n, (x, 7.35, z), (x+.05, 7.75, z+1.9), f'h{i-1}')
        if i > 2: m.cyl(n, 0, 8.05, .3+k, -18.88, z1, f'h{i}', 8, jitter=.001)
    # bipod: legs are modelled straight down and rest folded back under the handguard
    m.bone('bipod', 'gun', (0, 7.3, -16.0)); m.box('bipod', (-.95, 6.9, -16.8), (.95, 7.7, -15.7), 'black'); m.box('bipod', (-.4, 7.5, -16.7), (.4, 8.2, -15.8), 'black')
    for s, n in ((1, 'l'), (-1, 'r')):
        x = s*.95; L = f'leg_{n}'; m.bone(L, 'bipod', (x, 7.2, -16.2), (-84, 0, 0)); m.box(L, (x-.32, 6.4, -16.55), (x+.32, 7.55, -15.85), 'black'); m.box(L, (x-.24, 1.6, -16.44), (x+.24, 6.5, -15.96), 'tan2')
        for i in range(6): m.box(L, (x-.28, 2.0+i*.72, -16.48), (x+.28, 2.2+i*.72, -15.92), 'fde2')
        m.bone(f'foot_{n}', L, (x, 1.8, -16.2)); m.box(f'foot_{n}', (x-.17, -.9, -16.37), (x+.17, 1.7, -16.03), 'steel'); m.box(f'foot_{n}', (x-.34, -1.5, -16.6), (x+.34, -.8, -15.8), 'black')
    # sights: folded away as soon as an optic is fitted
    m.bone('sight', 'gun', (0, 10.8, 0)); si = 'sight'
    m.box(si, (-.42, 10.74, 6.6), (.42, 11.0, 7.6), 'black'); m.box(si, (-.5, 10.9, 6.95), (-.3, 12.2, 7.25), 'black'); m.box(si, (.3, 10.9, 6.95), (.5, 12.2, 7.25), 'black'); m.box(si, (-.5, 12.1, 6.95), (.5, 12.25, 7.25), 'black'); m.box(si, (-.5, 10.9, 6.95), (.5, 11.35, 7.25), 'black')
    m.box(si, (-.42, 10.74, -14.6), (.42, 11.0, -13.6), 'black'); m.box(si, (-.5, 10.9, -14.25), (-.34, 12.15, -13.95), 'black'); m.box(si, (.34, 10.9, -14.25), (.5, 12.15, -13.95), 'black'); m.box(si, (-.05, 10.95, -14.15), (.05, 11.72, -14.05), 'bright')
    m.bone('sight_folded', 'gun', (0, 10.8, 0)); m.box('sight_folded', (-.44, 10.74, -14.9), (.44, 11.1, -13.5), 'black')
    for n, p, ro in (('scope_pos', (0, 10.78, 3.6), None), ('grip_pos', (0, 6.32, -9.0), None), ('laser_pos', (1.12, 8.85, -11.0), (0, 0, 90))): m.bone(n, 'gun', p, ro)
    # feed door on the left: swings down and out to load the belt
    m.box(r, (.98, 8.3, -2.9), (1.03, 9.4, .5), 'dark'); m.bone('feed_door', 'gun', (1.05, 9.75, -1.2)); d = 'feed_door'
    m.box(d, (1.0, 9.05, -3.0), (1.32, 9.9, .8), 'black'); m.box(d, (1.0, 9.72, -3.1), (1.4, 9.95, .9), 'poly'); m.box(d, (1.28, 9.2, -.4), (1.42, 9.5, .5), 'steel')
    m.box(r, (.95, 8.0, -3.1), (1.75, 8.28, .7), 'black')                                                                      # feed lip
    m.box(r, (-.92, 6.05, -4.2), (.92, 6.6, .9), 'black')                                                                      # box mount
    # ammunition
    m.bone('magazine', 'gun', (0, 6, -1.6))
    def pouch(bone, y0, w0, w1, z0, z1, mat, hard):
        m.bone(bone, 'magazine', (0, 6, -1.6)); m.box(bone, (w0, y0, z0), (w1, 5.7, z1), mat); m.box(bone, (w0+.1, 5.6, z0+.1), (w1-.1, 6.08, z1-.1), 'black')
        m.box(bone, (1.3, 5.55, -3.3), (2.5, 6.2, .3), 'black'); zc = (z0+z1)/2
        if hard:
            for i in range(4): m.box(bone, (w0-.05, y0+.5+i*(5.0-y0)/4, z0-.05), (w1+.05, y0+.72+i*(5.0-y0)/4, z1+.05), mat+'2' if mat == 'tan' else 'black')
        else:
            m.box(bone, (w0-.06, y0+.1, zc-.45), (w1+.06, 5.75, zc+.45), 'strap'); m.box(bone, (w0-.08, 4.4, z0-.08), (w1+.08, 4.8, z1+.08), 'strap'); m.box(bone, (w1+.04, 3.6, zc-.3), (w1+.14, 4.4, zc+.3), 'black')
    pouch('extended_mag_default', 2.6, -1.0, 2.6, -3.9, .7, 'cloth', False); pouch('mag_extended_1', 1.9, -1.1, 2.7, -4.0, .9, 'cloth', False)
    pouch('mag_extended_2', 1.1, -1.4, 2.8, -4.1, 1.1, 'tan', True); pouch('mag_extended_3', .4, -1.9, 3.0, -4.3, 1.4, 'olive', True)
    m.bone('extended_mag_pos', 'magazine', (0, 6.1, -1.5))
    m.bone('bullet_chain', 'magazine', (1.5, 8, -1.6))
    for i, (x, y) in enumerate(belt_path(NB)):
        n = f'rd{i}'; m.bone(n, 'bullet_chain', (x, y, -1.4)); m.cyl(n, x, y, .185, -1.9, .1, 'brass', 6); m.cyl(n, x, y, .13, -2.5, -1.85, 'copper', 6); m.cyl(n, x, y, .07, -2.75, -2.45, 'copper', 4); m.box(n, (x-.21, y-.2, -1.2), (x+.21, y+.2, -.75), 'black')
    m.bone('shell', 'gun', (-1.1, 9.4, -.4))
    # hands, cameras and mount points
    m.bone('lefthand', 'root', (-6, 19, 0)); m.bone('lefthand_pos', 'lefthand', (0, 8, 0)); m.bone('righthand', 'root', (6, 19, 0)); m.bone('righthand_pos', 'righthand', (0, 8, 0)); m.bone('constraint', 'root', (0, 9.5, 2))
    m.bone('positioning'); m.bone('fixed', 'positioning', (.7, 7.4, -4.5), (0, 90, 0)); m.bone('ground', 'positioning', (0, 3.4, -3)); m.bone('thirdperson_hand', 'positioning', (0, 5.0, 5.4))
    m.bone('view'); m.bone('iron_view', 'view', (0, 12.0, 15.5)); m.bone('idle_view', 'view', (3.5, 12.6, 17.0))
    for n, p, ro in (('refit_view', (34, 8.5, -4), (0,89.9,0)), ('refit_muzzle_view', (10,10,-31), (0,120,0)), ('refit_stock_view', (13,8,12), (0,90,0)), ('refit_scope_view', (9,13,11), (0,50,0)), ('refit_extended_mag_view', (17,3,-1), (0,90,12)), ('refit_grip_view', (10,5,-8), (0,90,0)), ('refit_laser_view', (12,13,-16), (15,120,0))): m.bone(n, 'view', p, ro)
    m.bone('camera', None, (3.5, 12.6, 17.0))
    return m

def mag5000():
    """Twin saddle drums; origin is the box mount."""
    M = dict(MATS); M['num'] = TXT('5000', (232,214,170), (40,40,43)); m = Model('mag_5000', M, 512); b = 'drums'; m.bone(b)
    m.box(b, (-1.1, -1.4, -2.6), (1.1, 0, 2.4), 'black'); m.box(b, (1.2, -1.6, -1.9), (2.6, .1, 1.8), 'black'); m.box(b, (-1.6, -5.2, -1.8), (1.6, -1.2, 1.8), 'poly')
    for s in (-1, 1):
        x, y = s*3.35, -3.5
        m.cyl(b, x, y, 3.0, -2.6, 2.6, 'tan', 16); m.cyl(b, x, y, 3.12, -2.75, -2.2, 'black', 16); m.cyl(b, x, y, 3.12, 2.2, 2.75, 'black', 16); m.cyl(b, x, y, 3.06, -.25, .25, 'tan2', 16)
        for z in (-2.85, 2.72):
            m.cyl(b, x, y, .8, z, z+.13, 'steel', 8)
            for a in range(0, 180, 60): m.box(b, (x-2.5, y-.16, z+.04), (x+2.5, y+.16, z+.1), 'tan2', rot=(0,0,a+15), pivot=(x,y,0))
        m.box(b, (x-1.1, y+1.2, 2.86), (x+1.1, y+2.0, 2.9), 'black', faces={'south':'num'}); m.box(b, (x-1.1, y+1.2, -2.95), (x+1.1, y+2.0, -2.9), 'black', faces={'north':'num'})
        X = x+s*3.02; m.box(b, (X-.12, y-.6, -1.3), (X+.12, y+.6, 1.3), 'black', faces={'east':'num','west':'num'})
    return m

def mag9999():
    M = dict(MATS); M['num'] = TXT('9999', (255,120,30), (24,10,6)); m = Model('mag_9999', M, 512); b = 'crate'; m.bone(b)
    m.box(b, (-3.2, -6.4, -3.7), (3.6, -.9, 3.5), 'olive'); m.box(b, (-3.35, -1.5, -3.85), (3.75, -.7, 3.65), 'black'); m.box(b, (-3.35, -6.6, -3.85), (3.75, -6.0, 3.65), 'black'); m.box(b, (-1.1, -.8, -2.6), (1.1, 0, 2.4), 'black'); m.box(b, (1.2, -.9, -1.9), (2.6, .15, 1.8), 'black')
    for x in (-3.3, 3.45):
        for z in (-3.8, 3.35): m.box(b, (x, -6.5, z), (x+.25, -.8, z+.25), 'steel')
    for z in np.arange(-3.5, 3.2, 1.0): m.box(b, (-3.24, -5.7, z), (3.64, -5.1, z+.5), 'yellow')
    for x in np.arange(-3.0, 3.3, 1.0): m.box(b, (x, -5.7, -3.74), (x+.5, -5.1, 3.54), 'yellow')
    for i in range(12): x = -2.9+i*.5; m.cyl(b, x+.05, -.62, .2, 1.4, 3.3, 'brass', 6); m.cyl(b, x+.05, -.62, .13, .7, 1.45, 'copper', 4)
    m.box(b, (3.6, -4.2, -1.9), (3.78, -2.0, 1.9), 'black'); m.box(b, (-1.7, -4.2, 3.5), (2.1, -2.0, 3.68), 'black')
    m.bone('digits_illuminated', b); m.box('digits_illuminated', (3.76, -3.9, -1.6), (3.82, -2.3, 1.6), 'num', faces={'east':'num','west':'num'}); m.box('digits_illuminated', (-1.4, -3.9, 3.66), (1.8, -2.3, 3.72), 'num', faces={'south':'num','north':'num'})
    for z in (-1.6, 1.4): m.box(b, (-3.45, -2.4, z-.25), (-3.2, -.9, z+.25), 'bright')
    return m

def triple_barrel():
    """Three-barrel cluster that slides over the bare barrel; origin is the muzzle, the gun lies towards +z."""
    M = dict(MATS); m = Model('triple_barrel', M, 512); b = 'cluster'; m.bone(b); P = [(math.sin(a)*.72, math.cos(a)*.72) for a in (math.pi, math.pi/3, -math.pi/3)]
    for x, y in P:
        m.cyl(b, x, y, .36, -2.6, 5.0, 'steel', 8); m.cyl(b, x, y, .42, -2.7, -2.1, 'black', 8); m.cyl(b, x, y, .24, -2.74, -2.6, 'dark', 6)
        for z in (.2, .9, 1.6, 2.3): m.cyl(b, x, y, .41, z, z+.25, 'black', 8)
    for z, r, mt in ((-1.6, 1.28, 'black'), (3.1, 1.28, 'black'), (4.6, 1.34, 'fde')): m.cyl(b, 0, 0, r, z, z+.5, mt, 12)
    for a in range(0, 360, 60): m.box(b, (-.12, 1.2, -1.55), (.12, 1.36, -1.15), 'bright', rot=(0,0,a), pivot=(0,0,0)); m.box(b, (-.12, 1.2, 3.15), (.12, 1.36, 3.55), 'bright', rot=(0,0,a), pivot=(0,0,0))
    return m
