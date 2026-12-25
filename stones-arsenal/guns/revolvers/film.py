import subprocess, sys, numpy as np, anims
from view import *; from PIL import ImageDraw
W,H,FPS=640,400,30
def tl(g, base, evs, dur, label):
    A=anims.ALL[g](); s=Scene(f'../../mod/src/main/resources/assets/sixgun/geo_models/gun/{g}_geo.json', f'../../mod/src/main/resources/assets/sixgun/textures/gun/uv/{g}.png')
    for i in range(int(dur*FPS)):
        t=i/FPS; L=[(A[base],0,False)]+[(A[n],t-t0,bl) for t0,n,bl in evs if 0<=t-t0<=A[n]['animation_length']]
        im=s.render(L,size=(W,H)).convert('RGB'); ImageDraw.Draw(im).text((12,10),label,fill=(255,255,255)); yield im
N=int(sys.argv[1])
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','20',f'out/clip{N}.mp4'],stdin=subprocess.PIPE)
fan=[(.4+.0545*k,'shoot_fan',True) for k in range(6)]; rl=[(1.3,'reload_intro',False)]+[(2.0+.42*k,'reload_loop',False) for k in range(6)]+[(4.52,'reload_end_fan',False)]
for clip in [(tl('peacemaker','static_idle',[(0,'draw',False),(.8,'shoot',True),(1.3,'shoot',True)],2.0,'Peacemaker: draw, thumb-cocked shots'), tl('peacemaker','static_fan',fan+rl,5.4,'Peacemaker: fanning 6 shots, gate reload'),
             tl('peacemaker','static_idle',[(0,'inspect',False)],4.4,'Peacemaker: inspect'), tl('raging_bull','static_idle',[(0,'draw',False),(.8,'shoot',True),(1.3,'shoot',True),(2.0,'reload_tactical',False)],5.0,'Raging Bull: draw, shoot, speedloader reload'), tl('raging_bull','static_idle',[(0,'inspect',False)],4.1,'Raging Bull: inspect'))[N]]:
    for im in clip: p.stdin.write(np.asarray(im).tobytes())
p.stdin.close(); p.wait()
