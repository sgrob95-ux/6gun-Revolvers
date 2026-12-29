"""Contact sheet of one animation: strip.py [ak:]name t0 t1 n [cols] [view]"""
import json, sys, anims; from view import *; from PIL import ImageDraw
from concurrent.futures import ProcessPoolExecutor
P = '../../mod/src/main/resources/assets/mag2500/'; AK = sys.argv[1].startswith('ak:'); A = json.load(open(P+'animations/mag2500_akimbo.animation.json'))['animations'] if AK else anims.mag2500()
s = Scene(P+'geo_models/gun/mag2500_akimbo_geo.json' if AK else 'out/mag2500.geo.json', P+'textures/gun/uv/mag2500.png' if AK else 'out/mag2500.png'); n, a, b, N = sys.argv[1].removeprefix('ak:'), float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]); c = int(sys.argv[5]) if len(sys.argv) > 5 else 4
view = sys.argv[6] if len(sys.argv) > 6 else 'idle_view'
def one(t):
    im = s.render([(A['static_idle'], 0, False), (A[n], t, n.startswith('shoot'))], view, size=(480, 270)).convert('RGB'); ImageDraw.Draw(im).text((6, 4), f'{t:.2f}', fill=(255,255,0)); return im
if __name__ == '__main__':
    T = [a+(b-a)*i/max(1, N-1) for i in range(N)]
    with ProcessPoolExecutor(4) as ex: F_ = list(ex.map(one, T))
    o = Image.new('RGB', (480*c, 270*((N+c-1)//c)))
    for i, im in enumerate(F_): o.paste(im, (480*(i%c), 270*(i//c)))
    o.save(f'out/{n}.png')
