"""Tiny modelling kit: builds TaCZ/Bedrock 1.12 geometry with auto-packed per-face textures."""
import json, math, random
import numpy as np
from PIL import Image

PX = 10          # texture pixels per model unit
TEX = 512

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
    def world(s, mat, w, h, at):
        """Texture painted in gun space, so clouds and grain run on across neighbouring parts. at(u, v) -> y, z"""
        m = s.mats[mat]; pw = max(1, min(120, round(w * PX))); ph = max(1, min(120, round(h * PX)))
        vv, uu = np.mgrid[0:ph, 0:pw]; y, z = at((uu+.5)/pw, (vv+.5)/ph); L = 1 + s.rng.normal(0, m.get('n', .02), (ph, pw))
        if m.get('case'):
            f = np.sin(z*3.1+1.5*np.sin(y*3.4+1)) + np.sin(y*3.3+2+1.2*np.sin(z*2.6+.5)); pal = np.array([[74,84,104],[96,99,108],[122,112,98],[88,84,100]], float)
            q = np.clip((f+2)/4*3, 0, 2.999); i = q.astype(int); t = (q-i)[..., None]; c = pal[i]*(1-t)+pal[i+1]*t
        else: c = np.array(m['c'], float)[None, None]; L = L + m['grain']*(.5*np.sin(y*14+1.2*np.sin(z*1.1)) + .35*np.sin(y*31+.8*np.sin(z*2.3+1)))
        out = np.full((ph, pw, 4), 255, np.uint8); out[..., :3] = np.clip(c*L[..., None], 0, 255); u, v = s.place(out); return {'uv': [u, v], 'uv_size': [pw, ph]}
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
        base = np.array(m['c'], float); g = s.rng
        L = np.ones((h, w)) + g.normal(0, m.get('n', .02), (h, w))
        if m.get('along'):                       # wood on a chain of parts: streaks line up from one part to the next
            x = np.linspace(0, 1, w)[None] if side != 'end' or 1 else 0
            L = L + m['along'] * (np.sin(x*17+.6) + .6*np.sin(x*41+2))*.5
        if m.get('grain'):                       # wood: long wavy streaks
            yy, xx = np.mgrid[0:h, 0:w]
            L += m['grain'] * np.sin(xx * 1.25 + 1.3 * np.sin(yy * .33) + g.uniform(0, 6)) * .5
            L += m['grain'] * .5 * np.sin(xx * .5 + yy * .21)
        if m.get('brush'):                       # brushed steel
            L += np.repeat(g.normal(0, m['brush'], (h, 1)), w, 1)
        L *= {'up': 1.07, 'down': .80, 'side': 1.0, 'end': .92}[side]
        if min(w, h) >= 4:                       # worn, brighter edges
            e = m.get('edge', .10); L[0, :] += e; L[-1, :] -= e; L[:, 0] += e * .4; L[:, -1] -= e * .4
        c = base[None, None] * L[..., None]
        if m.get('case'):                        # colour case hardening: blue / straw / purple clouds
            yy, xx = np.mgrid[0:h, 0:w]; p = g.uniform(0, 6, 4)
            f = np.sin(xx*.3+p[0]+1.5*np.sin(yy*.35+p[1])) + np.sin(yy*.36+p[2]+1.2*np.sin(xx*.27+p[3]))
            pal = np.array([[74,84,104],[96,99,108],[122,112,98],[88,84,100]], float)
            q = np.clip((f+2)/4*3, 0, 2.999); i = q.astype(int); t = (q-i)[..., None]
            c = (pal[i]*(1-t)+pal[i+1]*t) * L[..., None]
        out = np.full((h, w, 4), 255, np.uint8); out[..., :3] = np.clip(c, 0, 255); return out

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
        s.var += 1; v = s.var % 3; uv = {}
        for f, (w, h, side) in {'north': (d[0], d[1], 'end'), 'south': (d[0], d[1], 'end'), 'east': (d[2], d[1], 'side'),
                               'west': (d[2], d[1], 'side'), 'up': (d[0], d[2], 'up'), 'down': (d[0], d[2], 'down')}.items():
            if f in skip: continue
            if f in ('east', 'west') and s.atlas.mats[mat].get('world') and not faces:
                a = math.radians(rot[0]) if rot is not None else 0; pv = pivot if pivot is not None else (lo+hi)/2; sg = f == 'east'
                def at(u, v_, a=a, pv=pv, sg=sg):
                    y = hi[1]-v_*d[1]-pv[1]; z = (hi[2]-u*d[2] if sg else lo[2]+u*d[2])-pv[2]; return pv[1]+math.cos(a)*y+math.sin(a)*z, pv[2]-math.sin(a)*y+math.cos(a)*z
                uv[f] = s.atlas.world(mat, w, h, at); continue
            uv[f] = s.atlas.face((faces or {}).get(f, mat), side, w, h, v)
        c = {'origin': n2(lo), 'size': n2(d), 'uv': uv}
        if rot is not None:
            c['pivot'] = n2(pivot if pivot is not None else (lo + hi) / 2); c['rotation'] = n2(rot)
        s.bones[bone]['cubes'].append(c); return c
    def cyl(s, bone, cx, cy, r, z0, z1, mat, n=8, jitter=.003, skip=()):
        """n-gon prism along z out of n/2 rotated slabs."""
        t = r * math.tan(math.pi / n)
        for i in range(n // 2):
            j = jitter * i
            s.box(bone, (cx - r, cy - t, z0 + j), (cx + r, cy + t, z1 - j), mat, rot=(0, 0, 360 / n * i + (0)), pivot=(cx, cy, z0), skip=skip)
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
