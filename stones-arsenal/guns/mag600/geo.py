"""Tiny modelling kit: builds TaCZ/Bedrock 1.12 geometry with auto-packed per-face textures."""
import json, math, random
import numpy as np
from PIL import Image

PX = 3          # texture pixels per model unit: big square texels, like the guns of Daffa's Arsenal
TEX = 256

def n2(v): return [round(float(x), 5) for x in v]

class Atlas:
    def __init__(s, size, mats, seed=1):
        s.size = size; s.img = np.zeros((size, size, 4), np.uint8); s.x = s.y = s.row = 0
        s.cache = {}; s.mats = mats; s.rng = np.random.default_rng(seed)
    def place(s, a):
        h, w = a.shape[:2]
        if s.x + w > s.size: s.x = 0; s.y += s.row; s.row = 0
        if s.y + h > s.size: raise SystemExit('atlas full')
        s.img[s.y:s.y+h, s.x:s.x+w] = a
        r = (s.x, s.y); s.x += w; s.row = max(s.row, h); return r
    def face(s, mat, side, w, h, variant):
        pw = max(1, min(120, round(w * PX))); ph = max(1, min(120, round(h * PX)))
        k = (mat, side, pw, ph, variant)
        if k not in s.cache:
            u, v = s.place(s.paint(mat, side, pw, ph))
            s.cache[k] = {'uv': [u, v], 'uv_size': [pw, ph]}
        return s.cache[k]
    def paint(s, mat, side, w, h):
        m = s.mats[mat]
        if 'art' in m:
            a = m['art']; out = np.zeros((h, w, 4), np.uint8)
            im = Image.fromarray(a).resize((w, h), Image.NEAREST); return np.array(im)
        ramp = np.array(m['ramp'], float); g = s.rng; I = np.full((h, w), float(m['at'] + {'up': 1, 'down': -1, 'side': 0, 'end': 0}[side]*m.get('lit', 1)))
        long = w >= h; n, k = (w, h) if long else (h, w); p = 0        # runs of one shade along the longer side, each row with its own
        for r in range(k):
            p = 0; q = 0.
            while p < n:
                l = int(g.integers(3, 8)) if n > 8 else int(g.integers(1, 4)); q = g.choice([-.9, -.4, 0, 0, .4, .7])*m.get('n', 1)
                if long: I[r, p:p+l] += q
                else: I[p:p+l, r] += q
                p += l
        if long and w > 12: I += np.where(np.arange(w) < w*g.uniform(.25, .5), .5, -.3)[None]*m.get('n', 1)       # one end of a long part catches more light
        if m.get('dots'): yy, xx = np.mgrid[0:h, 0:w]; I = np.where((xx+yy) % 2, I, I-m['dots'])                    # stippled rubber
        if h >= 3 and m.get('rim', 1): I[0] += 1; I[-1] -= 1
        return np.dstack([ramp[np.clip(np.rint(I), 0, len(ramp)-1).astype(int)], np.full((h, w), 255)]).astype(np.uint8)

UP = -1
class Model:
    def __init__(s, name, mats, tex=TEX):
        s.name = name; s.bones = {}; s.order = []; s.atlas = Atlas(tex, mats); s.var = 0
    def bone(s, name, parent=None, pivot=(0, 0, 0), rot=None):
        b = {'name': name}
        if parent: b['parent'] = parent; assert parent in s.bones, parent
        b['pivot'] = n2(pivot)
        if rot: b['rotation'] = n2(rot)
        b['cubes'] = []; s.bones[name] = b; s.order.append(name); return name
    def box(s, bone, lo, hi, mat, rot=None, pivot=None, faces=None, skip=()):
        lo, hi = np.minimum(lo, hi).astype(float), np.maximum(lo, hi).astype(float); d = hi - lo
        s.var += 1; v = s.var % 5; uv = {}
        for f, (w, h, side) in {'north': (d[0], d[1], 'end'), 'south': (d[0], d[1], 'end'), 'east': (d[2], d[1], 'side'),
                               'west': (d[2], d[1], 'side'), 'up': (d[0], d[2], 'up'), 'down': (d[0], d[2], 'down')}.items():
            if f in skip: continue
            uv[f] = s.atlas.face((faces or {}).get(f, mat), side, w, h, v)
        c = {'origin': n2(lo), 'size': n2(d), 'uv': uv}
        if rot is not None:
            c['pivot'] = n2(pivot if pivot is not None else (lo + hi) / 2); c['rotation'] = n2(rot)
        s.bones[bone]['cubes'].append(c); return c
    def cyl(s, bone, cx, cy, r, z0, z1, mat, n=8, jitter=.003, skip=(), turn=0.):
        """n-gon prism along z out of n/2 rotated slabs. Every facet gets the shade of the way it faces: mat+2 on the upper corner, mat-2 below."""
        t = r * math.tan(math.pi / n)
        for i in range(n // 2):
            j = jitter * i; a = 360/n*i + turn; up = math.sin(math.radians(a)); sh = lambda u: f"{mat}{('-2','-1','','+1','+2')[int(np.clip(round(u*2.6), -2, 2))+2]}" if mat+'+1' in s.atlas.mats else mat
            s.box(bone, (cx - r, cy - t, z0 + j), (cx + r, cy + t, z1 - j), mat, rot=(0, 0, a), pivot=(cx, cy, z0), skip=('up', 'down', *skip), faces={'west': sh(UP*up), 'east': sh(-UP*up)})
    def json(s):
        out = []
        for n in s.order:
            b = dict(s.bones[n])
            if not b['cubes']: b.pop('cubes')
            out.append(b)
        return {'format_version': '1.12.0', 'minecraft:geometry': [{'description': {'identifier': 'geometry.' + s.name,
            'texture_width': s.atlas.size, 'texture_height': s.atlas.size, 'visible_bounds_width': 4, 'visible_bounds_height': 3,
            'visible_bounds_offset': [0, 0.5, 0]}, 'bones': out}]}
    def save(s, geo, tex):
        json.dump(s.json(), open(geo, 'w'), separators=(',', ':')); Image.fromarray(s.atlas.img).save(tex)

FONT = {'R':'110101110101101','A':'010101111101101','G':'011100101101011','I':'111010010010111','N':'110101101101101','B':'110101110101110',
        'U':'101101101101111','L':'100100100100111',' ':'0'*15,'4':'101101111001001','M':'101111111101101','.':'000000000000010','C':'011100100100011',
        'O':'111101101101111','T':'111010010010010','5':'111100110001110',
        'D':'110101101101110','1':'010110010010111','8':'111101111101111','7':'111001010010010'}
def text_art(txt, fg, bg):
    W = len(txt) * 4 + 1; a = np.zeros((7, W, 4), np.uint8); a[..., :3] = bg; a[..., 3] = 255
    for i, ch in enumerate(txt):
        for k, b in enumerate(FONT[ch]):
            if b == '1': a[1 + k // 3, 1 + i * 4 + k % 3, :3] = fg
    return a
