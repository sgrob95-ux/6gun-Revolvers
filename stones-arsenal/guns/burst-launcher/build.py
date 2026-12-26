"""Writes every resource of the burst grenade launcher (the gun and its 24-round drum) into the Forge project. It fires TaCZ's own 40 mm grenades."""
import os, sys; sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import arsenal
import guns, anims
from view import Scene
from PIL import Image
NS = 'burstgl'; GUN = 'burstgl'; DRUM = 'drum_24'; A, D = arsenal.start(NS); w = arsenal.w
for d in ('geo_models/gun', 'textures/gun/uv', 'textures/gun/hud', 'textures/gun/slot', 'textures/attachment/slot', 'animations'): os.makedirs(f'{A}/{d}', exist_ok=True)
def crop(im, size, pad=1):
    im = im.crop(im.getbbox()); W, H = size; k = min((W-2*pad)/im.width, (H-2*pad)/im.height); im = im.resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.LANCZOS)
    o = Image.new('RGBA', size); o.paste(im, ((W-im.width)//2, (H-im.height)//2)); return o

# ---- the launcher
geo, tex = f'{A}/geo_models/gun/{GUN}_geo.json', f'{A}/textures/gun/uv/{GUN}.png'
guns.launcher().save(geo, tex); anims.dump(f'{A}/animations/{GUN}.animation.json'); S = Scene(geo, tex); box = lambda n: n != 'mag_extended_1'
side = S.render([], eye=((0, 6, -2), (0, 90, 0)), size=(1100, 560), hands=False, bg=(0, 0, 0), ortho=22, only=box); side = side.crop(side.getbbox())
crop(S.render([], eye=((24, 21, -34), (18, 143, 0)), size=(900, 900), hands=False, bg=(0, 0, 0), fov=50, only=box), (64, 64)).save(f'{A}/textures/gun/slot/{GUN}.png'); al = crop(side, (180, 60)); hud = Image.new('RGBA', al.size, (255, 255, 255, 0)); hud.putalpha(al.getchannel('A')); hud.save(f'{A}/textures/gun/hud/{GUN}.png')

T = lambda *v: [{'time': t, 'value': list(x)} for t, x in v]
w(f'{D}/data/guns/{GUN}_data.json', {
    'ammo': 'tacz:40mm', 'ammo_amount': 12, 'extended_mag_ammo_amount': [24, 24, 24], 'bolt': 'open_bolt', 'rpm': 140, 'fire_mode': ['burst', 'semi'],
    'burst_data': {'continuous_shoot': False, 'count': 3, 'bpm': 460, 'min_interval': 1.0},
    # the same grenade as from TaCZ's M320; stonesarsenal.burstgl.BurstLauncher lets all three of a burst hurt
    'bullet': {'life': 5, 'bullet_amount': 1, 'damage': 10, 'extra_damage': {'armor_ignore': 0.0, 'head_shot_multiplier': 1.0}, 'speed': 70, 'gravity': .15, 'knockback': 0, 'friction': .04, 'ignite': False, 'pierce': 0,
        'explosion': {'explode': True, 'damage': 50, 'radius': 6, 'knockback': True, 'destroy_block': False, 'delay': 30}},
    'reload': {'type': 'magazine', 'feed': {'empty': 2.05, 'tactical': 2.05}, 'cooldown': {'empty': 3.6, 'tactical': 2.8}},
    'draw_time': .9, 'put_away_time': .65, 'aim_time': .3, 'sprint_time': .25, 'weight': 8.5, 'movement_speed': {'base': -.03, 'aim': -.28, 'reload': -.2}, 'can_slide': False, 'allow_ammo_unload': True, 'crawl_recoil_multiplier': .5,
    'recoil': {'pitch': T((0, (1.5, 1.7)), (.08, (1.5, 1.7)), (.25, (.7, .8)), (.5, (-.15, -.15)), (.7, (0, 0))), 'yaw': T((0, (-.45, .45)), (.2, (-.25, .25)), (.5, (0, 0)))},
    'inaccuracy': {'stand': 2.4, 'move': 3.2, 'sneak': 1.7, 'lie': 1.2, 'aim': .7},
    'melee': {'distance': 1, 'cooldown': 1.0, 'default': {'animation_type': 'melee_stock', 'distance': 1.0, 'range_angle': 30, 'damage': 6, 'knockback': 1.0, 'prep': .15}},
    'allow_attachment_types': ['scope', 'extended_mag']})
w(f'{D}/index/guns/{GUN}.json', {'name': f'{NS}.gun.{GUN}.name', 'display': f'{NS}:{GUN}_display', 'data': f'{NS}:{GUN}_data', 'tooltip': f'{NS}.gun.{GUN}.desc', 'type': 'rpg', 'sort': 52})
w(f'{D}/tacz_tags/attachments/allow_attachments/{GUN}.json', [f'{NS}:{DRUM}', '#tacz:scope', '#tacz:scope_scope', '#tacz:scope_sight'])
back = {'pos': [-4.5, 21, 5], 'rotate': [-90, -5, -90], 'scale': [.5]*3}; pad = {'low_frequency': .7, 'high_frequency': .6, 'time': 120}
w(f'{A}/display/guns/{GUN}_display.json', {'ads_preset': 'tacz:renew', 'model': f'{NS}:gun/{GUN}_geo', 'texture': f'{NS}:gun/uv/{GUN}', 'hud': f'{NS}:gun/hud/{GUN}', 'slot': f'{NS}:gun/slot/{GUN}', 'animation': f'{NS}:{GUN}', 'use_default_animation': 'rifle', 'third_person_animation': 'default',
    'state_machine': f'{NS}:{GUN}_state_machine', 'player_animator_3rd': 'tacz:rifle_default.player_animation',
    'transform': {'scale': {'thirdperson': [.65]*3, 'ground': [.65]*3, 'fixed': [1.15]*3}}, 'iron_zoom': 1.25, 'model_fov': 60, 'zoom_model_fov': 50,
    'muzzle_flash': {'type': 'renew', 'texture': 'tacz:flash/common_muzzle_flash', 'scale': 1.0, 'smoke_scale': 2.2, 'initial_speed_scale': 1.7, 'smoke_spread_angle': 25},
    'shell': {'initial_velocity': [4, 1.6, .8], 'random_velocity': [.8, .6, .25], 'acceleration': [0, -10, 0], 'angular_velocity': [300, -800, 90], 'living_time': 1.0},
    'sounds': {'shoot': 'tacz:m320/m320_shoot', 'shoot_3p': 'tacz:m320/m320_shoot', 'dry_fire': 'tacz:dry_fire', 'fire_select': 'tacz:fire_select', 'head_hit': 'tacz:head_hit', 'flesh_hit': 'tacz:flesh_hit', 'kill': 'tacz:kill', 'melee_push': 'tacz:melee_stock/melee_stock_02', 'melee_stock': 'tacz:melee_stock/melee_stock_03'},
    'offhand_show': {**back, 'pos': [6, 21, 5]}, 'hotbar_show': {'0': back}, 'controllable': {'burst': pad, 'semi': pad}})

# ---- the drum: its model is part of the launcher (bone mag_extended_1), only the icon is separate
im = S.render([], eye=((13, 9, -18), (18, 143, 0)), size=(900, 900), hands=False, bg=(0, 0, 0), fov=60, only=lambda n: n == 'mag_extended_1'); im = im.crop(im.getbbox()); crop(im, (64, 64)).save(f'{A}/textures/attachment/slot/{DRUM}.png')
w(f'{A}/display/attachments/{DRUM}_display.json', {'slot': f'{NS}:attachment/slot/{DRUM}', 'sounds': {'install': 'tacz:attachments/extended_mag_install', 'uninstall': 'tacz:attachments/extended_mag_uninstall'}})
w(f'{D}/index/attachments/{DRUM}.json', {'name': f'{NS}.attachment.{DRUM}.name', 'tooltip': f'{NS}.attachment.{DRUM}.desc', 'display': f'{NS}:{DRUM}_display', 'data': f'{NS}:{DRUM}_data', 'type': 'extended_mag', 'sort': 1020})
w(f'{D}/data/attachments/{DRUM}_data.json', {'weight': 4.0, 'ads': {'addend': .05}, 'extended_mag_level': 1})

mat = lambda tag, k: {'item': {'tag': tag}, 'count': k}
rec = lambda path, mats, res: w(f'{D}/recipes/{path}.json', {'type': 'tacz:gun_smith_table_crafting', 'materials': mats, 'result': res})
rec(f'gun/{GUN}', [mat('forge:ingots/iron', 96), mat('forge:ingots/gold', 12), mat('forge:gems/diamond', 4), mat('forge:dusts/redstone', 24)], {'type': 'gun', 'id': f'{NS}:{GUN}'})
rec(f'attachments/{DRUM}', [mat('forge:ingots/iron', 48), mat('forge:ingots/gold', 8), mat('forge:dusts/redstone', 8)], {'type': 'attachment', 'id': f'{NS}:{DRUM}'})
w(f'{A}/lang/en_us.json', {f'pack.{NS}.name': arsenal.title('Burst Grenade Launcher'), f'pack.{NS}.desc': 'A grenade launcher that fires three at a time, and its drum.',
  f'{NS}.gun.{GUN}.name': 'BGL-3 Burst Grenade Launcher', f'{NS}.gun.{GUN}.desc': 'Three 40 mm grenades with every pull of the trigger, twelve in the magazine. On the Gun Harness it is a mortar.',
  f'{NS}.attachment.{DRUM}.name': '§6Grenade Drum (24 rounds)', f'{NS}.attachment.{DRUM}.desc': 'For the BGL-3. Holds twenty-four 40 mm grenades instead of twelve.',
  f'{NS}.mortar.no_target': 'No target: aim at something within %s blocks', f'{NS}.mortar.roof': 'The sky above you is blocked'})
arsenal.pack_info(NS)
L = Image.new('RGBA', (128, 128), (34, 40, 32, 255)); q = crop(side, (122, 60)); L.paste(q, (3, 8), q); q = crop(im, (54, 54)); L.paste(q, (37, 70), q); L.save(f'{A}/textures/pack.png')
print('files', sum(len(f) for p in (A, D) for _, _, f in os.walk(p)))
