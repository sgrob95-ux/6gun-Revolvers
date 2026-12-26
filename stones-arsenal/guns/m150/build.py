"""Writes every resource of the M150 (rifle, its round, its scope, its sideways magazine) into the Forge project."""
import json
import os, sys; sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import arsenal
import guns, anims
from geo import *
from view import Scene
from PIL import Image
NS = 'm150'; A, D = arsenal.start(NS); w = arsenal.w
for d in ('geo_models/gun', 'geo_models/attachment', 'geo_models/ammo', 'textures/gun/uv', 'textures/gun/hud', 'textures/gun/slot', 'textures/attachment/uv', 'textures/attachment/slot', 'textures/ammo/uv', 'textures/ammo/slot', 'animations'): os.makedirs(f'{A}/{d}', exist_ok=True)
def crop(im, size, pad=1):
    im = im.crop(im.getbbox()); W, H = size; k = min((W-2*pad)/im.width, (H-2*pad)/im.height); im = im.resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.LANCZOS)
    o = Image.new('RGBA', size); o.paste(im, ((W-im.width)//2, (H-im.height)//2)); return o

# ---- the rifle
geo, tex = f'{A}/geo_models/gun/m150_geo.json', f'{A}/textures/gun/uv/m150.png'
guns.m150().save(geo, tex); anims.dump(f'{A}/animations/m150.animation.json')
shut = {'bones': {'bolt_body': {'rotation': [0, 0, guns.SHUT]}}}
side = Scene(geo, tex).render([(shut, 0, False)], eye=((0, 7, -8.5), (0, 90, 0)), size=(1800, 500), hands=False, only=lambda n: not n.startswith(('loose_shell', 'chamber', 'mag')), bg=(0, 0, 0), ortho=27); side = side.crop(side.getbbox())
crop(side.rotate(32, expand=True, resample=Image.BICUBIC), (64, 64)).save(f'{A}/textures/gun/slot/m150.png'); al = crop(side, (180, 60)); hud = Image.new('RGBA', al.size, (255, 255, 255, 0)); hud.putalpha(al.getchannel('A')); hud.save(f'{A}/textures/gun/hud/m150.png')

T = lambda *v: [{'time': t, 'value': list(x)} for t, x in v]
w(f'{D}/data/guns/m150_data.json', {
    'ammo': f'{NS}:150cal', 'ammo_amount': 1, 'extended_mag_ammo_amount': [8, 8, 8], 'bolt': 'open_bolt', 'rpm': 60, 'fire_mode': ['semi'],
    'bullet': {'life': 1.7, 'bullet_amount': 1, 'damage': 200, 'tracer_count_interval': 0, 'speed': 700, 'gravity': .08, 'knockback': 1.2, 'friction': .01, 'ignite': False, 'pierce': 8,
        'extra_damage': {'armor_ignore': .9, 'head_shot_multiplier': 2.5, 'damage_adjust': [{'distance': 200, 'damage': 200}, {'distance': 400, 'damage': 170}, {'distance': 'infinite', 'damage': 140}]}},
    'reload': {'type': 'magazine', 'feed': {'empty': 3.3, 'tactical': 2.1}, 'cooldown': {'empty': 4.5, 'tactical': 3.6}},
    'recoil_push': {'ground_strength': .32, 'air_strength': .45, 'sneak_strength': .16, 'crawl_strength': 0.0},
    'draw_time': 1.2, 'put_away_time': .85, 'aim_time': .45, 'sprint_time': .3, 'weight': 15.5, 'movement_speed': {'base': -.08, 'aim': -.45, 'reload': -.3}, 'can_slide': False, 'allow_ammo_unload': True, 'force_aim_exit_on_reload': True, 'crawl_recoil_multiplier': .5,
    'recoil': {'pitch': T((0, (9, 9.5)), (.08, (8, 8.5)), (.2, (8.5, 9)), (.45, (4.5, 5)), (.8, (-.6, -.6)), (1.0, (0, 0))), 'yaw': T((0, (-1.8, 1.8)), (.1, (-1.2, 1.4)), (.4, (-.4, .4)), (.7, (0, 0)))},
    'inaccuracy': {'stand': 6.0, 'move': 6.8, 'sneak': 4.2, 'lie': 3.0, 'aim': .06},
    'melee': {'distance': 1, 'cooldown': 1.2, 'default': {'animation_type': 'melee_stock', 'distance': 1.0, 'range_angle': 30, 'damage': 7, 'knockback': 1.0, 'prep': .15}},
    'allow_attachment_types': ['scope', 'extended_mag']})
w(f'{D}/index/guns/m150.json', {'name': f'{NS}.gun.m150.name', 'display': f'{NS}:m150_display', 'data': f'{NS}:m150_data', 'tooltip': f'{NS}.gun.m150.desc', 'type': 'sniper', 'sort': 30})
w(f'{D}/tacz_tags/attachments/allow_attachments/m150.json', [f'{NS}:scope_1_48x', f'{NS}:mag_8', '#tacz:scope', '#tacz:scope_scope', '#tacz:scope_sight'])
v = lambda n: 'tacz:m95/m95_'+n; back = {'pos': [-3.5, 24, 4.5], 'rotate': [-90, -5, -90], 'scale': [.5]*3}
w(f'{A}/display/guns/m150_display.json', {'ads_preset': 'tacz:renew', 'model': f'{NS}:gun/m150_geo', 'texture': f'{NS}:gun/uv/m150', 'hud': f'{NS}:gun/hud/m150', 'slot': f'{NS}:gun/slot/m150', 'animation': f'{NS}:m150', 'use_default_animation': 'rifle', 'third_person_animation': 'default',
    'state_machine': f'{NS}:m150_state_machine', 'state_machine_param': {'reload_shell_ejecting_time': 1.0, 'mag_shell_ejecting_time': .82, 'cycle_delay': .42, 'cycle_shell_ejecting_time': .43}, 'player_animator_3rd': 'tacz:rifle_default.player_animation',
    'transform': {'scale': {'thirdperson': [.75]*3, 'ground': [.7]*3, 'fixed': [1.1]*3}}, 'iron_zoom': 1.5, 'model_fov': 60, 'zoom_model_fov': 36,
    'muzzle_flash': {'type': 'renew', 'texture': 'tacz:flash/common_muzzle_flash', 'scale': 3, 'smoke_scale': 3.5, 'initial_speed_scale': 4, 'smoke_particle_count': 70, 'smoke_directions': [{'plane_angle': 0, 'out_angle': -20}, {'plane_angle': 180, 'out_angle': -20}], 'smoke_spread_angle': 45},
    'shell': {'initial_velocity': [4, 1.6, 1.2], 'random_velocity': [.6, .5, .4], 'acceleration': [0, -14, 0], 'angular_velocity': [240, -700, 60], 'living_time': 1.4},
    'sounds': {'shoot': v('shoot'), 'shoot_3p': v('shoot_3p'), 'silence': v('silence'), 'silence_3p': v('silence_3p'), 'melee_push': 'tacz:melee_stock/melee_stock_02', 'melee_stock': 'tacz:melee_stock/melee_stock_03'},
    'offhand_show': {**back, 'pos': [5, 24, 4.5]}, 'hotbar_show': {'0': back}, 'controllable': {'semi': {'low_frequency': 1, 'high_frequency': 1, 'time': 300}}})

# ---- its round
m = Model('ammo_150cal', dict(guns.MATS), 256); m.bone('root'); m.bone('round', 'root', (0, 0, 0)); guns.cartridge(m, 'round', (0, 0, 0))
m.bone('positioning'); m.bone('ground', 'positioning', (0, -1.0, -2)); m.bone('fixed', 'positioning', (0, 0, -2.2), (0, 90, 0)); m.bone('thirdperson_hand', 'positioning', (0, 0, -1.5))
g, t = f'{A}/geo_models/ammo/150cal.json', f'{A}/textures/ammo/uv/150cal.png'; m.save(g, t)
im = Scene(g, t).render([], eye=((0, 0, -2.2), (0, 90, 0)), size=(900, 900), hands=False, bg=(0, 0, 0), ortho=60); crop(im.crop(im.getbbox()).rotate(40, expand=True, resample=Image.BICUBIC), (32, 32), 0).save(f'{A}/textures/ammo/slot/150cal.png')
w(f'{A}/display/ammo/150cal_display.json', {'model': f'{NS}:ammo/150cal', 'texture': f'{NS}:ammo/uv/150cal', 'slot': f'{NS}:ammo/slot/150cal', 'shell': {'model': f'{NS}:ammo/150cal_case', 'texture': f'{NS}:ammo/uv/150cal_case'}, 'tracer_color': '#ffb45a', 'hit_block_particle_count': 16,
    'hit_surface_particles': [{'name': 'minecraft:cloud', 'count': 16, 'count_range': [12, 20], 'life_time': 16, 'color': '#8A8175', 'scale': 1.6, 'surface_offset': .06, 'random_offset': .05, 'normal_speed': .24, 'random_speed': .05, 'spread_angle': 24},
        {'name': 'minecraft:campfire_cosy_smoke', 'count': 10, 'count_range': [8, 12], 'life_time': 60, 'scale': 1.4, 'surface_offset': .06, 'random_offset': .06, 'normal_speed': .05, 'random_speed': .03, 'spread_angle': 50}],
    'transform': {'scale': {'thirdperson': [.7]*3, 'ground': [.8]*3, 'fixed': [1.4]*3}}})
m = Model('ammo_150cal_case', dict(guns.MATS), 256); m.bone('root'); m.bone('round', 'root', (0, 0, 0)); guns.cartridge(m, 'round', (0, 0, 0), None, True); m.save(f'{A}/geo_models/ammo/150cal_case.json', f'{A}/textures/ammo/uv/150cal_case.png')
w(f'{D}/index/ammo/150cal.json', {'name': f'{NS}.ammo.150cal.name', 'display': f'{NS}:150cal_display', 'stack_size': 8, 'sort': 1})

# ---- its scope
n = 'scope_1_48x'; g, t = f'{A}/geo_models/attachment/{n}_geo.json', f'{A}/textures/attachment/uv/{n}.png'; guns.scope().save(g, t)
im = Scene(g, t).render([], eye=((9, 6, 11), (18, 40, 0)), size=(700, 700), hands=False, bg=(0, 0, 0), fov=60, only=lambda b: not b.startswith(('div', 'posts'))); crop(im, (64, 64)).save(f'{A}/textures/attachment/slot/{n}.png')
text = lambda s, align, color='#ff5a3c', **k: {'scale': .9, 'align': align, 'shadow': False, 'color': color, 'light': 15, 'text': s, **k}
w(f'{A}/display/attachments/{n}_display.json', {'slot': f'{NS}:attachment/slot/{n}', 'model': f'{NS}:attachment/{n}_geo', 'texture': f'{NS}:attachment/uv/{n}', 'zoom': [1, 2, 4, 8, 16, 20, 32, 48], 'fov': 18, 'scope': True, 'idle_scope_height_adjust': .75,
    'text_show': {'rangefinder_text_show_pos': text('%m150_range%', 'right', rangefinder={'max_distance': 999, 'refresh_tick': 2, 'show_impact_prediction': True, 'impact_prediction_color': '#ffd23c', 'impact_prediction_scale': 1.0}), 'zoom_text_show_pos': text('%m150_zoom%', 'left'), 'vision_text_show_pos': text('%m150_vision%', 'center')},
    'scope_lens': {'distortion': .02, 'aberration': .003, 'edge_width': .2, 'vignette_strength': 1.0, 'vignette_width': .15, 'tint': '#ffffff', 'tint_strength': 0, 'vision_mode': 'THERMAL_WHITE_HOT', 'vision_noise': .015},
    'sounds': {'install': 'tacz:attachments/scope_general_c', 'uninstall': 'tacz:attachments/scope_general_c'}})
w(f'{D}/index/attachments/{n}.json', {'name': f'{NS}.attachment.{n}.name', 'tooltip': f'{NS}.attachment.{n}.desc', 'display': f'{NS}:{n}_display', 'data': f'{NS}:{n}_data', 'type': 'scope', 'sort': 95})
w(f'{D}/data/attachments/{n}_data.json', {'weight': 1.4, 'ads': {'addend': .08}})

# ---- its sideways magazine: the model is part of the rifle (bone mag_extended_1), only the icon is separate
im = Scene(geo, tex).render([], eye=((16, 16, 11), (20, 38, 0)), size=(900, 900), hands=False, bg=(0, 0, 0), fov=60, only=lambda b: b.startswith(('mag_body', 'mag_rounds'))); crop(im, (64, 64)).save(f'{A}/textures/attachment/slot/mag_8.png')
w(f'{A}/display/attachments/mag_8_display.json', {'slot': f'{NS}:attachment/slot/mag_8', 'sounds': {'install': 'tacz:attachments/extended_mag_install', 'uninstall': 'tacz:attachments/extended_mag_uninstall'}})
w(f'{D}/index/attachments/mag_8.json', {'name': f'{NS}.attachment.mag_8.name', 'tooltip': f'{NS}.attachment.mag_8.desc', 'display': f'{NS}:mag_8_display', 'data': f'{NS}:mag_8_data', 'type': 'extended_mag', 'sort': 95})
w(f'{D}/data/attachments/mag_8_data.json', {'weight': 3.5, 'ads': {'addend': .06}, 'extended_mag_level': 1, 'rpm': {'multiplier': .62}})      # 37 rpm: time to work the bolt

mat = lambda tag, k: {'item': {'tag': tag}, 'count': k}; item = lambda i, k: {'item': {'item': i}, 'count': k}
rec = lambda path, mats, res: w(f'{D}/recipes/{path}.json', {'type': 'tacz:gun_smith_table_crafting', 'materials': mats, 'result': res})
rec('gun/m150', [mat('forge:ingots/iron', 160), mat('forge:ingots/gold', 24), mat('forge:gems/diamond', 8), item('minecraft:netherite_ingot', 1), mat('forge:leather', 6)], {'type': 'gun', 'id': f'{NS}:m150'})
rec('attachments/'+n, [mat('forge:ingots/iron', 32), mat('forge:gems/diamond', 4), item('minecraft:spyglass', 1), mat('forge:dusts/redstone', 24), mat('forge:gems/quartz', 16), item('minecraft:ender_eye', 1)], {'type': 'attachment', 'id': f'{NS}:{n}'})
rec('attachments/mag_8', [mat('forge:ingots/iron', 48), mat('forge:ingots/gold', 8), mat('forge:dusts/redstone', 4)], {'type': 'attachment', 'id': f'{NS}:mag_8'})
rec('ammo/150cal', [mat('forge:ingots/copper', 48), mat('forge:ingots/iron', 8), mat('forge:gunpowder', 16), mat('forge:rods/blaze', 1)], {'type': 'ammo', 'group': 'tacz:lc_specialized', 'id': f'{NS}:150cal', 'count': 4})
w(f'{A}/lang/en_us.json', {f'pack.{NS}.name': arsenal.title('M150 Sniper'), f'pack.{NS}.desc': 'A single-shot 150 caliber sniper rifle, its scope and its enormous round.',
  f'{NS}.gun.m150.name': 'M150 Sniper Rifle', f'{NS}.gun.m150.desc': 'One 150 caliber round at a time. Lie down or rest it on a block: the bipod makes it three times as accurate.',
  f'{NS}.ammo.150cal.name': '§6150 Caliber', f'{NS}.attachment.{n}.name': '§61-48x Thermal Scope', f'{NS}.attachment.{n}.desc': '1x, 2x, 4x, 8x, 16x, 20x, 32x and 48x with a range finder. While aiming, scroll to zoom and press N for thermal.',
  f'{NS}.attachment.mag_8.name': '§6Sideways Magazine (8 rounds)', f'{NS}.attachment.mag_8.desc': 'Sticks out of the left side of the M150 and holds eight 150 caliber rounds. Work the bolt between shots.',
  f'{NS}.bipod.down': 'Bipod down', f'{NS}.bipod.up': 'Bipod up', f'{NS}.vision.thermal': 'THERMAL', f'{NS}.vision.day': 'DAY',
  'key.categories.stonesarsenal': "Stone's Arsenal", f'key.{NS}.thermal': '1-48x scope: thermal on/off'})
arsenal.pack_info(NS)
L = Image.new('RGBA', (128, 128), (34, 40, 32, 255)); c = crop(side, (122, 60)); L.paste(c, (3, 14), c); im = Image.open(f'{A}/textures/attachment/slot/{n}.png'); L.paste(im, (6, 62), im); im = Image.open(f'{A}/textures/ammo/slot/150cal.png').resize((56, 56), Image.LANCZOS); L.paste(im, (68, 66), im); L.save(f'{A}/textures/pack.png')
print('files', sum(len(f) for p in (A, D) for _, _, f in os.walk(p)))
