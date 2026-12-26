"""Contact sheet of one animation: strip.py name t0 t1 n [cols] [view] (names ending in _drum show the drum)"""
import sys, anims; from view import *; from PIL import ImageDraw
from concurrent.futures import ProcessPoolExecutor
A = anims.launcher(); s = Scene('out/burstgl.geo.json', 'out/burstgl.png'); n, a, b, N = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]); c = int(sys.argv[5]) if len(sys.argv) > 5 else 4
view = sys.argv[6] if len(sys.argv) > 6 else 'idle_view'; HIDE = ('mag_standard', 'box_rounds') if n.endswith('_drum') else ('mag_extended_1',)
def one(t):
    im = s.render([(A['static_idle'], 0, False), (A[n], t, n.startswith('shoot'))], view, size=(480, 270), only=lambda b: b not in HIDE).convert('RGB'); ImageDraw.Draw(im).text((6, 4), f'{t:.2f}', fill=(255, 255, 0)); return im
if __name__ == '__main__':
    T = [a+(b-a)*i/max(1, N-1) for i in range(N)]
    with ProcessPoolExecutor(4) as ex: F_ = list(ex.map(one, T))
    o = Image.new('RGB', (480*c, 270*((N+c-1)//c)))
    for i, im in enumerate(F_): o.paste(im, (480*(i%c), 270*(i//c)))
    o.save(f'out/{n}.png')
