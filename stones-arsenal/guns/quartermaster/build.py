"""Writes the resources of the boss: his texture, the totem that summons him, their sounds, recipe and texts. His shape is in QuartermasterModel.java, what he does in stonesarsenal.quartermaster."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[1:1] = [os.path.join(HERE, '..')]
import arsenal, sounds
import numpy as np
from PIL import Image
NS = 'quartermaster'; A, D = arsenal.start(NS); w = arsenal.w
for d in ('textures/entity', 'textures/item'): os.makedirs(f'{A}/{d}', exist_ok=True)
rng = np.random.default_rng(1887)
COAT, DARK, SEAM = (54, 58, 52), (36, 39, 36), (27, 29, 27)
LEATHER, HIDE = (92, 62, 38), (62, 42, 27)
BRASS, BRIGHT = (176, 132, 58), (226, 186, 98)
STEEL, IRON, BLACK = (104, 108, 114), (66, 69, 75), (22, 23, 25)
LENS, HOT = (255, 150, 40), (255, 226, 150)

# ---- the texture, 128x128. Boxes are unwrapped the way Minecraft does it; the places are the texOffs in QuartermasterModel
tex = np.zeros((128, 128, 4), np.uint8); glow = np.zeros_like(tex)
class Box:
    """One box of the model: its faces by name, painted in their own coordinates."""
    def __init__(self, u, v, x, y, z, color):
        self.at = {'top': (u+z, v, x, z), 'bottom': (u+z+x, v, x, z), 'right': (u, v+z, z, y), 'front': (u+z, v+z, x, y), 'left': (u+z+x, v+z, z, y), 'back': (u+2*z+x, v+z, x, y)}
        for f, k in (('top', 1.12), ('bottom', .7), ('right', .9), ('front', 1), ('left', .9), ('back', .92)): self.fill(f, 0, 0, 99, 99, tuple(min(255, int(c*k)) for c in color))
    def fill(self, face, x0, y0, x1, y1, color, light=False):
        u, v, fw, fh = self.at[face]; x1, y1 = min(x1, fw), min(y1, fh)
        for t in (tex, glow) if light else (tex,): t[v+y0:v+y1, u+x0:u+x1] = (*color, 255)
    def ring(self, y0, y1, color):
        for f in ('right', 'front', 'left', 'back'): self.fill(f, 0, y0, 99, y1, color)

head = Box(0, 0, 8, 8, 8, (48, 46, 44)); head.fill('front', 0, 0, 8, 8, (58, 55, 52)); head.ring(6, 8, DARK)                 # a hood of oiled cloth under a mask
head.fill('front', 0, 2, 8, 5, IRON); head.fill('front', 1, 3, 3, 4, LENS, True); head.fill('front', 0, 2, 8, 3, STEEL)
for f in ('right', 'left'): head.fill(f, 0, 3, 8, 4, LEATHER)
head.fill('back', 0, 3, 8, 4, LEATHER); head.fill('back', 3, 3, 5, 4, BRASS)
body = Box(16, 16, 8, 12, 4, COAT); body.fill('front', 3, 0, 5, 12, DARK); body.fill('back', 4, 0, 5, 12, SEAM)
for y in (2, 5, 8): body.fill('front', 3, y, 4, y+1, BRIGHT)
for i in range(10): body.fill('front', max(0, 7-i), i, 9-i, i+1, LEATHER); body.fill('back', max(0, i-1), i, i+1, i+1, LEATHER)          # bandolier with rounds in it
for i in range(1, 9, 2): body.fill('front', 8-i, i, 9-i, i+1, BRIGHT)
body.ring(10, 12, HIDE); body.fill('front', 3, 10, 5, 12, BRASS)
for x in (40, 32): arm = Box(x, 16 if x == 40 else 48, 4, 12, 4, COAT); arm.ring(8, 9, BRASS); arm.ring(9, 12, BLACK); arm.fill('bottom', 0, 0, 4, 4, BLACK); arm.ring(4, 5, SEAM)
for x, y in ((0, 16), (16, 48)): leg = Box(x, y, 4, 12, 4, (44, 42, 38)); leg.ring(7, 12, BLACK); leg.ring(7, 8, LEATHER); leg.ring(11, 12, IRON); leg.fill('front', 0, 3, 4, 5, IRON)
crown = Box(64, 0, 9, 3, 9, COAT); crown.ring(2, 3, BLACK); crown.fill('front', 3, 0, 6, 2, BRASS); crown.fill('front', 4, 0, 5, 2, BRIGHT); crown.fill('top', 1, 1, 8, 8, (66, 71, 63))
peak = Box(64, 14, 9, 1, 3, BLACK); peak.fill('front', 0, 0, 9, 1, BRASS)
lens = Box(64, 20, 3, 3, 1, BRASS); lens.fill('front', 0, 0, 3, 3, BRIGHT); lens.fill('front', 1, 1, 2, 2, HOT, True)
for x, y in ((1, 0), (0, 1), (2, 1), (1, 2)): lens.fill('front', x, y, x+1, y+1, LENS, True)
mask = Box(76, 20, 5, 3, 2, IRON); mask.fill('front', 1, 1, 4, 2, BLACK); mask.fill('front', 0, 2, 5, 3, DARK)
for u in (64, 84): tail = Box(u, 28, 4, 8, 4, COAT); tail.ring(7, 8, SEAM); tail.ring(0, 1, HIDE)                              # skirts of the coat, one on each leg
for u in (64, 84): pad = Box(u, 44, 5, 4, 5, IRON); pad.ring(3, 4, BRASS); pad.fill('top', 1, 1, 4, 4, STEEL)
pouch = Box(64, 56, 2, 3, 1, LEATHER); pouch.fill('front', 0, 0, 2, 1, HIDE); pouch.fill('front', 0, 1, 1, 2, BRIGHT)
belt = Box(72, 56, 2, 5, 2, IRON); belt.ring(0, 1, BRIGHT)                                                                     # spare magazines on the hips
collar = Box(64, 66, 9, 3, 5, DARK); collar.ring(0, 1, BRASS)
on = tex[..., 3] > 0; f = tex[..., :3].astype(float)*rng.normal(1, .06, (128, 128, 1)); tex[..., :3] = np.where(on[..., None], np.clip(f, 0, 255), 0)
lit = glow[..., 3] > 0; tex[lit] = glow[lit]
Image.fromarray(tex).save(f'{A}/textures/entity/quartermaster.png'); Image.fromarray(glow).save(f'{A}/textures/entity/quartermaster_glow.png')

# ---- the totem: a little figure of netherite with a diamond block for a head
ROWS = ['................', '.....oooooo.....', '.....oWcccd.....'.replace('d.', 'do', 1)[:16], '.....oceecdo....', '.....occccdo....', '.....odddddo....', '..oooohhhhoooo..', '..onNNNNNNNNmo..', '..onoNmmmmNomo..', '..oooNmggmNooo..', '....oNmmmmNo....', '....oNNoNNmo....', '....oNmooNmo....', '....oNmooNmo....', '....oooooooo....', '................']
ROWS[2] = '.....oWcccdo....'; ROWS[1] = '.....ooooooo....'
KEY = {'o': (24, 20, 24), 'W': (226, 255, 252), 'c': (98, 226, 214), 'd': (42, 160, 158), 'e': (16, 84, 92), 'h': (54, 48, 52), 'n': (112, 102, 108), 'N': (82, 74, 80), 'm': (58, 51, 56), 'g': (222, 160, 60)}
icon = np.zeros((16, 16, 4), np.uint8)
for y, row in enumerate(ROWS):
    for x, c in enumerate(row):
        if c != '.': icon[y, x] = (*KEY[c], 255)
Image.fromarray(icon).save(f'{A}/textures/item/netherite_totem.png')
w(f'{A}/models/item/netherite_totem.json', {'parent': 'minecraft:item/generated', 'textures': {'layer0': f'{NS}:item/netherite_totem'}})
w(f'{D}/recipes/netherite_totem.json', {'type': 'minecraft:crafting_shaped', 'category': 'misc', 'pattern': [' D ', 'NNN', ' N '], 'key': {'D': {'item': 'minecraft:diamond_block'}, 'N': {'item': 'minecraft:netherite_ingot'}}, 'result': {'item': f'{NS}:netherite_totem'}})

sounds.write(f'{A}/sounds', sounds.WORLD)
w(f'{A}/sounds.json', {n: {'subtitle': f'subtitles.{NS}.{n}', 'sounds': [{'name': f'{NS}:{x}', 'attenuation_distance': sounds.FAR.get(n, 32)} for x in files]} for n, files in sounds.FILES.items()})
w(f'{A}/lang/en_us.json', {
  f'entity.{NS}.{NS}': 'The Quartermaster', f'item.{NS}.netherite_totem': 'Netherite Totem',
  f'item.{NS}.netherite_totem.tip': 'Use it on the ground to call the Quartermaster.', f'item.{NS}.netherite_totem.warning': 'He brings every gun he has.',
  f'{NS}.bar': '%s - %s', f'{NS}.bar.attachment': '%s - %s + %s',
  f'{NS}.totem.peaceful': 'He does not come on peaceful difficulty', f'{NS}.totem.here': 'He is already here', f'{NS}.totem.room': 'He needs more room to stand',
  f'subtitles.{NS}.summon': 'The Quartermaster arrives', f'subtitles.{NS}.scroll': 'The Quartermaster changes guns', f'subtitles.{NS}.swap': 'The Quartermaster fits an attachment', f'subtitles.{NS}.hurt': 'The Quartermaster is hit',
  f'subtitles.{NS}.refit': 'The Quartermaster refits', f'subtitles.{NS}.leap': 'The Quartermaster leaps', f'subtitles.{NS}.lock': 'The Quartermaster takes aim', f'subtitles.{NS}.death': 'The Quartermaster falls'})
print('files', sum(len(f) for _, _, f in os.walk(A))+sum(len(f) for _, _, f in os.walk(D)))
