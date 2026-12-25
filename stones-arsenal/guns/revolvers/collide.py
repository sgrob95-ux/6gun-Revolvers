"""Arms and guns of the two sides must never touch: oriented-box test over every akimbo animation."""
import json, sys, numpy as np
from view import *
AR = {'l': ('lefthand_pos', (-8, 8, -2, -4, 20, 2)), 'r': ('righthand_pos', (4, 8, -2, 8, 20, 2))}
def boxes(sc, geo, s):
    out = []; n, (x0,y0,z0,x1,y1,z1) = AR[s]; P = np.array(sc.b[n]['pivot'], float); c = np.array([(x0+x1)/2+P[0], (y0+y1)/2, (z0+z1)/2]) - P
    out.append(('arm', n, c*F, np.eye(3), np.array([2., 6, 2])))
    for n, b in sc.b.items():
        if not n.endswith('_'+s) or n.startswith(('loader','fresh','case','spent','loose')): continue
        for q in b.get('cubes', []):
            o, z = np.array(q['origin'], float), np.array(q['size'], float); p = np.array(q.get('pivot', b['pivot']), float); M = R(*q['rotation']) if 'rotation' in q else np.eye(3)
            out.append(('gun', n, (p-b['pivot'])*F + M @ ((o+z/2-p)*F), M, z/2))
    return out
def hit(a, b):
    ca, A, ea = a; cb, B, eb = b; d = cb-ca; ax = [A[:,i] for i in range(3)]+[B[:,i] for i in range(3)]+[np.cross(A[:,i],B[:,j]) for i in range(3) for j in range(3)]
    for v in ax:
        n = np.linalg.norm(v)
        if n < 1e-6: continue
        v = v/n
        if abs(d@v) > (np.abs(A.T@v)@ea) + (np.abs(B.T@v)@eb): return False
    return True
bad = 0
for g in ('peacemaker', 'raging_bull'):
    geo = f'../../mod/src/main/resources/assets/sixgun/geo_models/gun/{g}_akimbo_geo.json'; sc = Scene(geo, f'../../mod/src/main/resources/assets/sixgun/textures/gun/uv/{g}.png'); A = json.load(open(f'../../mod/src/main/resources/assets/sixgun/animations/{g}_akimbo.animation.json'))['animations']
    B = {s: boxes(sc, geo, s) for s in 'lr'}
    for n, a in A.items():
        if n == 'reload_empty' or n.startswith('side'): continue
        ts = np.arange(0, a['animation_length']+1e-6, 1/20); H = []
        for t in ts:
            m = sc.mats([(A['static_idle'], 0, False), (a, t, n.startswith('shoot'))])
            W = {s: [(k, (m[b][1]+m[b][0]@c, m[b][0]@M, e)) for k, b, c, M, e in B[s]] for s in 'lr'}
            for s, o in ('lr', 'rl'):
                arm = W[s][0][1]
                for k, x in W[o]:
                    if (k == 'gun' or s == 'l') and np.linalg.norm(x[0]-arm[0]) < 6.7+np.linalg.norm(x[2]) and hit(arm, x): H.append((round(float(t),2), s+'-arm/'+o+'-'+k)); break
        if H: bad += 1; print('TOUCH', g, n, H[0], '...', H[-1], len(H))
print('arms clear' if not bad else f'{bad} animations touch'); sys.exit(bool(bad))
