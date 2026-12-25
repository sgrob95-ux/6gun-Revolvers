"""Seen from the player's eye, the two barrels must not cross on screen in any akimbo animation."""
import json, sys, numpy as np
from view import *
bad = 0
for g in ('peacemaker', 'raging_bull'):
    sc = Scene(f'../../mod/src/main/resources/assets/sixgun/geo_models/gun/{g}_akimbo_geo.json', f'../../mod/src/main/resources/assets/sixgun/textures/gun/uv/{g}.png')
    A = json.load(open(f'../../mod/src/main/resources/assets/sixgun/animations/{g}_akimbo.animation.json'))['animations']; eye = np.array(sc.b['idle_view']['pivot'], float)*F
    for n, a in A.items():
        if n.startswith('side') or n == 'reload_empty': continue
        hits = []; low = 9
        for t in np.arange(0, a['animation_length']+1e-6, 1/40):
            m = sc.mats([(A['static_idle'], 0, False), (a, t, n.startswith('shoot'))]); P = {}
            for s in 'rl':
                for b in ('muzzle_', 'hammer_'):
                    v = m[b+s][1]-eye; P[b+s] = v[:2]/max(abs(v[2]), .1)
            c = lambda a, b, p: np.sign((b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]))
            r, q, l, k = P['muzzle_r'], P['hammer_r'], P['muzzle_l'], P['hammer_l']
            low = min(low, np.hypot(*(r-l)))
            if c(r, q, l) != c(r, q, k) and c(l, k, r) != c(l, k, q) and max(r[1], q[1]) > -.8 and max(l[1], k[1]) > -.8: hits.append(round(float(t), 2))
        if hits: bad += 1; print('CROSS', g, n, hits[0], '..', hits[-1], len(hits))
        if n.startswith('reload'): print(g, n, 'closest muzzles on screen', round(float(low), 2))
print('barrels clear' if not bad else f'{bad} animations cross'); sys.exit(bool(bad))
