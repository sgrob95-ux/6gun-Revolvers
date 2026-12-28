"""Writes every resource of the M202 (launcher and its 66 mm rocket) into the Forge project."""
import os, sys; sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import arsenal
import guns, anims
from geo import *
from view import Scene
from PIL import Image
NS = 'm202'; BLAZE = 'blaze_warheads'; A, D = arsenal.start(NS); w = arsenal.w
for d in ('geo_models/gun', 'geo_models/ammo', 'geo_models/ammo_entity', 'textures/gun/uv', 'textures/gun/hud', 'textures/gun/slot', 'textures/ammo/uv', 'textures/ammo/slot', 'textures/ammo_entity', 'textures/attachment/slot', 'animations'): os.makedirs(f'{A}/{d}', exist_ok=True)
def crop(im, size, pad=1):
    im = im.crop(im.getbbox()); W, H = size; k = min((W-2*pad)/im.width, (H-2*pad)/im.height); im = im.resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.LANCZOS)
    o = Image.new('RGBA', size); o.paste(im, ((W-im.width)//2, (H-im.height)//2)); return o

# ---- the launcher
geo, tex = f'{A}/geo_models/gun/m202_geo.json', f'{A}/textures/gun/uv/m202.png'
guns.m202().save(geo, tex); anims.dump(f'{A}/animations/m202.animation.json'); S = Scene(geo, tex)
side = S.render([], eye=((0, 7, -8), (0, 90, 0)), size=(1000, 420), hands=False, bg=(0, 0, 0), ortho=21); side = side.crop(side.getbbox())
crop(S.render([], eye=((23, 20, -40), (17, 145, 0)), size=(900, 900), hands=False, bg=(0, 0, 0), fov=50), (64, 64)).save(f'{A}/textures/gun/slot/m202.png'); al = crop(side, (180, 60)); hud = Image.new('RGBA', al.size, (255, 255, 255, 0)); hud.putalpha(al.getchannel('A')); hud.save(f'{A}/textures/gun/hud/m202.png')

T = lambda *v: [{'time': t, 'value': list(x)} for t, x in v]
w(f'{D}/data/guns/m202_data.json', {
    'ammo': f'{NS}:66mm_rocket', 'ammo_amount': 8, 'extended_mag_ammo_amount': [8, 8, 8], 'bolt': 'open_bolt', 'rpm': 240, 'fire_mode': ['auto', 'semi'],
    # 1000 for the rocket itself, and 500 from the explosion on top, which stonesarsenal.m202.M202 hands out
    'bullet': {'life': 6, 'bullet_amount': 1, 'damage': 1000, 'tracer_count_interval': -1, 'speed': 50, 'gravity': .012, 'knockback': .6, 'friction': .003, 'ignite': False, 'pierce': 1,
        'extra_damage': {'armor_ignore': 1.0, 'head_shot_multiplier': 1.0, 'damage_adjust': [{'distance': 'infinite', 'damage': 1000}]},
        'explosion': {'explode': True, 'damage': 500, 'radius': 6, 'knockback': False, 'destroy_block': True, 'delay': 30}},
    'reload': {'type': 'magazine', 'feed': {'empty': 3.1, 'tactical': 3.1}, 'cooldown': {'empty': 4.3, 'tactical': 4.3}},
    'draw_time': 1.1, 'put_away_time': .8, 'aim_time': .35, 'sprint_time': .3, 'weight': 12.0, 'movement_speed': {'base': -.06, 'aim': -.35, 'reload': -.25}, 'can_slide': False, 'allow_ammo_unload': True, 'crawl_recoil_multiplier': .5,
    'recoil': {'pitch': T((0, (1.1, 1.3)), (.1, (1.0, 1.2)), (.25, (.4, .5)), (.45, (-.1, -.1)), (.6, (0, 0))), 'yaw': T((0, (-.5, .5)), (.2, (-.2, .2)), (.4, (0, 0)))},
    'inaccuracy': {'stand': 2.6, 'move': 3.4, 'sneak': 1.8, 'lie': 1.4, 'aim': .35},
    'melee': {'distance': 1, 'cooldown': 1.1, 'default': {'animation_type': 'melee_push', 'distance': 1.0, 'range_angle': 30, 'damage': 7, 'knockback': 1.2, 'prep': .15}},
    'allow_attachment_types': ['scope', 'extended_mag']})
w(f'{D}/index/guns/m202.json', {'name': f'{NS}.gun.m202.name', 'display': f'{NS}:m202_display', 'data': f'{NS}:m202_data', 'tooltip': f'{NS}.gun.m202.desc', 'type': 'rpg', 'sort': 50})
w(f'{D}/tacz_tags/attachments/allow_attachments/m202.json', [f'{NS}:{BLAZE}', '#tacz:scope', '#tacz:scope_scope', '#tacz:scope_sight'])
back = {'pos': [-5.5, 22, 6.5], 'rotate': [-90, -5, -90], 'scale': [.5]*3}
w(f'{A}/display/guns/m202_display.json', {'model': f'{NS}:gun/m202_geo', 'texture': f'{NS}:gun/uv/m202', 'hud': f'{NS}:gun/hud/m202', 'slot': f'{NS}:gun/slot/m202', 'animation': f'{NS}:m202', 'use_default_animation': 'rifle', 'third_person_animation': 'default',
    'state_machine': f'{NS}:m202_state_machine', 'state_machine_param': {'swap_time': 1.75}, 'player_animator_3rd': 'tacz:rifle_default.player_animation',
    'transform': {'scale': {'thirdperson': [.75]*3, 'ground': [.7]*3, 'fixed': [1.1]*3}}, 'iron_zoom': 1.25, 'model_fov': 60, 'zoom_model_fov': 50,
    'muzzle_flash': {'texture': 'tacz:flash/common_muzzle_flash', 'scale': 1.6},
    'sounds': {'shoot': 'tacz:rpg7/rpg7_shoot', 'shoot_3p': 'tacz:rpg7/rpg7_shoot', 'melee_push': 'tacz:melee_stock/melee_stock_02'},
    'offhand_show': {**back, 'pos': [6.5, 22, 6.5]}, 'hotbar_show': {'0': back}, 'controllable': {'auto': {'low_frequency': .9, 'high_frequency': .6, 'time': 180}, 'semi': {'low_frequency': .9, 'high_frequency': .6, 'time': 180}}})

# ---- the rocket: as an item with folded fins, in flight with open ones
c = -guns.RL/2; m = Model('ammo_66mm_rocket', dict(guns.MATS), 512); m.bone('root'); m.bone('rocket', 'root', (0, 0, 0)); guns.rocket(m, 'rocket', 0, 0, c)
m.bone('positioning'); m.bone('ground', 'positioning', (0, -1.0, 0)); m.bone('fixed', 'positioning', (0, 0, 0), (0, 90, 0)); m.bone('thirdperson_hand', 'positioning', (0, 0, 0))
g, t = f'{A}/geo_models/ammo/66mm_rocket.json', f'{A}/textures/ammo/uv/66mm_rocket.png'; m.save(g, t)
im = Scene(g, t).render([], eye=((0, 0, 0), (0, 90, 0)), size=(1000, 300), hands=False, bg=(0, 0, 0), ortho=50); crop(im.crop(im.getbbox()).rotate(-45, expand=True, resample=Image.BICUBIC), (32, 32), 0).save(f'{A}/textures/ammo/slot/66mm_rocket.png')
m = Model('ammo_entity_66mm_rocket', dict(guns.MATS), 512); m.bone('root'); m.bone('rocket', 'root', (0, 0, 0)); guns.rocket(m, 'rocket', 0, 0, c, True); m.bone('positioning'); m.bone('ground', 'positioning', (0, 0, 0)); m.save(f'{A}/geo_models/ammo_entity/66mm_rocket.json', f'{A}/textures/ammo_entity/66mm_rocket.png')
w(f'{A}/display/ammo/66mm_rocket_display.json', {'model': f'{NS}:ammo/66mm_rocket', 'texture': f'{NS}:ammo/uv/66mm_rocket', 'slot': f'{NS}:ammo/slot/66mm_rocket', 'entity': {'model': f'{NS}:ammo_entity/66mm_rocket', 'texture': f'{NS}:ammo_entity/66mm_rocket'},
    'particle': {'name': 'campfire_cosy_smoke', 'delta': [.03, .03, .03], 'speed': .005, 'life_time': 22, 'count': 4}, 'transform': {'scale': {'thirdperson': [.7]*3, 'ground': [.8]*3, 'fixed': [1.2]*3}}})
w(f'{D}/index/ammo/66mm_rocket.json', {'name': f'{NS}.ammo.66mm_rocket.name', 'display': f'{NS}:66mm_rocket_display', 'stack_size': 8, 'sort': 7})

# ---- blaze warheads: sit in the ammo slot, like TaCZ's own ammo mods they are only an icon
m = Model('blaze', {**guns.MATS, 'nose': dict(c=(255,150,30), n=.08, edge=.1), 'body': dict(c=(250,196,60), n=.08, edge=.1), 'yellow': dict(c=(216,84,20), n=.05, edge=.1)}, 512); m.bone('root'); guns.rocket(m, 'root', 0, 0, c); m.save('out/blaze.geo.json', 'out/blaze.png')
im = Scene('out/blaze.geo.json', 'out/blaze.png').render([], eye=((0, 0, 0), (0, 90, 0)), size=(1000, 300), hands=False, bg=(0, 0, 0), ortho=50); im = im.crop(im.getbbox()); im = im.crop((0, 0, im.width//2, im.height)).rotate(-45, expand=True, resample=Image.BICUBIC); crop(im, (64, 64)).save(f'{A}/textures/attachment/slot/{BLAZE}.png')
w(f'{A}/display/attachments/{BLAZE}_display.json', {'slot': f'{NS}:attachment/slot/{BLAZE}', 'sounds': {'install': 'tacz:attachments/attachment_general_a', 'uninstall': 'tacz:attachments/attachment_general_uninstall'}})
w(f'{D}/index/attachments/{BLAZE}.json', {'name': f'{NS}.attachment.{BLAZE}.name', 'tooltip': f'{NS}.attachment.{BLAZE}.desc', 'display': f'{NS}:{BLAZE}_display', 'data': f'{NS}:{BLAZE}_data', 'type': 'extended_mag', 'sort': 1010})
w(f'{D}/data/attachments/{BLAZE}_data.json', {'weight': .6, 'explosion': {'explode': True, 'radius': {'multiplier': 4}, 'destroy_block': True}})

mat = lambda tag, k: {'item': {'tag': tag}, 'count': k}; item = lambda i, k: {'item': {'item': i}, 'count': k}
rec = lambda path, mats, res: w(f'{D}/recipes/{path}.json', {'type': 'tacz:gun_smith_table_crafting', 'materials': mats, 'result': res})
rec('gun/m202', [mat('forge:ingots/iron', 32), mat('forge:ingots/gold', 4), mat('forge:gems/diamond', 2), item('minecraft:obsidian', 1), mat('forge:dusts/redstone', 8)], {'type': 'gun', 'id': f'{NS}:m202'})
rec('ammo/66mm_rocket', [mat('forge:ingots/iron', 3), mat('forge:ingots/copper', 6), item('minecraft:tnt', 1)], {'type': 'ammo', 'group': 'explosives', 'id': f'{NS}:66mm_rocket', 'count': 4})
rec('attachments/'+BLAZE, [item('minecraft:tnt', 4), mat('minecraft:coals', 12)], {'type': 'attachment', 'id': f'{NS}:{BLAZE}'})
w(f'{A}/lang/en_us.json', {f'pack.{NS}.name': arsenal.title('M202 Launcher'), f'pack.{NS}.desc': 'A fully automatic rocket launcher with four tubes, and its rockets.',
  f'{NS}.gun.m202.name': 'M202 Quad Rocket Launcher', f'{NS}.gun.m202.desc': 'Eight rockets, two in each of its four tubes, as fast as you can hold the trigger. Stand well back: it breaks blocks.', f'{NS}.ammo.66mm_rocket.name': '§666mm Rocket',
  f'{NS}.attachment.{BLAZE}.name': '§6Blaze Warheads', f'{NS}.attachment.{BLAZE}.desc': 'For the M202. Its explosions reach four times as far: 24 blocks instead of 6. Do not fire at anything close.'})
arsenal.pack_info(NS)
L = Image.new('RGBA', (128, 128), (34, 40, 32, 255)); q = crop(side, (122, 60)); L.paste(q, (3, 8), q); im = Image.open(f'{A}/textures/ammo/slot/66mm_rocket.png').resize((56, 56), Image.LANCZOS); L.paste(im, (36, 68), im); L.save(f'{A}/textures/pack.png')
print('files', sum(len(f) for p in (A, D) for _, _, f in os.walk(p)))
