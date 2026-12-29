"""Writes the model, texture, animations, stats, recipe and icons of the USP Match into the mod."""
import json, shutil
import os, sys; sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import arsenal
import guns, anims
from geo import *
from view import Scene
NS, G = 'uspmatch', 'usp_match'; A, D = arsenal.start(NS)
w = arsenal.w
def crop(im, size, pad=1):
    im = im.crop(im.getbbox()); W, H = size; k = min((W-2*pad)/im.width, (H-2*pad)/im.height); im = im.resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.LANCZOS)
    o = Image.new('RGBA', size); o.paste(im, ((W-im.width)//2, (H-im.height)//2)); return o
for d in ('geo_models/gun', 'textures/gun/uv', 'textures/gun/hud', 'textures/gun/slot', 'animations'): os.makedirs(f'{A}/{d}', exist_ok=True)
m = guns.usp(); geo, tex = f'{A}/geo_models/gun/{G}_geo.json', f'{A}/textures/gun/uv/{G}.png'; m.save(geo, tex); shutil.copy(geo, 'out/usp.geo.json'); shutil.copy(tex, 'out/usp.png')
anims.dump('usp', f'{A}/animations/{G}.animation.json')
side = Scene(geo, tex).render([], eye=((0, 6.5, -1), (0, 90, 0)), size=(1400, 900), hands=False, only=lambda n: not n.startswith(('mag_ext', 'port_flash', 'bullet', 'fresh')), bg=(0, 0, 0), ortho=95)
crop(side.rotate(-12, expand=True, resample=Image.BICUBIC), (64, 64)).save(f'{A}/textures/gun/slot/{G}.png'); al = crop(side, (180, 60)); hud = Image.new('RGBA', al.size, (255, 255, 255, 0)); hud.putalpha(al.getchannel('A')); hud.save(f'{A}/textures/gun/hud/{G}.png')

K = lambda *v: [{'time': t, 'value': list(x)} for t, x in v]
w(f'{D}/index/guns/{G}.json', {'name': f'{NS}.gun.{G}.name', 'display': f'{NS}:{G}_display', 'data': f'{NS}:{G}_data', 'tooltip': f'{NS}.gun.{G}.desc', 'type': 'pistol', 'sort': 18})
# the compensator is part of the gun, so its effect is in these numbers: about half the climb of TaCZ's other 9 mm pistols. No muzzle attachments
w(f'{D}/data/guns/{G}_data.json', {'ammo': 'tacz:9mm', 'ammo_amount': 18, 'extended_mag_ammo_amount': [22, 26, 30], 'bolt': 'closed_bolt', 'allow_ammo_unload': True, 'rpm': 450, 'fire_mode': ['semi'], 'crawl_recoil_multiplier': .75,
  'bullet': {'life': .8, 'bullet_amount': 1, 'damage': 30, 'tracer_count_interval': 0, 'speed': 200, 'gravity': .15, 'knockback': 0, 'friction': .02, 'ignite': False, 'pierce': 1,
     'extra_damage': {'armor_ignore': .25, 'head_shot_multiplier': 1.6, 'damage_adjust': [{'distance': 25, 'damage': 30}, {'distance': 55, 'damage': 24}, {'distance': 'infinite', 'damage': 19}]}},
  'reload': {'type': 'magazine', 'feed': {'empty': 1.45, 'tactical': 1.2}, 'cooldown': {'empty': 1.95, 'tactical': 1.65}},
  'draw_time': .4, 'put_away_time': .34, 'aim_time': .18, 'sprint_time': .08, 'weight': 1.4, 'movement_speed': {'base': 0.0, 'aim': 0, 'reload': .1},
  'recoil': {'pitch': K((0,(.42,.46)),(.08,(.42,.46)),(.22,(-.05,0)),(.35,(0,0))), 'yaw': K((0,(-.18,.18)),(.18,(0,0)))},
  'inaccuracy': {'stand': 1.7, 'move': 2.2, 'sneak': 1.1, 'lie': .6, 'aim': .06},
  'allow_attachment_types': ['scope', 'extended_mag']})
w(f'{D}/tacz_tags/attachments/allow_attachments/{G}.json', ['#tacz:pistol_sight', '#tacz:light_extended_mag', '#tacz:ammo_mod_no_he'])
back = {'pos': [-5, 13, -1], 'rotate': [-90, -35, 90], 'scale': [.5]*3}
w(f'{A}/display/guns/{G}_display.json', {'ads_preset': 'tacz:renew', 'model': f'{NS}:gun/{G}_geo', 'texture': f'{NS}:gun/uv/{G}', 'hud': f'{NS}:gun/hud/{G}', 'slot': f'{NS}:gun/slot/{G}', 'animation': f'{NS}:{G}', 'use_default_animation': 'pistol',
  'state_machine': 'tacz:glock_17_state_machine', 'player_animator_3rd': 'tacz:pistol_default.player_animation',                # plays reload_..._xmag with an extended magazine
  'transform': {'scale': {'thirdperson': [.6]*3, 'ground': [.6]*3, 'fixed': [1.2]*3}}, 'iron_zoom': 1.25, 'model_fov': 60, 'zoom_model_fov': 45,
  'muzzle_flash': {'type': 'renew', 'texture': 'tacz:flash/common_muzzle_flash', 'scale': .4, 'smoke_scale': 1.1, 'initial_speed_scale': 1.2, 'smoke_particle_count': 20,
     'smoke_directions': [{'plane_angle': 70, 'out_angle': 5}, {'plane_angle': 110, 'out_angle': 5}, {'plane_angle': 20, 'out_angle': 10}, {'plane_angle': 160, 'out_angle': 10}], 'smoke_spread_angle': 14},
  'shell': {'initial_velocity': [6, 4, .5], 'random_velocity': [2, 1.5, .25], 'acceleration': [0, -20, 0], 'angular_velocity': [360, -900, 90], 'living_time': 1.0},
  'sounds': {'draw': 'tacz:m9a4/m9a4_draw', 'put_away': 'tacz:m9a4/m9a4_put_away', 'shoot': 'tacz:m9a4/m9a4_shoot', 'shoot_3p': 'tacz:m9a4/m9a4_shoot_3p'},
  'offhand_show': {**back, 'pos': [4, 13, -1]}, 'hotbar_show': {'0': back}, 'controllable': {'semi': {'low_frequency': .2, 'high_frequency': .35, 'time': 70}}})

mat = lambda tag, n: {'item': {'tag': tag}, 'count': n}
w(f'{D}/recipes/gun/{G}.json', {'type': 'tacz:gun_smith_table_crafting', 'materials': [mat('forge:ingots/iron', 7), mat('forge:ingots/gold', 1)], 'result': {'type': 'gun', 'id': f'{NS}:{G}'}})
w(f'{A}/lang/en_us.json', {f'pack.{NS}.name': arsenal.title('USP Match'), f'pack.{NS}.desc': 'A long match pistol with a compensator built into its barrel weight.', f'{NS}.gun.{G}.name': 'USP Match', f'{NS}.gun.{G}.desc': 'The built-in compensator vents upwards and keeps the muzzle down.'})
arsenal.pack_info(NS)
L = Image.new('RGBA', (128, 128), (44, 46, 56, 255)); c = crop(side.rotate(-12, expand=True, resample=Image.BICUBIC), (120, 120)); L.paste(c, (4, 4), c); L.save(f'{A}/textures/pack.png')
