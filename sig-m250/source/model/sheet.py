import sys, json; from view import *; from PIL import ImageDraw
def sheet(geo,tex,A,items,base='static_idle',out='out/sheet.png',size=(400,250),cols=4,view='idle_view',hide=('mag_ext','heat','sight_folded')):
    s=Scene(geo,tex); ims=[]
    for n,t in items:
        L=[(A[base],0,False)]+([(A[n],t,n.startswith('shoot'))] if n else [])
        im=s.render(L,view=view,size=size,only=lambda b:not b.startswith(hide)).convert('RGB'); ImageDraw.Draw(im).text((6,4),f'{n} {t:.2f}',fill=(255,255,255)); ims.append(im)
    r=-(-len(ims)//cols); W=Image.new('RGB',(size[0]*cols,size[1]*r))
    for i,im in enumerate(ims): W.paste(im,(i%cols*size[0],i//cols*size[1]))
    W.save(out)
if __name__=='__main__':
    import anims, guns; m=guns.m250(); m.save('out/g.json','out/g.png'); A=anims.build()
    for n,a in A.items():
        for b in a['bones']: assert b in m.bones,(n,b)
    sheet('out/g.json','out/g.png',A,[('',0),('static_bipod',0)]+[('reload_empty',t) for t in (.5,.95,1.3,1.65,1.95,2.8,3.05,3.45,3.65,3.95,4.7,4.98,5.4)]+[('inspect',1.4),('inspect',3.4),('inspect',5),('shoot',.02),('draw',.3)])
