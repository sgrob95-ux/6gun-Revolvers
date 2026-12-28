"""Writes the resources of the harness: its texture, icons, item models, recipes and text. Its shape on the back is in HarnessLayer.java.
The icons are drawn from the models of the weapons, so build those first (build_all.py does)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[1:1] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', 'sig-m250')]
import arsenal
import numpy as np
from PIL import Image, ImageDraw
from view import Scene
# Weapons that fight from the harness (stonesarsenal.harness.HarnessWeapon), one line per gun:
#   name in Java and in the files, icon number in Java, gun id, rounds shown in the recipe, name of the harness with it, picture of the gun for the icon: (yaw it is seen from, turn of the finished picture)
WEAPONS = [
    ('swarm32', 2, 'swarm32:swarm32', 32, 'Swarm-32 Missile Harness', (90, 0)),
    ('mortar', 3, 'burstgl:burstgl', 12, 'Harness Grenade Mortar', (90, -70)),
]
NS = 'stonesarsenal'; A, D = arsenal.start(NS); w = arsenal.w
for d in ('textures/entity', 'textures/item'): os.makedirs(f'{A}/{d}', exist_ok=True)
rng = np.random.default_rng(590)
STRAP, EDGE, PLATE, STEEL, BUCKLE = (92, 74, 48), (66, 52, 34), (58, 60, 54), (96, 99, 106), (176, 178, 184)

# worn texture, 64x32. Places are the texOffs in HarnessLayer.harness; the unwrapping is Minecraft's: top row up/down, then side, front, side, back
tex = Image.new('RGBA', (64, 32)); g = ImageDraw.Draw(tex)
def rect(x, y, x1, y1, c): g.rectangle((x, y, x1-1, y1-1), fill=(*c, 255))
for x0, front in ((4, True), (16, False)):                             # front and back of the straps
    for x in (1, 5): rect(x0+x, 4, x0+x+2, 13, STRAP); rect(x0+x, 4, x0+x+1, 13, EDGE)
    rect(x0, 12, x0+8, 14, STRAP); rect(x0, 13, x0+8, 14, EDGE)
    if front: rect(x0+1, 7, x0+7, 8, STRAP); rect(x0+3, 12, x0+5, 14, BUCKLE); rect(x0+3, 7, x0+5, 8, BUCKLE)
for x0 in (0, 12): rect(x0, 12, x0+4, 14, STRAP); rect(x0, 13, x0+4, 14, EDGE)                 # belt on the sides
for x in (1, 5): rect(4+x, 0, 4+x+2, 4, STRAP); rect(4+x, 0, 4+x+1, 4, EDGE)                  # over the shoulders
rect(0, 16, 12, 26, PLATE); rect(7, 17, 12, 18, STEEL); rect(7, 25, 12, 26, (40, 42, 38))      # back plate
for y in (19, 21, 23): rect(8, y, 11, y+1, (40, 42, 38))
rect(24, 0, 34, 12, STEEL); rect(24, 16, 44, 18, (70, 72, 78)); rect(24, 20, 48, 25, (46, 47, 50))
for x in (27, 39): rect(x, 23, x+1, 24, BUCKLE)
a = np.array(tex).astype(float); a[..., :3] *= rng.normal(1, .05, a.shape[:2])[..., None]; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f'{A}/textures/entity/gun_harness.png')

# icons: seen from behind
S = 1024
def weapon(gun, yaw, turn):
    """A gun of stonesarsenal.harness, big enough to cover most of the harness."""
    ns, n = gun.split(':'); d = f'{arsenal.OUT}/assets/{ns}'
    s = Scene(f'{d}/geo_models/gun/{n}_geo.json', f'{d}/textures/gun/uv/{n}.png').render([], eye=((0, 8, -4), (0, yaw, 0)), size=(1500, 900), hands=False, only=lambda n: not n.startswith('mag_extended'), bg=(0, 0, 0), ortho=24)
    s = s.crop(s.getbbox()).rotate(turn, expand=True, resample=Image.BICUBIC); s = s.crop(s.getbbox()); k = min(880/s.width, 880/s.height); return s.resize((round(s.width*k), round(s.height*k)), Image.LANCZOS)
def icon(name, front=None):
    im = Image.new('RGBA', (S, S)); d = ImageDraw.Draw(im)
    for s in (-1, 1): d.rectangle(sorted((S/2+s*70, S/2+s*130))[:1]+[150]+sorted((S/2+s*70, S/2+s*130))[1:]+[850], fill=(*STRAP, 255), outline=(*EDGE, 255), width=10)
    d.rectangle((S/2-200, 760, S/2+200, 830), fill=(*STRAP, 255), outline=(*EDGE, 255), width=10); d.rectangle((S/2-45, 745, S/2+45, 845), fill=(*BUCKLE, 255), outline=(80, 82, 88, 255), width=10)
    d.rounded_rectangle((S/2-120, 220, S/2+120, 680), 24, fill=(*PLATE, 255), outline=(34, 36, 32, 255), width=14)
    for y in (300, 560): d.rectangle((S/2-270, y, S/2+270, y+62), fill=(*STEEL, 255), outline=(52, 54, 60, 255), width=10)
    for s in (-1, 1):
        for y in (285, 545): d.rectangle((S/2+s*235-45, y, S/2+s*235+45, y+92), fill=(46, 47, 50, 255), outline=(24, 24, 26, 255), width=8)
    if front: im.alpha_composite(front, ((S-front.width)//2, (S-front.height)//2))
    else: im = im.crop((190, 120, S-190, 870)); q = max(im.size); o = Image.new('RGBA', (q, q)); o.paste(im, ((q-im.width)//2, (q-im.height)//2)); im = o
    im.resize((64, 64), Image.LANCZOS).save(f'{A}/textures/item/{name}.png'); im.save(f'out/{name}.png')
icon('gun_harness')
for name, number, g, rounds, title, look in WEAPONS: icon(f'gun_harness_{name}', weapon(g, *look))
def double():
    """Two weapons, one above the other."""
    im = Image.new('RGBA', (980, 980)); y = 20
    for name, number, g, rounds, title, look in WEAPONS[:2]: p = weapon(g, look[0], 0); k = min(940/p.width, 450/p.height); p = p.resize((round(p.width*k), round(p.height*k)), Image.LANCZOS); im.alpha_composite(p, ((980-p.width)//2, y+(450-p.height)//2)); y += 490
    return im
DOUBLE = 100        # HarnessClient.java has the same
icon('gun_harness_double', double())

flat = lambda n: {'parent': 'minecraft:item/generated', 'textures': {'layer0': f'{NS}:item/{n}'}}
more = [{'predicate': {f'{NS}:guns': k}, 'model': f'{NS}:item/gun_harness_{name}'} for name, k, *_ in sorted(WEAPONS, key=lambda q: q[1])]+[{'predicate': {f'{NS}:guns': DOUBLE}, 'model': f'{NS}:item/gun_harness_double'}]     # the last one that fits counts
w(f'{A}/models/item/gun_harness.json', {**flat('gun_harness'), 'overrides': more})
w(f'{A}/models/item/gun_harness_elytra.json', {'parent': 'minecraft:item/elytra'})     # the winged gun-jetpack of old worlds, see OldWingedJetpack.java

for name in [q[0] for q in WEAPONS]+['double']: w(f'{A}/models/item/gun_harness_{name}.json', flat(f'gun_harness_{name}'))

gun = lambda g: {'type': 'forge:partial_nbt', 'item': 'tacz:modern_kinetic_gun', 'nbt': {'GunId': g}}; it = lambda i: {'item': i}
w(f'{D}/recipes/gun_harness.json', {'type': 'minecraft:crafting_shaped', 'category': 'equipment', 'pattern': ['L L', 'ICI', 'L L'], 'key': {'L': {'tag': 'forge:leather'}, 'I': {'tag': 'forge:ingots/iron'}, 'C': it('minecraft:chain')}, 'result': it(f'{NS}:gun_harness')})
for name, number, g, rounds, title, look in WEAPONS:
    w(f'{D}/recipes/harness_{name}.json', {'type': f'{NS}:attach_to_harness', 'category': 'equipment', 'group': 'gun_harness', 'ingredients': [it(f'{NS}:gun_harness'), gun(g)], 'result': {'item': f'{NS}:gun_harness', 'nbt': {'Guns': {'id': 'tacz:modern_kinetic_gun', 'Count': 1, 'tag': {'GunId': g, 'GunCurrentAmmoCount': rounds, 'GunFireMode': 'BURST'}}}}})
w(f'{D}/recipes/detach_from_harness.json', {'type': f'{NS}:detach_from_harness', 'category': 'equipment'})
# not part of the harness: a compass without redstone, because attachments of several guns are made with one
w(f'{D}/recipes/compass_from_stick.json', {'type': 'minecraft:crafting_shaped', 'category': 'equipment', 'group': 'compass', 'pattern': [' I ', 'ISI', ' I '], 'key': {'I': {'tag': 'forge:ingots/iron'}, 'S': {'tag': 'forge:rods/wooden'}}, 'result': it('minecraft:compass')})
# TaCZ's own recipe for its attachment workbench, with a normal torch instead of a redstone torch
w(f'{D}/recipes/attachment_workbench_from_torch.json', {'type': 'minecraft:crafting_shaped', 'result': {'item': 'tacz:workbench_c', 'nbt': {'BlockId': 'tacz:attachment_workbench'}}, 'pattern': ['GCG', 'G G', 'IBI'], 'key': {'G': {'tag': 'forge:glass'}, 'I': {'tag': 'forge:ingots/iron'}, 'C': {'item': 'minecraft:torch'}, 'B': {'item': 'minecraft:chest'}}})

H = 'stonesarsenal.harness'
w(f'{A}/lang/en_us.json', {f'itemGroup.{NS}.arsenal': "Stone's Arsenal",
  f'item.{NS}.gun_harness': 'Gun Harness', f'item.{NS}.gun_harness_elytra': 'Old Winged Gun-Jetpack',
  f'{H}.old_jetpack': 'The gun-jetpack is gone from this version. You got its parts back.', f'{H}.old_jetpack.tip': 'The gun-jetpack is gone. Take this into your inventory to get its parts back.',
  f'{H}.tip.attach': 'Craft it with a gun that fits: the Swarm-32 or the BGL-3.', f'{H}.tip.detach': 'Put it in a crafting grid alone to take it apart.', f'{H}.tip.rounds': '%s: %s / %s rounds',
  f'{H}.no_ammo': 'No %s left', f'{H}.hud.reload': '%s to reload',
  **{f'item.{NS}.gun_harness.{name}': title for name, number, g, rounds, title, look in WEAPONS}, f'item.{NS}.gun_harness.double': 'Double Weapon Harness', f'key.{NS}.harness_fire': 'Fire Harness Weapon', f'key.{NS}.harness_fire_second': 'Fire Second Harness Weapon', f'{H}.hud.fire': '%s to fire', f'{H}.no_room': 'No room above you to fire',
  f'{H}.tip.fire': '%s fires it, whatever you hold. Hold the key to keep firing.', f'{H}.tip.reload': '%s reloads it when there is no gun in your hand.', f'{H}.tip.second': 'Another weapon fits next to it.'})
print('files', sum(len(f) for _, _, f in os.walk(A))+sum(len(f) for _, _, f in os.walk(D)))
