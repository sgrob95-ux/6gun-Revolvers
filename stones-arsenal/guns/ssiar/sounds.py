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
def fold(x, L):                   # what rings on beyond the end of a loop goes to its start
    n = int(SR*L); o = np.zeros(n); np.add.at(o, np.arange(len(x)) % n, x); return o
def white_alarm():
    """The bad hum louder, torn, with a buzzer four times a second in step with the white flashes."""
    L = 1.; t = t_(L); w = 2*np.pi*t; hum = sum(a*np.sin(f*w+i) for i, (f, a) in enumerate(((50, 1), (100, 1), (150, .8), (157, .6), (200, .6), (301, .5), (450, .3)))); q = t % .25; gate = np.minimum(1, q/.008)*np.clip((.13-q)/.02, 0, 1)
    return np.tanh(2.6*hum)*.6+np.tanh(4*(np.sin(277*w)+.8*np.sin(415*w)+.5*np.sin(554*w)))*gate*.75
def siren():
    """An air raid siren of our own: two rotors a fifth apart that wind up and down, with the echo of a town around them. Goes round without a seam."""
    L = 8.; t = t_(L); up = .5-.5*np.cos(2*np.pi*t/L); f = 205+235*np.minimum(1, up*1.35)**.8; n = np.round(f.mean()*L); f *= n/L/f.mean(); ph = 2*np.pi*np.cumsum(f)/SR
    horn = lambda p: sum(np.sin(k*p)/k**1.1 for k in range(1, 8)); a = np.tanh(1.3*(horn(ph)+.7*horn(1.5*ph) if n % 2 == 0 else horn(ph)+.7*horn(2*ph)))*(.55+.45*up)*(1+.12*np.sin(2*np.pi*9*t)); a = band(np.tile(a, 3), 180, 2600)[len(t):2*len(t)]
    return a+.35*np.roll(a, int(.31*SR))+.22*np.roll(a, int(.67*SR))
def synth_part(beats):
    """Eight bars of dark electronic music, our own: a driving bass, a kick on every beat, a fast arpeggio with echoes, a wide pad and a melody over the second half."""
    beat = 60/116; L = 32*beat; N = int(SR*L); out = np.zeros(N+3*SR); hz = lambda n: 440*2**((n-69)/12)
    def put(s, x, g): i = int(s*beat*SR); x = x[:len(out)-i]; out[i:i+len(x)] += x*g
    def saw(f, L_, bright, k=14): t = t_(L_); return sum(np.sin(2*np.pi*f*j*t+j)/j*np.exp(-j/bright) for j in range(1, k) if f*j < 9000)
    chords = [(45, (57, 60, 64)), (45, (57, 60, 64)), (41, (57, 60, 65)), (41, (57, 60, 65)), (38, (57, 62, 65)), (38, (57, 62, 65)), (40, (56, 59, 64)), (40, (56, 59, 62))]
    kick = sweep(46+170*np.exp(-t_(.32)/.03))*env(t_(.32), .001, .1); sn = (band(noise(.22, 91), 900, 8000)*1.3+np.sin(2*np.pi*190*t_(.22)))*env(t_(.22), .001, .06); hat = band(noise(.05, 92), 6000, 14000)*env(t_(.05), .0005, .012)
    for bar, (root, tri) in enumerate(chords):
        b = bar*4
        for k in range(4) if beats else (): put(b+k, np.tanh(2*kick), .8)
        for k in (1, 3) if beats else (): put(b+k, sn, .6)
        for k in range(8) if beats else (): put(b+k/2+.25, hat, .7)
        for k in range(16) if beats else ():       # bass in sixteenths that leaves room for the kick
            if k % 4: L_ = beat*.24; put(b+k/4, np.tanh(1.8*saw(hz(root-12+(12 if k in (6, 14) else 0)), L_, 8+6*(k % 4 == 2), 30))*env(t_(L_), .004, .16), .5)
        if beats: continue
        for k in range(16):       # arpeggio over two octaves
            n = (tri+tuple(x+12 for x in tri))[(0, 3, 1, 4, 2, 5, 4, 3)[k % 8]]+12; L_ = .3; x = saw(hz(n), L_, 6, 12)*env(t_(L_), .002, .1)
            for d, g in ((0, .2), (.75, .09), (1.5, .045)): put(b+k/4+d, x, g)
        L_ = beat*4+.35; t = t_(L_); pad = sum(saw(hz(n)*(1+c), L_, 2.4, 9) for n in tri for c in (-.004, .0037))*np.minimum(1, t/.25)*np.clip((L_-t)/.35, 0, 1); put(b, pad*(1-.45*np.exp(-(t % beat)/.13)), .05)
    for s, l, n in () if beats else ((16, 1.5, 76), (17.5, .5, 74), (18, 2, 72), (20, 1.5, 74), (21.5, .5, 72), (22, 2, 69), (24, 1.5, 71), (25.5, .5, 72), (26, 1, 74), (27, 1, 77), (28, 2, 76), (30, 2, 80)):
        L_ = l*beat+.2; t = t_(L_); x = np.tanh(1.2*(sweep(hz(n)*(1+.004*np.sin(2*np.pi*5.5*t)*np.minimum(1, t/.3)))+.5*saw(hz(n), L_, 4, 9)))*np.minimum(1, t/.02)*np.clip((L_-t)/.2, 0, 1)
        put(s, x, .35); put(s+.75, x, .1)
    return np.tanh((2.2 if beats else 1.7)*fold(out, L))
def synth():
    """The drums and the bass are pressed flat on their own, or every kick would push the tune down. It has to be loud, as it plays against the buzzer and the siren."""
    return np.tanh(1.25*(synth_part(False)+.42*synth_part(True)))
def white_surge():
    """Everything is sucked in, and then a crack and a chord that hangs in the air."""
    t = t_(2.2); suck = band(noise(.35, 95), 400, 9000)*np.linspace(0, 1, int(SR*.35))**2*1.5; u = np.maximum(0, t-.12); on = t > .12; hit = on*(np.tanh(4*sweep(np.where(on, 55+900*np.exp(-u/.05), 0)))*np.exp(-u/.4)+sum(np.sin(2*np.pi*f*t)*np.exp(-u/.7)*.22 for f in (440, 660, 880, 1318, 1976))+band(noise(2.2, 96), 500, 14000)*np.exp(-u/.06)*2)
    return room(at(2.2, (0, suck[-int(.12*SR):]), (0, hit))+crackle(2.2, 90, 97)*1.6, .5, 1.5)
def white_burst():
    """A crack, a moment of nothing, and then a blast that goes on and on."""
    L = 11.; t = t_(L); u = np.maximum(0, t-.45); on = t > .45; roll = band(noise(L, 98), 20, 300)*np.exp(-u/3.6)*(1+.6*np.sin(2*np.pi*(2.1*t+.9*np.sin(1.3*t))))*7*on*np.minimum(1, u/.05)
    crack = band(noise(L, 99), 500, 15000)*env(t, .0005, .05)*4; boom = on*np.tanh(4*sweep(np.where(on, 20+210*np.exp(-u/.16), 0)))*np.exp(-u/2.2)*2; tear = on*band(noise(L, 100), 250, 7000)*np.exp(-u/.35)*3
    return np.tanh(1.3*room(crack+boom+roll+tear, .6, 3.5))
def quiet(f, lo, hi, boom):       # a shot through the silencer: no crack, only a soft thump and the hum of the coils
    x = band(f(), 60, lo); t = t_(len(x)/SR); return x*.7+sweep(np.full(len(t), 520.)+260*np.exp(-t/.02))*env(t, .001, .03)*.18+band(noise(len(x)/SR, 101), 1200, hi)*env(t, .001, .02)*.35+sweep(58+boom*np.exp(-t/.02))*env(t, .001, .04)*.4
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

GUN = {'shoot': (shot, .8), 'shoot_3p': (lambda: band(shot(), 40, 5000), .8), 'shoot_scatter': (scatter, .7), 'shoot_scatter_3p': (lambda: band(scatter(), 40, 5000), .7), 'shoot_lance': (lance, .92), 'shoot_lance_3p': (lambda: band(lance(), 40, 6000), .92), 'silence': (lambda: quiet(shot, 900, 5000, 80), .32), 'silence_3p': (lambda: quiet(shot, 700, 3500, 60), .28), 'silence_scatter': (lambda: quiet(scatter, 700, 4500, 120), .36), 'silence_scatter_3p': (lambda: quiet(scatter, 550, 3500, 90), .3), 'silence_lance': (lambda: quiet(lance, 900, 6000, 140), .42), 'silence_lance_3p': (lambda: quiet(lance, 700, 4000, 110), .34), 'handle': (handle, .35), 'cell_out': (cell_out, .6), 'cell_in': (cell_in, .7), 'power_up': (power_up, .4), 'slap': (slap, .6), 'dry_fire': (dry, .5)}
WORLD = {'stream': (stream, .8), 'charge': (charge, .8), 'charge_full': (charge_full, .6), 'alarm': (alarm, .75), 'surge': (surge, .95), **{f'arc_{i}': (lambda i=i: arc(50+2*i), .8) for i in (1, 2, 3, 4)}, 'white_alarm': (white_alarm, .72), 'siren': (siren, .4), 'synth': (synth, .97), 'white_surge': (white_surge, .97), 'white_burst': (white_burst, .99), 'red_burst': (red_burst, .98), 'orb_launch': (orb_launch, .95), 'orb_burst': (burst, .95), **{f'orb_zap_{i}': (lambda i=i: zap(30+i), .7) for i in (1, 2, 3)}}
LOOPS = 'charge', 'alarm', 'stream', 'white_alarm', 'siren', 'synth'
def write(folder, group):
    os.makedirs(folder, exist_ok=True)
    for n, (f, peak) in group.items():
        x = np.asarray(f()); x = x/np.abs(x).max()*peak; k = int(.012*SR)
        if n not in LOOPS: x[-k:] *= np.linspace(1, 0, k)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-fflags', '+bitexact', '-flags:a', '+bitexact', '-c:a', 'libvorbis', '-q:a', '4', f'{folder}/{n}.ogg'], input=(x*32767).astype('<i2').tobytes(), check=True)
