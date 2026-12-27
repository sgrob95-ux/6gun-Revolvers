"""Writes every resource of the MG3 into the Forge project. Its tripod is the one of the M500, see stonesarsenal.m500.Mount."""
import os, sys; sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import arsenal
import guns, anims
from geo import *
from view import Scene
from PIL import Image
NS = G = 'mg3'; A, D = arsenal.start(NS); w = arsenal.w
for d in ('geo_models/gun', 'textures/gun/uv', 'textures/gun/hud', 'textures/gun/slot', 'animations'): os.makedirs(f'{A}/{d}', exist_ok=True)
def crop(im, size, pad=1):
    im = im.crop(im.getbbox()); W, H = size; k = min((W-2*pad)/im.width, (H-2*pad)/im.height); im = im.resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.LANCZOS)
    o = Image.new('RGBA', size); o.paste(im, ((W-im.width)//2, (H-im.height)//2)); return o

geo, tex = f'{A}/geo_models/gun/{G}_geo.json', f'{A}/textures/gun/uv/{G}.png'
guns.mg3().save(geo, tex); anims.dump(f'{A}/animations/{G}.animation.json')
side = Scene(geo, tex).render([], eye=((0, 7, -6.5), (0, 90, 0)), size=(1700, 520), hands=False, only=guns.plain, bg=(0, 0, 0), ortho=30); side = side.crop(side.getbbox())
crop(side.rotate(32, expand=True, resample=Image.BICUBIC), (64, 64)).save(f'{A}/textures/gun/slot/{G}.png'); al = crop(side, (180, 60)); hud = Image.new('RGBA', al.size, (255, 255, 255, 0)); hud.putalpha(al.getchannel('A')); hud.save(f'{A}/textures/gun/hud/{G}.png')

T = lambda *v: [{'time': t, 'value': list(x)} for t, x in v]
w(f'{D}/data/guns/{G}_data.json', {
    'ammo': 'tacz:308', 'ammo_amount': 120, 'extended_mag_ammo_amount': [150, 200, 300], 'bolt': 'open_bolt', 'rpm': 1300, 'fire_mode': ['auto'], 'script': f'{NS}:{G}_gun_logic',
    'bullet': {'life': 1.3, 'bullet_amount': 1, 'damage': 9, 'tracer_count_interval': 4, 'speed': 340, 'gravity': .13, 'knockback': .03, 'friction': .012, 'ignite': False, 'pierce': 2,
        'extra_damage': {'armor_ignore': .45, 'head_shot_multiplier': 1.5, 'damage_adjust': [{'distance': 50, 'damage': 9}, {'distance': 100, 'damage': 7.5}, {'distance': 'infinite', 'damage': 6}]}},
    'reload': {'type': 'magazine', 'feed': {'empty': 3.55, 'tactical': 2.2}, 'cooldown': {'empty': 6.0, 'tactical': 4.65}},
    # a hundred rounds without a pause make the barrel too hot; it is changed then, see mg3_gun_logic.lua and the animation barrel_change
    'heat': {'max': 100, 'per_shot': 1, 'cooling_multiplier': 6, 'inventory_cooling_per_tick': 1.4, 'cooling_delay': 500, 'over_heat_time': 3700, 'min_inaccuracy': 1, 'max_inaccuracy': 1.35, 'min_rpm_mod': 1, 'max_rpm_mod': 1},
    'draw_time': 1.1, 'put_away_time': .7, 'aim_time': .36, 'sprint_time': .28, 'weight': 11.5, 'movement_speed': {'base': -.06, 'aim': -.35, 'reload': -.25}, 'can_slide': False, 'allow_ammo_unload': True, 'force_aim_exit_on_reload': True, 'crawl_recoil_multiplier': .5,
    'recoil': {'pitch': T((0, (.6, .8)), (.05, (.6, .8)), (.18, (.32, .45)), (.4, (-.2, -.2)), (.6, (0, 0))), 'yaw': T((0, (-.6, .6)), (.18, (-.35, .4)), (.45, (0, 0)))},
    'inaccuracy': {'stand': 6.0, 'move': 7.4, 'sneak': 4.2, 'lie': 3.0, 'aim': .6},
    'melee': {'distance': 1, 'cooldown': .9, 'default': {'animation_type': 'melee_stock', 'distance': .5, 'range_angle': 30, 'damage': 6, 'knockback': .9, 'prep': .15}},
    'allow_attachment_types': ['scope', 'extended_mag']})
w(f'{D}/index/guns/{G}.json', {'name': f'{NS}.gun.{G}.name', 'display': f'{NS}:{G}_display', 'data': f'{NS}:{G}_data', 'tooltip': f'{NS}.gun.{G}.desc', 'type': 'mg', 'sort': 44})
w(f'{D}/tacz_tags/attachments/allow_attachments/{G}.json', ['m150:scope_1_48x', '#tacz:scope', '#tacz:scope_scope', '#tacz:scope_sight', '#tacz:extended_mag'])
v = lambda n: 'tacz:hk_g3/hk_g3_'+n; back = {'pos': [-4, 22, 4.5], 'rotate': [-90, -5, -90], 'scale': [.45]*3}; buzz = {'low_frequency': .9, 'high_frequency': 1, 'time': 70}
w(f'{A}/display/guns/{G}_display.json', {'ads_preset': 'tacz:renew', 'model': f'{NS}:gun/{G}_geo', 'texture': f'{NS}:gun/uv/{G}', 'hud': f'{NS}:gun/hud/{G}', 'slot': f'{NS}:gun/slot/{G}', 'animation': f'{NS}:{G}', 'use_default_animation': 'rifle', 'third_person_animation': 'default',
    'state_machine': f'{NS}:{G}_state_machine', 'player_animator_3rd': 'tacz:rifle_default.player_animation',
    'transform': {'scale': {'thirdperson': [.62]*3, 'ground': [.6]*3, 'fixed': [1.0]*3}}, 'iron_zoom': 1.33, 'model_fov': 60, 'zoom_model_fov': 42, 'show_crosshair': False,
    'muzzle_flash': {'texture': 'tacz:flash/common_muzzle_flash', 'scale': 1.15},
    # the empties fall out of the bottom
    'shell': {'initial_velocity': [.5, -3, .4], 'random_velocity': [.6, .5, .4], 'acceleration': [0, -10, 0], 'angular_velocity': [360, -1200, 90], 'living_time': .8},
    'sounds': {'shoot': v('shoot'), 'shoot_3p': v('shoot_3p'), 'silence': v('silence'), 'silence_3p': v('silence_3p'), 'melee_push': 'tacz:melee_stock/melee_stock_02', 'melee_stock': 'tacz:melee_stock/melee_stock_03'},
    'offhand_show': {**back, 'pos': [6, 22, 4.5]}, 'hotbar_show': {'0': back}, 'controllable': {'auto': buzz}})
mat = lambda tag, k: {'item': {'tag': tag}, 'count': k}
w(f'{D}/recipes/gun/{G}.json', {'type': 'tacz:gun_smith_table_crafting', 'materials': [mat('forge:ingots/iron', 144), mat('forge:ingots/gold', 16), mat('forge:gems/diamond', 4), mat('forge:rods/blaze', 4), mat('minecraft:logs', 4)], 'result': {'type': 'gun', 'id': f'{NS}:{G}'}})
w(f'{A}/lang/en_us.json', {f'pack.{NS}.name': arsenal.title('MG3'), f'pack.{NS}.desc': 'The German MG3, one of the fastest-firing machine guns there are.',
  f'{NS}.gun.{G}.name': 'MG3', f'{NS}.gun.{G}.desc': '1300 rounds a minute. Lie down or rest it on a block for the bipod, or set it up on a tripod. After 100 rounds without a pause the barrel has to be changed.',
  f'{NS}.bipod.down': 'Bipod down', f'{NS}.bipod.up': 'Bipod up'})
arsenal.pack_info(NS); L = Image.new('RGBA', (128, 128), (58, 62, 50, 255)); c = crop(side, (122, 70)); L.paste(c, (3, 29), c); L.save(f'{A}/textures/pack.png')
print('files', sum(len(f) for p in (A, D) for _, _, f in os.walk(p)))
