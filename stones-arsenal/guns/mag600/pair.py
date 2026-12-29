"""The two guns of the pair, their loaders and the arms must stay clear of the other side: oriented-box test over every animation, one of the reloads."""
import sys, numpy as np, akimbo
from concurrent.futures import ProcessPoolExecutor
from view import *
A, G, T = akimbo.make() if __name__ == '__main__' else (None,)*3
sc = Scene('out/mag600_akimbo.geo.json', 'out/mag600_akimbo.png') if A else None; ARM = {'l': 'lefthand_pos', 'r': 'righthand_pos'}
def boxes(s):
    o = []; q = ARM[s]; x0, y0, z0, x1, y1, z1 = SKIN[q]; P = np.array(sc.b[q]['pivot'], float); o.append(('arm', q, np.array([(x0+x1)/2+P[0], -(y0+y1)/2, (z0+z1)/2])-P*F, np.eye(3), np.array([2., 6, 2])))
    for n, b in sc.b.items():
        if not n.endswith('_'+s) or n.startswith(('fresh', 'case')): continue
        for c in b.get('cubes', []):
            a, z = np.array(c['origin'], float), np.array(c['size'], float); p = np.array(c.get('pivot', b['pivot']), float); M = R(*c['rotation']) if 'rotation' in c else np.eye(3); o.append(('loader' if n.startswith('loader') else 'gun', n, (p-b['pivot'])*F+M@((a+z/2-p)*F), M, z/2))
    return o
def apart(a, b):
    ca, X, ea = a; cb, Y, eb = b; d = cb-ca
    for v in [X[:, i] for i in range(3)]+[Y[:, i] for i in range(3)]+[np.cross(X[:, i], Y[:, j]) for i in range(3) for j in range(3)]:
        k = np.linalg.norm(v)
        if k > 1e-6 and abs(d@v) > np.abs(X.T@v)@ea+np.abs(Y.T@v)@eb: return True
    return False
def look(q):
    n, t = q; m = sc.mats([(A['static_idle'], 0, False), (A[n], t, n.startswith(('shoot', 'run')))]); W = {}
    for s in 'lr':
        W[s] = []
        for k, b, c, M, e in BX[s]:
            S = np.linalg.norm(m[b][0], axis=0)
            if S.min() > .01: W[s].append((k, b, (m[b][1]+m[b][0]@c, m[b][0]/S@M, e*S)))
    hit = set()
    C = np.array([x[2][0] for x in W['r']]); r = np.array([np.linalg.norm(x[2][2]) for x in W['r']])
    for k, b, x in W['l']:
        for i in np.nonzero(np.linalg.norm(C-x[0], axis=1) < r+np.linalg.norm(x[2]))[0]:
            if not apart(x, W['r'][i][2]): hit.add((b, W['r'][i][1]))
    return n, t, hit
if __name__ == '__main__':
    BX = {s: boxes(s) for s in 'lr'}; J = [(n, float(t)) for n, a in A.items() if not n.startswith(('side', 'ready', 'reload_tactical')) for t in np.arange(0, a['animation_length']+1e-6, 1/20)]; H = {}
    with ProcessPoolExecutor(4) as ex:
        for n, t, h in ex.map(look, J, chunksize=8):
            for p in h: H.setdefault((n, p), []).append(t)
    for (n, p), t in sorted(H.items()): print('TOUCH', n, *p, f'{t[0]:.2f}..{t[-1]:.2f}', len(t))
    print('clear' if not H else f'{len(H)} touch'); sys.exit(bool(H))
