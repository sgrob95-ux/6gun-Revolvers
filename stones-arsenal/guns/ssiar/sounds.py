"""Synthesizes every sound of the SSIAR from scratch: sines, noise and filters. Nothing is sampled."""
import os, subprocess
import numpy as np
SR = 44100
def t_(L): return np.arange(int(SR*L))/SR
def sweep(f): return np.sin(2*np.pi*np.cumsum(f)/SR)
def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR); g = 1/(1+(f/hi)**6)/(1+(lo/np.maximum(f, 1))**6); return np.fft.irfft(X*g, len(x))
def env(t, a, d): return np.minimum(1, t/a)*np.exp(-np.maximum(0, t-a)/d)
def at(L, *parts):                # parts: (start in seconds, sound)
    o = np.zeros(int(SR*L))
    for s, x in parts: i = int(s*SR); x = x[:len(o)-i]; o[i:i+len(x)] += x
    return o
def room(x, mix=.25, L=.5, seed=9):
    n = np.random.default_rng(seed).normal(0, 1, int(SR*L))*np.exp(-t_(L)/(L/5)); n = band(n, 150, 5000); n /= np.sqrt((n**2).sum()); N = len(x)+len(n)
    return np.concatenate([x, np.zeros(len(n))])+mix*np.fft.irfft(np.fft.rfft(x, N)*np.fft.rfft(n, N), N)
def click(f, d, seed, L=.12): t = t_(L); r = np.random.default_rng(seed); return (sum(np.sin(2*np.pi*f*k*t+r.uniform(0, 6))/k for k in (1, 1.52, 2.31, 3.7))*.5+band(r.normal(0, 1, len(t)), 1500, 9000)*1.2)*env(t, .0008, d)
def noise(L, seed): return np.random.default_rng(seed).normal(0, 1, int(SR*L))

def shot():
    """A plucked string an octave and a fifth apart, a short thump below and a hiss of sparks above."""
    t = t_(.3); f = 310+900*np.exp(-t/.018); s = sweep(f)+.6*sweep(f*1.5+7)+.25*np.sign(sweep(f*.5)); s = np.tanh(1.8*s)*env(t, .0008, .05)
    return room(.75*s+1.1*sweep(62+150*np.exp(-t/.02))*env(t, .001, .055)+.9*band(noise(.3, 1), 2500, 12000)*env(t, .0005, .018), .22, .35)
def scatter():
    """Ten strings plucked almost at once over a heavy thump."""
    L = .55; t = t_(L); r = np.random.default_rng(71); s = sum(np.concatenate([np.zeros(k), sweep(f+700*np.exp(-t/.02))*env(t, .0008, .06)])[:len(t)] for f, k in zip(r.uniform(170, 420, 10), r.integers(0, 700, 10)))/4
    return room(np.tanh(1.6*s)*.8+np.tanh(2.5*sweep(48+190*np.exp(-t/.03)))*env(t, .001, .11)*1.4+band(noise(L, 72), 300, 9000)*env(t, .0006, .04)*2.2+crackle(L, 14, 73)*.5, .35, .7)
def lance():
    """A whip crack that sweeps down, and a long ring after it."""
    L = 1.5; t = t_(L); ring = sum(np.sin(2*np.pi*f*t)*np.exp(-t/d) for f, d in ((1180, .28), (1770, .2), (590, .35)))*.13
    return room(np.sign(sweep(110+3600*np.exp(-t/.022)))*env(t, .0005, .06)*.55+np.tanh(3*sweep(40+260*np.exp(-t/.035)))*env(t, .001, .2)*1.3+band(noise(L, 74), 900, 14000)*env(t, .0004, .03)*2.4+ring+crackle(L, 26, 75)*.5, .5, 1.6)
def stream():
    """The roar of the lightning thrower: a torn mains buzz with sparks all over it. It goes round without a seam."""
    L = 2.; N = int(SR*L); t = t_(L); w = 2*np.pi*t; r = np.random.default_rng(76); buzz = np.tanh(3*(np.sin(100*w+1.5*np.sin(7*w))+.6*np.sin(200*w+2*np.sin(11*w))+.4*np.sin(50*w)))
    X = np.fft.rfft(r.normal(0, 1, N)); f = np.fft.rfftfreq(N, 1/SR); hiss = np.fft.irfft(X/(1+(f/7000)**4)/(1+(500/np.maximum(f, 1))**4), N); hiss /= hiss.std(); gate = np.maximum(0, np.sin(100*w+1.5*np.sin(7*w)))**2
    o = .45*buzz*(1+.3*np.sin(5*w))+.4*hiss*gate*(1+.5*np.sin(3*w)*np.sin(13*w))
    for _ in range(110): d = r.uniform(.002, .009); q = t_(d*6); i = r.integers(0, N); np.add.at(o, (i+np.arange(len(q))) % N, band(r.normal(0, 1, len(q)), 900, 12000)*np.exp(-q/d)*r.uniform(.5, 1.6))
    return np.tanh(.9*o)
def charge():
    """A low mains hum that goes round without a seam: every part of it fits a whole number of times into the two seconds. The mod turns it up while the orb grows."""
    L = 2.; t = t_(L); w = 2*np.pi*t; hum = sum(a*np.sin(60*n*w+n*n*.7) for n, a in ((1, 1), (2, .9), (3, .45), (4, .5), (5, .2), (6, .28), (8, .16), (10, .1), (12, .06)))
    X = np.fft.rfft(noise(L, 2)); f = np.fft.rfftfreq(len(t), 1/SR); fizz = np.fft.irfft(X/(1+(f/3200)**6)/(1+(900/np.maximum(f, 1))**6), len(t)); fizz /= fizz.std()
    return np.tanh(.7*hum)*(1+.06*np.sin(3*w))+.05*fizz*np.maximum(0, np.sin(120*w))**4*(1+.5*np.sin(2*w))
def charge_full(): t = t_(.6); return room(sum(sweep(np.full(len(t), f))*np.where(t > s, np.exp(-np.maximum(0, t-s)/.12), 0)*np.minimum(1, np.maximum(0, t-s)/.004) for f, s in ((880, 0), (1320, .07), (1760, .14)))+crackle(.6, 14, 24)*.4, .3, .5)
def alarm():
    """The hum gone bad, with a low buzzer twice a second in step with the red flashes. It goes round like the hum."""
    L = 1.; t = t_(L); w = 2*np.pi*t; hum = sum(a*np.sin(f*w+i) for i, (f, a) in enumerate(((60, 1), (90, .8), (120, .7), (127, .5), (180, .4), (247, .25)))); q = t % .5; gate = np.minimum(1, q/.012)*np.clip((.2-q)/.03, 0, 1)
    buzz = np.tanh(2.2*(np.sin(220*w)+.7*np.sin(330*w)+.4*np.sin(440*w)))*gate; return np.tanh(1.1*hum)*.7+buzz*.5
def arc(seed):
    """One arc: a hard snap and a few sparks after it."""
    r = np.random.default_rng(seed); L = r.uniform(.16, .3); t = t_(L); return room(band(noise(L, seed), 700, 12000)*env(t, .0006, .009)*1.6+crackle(L, 9, seed+1)*1.3+np.sign(sweep(r.uniform(90, 150)+60*np.exp(-t/.02)))*env(t, .001, .025)*.35, .15, .2)
def surge(): t = t_(1.2); return room(np.tanh(3*sweep(70+420*np.exp(-t/.09)))*env(t, .002, .3)+crackle(1.2, 60, 42)*1.6+band(noise(1.2, 43), 90, 2400)*env(t, .004, .15)*1.8, .4, .9)
def red_burst():
    """A long, deep blast that rolls away."""
    L = 5.; t = t_(L); roll = band(noise(L, 44), 25, 420)*np.exp(-t/1.5)*(1+.5*np.sin(2*np.pi*(3.1*t+.8*np.sin(2*t))))*5; return np.tanh(1.3*room(np.tanh(3*sweep(26+190*np.exp(-t/.1)))*env(t, .003, 1.1)*1.5+roll*np.minimum(1, t/.02)+band(noise(L, 45), 300, 6000)*env(t, .002, .12)*2.5, .5, 2.))
def orb_launch():
    t = t_(1.1); f = 45+260*np.exp(-t/.07); s = np.tanh(3*sweep(f))*env(t, .002, .28); b = band(noise(1.1, 3), 80, 1600)*env(t, .002, .16)*2.2; r = sweep(900*np.exp(-t/.25)+110)*env(t, .01, .2)*.5
    return room(s+b+r, .4, 1.0)
def crackle(L, n, seed):
    r = np.random.default_rng(seed); o = np.zeros(int(SR*L))
    for s in np.sort(r.uniform(0, L*.75, n)): d = r.uniform(.003, .014); q = t_(d*6); x = band(r.normal(0, 1, len(q)), 900, 11000)*np.exp(-q/d)*r.uniform(.4, 1)*(1-s/L); i = int(s*SR); x = x[:len(o)-i]; o[i:i+len(x)] += x
    return o
def zap(seed): t = t_(.28); return room(crackle(.28, 16, seed)*1.6+np.sign(sweep(130+40*np.sin(2*np.pi*37*t)))*env(t, .002, .06)*.35, .15, .25)
def burst():
    t = t_(1.5); return room(np.tanh(2.5*sweep(38+170*np.exp(-t/.06)))*env(t, .002, .4)*1.2+band(noise(1.5, 5), 60, 2600)*env(t, .003, .22)*2.5+crackle(1.5, 60, 6)*1.2+sweep(1400*np.exp(-t/.12)+70)*env(t, .003, .14)*.5, .45, 1.3)
def power_up(): t = t_(.55); f = 160+420*(1-np.exp(-t/.16)); return (sweep(f)+.5*sweep(f*1.5)+.3*sweep(f*2))*np.minimum(1, t/.05)*np.exp(-np.maximum(0, t-.25)/.09)*.5
def cell_out(): t = t_(.35); f = 520*np.exp(-t/.13)+70; return at(.5, (0, click(820, .012, 11)), (.06, band(noise(.2, 12), 600, 4200)*env(t_(.2), .02, .06)*.8), (.02, sweep(f)*env(t, .01, .1)*.4), (.24, click(430, .02, 13)*.6))
def cell_in(): return at(.4, (0, band(noise(.1, 14), 700, 4500)*env(t_(.1), .05, .03)*.7), (.07, click(330, .03, 15)*1.3), (.075, sweep(np.full(4000, 95.))*env(np.arange(4000)/SR, .001, .03)), (.15, click(960, .01, 16)*.6))
def handle(): return at(.35, (0, band(noise(.25, 17), 250, 2200)*env(t_(.25), .06, .06)*.9), (.12, click(520, .012, 18)*.25))
def slap(): return at(.25, (0, band(noise(.12, 19), 120, 1500)*env(t_(.12), .001, .02)*2), (.005, click(260, .03, 20)*.7))
def dry(): t = t_(.16); return at(.25, (0, click(1100, .007, 21)*.6), (.02, np.sign(np.sin(2*np.pi*140*t))*env(t, .004, .035)*.3))

GUN = {'shoot': (shot, .8), 'shoot_3p': (lambda: band(shot(), 40, 5000), .8), 'shoot_scatter': (scatter, .7), 'shoot_scatter_3p': (lambda: band(scatter(), 40, 5000), .7), 'shoot_lance': (lance, .92), 'shoot_lance_3p': (lambda: band(lance(), 40, 6000), .92), 'handle': (handle, .35), 'cell_out': (cell_out, .6), 'cell_in': (cell_in, .7), 'power_up': (power_up, .4), 'slap': (slap, .6), 'dry_fire': (dry, .5)}
WORLD = {'stream': (stream, .8), 'charge': (charge, .8), 'charge_full': (charge_full, .6), 'alarm': (alarm, .75), 'surge': (surge, .95), **{f'arc_{i}': (lambda i=i: arc(50+2*i), .8) for i in (1, 2, 3, 4)}, 'red_burst': (red_burst, .98), 'orb_launch': (orb_launch, .95), 'orb_burst': (burst, .95), **{f'orb_zap_{i}': (lambda i=i: zap(30+i), .7) for i in (1, 2, 3)}}
LOOPS = 'charge', 'alarm', 'stream'
def write(folder, group):
    os.makedirs(folder, exist_ok=True)
    for n, (f, peak) in group.items():
        x = np.asarray(f()); x = x/np.abs(x).max()*peak; k = int(.012*SR)
        if n not in LOOPS: x[-k:] *= np.linspace(1, 0, k)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-fflags', '+bitexact', '-flags:a', '+bitexact', '-c:a', 'libvorbis', '-q:a', '4', f'{folder}/{n}.ogg'], input=(x*32767).astype('<i2').tobytes(), check=True)
