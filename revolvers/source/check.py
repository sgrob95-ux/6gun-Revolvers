"""Cross-reference check of the built pack."""
import json, os
P='pack/assets/sixgun/'; D='pack/data/sixgun/'
R=lambda i,sub,ext: os.path.exists(P+sub+'/'+i.split(':')[1]+ext)
for g in ('peacemaker','raging_bull','peacemaker_akimbo','raging_bull_akimbo'):
    d=json.load(open(P+f'display/guns/{g}_display.json')); bones={b['name'] for b in json.load(open(P+f'geo_models/gun/{g}_geo.json'))['minecraft:geometry'][0]['bones']}
    for n,a in json.load(open(P+f'animations/{g}.animation.json'))['animations'].items():
        assert not set(a['bones'])-bones,(g,n)
        for b,ch in a['bones'].items():
            for k,v in ch.items():
                if isinstance(v,dict): assert max(map(float,v))<=a['animation_length']+1e-6 and len({float(x) for x in v})==len(v),(g,n,b)
    assert R(d['model'],'geo_models','.json') and all(R(d[k],'textures','.png') for k in ('texture','hud','slot'))
    a=json.load(open(D+f'data/guns/{g}_data.json'))['ammo']; assert os.path.exists(D+'index/ammo/'+a.split(':')[1]+'.json')
L=json.load(open(P+'lang/en_us.json'))
for r in ('guns','ammo'):
    for f in os.listdir(D+'index/'+r): assert json.load(open(D+f'index/{r}/{f}'))['name'] in L
print('cross-references ok')
