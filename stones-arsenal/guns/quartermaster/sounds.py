"""Synthesizes the sounds of the Quartermaster with the tools of the SSIAR's. Nothing is sampled."""
import importlib.util, os
import numpy as np
_s = importlib.util.spec_from_file_location('ssiar_sounds', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ssiar', 'sounds.py')); S = importlib.util.module_from_spec(_s); _s.loader.exec_module(S)
SR, t_, sweep, band, env, at, room, click, noise, write = S.SR, S.t_, S.sweep, S.band, S.env, S.at, S.room, S.click, S.noise, S.write

def plate(f, d, seed, L=.7):
    """A struck steel plate."""
    t = t_(L); r = np.random.default_rng(seed); return sum(np.sin(2*np.pi*f*k*t+r.uniform(0, 6))*np.exp(-t/(d/k**.6))/k**.7 for k in (1, 1.47, 2.09, 2.76, 3.41, 4.33))*.4+band(noise(L, seed+1), 400, 7000)*env(t, .0006, .012)*1.6
def summon():
    """Two low horn calls over a rumble, and a heavy lock that falls shut."""
    L = 3.4; t = t_(L); horn = lambda f, l: (lambda q: np.tanh(2.2*sum(np.sin(2*np.pi*f*k*q+.3*np.sin(2*np.pi*4.5*q))/k**1.2 for k in range(1, 9)))*np.minimum(1, q/.09)*np.clip((l-q)/.3, 0, 1))(t_(l))
    rumble = band(noise(L, 81), 25, 140)*np.minimum(1, t/.8)*np.clip((L-t)/.8, 0, 1)*3
    return room(at(L, (0, rumble), (.05, horn(73.4, 1.2)*.6), (1.2, horn(98, 1.5)*.7), (1.2, horn(146.8, 1.5)*.3), (2.75, plate(95, .3, 82)*1.8), (2.76, band(noise(.3, 83), 40, 500)*env(t_(.3), .001, .07)*4)), .5, 1.6)
def scroll(seed): return at(.1, (0, click(1500, .006, seed, .06)*.8), (.022, click(780, .009, seed+1, .07)))
def swap(): return at(.45, (0, click(620, .012, 91)), (.07, band(noise(.12, 92), 700, 5000)*env(t_(.12), .05, .03)*.7), (.17, click(410, .02, 93)*1.2), (.26, click(1150, .008, 94)*.7))
def hurt(seed): return room(plate(210+37*(seed % 5), .06, seed, .35)+band(noise(.35, seed+7), 60, 420)*env(t_(.35), .001, .04)*2.5, .2, .3)
def refit():
    """Steam, a ratchet and two locks."""
    L = 2.3; t = t_(L); hiss = band(noise(L, 95), 1800, 11000)*np.minimum(1, t/.02)*np.exp(-t/.45)*1.3; r = [(.35+.075*i, click(700+22*i, .008, 100+i)*.8) for i in range(16)]
    return room(at(L, (0, hiss), *r, (1.65, plate(130, .2, 96)*1.4), (1.9, plate(174, .2, 97)*1.4)), .3, .8)
def leap(): t = t_(.8); return room(band(noise(.8, 98), 150, 3200)*env(t, .03, .16)*2.6+np.tanh(2*sweep(60+130*np.exp(-t/.1)))*env(t, .002, .12), .3, .6)
def lock(): t = t_(.5); g = ((t < .09) | ((t > .14) & (t < .23)) | ((t > .28) & (t < .5))).astype(float); g = np.convolve(g, np.ones(200)/200, 'same'); return (np.sin(2*np.pi*1650*t)+.4*np.sin(2*np.pi*3300*t))*g
def death():
    """Something large runs down and falls over."""
    L = 3.2; t = t_(L); f = 190*np.exp(-t/.8)+28; down = np.tanh(2.5*sweep(f)+1.2*sweep(f*1.51))*np.clip((2-t)/1.2, 0, 1)*.6
    return room(at(L, (0, down), (.3, plate(240, .1, 110)), (.75, plate(180, .15, 112)), (1.3, plate(80, .4, 114)*2.2), (1.31, band(noise(.6, 115), 30, 400)*env(t_(.6), .002, .16)*5), (1.75, plate(320, .06, 116)*.6), (1.95, plate(290, .05, 118)*.4)), .5, 1.4)
WORLD = {'summon': (summon, .95), **{f'scroll_{i}': (lambda i=i: scroll(120+3*i), .5) for i in (1, 2, 3)}, 'swap': (swap, .7), **{f'hurt_{i}': (lambda i=i: hurt(130+i), .7) for i in (1, 2, 3)}, 'refit': (refit, .85), 'leap': (leap, .8), 'lock': (lock, .4), 'death': (death, .95)}
FILES = {'summon': ['summon'], 'scroll': ['scroll_1', 'scroll_2', 'scroll_3'], 'swap': ['swap'], 'hurt': ['hurt_1', 'hurt_2', 'hurt_3'], 'refit': ['refit'], 'leap': ['leap'], 'lock': ['lock'], 'death': ['death']}
FAR = {'summon': 96, 'death': 96, 'refit': 64, 'leap': 48, 'lock': 128}
