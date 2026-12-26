"""Arms must stay out of the gun and of each other: oriented-box test over every animation.
Holding is allowed: the right hand may touch the stock, the left hand the forend, while they rest there.
collide.py [animation...]"""
import sys, numpy as np, anims
from view import *
from concurrent.futures import ProcessPoolExecutor
ARGS = sys.argv[1:]; A = anims.swarm32(); sc = Scene('out/swarm32.geo.json', 'out/swarm32.png'); AR = {'l': 'lefthand_pos', 'r': 'righthand_pos'}
def boxes():
    o = []
    for n, b in sc.b.items():
        if n.startswith(('loose_shell', 'chamber_shell', 'chamber_bullet')): continue
        for q in b.get('cubes', []):
            a, z = np.array(q['origin'], float), np.array(q['size'], float); p = np.array(q.get('pivot', b['pivot']), float); M = R(*q['rotation']) if 'rotation' in q else np.eye(3)
            o.append((n, (p-b['pivot'])*F + M @ ((a+z/2-p)*F), M, z/2))
    return o
BX = boxes()
def depth(a, b):                  # penetration depth of two boxes, 0 if apart
    ca, X, ea = a; cb, Y, eb = b; d = cb-ca; best = 9
    for v in [X[:,i] for i in range(3)]+[Y[:,i] for i in range(3)]+[np.cross(X[:,i], Y[:,j]) for i in range(3) for j in range(3)]:
        n = np.linalg.norm(v)
        if n < 1e-6: continue
        v = v/n; g = np.abs(X.T@v)@ea + np.abs(Y.T@v)@eb - abs(d@v)
        if g <= 0: return 0
        best = min(best, g)
    return best
def arm(m, s):
    n = AR[s]; M, T = m[n]; k = np.linalg.norm(M, axis=0); x0, y0, z0, x1, y1, z1 = SKIN[n]; P = np.array(sc.b[n]['pivot'], float); c = np.array([(x0+x1)/2, -(y0+y1)/2, (z0+z1)/2]) - P*F
    c = np.array([(x0+x1)/2 + P[0], -(y0+y1)/2, (z0+z1)/2]) - P*F; return T + M@c, M/k, np.array([2, 6, 2])*k
def frame(a):
    n, t = a; m = sc.mats([(A['static_idle'], 0, False), (A[n], t, n.startswith('shoot'))]); L, R_ = arm(m, 'l'), arm(m, 'r'); hit = {}
    g = depth(L, R_);  hit['arms'] = g
    for b, c, M, e in BX:
        q = m[b]; box = (q[1]+q[0]@c, q[0]@M, e)
        for s, x in (('l', L), ('r', R_)):
            if np.linalg.norm(box[0]-x[0]) > 9.5+np.linalg.norm(e): continue
            g = depth(x, box); k = s+':'+b; hit[k] = max(hit.get(k, 0), g)
    return n, t, {k: round(float(v), 2) for k, v in hit.items() if v > .05}
if __name__ == '__main__':
    J = [(n, float(t)) for n in (ARGS or [k for k in A if k != 'static_idle']) for t in np.arange(0, A[n]['animation_length']+1e-6, 1/30)]
    out = {}
    with ProcessPoolExecutor(4) as ex:
        for n, t, h in ex.map(frame, J, chunksize=8):
            for k, v in h.items(): out.setdefault((n, k), []).append((t, v))
    for (n, k), v in sorted(out.items()): w = max(v, key=lambda x: x[1]); print(f'{n:14s} {k:12s} {v[0][0]:.2f}..{v[-1][0]:.2f} n={len(v)} worst {w[1]} @ {w[0]:.2f}')
