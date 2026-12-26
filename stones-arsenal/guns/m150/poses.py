from view import *
PV = {'l': np.array([-6, 19, 0.]), 'r': np.array([6, 19, 0.])}
def hand(side, palm, fore, roll=0, sc=(1, 1.4, 1)):
    return {'position': [round(float(x), 3) for x in np.array(palm) - PV[side]], 'rotation': euler_for(fore, roll), 'scale': list(sc)}

def glide(way, dt=1/30):
    """Smooth path through {t: vector} without overshoot: eases in and out of every rest, sampled so linear keys follow it."""
    T = np.array(sorted(way), float); V = np.array([way[t] for t in sorted(way)], float); h = np.diff(T)[:, None]; s = np.diff(V, axis=0)/h; m = np.zeros_like(V)
    a, b = s[:-1], s[1:]; same = a*b > 0; m[1:-1][same] = (2*a*b/np.where(same, a+b, 1))[same]
    def at(t):
        i = int(np.clip(np.searchsorted(T, t, 'right')-1, 0, len(T)-2)); d = T[i+1]-T[i]; u = min(1, max(0, (t-T[i])/d))
        return (1+2*u)*(1-u)**2*V[i] + u*(1-u)**2*d*m[i] + u*u*(3-2*u)*V[i+1] + u*u*(u-1)*d*m[i+1]
    return at, sorted({*map(float, T), *[round(float(t), 4) for t in np.arange(T[0], T[-1], dt)]})
def carried(p, pivot, off, rot):  # where a point of a bone ends up once the bone is moved and turned
    pivot = np.array(pivot, float); return pivot + np.array(off, float) + F*(R(*rot) @ (F*(np.array(p, float)-pivot)))
