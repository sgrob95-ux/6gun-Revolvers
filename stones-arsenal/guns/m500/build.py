"""Writes every resource of the M500 (rifle, shell and tripod) into the Forge project. It takes the M150's scope, which has its own build."""
import os, sys; sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import arsenal
import guns, anims, tripod
from geo import *
from view import Scene
from PIL import Image
NS = 'm500'; A, D = arsenal.start(NS); w = arsenal.w
for d in ('geo_models/gun', 'geo_models/ammo', 'textures/gun/uv', 'textures/gun/hud', 'textures/gun/slot', 'textures/ammo/uv', 'textures/ammo/slot', 'textures/entity', 'textures/item', 'animations'): os.makedirs(f'{A}/{d}', exist_ok=True)
def crop(im, size, pad=1):
    im = im.crop(im.getbbox()); W, H = size; k = min((W-2*pad)/im.width, (H-2*pad)/im.height); im = im.resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.LANCZOS)
    o = Image.new('RGBA', size); o.paste(im, ((W-im.width)//2, (H-im.height)//2)); return o

# ---- the rifle
geo, tex = f'{A}/geo_models/gun/m500_geo.json', f'{A}/textures/gun/uv/m500.png'
guns.m500().save(geo, tex); anims.dump(f'{A}/animations/m500.animation.json')
side = Scene(geo, tex).render([], eye=((0, 5, -12), (0, 90, 0)), size=(1800, 560), hands=False, only=lambda n: not n.startswith(('loose_shell', 'chamber')), bg=(0, 0, 0), ortho=21); side = side.crop(side.getbbox())
crop(side.rotate(32, expand=True, resample=Image.BICUBIC), (64, 64)).save(f'{A}/textures/gun/slot/m500.png'); al = crop(side, (180, 60)); hud = Image.new('RGBA', al.size, (255, 255, 255, 0)); hud.putalpha(al.getchannel('A')); hud.save(f'{A}/textures/gun/hud/m500.png')

T = lambda *v: [{'time': t, 'value': list(x)} for t, x in v]
w(f'{D}/data/guns/m500_data.json', {
    'ammo': f'{NS}:500cal', 'ammo_amount': 1, 'bolt': 'open_bolt', 'rpm': 45, 'fire_mode': ['semi'],
    'bullet': {'life': 2.2, 'bullet_amount': 1, 'damage': 1200, 'tracer_count_interval': 0, 'speed': 700, 'gravity': .08, 'knockback': 3.0, 'friction': .005, 'ignite': False, 'pierce': 20,
        'extra_damage': {'armor_ignore': 1.0, 'head_shot_multiplier': 2.0, 'damage_adjust': [{'distance': 'infinite', 'damage': 1200}]}},
    'reload': {'type': 'magazine', 'feed': {'empty': 3.95, 'tactical': 3.95}, 'cooldown': {'empty': 5.3, 'tactical': 5.3}},
    'recoil_push': {'ground_strength': .5, 'air_strength': .7, 'sneak_strength': .28, 'crawl_strength': 0.0},
    'draw_time': 1.6, 'put_away_time': 1.0, 'aim_time': .65, 'sprint_time': .4, 'weight': 32, 'movement_speed': {'base': -.2, 'aim': -.6, 'reload': -.5}, 'can_slide': False, 'allow_ammo_unload': True, 'force_aim_exit_on_reload': True, 'crawl_recoil_multiplier': .5,
    'recoil': {'pitch': T((0, (15, 16)), (.08, (14, 15)), (.25, (14, 15)), (.6, (7, 8)), (1.0, (-.8, -.8)), (1.3, (0, 0))), 'yaw': T((0, (-3, 3)), (.12, (-2, 2.4)), (.5, (-.6, .6)), (.9, (0, 0)))},
    'inaccuracy': {'stand': 8.0, 'move': 9.0, 'sneak': 5.5, 'lie': 3.6, 'aim': .06},
    'melee': {'distance': 1, 'cooldown': 1.4, 'default': {'animation_type': 'melee_stock', 'distance': 1.2, 'range_angle': 30, 'damage': 10, 'knockback': 1.5, 'prep': .2}},
    'allow_attachment_types': ['scope']})
w(f'{D}/index/guns/m500.json', {'name': f'{NS}.gun.m500.name', 'display': f'{NS}:m500_display', 'data': f'{NS}:m500_data', 'tooltip': f'{NS}.gun.m500.desc', 'type': 'sniper', 'sort': 31})
w(f'{D}/tacz_tags/attachments/allow_attachments/m500.json', ['m150:scope_1_48x', '#tacz:scope', '#tacz:scope_scope', '#tacz:scope_sight'])
v = lambda n: 'tacz:m95/m95_'+n; back = {'pos': [-4, 24, 6], 'rotate': [-90, -5, -90], 'scale': [.45]*3}
w(f'{A}/display/guns/m500_display.json', {'ads_preset': 'tacz:renew', 'model': f'{NS}:gun/m500_geo', 'texture': f'{NS}:gun/uv/m500', 'hud': f'{NS}:gun/hud/m500', 'slot': f'{NS}:gun/slot/m500', 'animation': f'{NS}:m500', 'use_default_animation': 'rifle', 'third_person_animation': 'default',
    'state_machine': f'{NS}:m500_state_machine', 'player_animator_3rd': 'tacz:rifle_default.player_animation',
    'transform': {'scale': {'thirdperson': [.75]*3, 'ground': [.65]*3, 'fixed': [.9]*3}}, 'iron_zoom': 1.5, 'model_fov': 60, 'zoom_model_fov': 36,
    'muzzle_flash': {'type': 'renew', 'texture': 'tacz:flash/common_muzzle_flash', 'scale': 5, 'smoke_scale': 5, 'initial_speed_scale': 5, 'smoke_particle_count': 90, 'smoke_directions': [{'plane_angle': 0, 'out_angle': -20}, {'plane_angle': 180, 'out_angle': -20}], 'smoke_spread_angle': 45},
    'sounds': {'shoot': v('shoot'), 'shoot_3p': v('shoot_3p'), 'silence': v('silence'), 'silence_3p': v('silence_3p'), 'melee_push': 'tacz:melee_stock/melee_stock_02', 'melee_stock': 'tacz:melee_stock/melee_stock_03'},
    'offhand_show': {**back, 'pos': [6, 24, 6]}, 'hotbar_show': {'0': back}, 'controllable': {'semi': {'low_frequency': 1, 'high_frequency': 1, 'time': 400}}})

# ---- its shell
m = Model('ammo_500cal', dict(guns.MATS), 512); m.bone('root'); m.bone('round', 'root', (0, 0, 0)); guns.cartridge(m, 'round', (0, 0, 0))
m.bone('positioning'); m.bone('ground', 'positioning', (0, -2.4, 0)); m.bone('fixed', 'positioning', (0, 0, 0), (0, 90, 0)); m.bone('thirdperson_hand', 'positioning', (0, 0, 0))
g, t = f'{A}/geo_models/ammo/500cal.json', f'{A}/textures/ammo/uv/500cal.png'; m.save(g, t)
im = Scene(g, t).render([], eye=((0, 0, 0), (0, 90, 0)), size=(900, 900), hands=False, bg=(0, 0, 0), ortho=60); crop(im.crop(im.getbbox()).rotate(40, expand=True, resample=Image.BICUBIC), (32, 32), 0).save(f'{A}/textures/ammo/slot/500cal.png')
w(f'{A}/display/ammo/500cal_display.json', {'model': f'{NS}:ammo/500cal', 'texture': f'{NS}:ammo/uv/500cal', 'slot': f'{NS}:ammo/slot/500cal', 'tracer_color': '#ff8c3a', 'hit_block_particle_count': 40,
    'hit_surface_particles': [{'name': 'minecraft:cloud', 'count': 34, 'count_range': [28, 40], 'life_time': 24, 'color': '#8A8175', 'scale': 2.8, 'surface_offset': .1, 'random_offset': .2, 'normal_speed': .42, 'random_speed': .1, 'spread_angle': 32},
        {'name': 'minecraft:campfire_cosy_smoke', 'count': 18, 'count_range': [14, 22], 'life_time': 90, 'scale': 2.4, 'surface_offset': .1, 'random_offset': .2, 'normal_speed': .09, 'random_speed': .05, 'spread_angle': 50}],
    'transform': {'scale': {'thirdperson': [.6]*3, 'ground': [.7]*3, 'fixed': [1.0]*3}}})
w(f'{D}/index/ammo/500cal.json', {'name': f'{NS}.ammo.500cal.name', 'display': f'{NS}:500cal_display', 'stack_size': 4, 'sort': 1})

# ---- its tripod: an entity and an item of the mod, not a TaCZ part. MountRenderer draws the model
g, t = f'{A}/geo_models/tripod.json', f'{A}/textures/entity/tripod.png'; tripod.tripod().save(g, t)
crop(Scene(g, t).render([], eye=((24, 24, 28), (-22, 40, 0)), size=(1600, 1600), hands=False, bg=(0, 0, 0), ortho=13), (64, 64)).save(f'{A}/textures/item/tripod.png')
w(f'{A}/models/item/tripod.json', {'parent': 'minecraft:item/generated', 'textures': {'layer0': f'{NS}:item/tripod'}})
w(f'{D}/recipes/tripod.json', {'type': 'minecraft:crafting_shaped', 'category': 'equipment', 'pattern': [' B ', 'III', 'I I'], 'key': {'B': {'tag': 'forge:storage_blocks/iron'}, 'I': {'tag': 'forge:ingots/iron'}}, 'result': {'item': f'{NS}:tripod'}})

mat = lambda tag, k: {'item': {'tag': tag}, 'count': k}; item = lambda i, k: {'item': {'item': i}, 'count': k}
rec = lambda path, mats, res: w(f'{D}/recipes/{path}.json', {'type': 'tacz:gun_smith_table_crafting', 'materials': mats, 'result': res})
rec('gun/m500', [mat('forge:ingots/iron', 256), mat('forge:ingots/gold', 48), mat('forge:gems/diamond', 16), item('minecraft:netherite_ingot', 2), mat('forge:leather', 12)], {'type': 'gun', 'id': f'{NS}:m500'})
rec('ammo/500cal', [mat('forge:ingots/copper', 64), mat('forge:ingots/iron', 32), mat('forge:gunpowder', 32), mat('forge:rods/blaze', 2)], {'type': 'ammo', 'group': 'tacz:lc_specialized', 'id': f'{NS}:500cal', 'count': 2})
w(f'{A}/lang/en_us.json', {f'pack.{NS}.name': arsenal.title('M500 Sniper'), f'pack.{NS}.desc': 'A single-shot 500 caliber sniper rifle, built like a field gun, and its shell.',
  f'{NS}.gun.m500.name': 'M500 Anti-Tripod Rifle', f'{NS}.gun.m500.desc': 'One 500 caliber shell at a time. Lie down, rest it on a block or put it on its tripod, or it throws you back. Bursts the shield of a tripod.',
  f'{NS}.ammo.500cal.name': '§6500 Caliber', f'{NS}.bipod.down': 'Bipod down', f'{NS}.bipod.up': 'Bipod up',
  f'item.{NS}.tripod': 'M500 Tripod', f'entity.{NS}.tripod': 'M500 Tripod', f'{NS}.tripod.joke': 'It takes a tripod to kill a tripod.',
  f'{NS}.tripod.tip.place': '%s + %s on the floor: set it up', f'{NS}.tripod.tip.mount': '%s on it with the M500, the SSIAR or the MG3: stand behind it', f'{NS}.tripod.tip.leave': '%s: step away, the rifle stays on it', f'{NS}.tripod.tip.take': '%s + %s on it: take the rifle, then the tripod',
  f'{NS}.tripod.sneak': 'Hold %s to set it up on the floor', f'{NS}.tripod.floor': 'It needs a flat floor to stand on', f'{NS}.tripod.room': 'There is not enough room here', f'{NS}.tripod.empty': 'Right-click it with the M500, the SSIAR or the MG3 in your hand', f'{NS}.tripod.hand': 'You need a free place in your hotbar'})
arsenal.pack_info(NS)
L = Image.new('RGBA', (128, 128), (44, 38, 30, 255)); c = crop(side, (122, 60)); L.paste(c, (3, 12), c); im = Image.open(f'{A}/textures/ammo/slot/500cal.png').resize((60, 60), Image.LANCZOS); L.paste(im, (34, 64), im); L.save(f'{A}/textures/pack.png')
print('files', sum(len(f) for p in (A, D) for _, _, f in os.walk(p)))
