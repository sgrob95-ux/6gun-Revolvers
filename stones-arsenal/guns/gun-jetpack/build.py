"""Writes the resources of the gun-jetpack: harness texture, icons, item models, recipes and text. Its shape on the back is in JetpackLayer.java.
The icons are drawn from the M250's model, so build sig-m250 first (build_all.py does)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[1:1] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', 'sig-m250')]
import arsenal
import numpy as np
from PIL import Image, ImageDraw
from view import Scene
# Weapons that fight from the harness instead of flying with it (stonesarsenal.harness.HarnessWeapon), one line per gun:
#   name in Java and in the files, icon number in Java, gun id, rounds shown in the recipe, name of the harness with it, picture of the gun for the icon: (yaw it is seen from, turn of the finished picture)
WEAPONS = [
    ('swarm32', 2, 'swarm32:swarm32', 32, 'Swarm-32 Missile Harness', (90, 0)),
    ('mortar', 3, 'burstgl:burstgl', 12, 'Harness Grenade Mortar', (90, -70)),
]
NS = 'stonesarsenal'; A, D = arsenal.start(NS); w = arsenal.w
for d in ('textures/entity', 'textures/item'): os.makedirs(f'{A}/{d}', exist_ok=True)
rng = np.random.default_rng(590)
STRAP, EDGE, PLATE, STEEL, BUCKLE = (92, 74, 48), (66, 52, 34), (58, 60, 54), (96, 99, 106), (176, 178, 184)

# worn texture, 64x32. Places are the texOffs in JetpackLayer.harness; the unwrapping is Minecraft's: top row up/down, then side, front, side, back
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

# icons: seen from behind, guns hanging barrel down
M = f'{arsenal.OUT}/assets/m250'; S = 1024
def weapon(gun, yaw, turn):
    """A gun of stonesarsenal.harness, big enough to cover most of the harness."""
    ns, n = gun.split(':'); d = f'{arsenal.OUT}/assets/{ns}'
    s = Scene(f'{d}/geo_models/gun/{n}_geo.json', f'{d}/textures/gun/uv/{n}.png').render([], eye=((0, 8, -4), (0, yaw, 0)), size=(1500, 900), hands=False, only=lambda n: not n.startswith('mag_extended'), bg=(0, 0, 0), ortho=24)
    s = s.crop(s.getbbox()).rotate(turn, expand=True, resample=Image.BICUBIC); s = s.crop(s.getbbox()); k = min(880/s.width, 880/s.height); return s.resize((round(s.width*k), round(s.height*k)), Image.LANCZOS)
def gun():
    s = Scene(f'{M}/geo_models/gun/m250_geo.json', f'{M}/textures/gun/uv/m250.png').render([], eye=((0, 8, -4), (0, 90, 0)), size=(1500, 700), hands=False, only=lambda n: not n.startswith(('mag_ext', 'heat', 'sight_folded')), bg=(0, 0, 0), ortho=30)
    s = s.crop(s.getbbox()); a = np.array(s)[..., 3]
    if (a[:, :60] > 0).sum() > (a[:, -60:] > 0).sum(): s = s.transpose(Image.FLIP_LEFT_RIGHT)      # stock to the right, muzzle to the left
    return s.rotate(90, expand=True)                                                               # muzzle down
def icon(name, wings, guns, front=None):
    im = Image.new('RGBA', (S, S)); d = ImageDraw.Draw(im)
    if wings:
        for s in (-1, 1):
            X = lambda x: S/2 + s*x
            for i in range(5):                                         # feathers, the outermost one longest
                x0, x1, y1 = 60+i*78, 160+i*84, 800+i*36-(i == 4)*70; c = 150-i*11+(i % 2)*14
                d.polygon([(X(40), 120), (X(x0), y1-60), (X((x0+x1)/2), y1), (X(x1), y1-90), (X(300+i*30), 170+i*22)], fill=(c, c, c+16, 255), outline=(74, 72, 92, 255), width=8)
            d.line([(X(40), 120), (X(300), 165), (X(452), 330)], fill=(92, 90, 112, 255), width=34, joint='curve')
    for s in (-1, 1): d.rectangle(sorted((S/2+s*70, S/2+s*130))[:1]+[150]+sorted((S/2+s*70, S/2+s*130))[1:]+[850], fill=(*STRAP, 255), outline=(*EDGE, 255), width=10)
    d.rectangle((S/2-200, 760, S/2+200, 830), fill=(*STRAP, 255), outline=(*EDGE, 255), width=10); d.rectangle((S/2-45, 745, S/2+45, 845), fill=(*BUCKLE, 255), outline=(80, 82, 88, 255), width=10)
    d.rounded_rectangle((S/2-120, 220, S/2+120, 680), 24, fill=(*PLATE, 255), outline=(34, 36, 32, 255), width=14)
    for y in (300, 560): d.rectangle((S/2-270, y, S/2+270, y+62), fill=(*STEEL, 255), outline=(52, 54, 60, 255), width=10)
    for s in (-1, 1):
        for y in (285, 545): d.rectangle((S/2+s*235-45, y, S/2+s*235+45, y+92), fill=(46, 47, 50, 255), outline=(24, 24, 26, 255), width=8)
    if guns:
        k = GUN.resize((round(GUN.width*1000/GUN.height*1.12), 1000), Image.LANCZOS)
        for s in (-1, 1):
            p = k if s == TOP else k.transpose(Image.FLIP_LEFT_RIGHT); im.alpha_composite(p, (round(S/2-p.width-24 if s < 0 else S/2+24), 12))
    if front: im.alpha_composite(front, ((S-front.width)//2, (S-front.height)//2))
    elif not guns: im = im.crop((40, 60, S-40, S-100) if wings else (190, 120, S-190, 870)); q = max(im.size); o = Image.new('RGBA', (q, q)); o.paste(im, ((q-im.width)//2, (q-im.height)//2)); im = o
    im.resize((64, 64), Image.LANCZOS).save(f'{A}/textures/item/{name}.png'); im.save(f'out/{name}.png')
GUN = gun(); half = np.array(GUN)[..., 3] > 0
TOP = 1 if half[:, :12].sum() < half[:, -12:].sum() else -1            # side of the picture on which the flat sight rail already faces the middle
for wings in (0, 1):
    for guns in (0, 1): icon('gun_harness' + '_elytra'*wings + '_loaded'*guns, wings, guns)
for name, number, g, rounds, title, look in WEAPONS: icon(f'gun_harness_{name}', 0, 0, weapon(g, *look))
def double():
    """Two weapons, one above the other."""
    im = Image.new('RGBA', (980, 980)); y = 20
    for name, number, g, rounds, title, look in WEAPONS[:2]: p = weapon(g, look[0], 0); k = min(940/p.width, 450/p.height); p = p.resize((round(p.width*k), round(p.height*k)), Image.LANCZOS); im.alpha_composite(p, ((980-p.width)//2, y+(450-p.height)//2)); y += 490
    return im
DOUBLE = 100        # JetpackClient.java has the same
icon('gun_harness_double', 0, 0, double())

flat = lambda n: {'parent': 'minecraft:item/generated', 'textures': {'layer0': f'{NS}:item/{n}'}}
for n in ('gun_harness', 'gun_harness_elytra'):
    more = [{'predicate': {f'{NS}:guns': k}, 'model': f'{NS}:item/{n}_{name}'} for name, k, *_ in sorted(WEAPONS, key=lambda q: q[1])]+[{'predicate': {f'{NS}:guns': DOUBLE}, 'model': f'{NS}:item/{n}_double'}] if n == 'gun_harness' else []     # the last one that fits counts
    w(f'{A}/models/item/{n}.json', {**flat(n), 'overrides': [{'predicate': {f'{NS}:guns': 1}, 'model': f'{NS}:item/{n}_loaded'}]+more}); w(f'{A}/models/item/{n}_loaded.json', flat(n+'_loaded'))

for name in [q[0] for q in WEAPONS]+['double']: w(f'{A}/models/item/gun_harness_{name}.json', flat(f'gun_harness_{name}'))

pair = lambda g: {'type': 'forge:partial_nbt', 'item': 'tacz:modern_kinetic_gun', 'nbt': {'GunId': g if ':' in g else f'm250:{g}'}}
PAIRS = [pair('m250_akimbo'), pair('m250_creative_akimbo')]; it = lambda i: {'item': i}
shown = {'Guns': {'id': 'tacz:modern_kinetic_gun', 'Count': 1, 'tag': {'GunId': 'm250:m250_akimbo', 'GunCurrentAmmoCount': 200, 'GunFireMode': 'AUTO'}}}
w(f'{D}/recipes/gun_harness.json', {'type': 'minecraft:crafting_shaped', 'category': 'equipment', 'pattern': ['L L', 'ICI', 'L L'], 'key': {'L': {'tag': 'forge:leather'}, 'I': {'tag': 'forge:ingots/iron'}, 'C': it('minecraft:chain')}, 'result': it(f'{NS}:gun_harness')})
for name, parts, res in (('gun_jetpack', [it(f'{NS}:gun_harness'), PAIRS], {'item': f'{NS}:gun_harness', 'nbt': shown}), ('gun_jetpack_elytra', [it(f'{NS}:gun_harness_elytra'), PAIRS], {'item': f'{NS}:gun_harness_elytra', 'nbt': shown}),
                         ('gun_harness_elytra', [it(f'{NS}:gun_harness'), it('minecraft:elytra')], it(f'{NS}:gun_harness_elytra'))):
    w(f'{D}/recipes/{name}.json', {'type': f'{NS}:attach_to_harness', 'category': 'equipment', 'group': 'gun_harness', 'ingredients': parts, 'result': res})
for name, number, g, rounds, title, look in WEAPONS:
    w(f'{D}/recipes/harness_{name}.json', {'type': f'{NS}:attach_to_harness', 'category': 'equipment', 'group': 'gun_harness', 'ingredients': [it(f'{NS}:gun_harness'), pair(g)], 'result': {'item': f'{NS}:gun_harness', 'nbt': {'Guns': {'id': 'tacz:modern_kinetic_gun', 'Count': 1, 'tag': {'GunId': g, 'GunCurrentAmmoCount': rounds, 'GunFireMode': 'BURST'}}}}})
w(f'{D}/recipes/detach_from_harness.json', {'type': f'{NS}:detach_from_harness', 'category': 'equipment'})

T = 'stonesarsenal.jetpack'; H = 'stonesarsenal.harness'
w(f'{A}/lang/en_us.json', {f'itemGroup.{NS}.jetpack': "Stone's Arsenal: Gear",
  f'item.{NS}.gun_harness': 'Gun-Jetpack Harness', f'item.{NS}.gun_harness.loaded': 'M250 Gun-Jetpack', f'item.{NS}.gun_harness_elytra': 'Winged Gun-Jetpack Harness', f'item.{NS}.gun_harness_elytra.loaded': 'Winged M250 Gun-Jetpack',
  f'{T}.tip.attach': 'Craft it with Akimbo SIG M250s to fly' + (', or with another gun that fits.' if WEAPONS else '.'), f'{T}.tip.elytra': 'Craft it with an elytra to glide as well.', f'{T}.tip.detach': 'Put it in a crafting grid alone to take it apart.',
  f'{T}.tip.rounds': '%s: %s / %s rounds', f'{T}.tip.boost': 'With an empty hand, hold %s to boost, and %s as well to hover.', f'{T}.tip.reload': '%s reloads, even in flight. The rounds that are left keep firing meanwhile.',
  f'{T}.no_ammo': 'No %s left', f'{T}.hud.reload': '%s to reload', f'{T}.hud.hand': 'Empty your hand to boost', f'{T}.hud.hold': 'Hold %s to boost',
  **{f'item.{NS}.gun_harness.{name}': title for name, number, g, rounds, title, look in WEAPONS}, f'item.{NS}.gun_harness.double': 'Double Weapon Harness', f'key.{NS}.harness_fire': 'Fire Harness Weapon', f'key.{NS}.harness_fire_second': 'Fire Second Harness Weapon', f'{H}.hud.fire': '%s to fire', f'{H}.no_room': 'No room above you to fire',
  f'{H}.tip.fire': '%s fires it, whatever you hold. Hold the key to keep firing.', f'{H}.tip.reload': '%s reloads it when there is no gun in your hand. You cannot fly with this one.', f'{H}.tip.second': 'Another weapon fits next to it.'})
print('files', sum(len(f) for _, _, f in os.walk(A))+sum(len(f) for _, _, f in os.walk(D)))
