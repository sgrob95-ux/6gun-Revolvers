"""Software renderer that repeats TaCZ's bone maths, so a frame here matches the first-person view."""
import json, math
import numpy as np
np.seterr(all='ignore')
from PIL import Image

def R(x, y, z):
    x, y, z = map(math.radians, (x, y, z)); cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]) @ np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]) @ np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
F = np.array([1, -1, 1.])
SKIN = {'lefthand_pos': (-8, 8, -2, -4, 20, 2), 'righthand_pos': (4, 8, -2, 8, 20, 2)}

def key(v):
    if isinstance(v, dict): return v.get('pre', v.get('post')), v.get('post', v.get('pre')), v.get('lerp_mode') == 'catmullrom'
    return v, v, False
def spline(p0, p1, p2, p3, t):
    a = (p2 - p0) * .5; b = (p3 - p1) * .5
    return (2*p1 - 2*p2 + a + b)*t**3 + (-3*p1 + 3*p2 - 2*a - b)*t*t + a*t + p1
def sample(ch, t):
    if isinstance(ch, (int, float)): return np.array([ch]*3, float)
    if isinstance(ch, list): return np.array(ch, float)
    ks = sorted((float(k), key(v)) for k, v in ch.items())
    if t <= ks[0][0]: return np.array(ks[0][1][1], float)
    for i in range(len(ks) - 1):
        a, b = ks[i], ks[i+1]
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0]); f = np.array(a[1][1], float); g = np.array(b[1][0], float)
            if a[1][2] or b[1][2]:
                p = np.array(ks[max(i-1, 0)][1][1], float); n = np.array(ks[min(i+2, len(ks)-1)][1][0], float); return spline(p, f, g, n, u)
            return f*(1-u) + g*u
    return np.array(ks[-1][1][1], float)

class Scene:
    def __init__(s, geo, tex):
        g = json.load(open(geo))['minecraft:geometry'][0]; s.tex = np.array(Image.open(tex).convert('RGBA'))
        s.ts = g['description']['texture_width'], g['description']['texture_height']
        s.b = {b['name']: b for b in g['bones']}; s.q = {}
        for n, b in s.b.items():
            L = []
            for c in b.get('cubes', []):
                o = np.array(c['origin'], float); e = o + c['size']; p = np.array(c.get('pivot', b['pivot']), float)
                M = R(*c['rotation']) if 'rotation' in c else np.eye(3); base = (p - b['pivot']) * F
                lo = np.minimum(o*F, e*F) - p*F; hi = np.maximum(o*F, e*F) - p*F
                V = lambda a, bb, cc: base + M @ np.array([(lo, hi)[a][0], (lo, hi)[bb][1], (lo, hi)[cc][2]])
                v = [None, V(0,0,0), V(1,0,0), V(1,1,0), V(0,1,0), V(0,0,1), V(1,0,1), V(1,1,1), V(0,1,1)]
                for f, ids in {'up': (6,5,1,2), 'down': (3,4,8,7), 'east': (1,5,8,4), 'north': (2,1,4,3), 'west': (6,2,3,7), 'south': (5,6,7,8)}.items():
                    if f in c['uv']:
                        u, w = c['uv'][f]['uv']; du, dv = c['uv'][f]['uv_size']
                        L.append((np.array([v[i] for i in ids]), np.array([[u+du,w],[u,w],[u,w+dv],[u+du,w+dv]], float), None))
            if n in SKIN:
                x0,y0,z0,x1,y1,z1 = SKIN[n]; P = np.array(b['pivot'])*F; C = [np.array([x + b['pivot'][0], -y, z], float) - P for x in (x0,x1) for y in (y0,y1) for z in (z0,z1)]
                sleeve = lambda k: (205,160,130)
                cols = [(110,75,140)]*9 + [(214,168,138)]*3
                for k in range(12):                       # sliced so parts behind the camera can be dropped
                    lo_, hi_ = k/12, (k+1)/12; S = [C[i] + ((C[i^2]-C[i])*lo_ if not i & 2 else (C[i^2]-C[i])*(1-hi_)) for i in range(8)]
                    for ids in ((0,1,3,2),(4,5,7,6),(0,2,6,4),(1,3,7,5)): L.append((np.array([S[i] for i in ids]), None, cols[k]))
                L.append((np.array([C[i] for i in (2,3,7,6)]), None, cols[11]))
            s.q[n] = L
    def mats(s, layers):
        """layers: list of (anim, t, blend)"""
        out = {}
        st = {n: [np.zeros(3), np.zeros(3), np.ones(3)] for n in s.b}
        for an, t, bl in layers:
            for n, ch in an.get('bones', {}).items():
                if n not in st: continue
                if 'position' in ch: v = sample(ch['position'], t); st[n][0] = st[n][0] + v if bl else v
                if 'rotation' in ch: v = sample(ch['rotation'], t); st[n][1] = st[n][1] + v if bl else v
                if 'scale' in ch: v = sample(ch['scale'], t); st[n][2] = st[n][2] * v if bl else v
        def m(n):
            if n in out: return out[n]
            b = s.b[n]; par = b.get('parent'); pv = np.array(b['pivot'], float)*F
            if par: PM, PT = m(par); rel = pv - np.array(s.b[par]['pivot'], float)*F
            else: PM, PT = np.eye(3), np.zeros(3); rel = pv
            pos, rot, sc = st[n]; T = PT + PM @ (rel + pos*F)
            M = PM @ R(*b.get('rotation', (0,0,0))) @ R(*rot) @ np.diag(sc); out[n] = (M, T); return out[n]
        for n in s.b: m(n)
        return out
    def render(s, layers, view='idle_view', size=(640, 400), fov=60, hands=True, only=None, bg=(120,150,185), eye=None, ortho=None):
        W, H = size; img = np.zeros((H, W, 4), np.uint8); img[..., :3] = bg; img[..., 3] = 255 if bg != (0,0,0) else 0; zb = np.full((H, W), 1e9)
        mm = s.mats(layers); VM, VT = (R(*s.b[view].get('rotation', (0,0,0))), np.array(s.b[view]['pivot'], float)*F) if eye is None else (R(*eye[1]), np.array(eye[0], float)*F)
        f = H/2/math.tan(math.radians(fov/2)); L = np.array([.35, .8, .5]); L /= np.linalg.norm(L)
        for n, qs in s.q.items():
            if (not hands and n in SKIN) or (only and not only(n)): continue
            M, T = mm[n]
            for P, uv, col in qs:
                p = (P @ M.T + T - VT) @ VM            # inverse view rotation
                p = p * np.array([-1, -1, 1])          # 180 deg about z -> screen space
                if (p[:, 2] > -.5).any():
                    if ortho is None: continue
                nr = np.cross(p[1]-p[0], p[2]-p[0]); ln = np.linalg.norm(nr)
                if ln < 1e-9: continue
                nr = nr/ln; nr = nr if nr[2] > 0 or nr @ -p[0] > 0 else -nr
                sh = .62 + .38*max(0, nr @ L) + .1*max(0, nr[2])
                d = -p[:, 2] if ortho is None else np.ones(4)
                k = f/d if ortho is None else np.full(4, ortho)
                X = W/2 + p[:, 0]*k; Y = H/2 - p[:, 1]*k
                for tri in ((0,1,2),(0,2,3)):
                    i = list(tri); x, y, iz = X[i], Y[i], 1/d[i]; zz = -p[i, 2]
                    x0, x1, y0, y1 = max(0, int(x.min())), min(W-1, int(x.max())+1), max(0, int(y.min())), min(H-1, int(y.max())+1)
                    if x0 > x1 or y0 > y1: continue
                    ar = (x[1]-x[0])*(y[2]-y[0]) - (x[2]-x[0])*(y[1]-y[0])
                    if abs(ar) < 1e-9: continue
                    gy, gx = np.mgrid[y0:y1+1, x0:x1+1]; gx = gx + .5; gy = gy + .5
                    b1 = ((gx-x[0])*(y[2]-y[0]) - (x[2]-x[0])*(gy-y[0]))/ar; b2 = ((x[1]-x[0])*(gy-y[0]) - (gx-x[0])*(y[1]-y[0]))/ar; b0 = 1-b1-b2
                    ins = (b0 >= -1e-6) & (b1 >= -1e-6) & (b2 >= -1e-6)
                    if not ins.any(): continue
                    q = b0*iz[0] + b1*iz[1] + b2*iz[2]
                    z = 1/q if ortho is None else b0*zz[0] + b1*zz[1] + b2*zz[2]
                    sub = zb[y0:y1+1, x0:x1+1]; ok = ins & (z < sub)
                    if not ok.any(): continue
                    if uv is None: c = np.array(col)[None]*sh; ok2 = ok
                    else:
                        w = [b0*iz[0]/q, b1*iz[1]/q, b2*iz[2]/q]; t = uv[i]
                        u = np.clip((w[0]*t[0,0]+w[1]*t[1,0]+w[2]*t[2,0])[ok].astype(int), 0, s.tex.shape[1]-1); v = np.clip((w[0]*t[0,1]+w[1]*t[1,1]+w[2]*t[2,1])[ok].astype(int), 0, s.tex.shape[0]-1)
                        c = s.tex[v, u, :3]*sh; ok2 = ok
                    sub[ok2] = z[ok2]; r = img[y0:y1+1, x0:x1+1]; r[ok2, :3] = np.clip(c, 0, 255); r[ok2, 3] = 255
        return Image.fromarray(img)

def euler_for(fore, roll=0):
    """Euler angles that point a hand bone's forearm along `fore` (palm -> elbow, model space)."""
    a = np.array(fore, float)*F; a /= np.linalg.norm(a)
    up = np.array([1., 0, 0]); x = up - a*(up @ a); x /= np.linalg.norm(x); z = np.cross(x, a)
    c, s_ = math.cos(math.radians(roll)), math.sin(math.radians(roll)); X = c*x + s_*z; Z = np.cross(X, a); M = np.stack([X, a, Z], 1)
    y = math.asin(max(-1, min(1, -M[2,0]))); return [round(math.degrees(v), 3) for v in (math.atan2(M[2,1], M[2,2]), y, math.atan2(M[1,0], M[0,0]))]
