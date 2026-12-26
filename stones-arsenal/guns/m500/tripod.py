"""The tripod that the M500 stands on. Unlike the guns it is built to the scale of the world: 16 units are one block, the floor is y = 0.
Its bones are moved by MountRenderer: "column" rises with the elevation, "head" turns, "cradle" tilts the gun around its trunnions."""
from guns import *
PIVOT = 22.4                                        # height of the trunnions, MountEntity.PIVOT * 16
HUB = 10.0

def tripod():
    m = Model('m500_tripod', dict(MATS), 1024); m.bone('root'); x = lambda s, a, c: (min(s*a, s*c), max(s*a, s*c))
    # ---- three arched legs, like the ones of the machines it is made for
    ARC = [(1.4, HUB+.2), (4.6, HUB+2.0), (8.0, HUB+.9), (10.6, HUB-3.4), (12.2, 1.1)]; W = (1.7, 1.55, 1.35, 1.1)
    for i in range(3):
        L = f'leg_{i}'; m.bone(L, 'root', (0, 0, 0), (0, 120*i, 0))
        for k, (p, q) in enumerate(zip(ARC, ARC[1:])):
            a, b = (p[1], -p[0]), (q[1], -q[0]); bar(m, L, a, b, W[k], W[k]*1.1, 'tan', .12); c = [(u+v)/2 for u, v in zip(a, b)]
            bar(m, L, [u*.8+v*.2 for u, v in zip(a, b)], [u*.2+v*.8 for u, v in zip(a, b)], W[k]+.24, W[k]*.5, 'tan2', 0)
        for k, (r, y) in enumerate(ARC[1:-1]): m.cyl_x(L, y, -r, W[k]*.82, W[k]*.62, 'steel')
        for r, y, dy, dz in ((4.7, HUB+2.6, 1.5, -.3), (7.9, HUB+1.5, 1.5, -.9), (10.5, HUB-2.9, .8, -1.7)): bar(m, L, (y, -r), (y+dy, -r+dz), .34, .4, 'black', 0)           # barbs
        m.box(L, (-1.0, .0, -13.2), (1.0, .55, -11.0), 'rubber'); m.box(L, (-.8, .5, -12.9), (.8, 1.3, -11.3), 'black')
        for s in (-1, 0, 1): m.box(L, (s*.75-.22, .0, -14.9), (s*.75+.22, .5, -12.8), 'steel', rot=(0, -s*24, 0), pivot=(s*.6, 0, -13))                                          # claws
    h = 'hub'; m.bone(h, 'root')
    upright(m, h, 2.3, HUB-1.0, HUB+1.2, 'recv'); upright(m, h, 2.55, HUB+1.1, HUB+1.6, 'black'); upright(m, h, 1.7, HUB-1.7, HUB-.9, 'black')
    m.cyl(h, 0, HUB+.1, .75, 1.9, 2.5, 'steel', 12); m.cyl(h, 0, HUB+.1, .5, 2.4, 2.6, 'red', 8)                                                                                     # it looks at you
    # ---- the column slides in the hub
    c = 'column'; m.bone(c, 'root'); upright(m, c, 1.15, 1.6, 14.0, 'bright'); upright(m, c, 1.35, 1.3, 1.9, 'black'); upright(m, c, 2.0, 13.0, 13.7, 'steel')
    # ---- the head turns, its fork holds the gun by the trunnions
    d = 'head'; m.bone(d, c, (0, 13.7, 0)); upright(m, d, 2.2, 13.65, 14.4, 'black'); m.box(d, (-3.9, 14.2, -1.3), (3.9, 15.3, 1.3), 'recv')
    for s in (-1, 1):
        a, e = x(s, 3.15, 3.95); m.box(d, (a, 15.0, -1.2), (e, PIVOT-1.0, 1.2), 'recv'); m.box(d, (a, PIVOT-1.6, -1.45), (e, PIVOT+1.35, 1.45), 'black')
        a, e = x(s, 3.93, 4.1); m.box(d, (a, 15.4, -1.05), (e, PIVOT-2.0, 1.05), 'recv', faces={'east': 'haz', 'west': 'haz'})
        m.cyl_x(d, PIVOT, 0, .85, 0, 'bright', at=x(s, 3.9, 4.35))
    # ---- a sleeve around the barrel's jacket
    e = 'cradle'; m.bone(e, d, (0, PIVOT, 0))
    for i in range(8): r = 3.02; t = r*math.tan(math.pi/8)+.01; m.box(e, (-t, PIVOT+r-.42, -1.1), (t, PIVOT+r, 1.1), 'steel', rot=(0, 0, 45*i), pivot=(0, PIVOT, 0))
    return m

def cyl_x(m, bone, y, z, r, half, mat, n=8, at=None):
    """Prism along x."""
    x0, x1 = at or (-half-.35, half+.35); t = r*math.tan(math.pi/n)
    for i in range(n//2): j = .003*i; m.box(bone, (x0+j, y-t, z-r), (x1-j, y+t, z+r), mat, rot=(360/n*i, 0, 0), pivot=(0, y, z))
Model.cyl_x = cyl_x
def upright(m, bone, r, y0, y1, mat, n=12):
    """Prism along y in the middle."""
    t = r*math.tan(math.pi/n)
    for i in range(n//2): j = .003*i; m.box(bone, (-r, y0+j, -t), (r, y1-j, t), mat, rot=(0, 360/n*i, 0), pivot=(0, 0, 0))

if __name__ == '__main__':
    import os; os.makedirs('out', exist_ok=True); m = tripod(); m.save('out/tripod.geo.json', 'out/tripod.png'); print(sum(len(b['cubes']) for b in m.bones.values()), 'cubes, atlas row', m.atlas.y, 'of', m.atlas.size)
    from view import Scene
    S = Scene('out/tripod.geo.json', 'out/tripod.png'); o = Image.new('RGB', (1500, 600))
    for i, e in enumerate((((0, 12, -30), (0, 180, 0)), ((26, 26, 30), (-22, 40, 0)), ((30, 12, 0), (0, 90, 0)))): o.paste(S.render([], eye=e, size=(500, 600), hands=False, bg=(120, 130, 150), **({} if i == 1 else {'ortho': 17})), (i*500, 0))
    o.save('out/tripod_sheet.png')
