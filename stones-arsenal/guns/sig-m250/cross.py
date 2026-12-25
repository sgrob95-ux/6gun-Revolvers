"""Akimbo: barrels must not cross on screen, and the two guns' boxes must not touch (with either oversized magazine in mind, the plain one is tested)."""
import json, numpy as np, akimbo
from view import *
P='../mod/src/main/resources/assets/m250/'; sc=Scene(P+'geo_models/gun/m250_akimbo_geo.json',P+'textures/gun/uv/m250.png'); A=json.load(open(P+'animations/m250_akimbo.animation.json'))['animations']; eye=np.array(sc.b['idle_view']['pivot'],float)*F
side={}
for n in sc.b:
    k=n
    while k and k not in('right_a','left_a'): k=sc.b[k].get('parent')
    if k: side[n]=k[0]
def obb(n,m):
    b=sc.b[n]; out=[]
    if n in SKIN:
        x0,y0,z0,x1,y1,z1=SKIN[n]; pv=np.array(b['pivot'],float); c=(np.array([(x0+x1)/2+pv[0],(y0+y1)/2,(z0+z1)/2])-pv)*np.array([1,1,1.]); out.append((c,np.eye(3),np.array([2.,6,2])))
    if n.startswith(('mag_ext','heat','sight_folded','rd','bullet','magazine','extended')): return []
    for q in b.get('cubes',[]):
        o,z=np.array(q['origin'],float),np.array(q['size'],float); p=np.array(q.get('pivot',b['pivot']),float); M=R(*q['rotation']) if 'rotation' in q else np.eye(3); out.append(((p-b['pivot'])*F+M@((o+z/2-p)*F),M,z/2))
    M,T=m[n]; return [(T+M@c,M@Q,e) for c,Q,e in out]
def hit(a,b):
    ca,X,ea=a; cb,Y,eb=b; d=cb-ca
    if np.linalg.norm(d)>np.linalg.norm(ea)+np.linalg.norm(eb): return False
    for v in [X[:,i] for i in range(3)]+[Y[:,i] for i in range(3)]+[np.cross(X[:,i],Y[:,j]) for i in range(3) for j in range(3)]:
        n=np.linalg.norm(v)
        if n<1e-6: continue
        v=v/n
        if abs(d@v)>np.abs(X.T@v)@ea+np.abs(Y.T@v)@eb: return False
    return True
bad=0
for n,a in A.items():
    if n.startswith('side') or n=='reload_empty' or n=='inspect_empty': continue
    cr=[];tc=[]
    for t in np.arange(0,a['animation_length']+1e-6,.05):
        m=sc.mats([(A['static_idle'],0,False),(a,t,n.startswith('shoot'))]); s={}
        for k in('muzzle_r','sight','muzzle_l','sight_l'): v=m[k][1]-eye; s[k]=v[:2]/max(abs(v[2]),.1)
        c=lambda a,b,p: np.sign((b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])); r,q,l,k=s['muzzle_r'],s['sight'],s['muzzle_l'],s['sight_l']
        if c(r,q,l)!=c(r,q,k) and c(l,k,r)!=c(l,k,q) and max(-r[1],-q[1])>-.8 and max(-l[1],-k[1])>-.8: cr.append(round(float(t),2))
        B={x:[o for b,z in side.items() if z==x for o in obb(b,m)] for x in'rl'}
        if any(hit(x,y) for x in B['r'] for y in B['l']): tc.append(round(float(t),2))
    if cr or tc: bad=1; print(n,'cross',cr,'touch',tc)
print('done',bad)
