"""Checks the resources of all guns: everything a file refers to has to exist, and no two guns may share a place in the lists.
References to TaCZ's own files (tacz:...) are not checked."""
import json, os
from arsenal import OUT
bad = []
def need(ok, *what):
    if not ok: bad.append(' '.join(map(str, what)))
def load(p): return json.load(open(p, encoding='utf8'))
def path(side, sub, ident, ext):
    ns, p = ident.split(':'); return f'{OUT}/{side}/{ns}/{sub}/{p}{ext}'
def refer(who, side, sub, ident, ext):
    """True if ident is one of our own files and it exists."""
    if ident is None or ident.startswith(('tacz:', 'minecraft:')): return False
    ok = os.path.isfile(path(side, sub, ident, ext)); need(ok, who, 'refers to missing', side, sub, ident); return ok

sorts, names = {}, sorted(n for n in os.listdir(f'{OUT}/data') if os.path.isfile(f'{OUT}/assets/{n}/gunpack_info.json'))   # the gun-jetpack is not a TaCZ pack
for ns in names:
    lang = load(f'{OUT}/assets/{ns}/lang/en_us.json')
    info = load(f'{OUT}/assets/{ns}/gunpack_info.json'); refer(ns, 'assets', '', info['logo'], '')
    need(info['name'] in lang and info['desc'] in lang, ns, 'pack name or description is not in en_us.json')
    for kind in ('guns', 'ammo', 'attachments'):
        folder = f'{OUT}/data/{ns}/index/{kind}'
        for f in sorted(os.listdir(folder)) if os.path.isdir(folder) else ():
            who = f'{ns}:{f[:-5]}'; index = load(f'{folder}/{f}')
            for k in ('name', 'tooltip'): need(k not in index or index[k] in lang, who, k, 'is not in en_us.json')
            if kind == 'guns':
                key = (index['type'], index['sort']); need(key not in sorts, who, 'has the same type and sort number as', sorts.get(key)); sorts[key] = who
            if 'data' in index and refer(who, 'data', f'data/{kind}', index['data'], '.json') and kind == 'guns':
                data = load(path('data', 'data/guns', index['data'], '.json'))
                refer(who, 'data', 'index/ammo', data['ammo'], '.json'); refer(who, 'data', 'scripts', data.get('script'), '.lua')
            if not refer(who, 'assets', f'display/{kind}', index['display'], '.json'): continue
            d = load(path('assets', f'display/{kind}', index['display'], '.json'))
            for k in ('texture', 'hud', 'slot'): refer(who, 'assets', 'textures', d.get(k), '.png')
            refer(who, 'assets', 'scripts', d.get('state_machine'), '.lua'); refer(who, 'assets', 'player_animator', d.get('player_animator_3rd'), '.json')
            if refer(who, 'assets', 'geo_models', d.get('model'), '.json') and refer(who, 'assets', 'animations', d.get('animation'), '.animation.json'):
                bones = {b['name'] for b in load(path('assets', 'geo_models', d['model'], '.json'))['minecraft:geometry'][0]['bones']}
                for n, a in load(path('assets', 'animations', d['animation'], '.animation.json'))['animations'].items():
                    need(not set(a['bones'])-bones, who, 'animation', n, 'moves bones the model lacks:', set(a['bones'])-bones)
    for r, _, fs in os.walk(f'{OUT}/data/{ns}/recipes'):
        for f in fs:
            res = load(f'{r}/{f}')['result']
            if 'type' in res: refer(f'recipe {ns}:{f}', 'data', 'index/'+{'gun': 'guns', 'ammo': 'ammo', 'attachment': 'attachments'}[res['type']], res['id'], '.json')
if bad: raise SystemExit('\n'.join(bad))
print('all references ok:', len(sorts), 'guns in', ', '.join(names))
