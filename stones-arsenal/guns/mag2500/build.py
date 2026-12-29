"""Writes every resource of the 2.500 Magnum revolver and its round into the Forge project."""
import os, sys; sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import arsenal
import guns, anims
from geo import *
from view import Scene
from PIL import Image
NS = 'mag2500'; A, D = arsenal.start(NS); w = arsenal.w
for d in ('geo_models/gun', 'geo_models/ammo', 'textures/gun/uv', 'textures/gun/hud', 'textures/gun/slot', 'textures/ammo/uv', 'textures/ammo/slot', 'animations'): os.makedirs(f'{A}/{d}', exist_ok=True)
def crop(im, size, pad=1):
    im = im.crop(im.getbbox()); W, H = size; k = min((W-2*pad)/im.width, (H-2*pad)/im.height); im = im.resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.LANCZOS)
    o = Image.new('RGBA', size); o.paste(im, ((W-im.width)//2, (H-im.height)//2)); return o

# ---- the revolver
geo, tex = f'{A}/geo_models/gun/mag2500_geo.json', f'{A}/textures/gun/uv/mag2500.png'
guns.mag2500().save(geo, tex); anims.dump(f'{A}/animations/mag2500.animation.json')
side = Scene(geo, tex).render([], eye=((0, 9.5, -7), (0, 90, 0)), size=(1300, 700), hands=False, only=lambda n: not n.startswith(('fresh', 'loader')), bg=(0, 0, 0), ortho=45); side = side.crop(side.getbbox())
crop(side.rotate(-30, expand=True, resample=Image.BICUBIC), (64, 64)).save(f'{A}/textures/gun/slot/mag2500.png'); al = crop(side, (180, 60)); hud = Image.new('RGBA', al.size, (255, 255, 255, 0)); hud.putalpha(al.getchannel('A')); hud.save(f'{A}/textures/gun/hud/mag2500.png')

T = lambda *v: [{'time': t, 'value': list(x)} for t, x in v]
# half the caliber of the M500 (5.00 inch, 1200 damage), so half its damage
w(f'{D}/data/guns/mag2500_data.json', {
    'ammo': f'{NS}:2500mag', 'ammo_amount': guns.SHOTS, 'extended_mag_ammo_amount': [guns.SHOTS]*3, 'bolt': 'open_bolt', 'rpm': 70, 'fire_mode': ['semi'],
    'bullet': {'life': 1.5, 'bullet_amount': 1, 'damage': 600, 'tracer_count_interval': 0, 'speed': 260, 'gravity': .15, 'knockback': 2.0, 'friction': .02, 'ignite': False, 'pierce': 8,
        'extra_damage': {'armor_ignore': 1.0, 'head_shot_multiplier': 2.0, 'damage_adjust': [{'distance': 48, 'damage': 600}, {'distance': 80, 'damage': 450}, {'distance': 'infinite', 'damage': 300}]}},
    'reload': {'type': 'magazine', 'feed': {'empty': 2.75, 'tactical': 2.75}, 'cooldown': {'empty': 4.2, 'tactical': 4.2}},
    'recoil_push': {'ground_strength': .4, 'air_strength': .6, 'sneak_strength': .22, 'crawl_strength': 0.0},
    'draw_time': .7, 'put_away_time': .55, 'aim_time': .3, 'sprint_time': .2, 'weight': 9, 'movement_speed': {'base': -.05, 'aim': -.32, 'reload': -.1}, 'can_slide': False, 'allow_ammo_unload': True, 'force_aim_exit_on_reload': True, 'crawl_recoil_multiplier': .7,
    'recoil': {'pitch': T((0, (11, 12)), (.08, (11, 12)), (.2, (10, 11)), (.45, (3, 3.6)), (.65, (-.5, -.5)), (.85, (0, 0))), 'yaw': T((0, (-3.2, 1.4)), (.1, (-2.8, 1.4)), (.3, (-1, .5)), (.6, (0, 0)))},
    'inaccuracy': {'stand': 4.5, 'move': 6.5, 'sneak': 3.2, 'lie': 2.4, 'aim': .15},
    'allow_attachment_types': []})
w(f'{D}/index/guns/mag2500.json', {'name': f'{NS}.gun.mag2500.name', 'display': f'{NS}:mag2500_display', 'data': f'{NS}:mag2500_data', 'tooltip': f'{NS}.gun.mag2500.desc', 'type': 'pistol', 'sort': 19})
back = {'pos': [-6, 14, -1], 'rotate': [-90, -35, 90], 'scale': [.45]*3}; v = lambda n: 'tacz:taurus500/taurus500_'+n
w(f'{A}/display/guns/mag2500_display.json', {'ads_preset': 'tacz:renew', 'model': f'{NS}:gun/mag2500_geo', 'texture': f'{NS}:gun/uv/mag2500', 'hud': f'{NS}:gun/hud/mag2500', 'slot': f'{NS}:gun/slot/mag2500', 'animation': f'{NS}:mag2500', 'use_default_animation': 'pistol',
    'state_machine': 'tacz:default_state_machine', 'player_animator_3rd': 'tacz:pistol_default.player_animation', 'transform': {'scale': {'thirdperson': [.6]*3, 'ground': [.6]*3, 'fixed': [1.0]*3}}, 'iron_zoom': 1.35, 'model_fov': 60, 'zoom_model_fov': 45,
    'muzzle_flash': {'type': 'renew', 'texture': 'tacz:flash/common_muzzle_flash', 'scale': 3.4, 'smoke_scale': 3.6, 'initial_speed_scale': 3.6, 'smoke_particle_count': 70, 'smoke_directions': [{'plane_angle': 0, 'out_angle': 0}, {'plane_angle': 0, 'out_angle': -20}, {'plane_angle': 180, 'out_angle': -20}], 'smoke_spread_angle': 40},
    'sounds': {'draw': v('draw'), 'put_away': v('put_away'), 'shoot': 'tacz:m107/m107_shoot', 'shoot_3p': 'tacz:m107/m107_shoot_3p'},
    'offhand_show': {**back, 'pos': [5, 14, -1]}, 'hotbar_show': {'0': back}, 'controllable': {'semi': {'low_frequency': 1, 'high_frequency': 1, 'time': 350}}})

# ---- its round
m = Model('ammo_2500mag', dict(guns.MATS), 256); m.bone('root'); m.bone('round', 'root'); L = guns.Z1-guns.Z0-.35; guns.cartridge(m, 'round', 0, 0, L/2, 'bullet')
m.bone('positioning'); m.bone('ground', 'positioning', (0, -.7, 0)); m.bone('fixed', 'positioning', (0, 0, 0), (0, 90, 0)); m.bone('thirdperson_hand', 'positioning', (0, 0, 0))
g, t = f'{A}/geo_models/ammo/2500mag.json', f'{A}/textures/ammo/uv/2500mag.png'; m.save(g, t)
im = Scene(g, t).render([], eye=((0, 0, 0), (0, 90, 0)), size=(900, 900), hands=False, bg=(0, 0, 0), ortho=150); crop(im.crop(im.getbbox()).rotate(-45, expand=True, resample=Image.BICUBIC), (32, 32), 0).save(f'{A}/textures/ammo/slot/2500mag.png')
w(f'{A}/display/ammo/2500mag_display.json', {'model': f'{NS}:ammo/2500mag', 'texture': f'{NS}:ammo/uv/2500mag', 'slot': f'{NS}:ammo/slot/2500mag', 'tracer_color': '#ffa24a', 'hit_block_particle_count': 24,
    'hit_surface_particles': [{'name': 'minecraft:cloud', 'count': 16, 'count_range': [12, 20], 'life_time': 18, 'color': '#8A8175', 'scale': 2.0, 'surface_offset': .1, 'random_offset': .15, 'normal_speed': .3, 'random_speed': .08, 'spread_angle': 32}],
    'transform': {'scale': {'thirdperson': [.6]*3, 'ground': [.7]*3, 'fixed': [1.6]*3}}})
w(f'{D}/index/ammo/2500mag.json', {'name': f'{NS}.ammo.2500mag.name', 'display': f'{NS}:2500mag_display', 'stack_size': 15, 'sort': 2})

mat = lambda tag, k: {'item': {'tag': tag}, 'count': k}
rec = lambda path, mats, res: w(f'{D}/recipes/{path}.json', {'type': 'tacz:gun_smith_table_crafting', 'materials': mats, 'result': res})
rec('gun/mag2500', [mat('forge:ingots/iron', 18), mat('forge:ingots/gold', 3), mat('forge:gems/diamond', 2), mat('minecraft:logs', 1)], {'type': 'gun', 'id': f'{NS}:mag2500'})
rec('ammo/2500mag', [mat('forge:ingots/copper', 8), mat('forge:ingots/iron', 2), mat('forge:gunpowder', 3)], {'type': 'ammo', 'group': 'tacz:lc_specialized', 'id': f'{NS}:2500mag', 'count': 5})
w(f'{A}/lang/en_us.json', {f'pack.{NS}.name': arsenal.title('2.500 Magnum'), f'pack.{NS}.desc': 'A five-shot revolver for a round two and a half inches wide.',
  f'{NS}.gun.mag2500.name': '2.500 Magnum Revolver', f'{NS}.gun.mag2500.desc': 'Five rounds, two and a half inches wide each. Hold on with both hands, it still throws you back.', f'{NS}.ammo.2500mag.name': '§62.500 Magnum'})
arsenal.pack_info(NS)
P = Image.new('RGBA', (128, 128), (44, 34, 28, 255)); c = crop(side, (122, 66)); P.paste(c, (3, 10), c); im = Image.open(f'{A}/textures/ammo/slot/2500mag.png').resize((44, 44), Image.LANCZOS); P.paste(im, (42, 78), im); P.save(f'{A}/textures/pack.png')
print('files', sum(len(f) for p in (A, D) for _, _, f in os.walk(p)))
