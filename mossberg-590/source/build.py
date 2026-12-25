import json, os, shutil, zipfile
import guns, anims
from geo import *
from view import Scene
NS, VER, G = 'mossberg590', '1.0.0', 'mb590'
BLANK = .5                                                      # chance that a shell is a blank
OUT = 'pack'; A = f'{OUT}/assets/{NS}'; D = f'{OUT}/data/{NS}'
def w(path, obj): os.makedirs(os.path.dirname(path), exist_ok=True); json.dump(obj, open(path, 'w', encoding='utf8'), indent=2, ensure_ascii=False)
def crop(im, size, pad=1):
    im = im.crop(im.getbbox()); W, H = size; k = min((W-2*pad)/im.width, (H-2*pad)/im.height); im = im.resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.LANCZOS)
    o = Image.new('RGBA', size); o.paste(im, ((W-im.width)//2, (H-im.height)//2)); return o
os.makedirs('out', exist_ok=True); shutil.rmtree(OUT, ignore_errors=True); shutil.copytree('src', OUT)
for d in ('geo_models/gun', 'textures/gun/uv', 'textures/gun/hud', 'textures/gun/slot', 'animations'): os.makedirs(f'{A}/{d}', exist_ok=True)
m = guns.mossberg(); geo, tex = f'{A}/geo_models/gun/{G}_geo.json', f'{A}/textures/gun/uv/{G}.png'; m.save(geo, tex); shutil.copy(geo, f'out/{G}.geo.json'); shutil.copy(tex, f'out/{G}.png')
AN = anims.mb590(); anims.dump(G, f'{A}/animations/{G}.animation.json'); T = lambda n: AN[n]['animation_length']
side = Scene(geo, tex).render([], eye=((0, 8, -1), (0, 90, 0)), size=(1600, 600), hands=False, only=lambda n: 'shell' not in n, bg=(0, 0, 0), ortho=38)
crop(side.rotate(-28, expand=True, resample=Image.BICUBIC), (64, 64)).save(f'{A}/textures/gun/slot/{G}.png'); al = crop(side, (180, 60)); hud = Image.new('RGBA', al.size, (255, 255, 255, 0)); hud.putalpha(al.getchannel('A')); hud.save(f'{A}/textures/gun/hud/{G}.png')

K = lambda *v: [{'time': t, 'value': list(x)} for t, x in v]
w(f'{D}/index/guns/{G}.json', {'name': f'{NS}.gun.{G}.name', 'display': f'{NS}:{G}_display', 'data': f'{NS}:{G}_data', 'tooltip': f'{NS}.gun.{G}.desc', 'type': 'shotgun', 'item_type': 'modern_kinetic', 'sort': 22})
w(f'{D}/data/guns/{G}_data.json', {'ammo': 'tacz:12g', 'ammo_amount': 8, 'extended_mag_ammo_amount': [8, 8, 8], 'bolt': 'manual_action', 'allow_ammo_unload': True, 'force_aim_exit_on_reload': True, 'can_slide': False, 'crawl_recoil_multiplier': .5,
  'rpm': 200, 'fire_mode': ['semi'],
  'bullet': {'life': .6, 'bullet_amount': 9, 'damage': 60, 'tracer_count_interval': 0, 'speed': 150, 'gravity': .15, 'knockback': .4, 'friction': .05, 'ignite': False, 'pierce': 1,
     'extra_damage': {'armor_ignore': .25, 'head_shot_multiplier': 1.3, 'damage_adjust': [{'distance': 15, 'damage': 60}, {'distance': 25, 'damage': 44}, {'distance': 36, 'damage': 30}, {'distance': 'infinite', 'damage': 18}]}},
  'script': f'{NS}:{G}_gun_logic', 'script_param': {'blank_chance': BLANK, 'bolt': T('bolt'), 'bolt_feed': .37, 'intro': T('reload_intro'), 'intro_empty': T('reload_intro_empty'), 'intro_empty_feed': 1.2, 'loop': T('reload_loop'), 'loop_feed': .33, 'ending': T('reload_end')},
  'reload': {'type': 'magazine', 'feed': {'empty': 1, 'tactical': 1}, 'cooldown': {'empty': 1, 'tactical': 1}},
  'draw_time': .45, 'put_away_time': .4, 'aim_time': .19, 'sprint_time': .14, 'weight': 3.3, 'movement_speed': {'base': 0.0, 'aim': -.18, 'reload': 0},
  'recoil': {'pitch': K((0,(3.4,3.6)),(.15,(3.4,3.6)),(.4,(.1,.1)),(.65,(0,0))), 'yaw': K((0,(-1.3,.4)),(.12,(-1,.3)),(.45,(0,0)))},
  'inaccuracy': {'stand': 3.6, 'move': 3.9, 'sneak': 3.3, 'lie': 3.1, 'aim': 2.8},
  'melee': {'distance': 1.2, 'cooldown': .7, 'default': {'animation_type': 'melee_stock', 'distance': 1, 'range_angle': 30, 'damage': 2, 'knockback': .6, 'prep': .1}},
  'allow_attachment_types': []})
w(f'{A}/display/guns/{G}_display.json', {'model': f'{NS}:gun/{G}_geo', 'texture': f'{NS}:gun/uv/{G}', 'hud': f'{NS}:gun/hud/{G}', 'slot': f'{NS}:gun/slot/{G}', 'animation': f'{NS}:{G}', 'use_default_animation': 'rifle',
  'state_machine': f'{NS}:{G}_state_machine', 'state_machine_param': {'bolt_shell_ejecting_time': .16, 'intro_shell_ejecting_time': .34}, 'player_animator_3rd': 'tacz:rifle_default.player_animation',
  'transform': {'scale': {'thirdperson': [.6]*3, 'ground': [.6]*3, 'fixed': [1.2]*3}}, 'iron_zoom': 1.2, 'model_fov': 60, 'zoom_model_fov': 50, 'muzzle_flash': {'texture': 'tacz:flash/common_muzzle_flash', 'scale': 1.2},
  'shell': {'initial_velocity': [5, 1.5, 1], 'random_velocity': [1, .5, .3], 'acceleration': [0, -14, 0], 'angular_velocity': [360, -900, 90], 'living_time': 1.2},
  'sounds': {'draw': 'tacz:m870/m870_draw', 'put_away': 'tacz:m870/m870_put_away', 'shoot': 'tacz:m870/m870_shoot', 'shoot_3p': 'tacz:m870/m870_shoot_3p', 'melee_push': 'tacz:melee_stock/melee_stock_02', 'melee_stock': 'tacz:melee_stock/melee_stock_03'},
  'offhand_show': {'pos': [2, 22, 3.5], 'rotate': [0, 0, 60], 'scale': [.5]*3}, 'hotbar_show': {'0': {'pos': [-2, 22, 3], 'rotate': [-180, 0, 120], 'scale': [.5]*3}}, 'controllable': {'semi': {'low_frequency': 1, 'high_frequency': 1, 'time': 220}}})

mat = lambda tag, n: {'item': {'tag': tag}, 'count': n}
w(f'{D}/recipes/gun/{G}.json', {'type': 'tacz:gun_smith_table_crafting', 'materials': [mat('forge:ingots/iron', 36), mat('minecraft:logs', 8), mat('forge:dusts/redstone', 8), mat('forge:gems/lapis', 8)], 'result': {'type': 'gun', 'id': f'{NS}:{G}'}})
w(f'{A}/lang/en_us.json', {f'pack.{NS}.name': 'Mossberg 590', f'pack.{NS}.desc': 'A pump-action shotgun loaded with live shells and blanks, in no particular order.', f'{NS}.gun.{G}.name': 'Mossberg 590', f'{NS}.gun.{G}.desc': 'Live or blank? Pull the trigger and find out.'})
w(f'{A}/gunpack_info.json', {'version': VER, 'name': f'pack.{NS}.name', 'desc': f'pack.{NS}.desc', 'license': 'All rights reserved', 'authors': ['stone'], 'date': '2026-12-25', 'logo': f'{NS}:textures/pack.png'})
w(f'{OUT}/gunpack.meta.json', {'namespace': NS, 'dependencies': {'tacz': '[1.2.0,1.3)'}})
L = Image.new('RGBA', (128, 128), (44, 46, 56, 255)); c = crop(side.rotate(-22, expand=True, resample=Image.BICUBIC), (120, 120)); L.paste(c, (4, 4), c); L.save(f'{A}/textures/pack.png')
# cross-references
bones = {b['name'] for b in json.load(open(geo))['minecraft:geometry'][0]['bones']}
for n, a in AN.items():
    assert not set(a['bones']) - bones, n
    for b, ch in a['bones'].items():
        for k, v in ch.items(): assert not isinstance(v, dict) or max(map(float, v)) <= a['animation_length'] + 1e-3, (n, b, k)
z = f'mossberg-590-{VER}.zip'
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as Z:
    for r, _, fs in sorted(os.walk(OUT)):
        for f in sorted(fs): p = os.path.join(r, f); Z.write(p, os.path.relpath(p, OUT))
print(z, os.path.getsize(z))
