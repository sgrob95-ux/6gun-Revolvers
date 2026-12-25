import json, os, sys
from lupa.lua52 import LuaRuntime
T = sys.argv[1]; P = 'pack'
SRC = {}
for base, pre in ((T+'/assets/tacz/scripts', 'tacz_'), (P+'/assets/sixgun/scripts', 'sixgun_')):
    for f in os.listdir(base): SRC[pre+f[:-4]] = open(f'{base}/{f}', encoding='utf8').read()
L = LuaRuntime(unpack_returned_tuples=True); G = L.globals()
C = dict(INPUT_BOLT='blot', INPUT_DRAW='draw', INPUT_PUT_AWAY='put_away', INPUT_FIRE_SELECT='fire_select', INPUT_INSPECT='inspect', INPUT_BAYONET_MUZZLE='bm', INPUT_BAYONET_STOCK='bs', INPUT_BAYONET_PUSH='bp',
  INPUT_RELOAD='reload', INPUT_CANCEL_RELOAD='cancel_reload', INPUT_SHOOT='shoot', INPUT_WALK='walk', INPUT_RUN='run', INPUT_IDLE='idle', PLAY_ONCE_HOLD=0, PLAY_ONCE_STOP=1, LOOP=2, AUTO=0, SEMI=1, BURST=2, UNKNOWN=3,
  NOT_RELOADING=0, EMPTY_RELOAD_FEEDING=1, EMPTY_RELOAD_FINISHING=2, TACTICAL_RELOAD_FEEDING=3, TACTICAL_RELOAD_FINISHING=4)
for k, v in C.items(): G[k] = v
mods = {}
def req(n):
    if n not in mods: mods[n] = L.execute(SRC[n])
    return mods[n]
G.require = req
AN = json.load(open(P+'/assets/sixgun/animations/peacemaker.animation.json'))['animations']; LEN = {k: v['animation_length'] for k, v in AN.items()}
class Ctx:
    def __init__(s): s.t = 0; s.tr = {}; s.ammo = 6; s.mode = 1; s.q = []; s.log = []; s.reserve = 99; s.n = 1000
    def getTrack(s, a, b): return a*100+b
    def findIdleTrack(s, a, b): s.n += 1; return s.n
    def runAnimation(s, n, tr, bl, pt, trans):
        if n in LEN: s.tr[tr] = (n, s.t, pt); s.log.append((round(s.t, 3), n))
    def _st(s, tr):
        if tr not in s.tr: return 'stop'
        n, t0, pt = s.tr[tr]
        return 'run' if pt == 2 or s.t - t0 <= LEN[n] else ('hold' if pt == 0 else 'stop')
    def isHolding(s, tr): return s._st(tr) == 'hold'
    def isStopped(s, tr): return s._st(tr) == 'stop'
    def stopAnimation(s, tr): s.tr.pop(tr, None)
    def trigger(s, i): s.q.append(i)
    def getAmmoCount(s): return s.ammo
    def getMaxAmmoCount(s): return 6
    def hasAmmoToConsume(s): return s.reserve > 0
    def getFireMode(s): return s.mode
    def getAimingProgress(s): return 0
    def getPutAwayTime(s): return .4
    def __getattr__(s, n):
        if n.startswith('_'): raise AttributeError(n)
        return lambda *a: False if n.startswith(('is', 'has', 'should')) else 0
call = lambda f, *a: f(*a) if f else None
c = Ctx(); m = req('sixgun_peacemaker_state_machine')
wrap = L.eval('function(o) return setmetatable({}, {__index=function(_,k) return function(_,...) return o[k](...) end end}) end'); lc = wrap(c)
m.initialize(m, lc); st = [x for x in m.states(m).values()]
for x in st: call(x.entry, m, lc)
def fire(i):
    for k, x in enumerate(st):
        n = call(x.transition, m, lc, i) if x.transition else None
        if n is not None: call(x.exit, m, lc) if x.exit else 0; st[k] = n; call(n.entry, m, lc) if n.entry else 0
def run(d, srv=None):
    e = c.t + d
    while c.t < e:
        c.t += 1/60
        for x in list(st): call(x.update, m, lc) if x.update else 0
        q, c.q = c.q, []
        for i in q: fire(i)
        if srv: srv()
fire('draw'); run(.6); fire('shoot'); run(.5); c.mode = 0; run(.3)
for _ in range(5): fire('shoot'); run(.055)
c.ammo = 0; run(.4); print(c.log); c.log.clear()

# server script against the same clock
g = L.execute(open(P+'/data/sixgun/scripts/peacemaker_gun_logic.lua').read()); par = json.load(open(P+'/data/sixgun/data/guns/peacemaker_data.json'))['script_param']
class Api:
    def __init__(s): s.t0 = c.t; s.cache = None
    def cacheScriptData(s, d): s.cache = d
    def getCachedScriptData(s): return s.cache
    def getScriptParams(s): return L.table_from(par)
    def getNeededAmmoAmount(s): return 6 - c.ammo
    def getReloadTime(s): return int((c.t - s.t0)*1000)
    def hasAmmoToConsume(s): return c.reserve > 0
    def isReloadingNeedConsumeAmmo(s): return True
    def consumeAmmoFromPlayer(s, n): k = min(n, c.reserve); c.reserve -= k; return k
    def putAmmoInMagazine(s, n): c.ammo += n; c.log.append((round(c.t, 3), f'+round ({c.ammo})')); return 0
def reload(label, ammo, reserve, cancel=None):
    c.ammo, c.reserve = ammo, reserve; c.log.clear(); a = Api(); la = wrap(a); t0 = c.t; done = []
    assert g.start_reload(la); fire('reload')
    def srv():
        if done: return
        if cancel and c.t - t0 > cancel and not a.x: a.x = True; g.interrupt_reload(la); fire('cancel_reload')
        r = g.tick_reload(la)
        if r[0] == 0: done.append(c.t - t0)
        else: assert r[1] >= 0
    a.x = False; run(5, srv); print(label, '| ammo', c.ammo, 'reserve', c.reserve, '| server done at %.2fs' % done[0], '|', [(round(t-t0, 2), n) for t, n in c.log])
reload('empty', 0, 99); reload('partial', 4, 99); reload('short of ammo', 0, 2); reload('cancelled', 0, 99, 1.5)
c.log.clear(); fire('inspect'); run(1); fire('shoot'); run(.2); fire('put_away'); run(.4); print(c.log)
