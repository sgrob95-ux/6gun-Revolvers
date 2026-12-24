import json, os, shutil, zipfile
import guns, anims, akimbo
from geo import *
from view import Scene
NS, VER, G = 'win1887', '1.2.0', 'm1887'
OUT = 'pack'; A = f'{OUT}/assets/{NS}'; D = f'{OUT}/data/{NS}'
def w(path, obj): os.makedirs(os.path.dirname(path), exist_ok=True); json.dump(obj, open(path, 'w', encoding='utf8'), indent=2, ensure_ascii=False)
def crop(im, size, pad=1):
    im = im.crop(im.getbbox()); W, H = size; k = min((W-2*pad)/im.width, (H-2*pad)/im.height); im = im.resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.LANCZOS)
    o = Image.new('RGBA', size); o.paste(im, ((W-im.width)//2, (H-im.height)//2)); return o
os.makedirs('out', exist_ok=True); shutil.rmtree(OUT, ignore_errors=True); shutil.copytree('src', OUT)
for d in ('geo_models/gun', 'textures/gun/uv', 'textures/gun/hud', 'textures/gun/slot', 'animations'): os.makedirs(f'{A}/{d}', exist_ok=True)
m = guns.winchester(); geo, tex = f'{A}/geo_models/gun/{G}_geo.json', f'{A}/textures/gun/uv/{G}.png'; m.save(geo, tex); shutil.copy(geo, 'out/m1887.geo.json'); shutil.copy(tex, 'out/m1887.png')
AN = anims.m1887(); anims.dump(G, f'{A}/animations/{G}.animation.json'); T = lambda n: AN[n]['animation_length']
side = Scene(geo, tex).render([], eye=((0, 9, -2), (0, 90, 0)), size=(1600, 700), hands=False, only=lambda n: 'shell' not in n, bg=(0, 0, 0), ortho=52); side.crop(side.getbbox()).save('out/side.png')
crop(side.rotate(-28, expand=True, resample=Image.BICUBIC), (64, 64)).save(f'{A}/textures/gun/slot/{G}.png'); al = crop(side, (180, 60)); hud = Image.new('RGBA', al.size, (255, 255, 255, 0)); hud.putalpha(al.getchannel('A')); hud.save(f'{A}/textures/gun/hud/{G}.png')

K = lambda *v: [{'time': t, 'value': list(x)} for t, x in v]
w(f'{D}/index/guns/{G}.json', {'name': f'{NS}.gun.{G}.name', 'display': f'{NS}:{G}_display', 'data': f'{NS}:{G}_data', 'tooltip': f'{NS}.gun.{G}.desc', 'type': 'shotgun', 'item_type': 'modern_kinetic', 'sort': 20})
w(f'{D}/data/guns/{G}_data.json', {'ammo': 'tacz:12g', 'ammo_amount': 5, 'extended_mag_ammo_amount': [5, 5, 5], 'bolt': 'manual_action', 'allow_ammo_unload': True, 'force_aim_exit_on_reload': True, 'can_slide': False, 'crawl_recoil_multiplier': .5,
  'rpm': 240, 'fire_mode': ['semi'],
  'bullet': {'life': .6, 'bullet_amount': 10, 'damage': 42, 'tracer_count_interval': 0, 'speed': 150, 'gravity': .15, 'knockback': .3, 'friction': .05, 'ignite': False, 'pierce': 1,
     'extra_damage': {'armor_ignore': .25, 'head_shot_multiplier': 1.3, 'damage_adjust': [{'distance': 12, 'damage': 42}, {'distance': 20, 'damage': 32}, {'distance': 30, 'damage': 22}, {'distance': 'infinite', 'damage': 14}]}},
  'script': f'{NS}:{G}_gun_logic', 'script_param': {'bolt': T('bolt'), 'bolt_feed': .45, 'intro_loaded': T('reload_intro_loaded'), 'intro_empty': T('reload_intro_empty'), 'loop': T('reload_loop'), 'loop_feed': .3, 'ending': T('reload_end')},
  'reload': {'type': 'magazine', 'feed': {'empty': 1, 'tactical': 1}, 'cooldown': {'empty': 1, 'tactical': 1}},
  'draw_time': .45, 'put_away_time': .4, 'aim_time': .17, 'sprint_time': .12, 'weight': 2.9, 'movement_speed': {'base': 0.0, 'aim': -.12, 'reload': 0},
  'recoil': {'pitch': K((0,(3,3.2)),(.15,(3,3.2)),(.4,(.1,.1)),(.65,(0,0))), 'yaw': K((0,(-1.3,.4)),(.12,(-1,.3)),(.45,(0,0)))},
  'inaccuracy': {'stand': 4.2, 'move': 4.5, 'sneak': 3.9, 'lie': 3.7, 'aim': 3.3},
  'melee': {'distance': 1, 'cooldown': .7, 'default': {'animation_type': 'melee_push', 'distance': 1, 'range_angle': 30, 'damage': 2, 'knockback': .6, 'prep': .1}},
  'allow_attachment_types': []})
w(f'{A}/display/guns/{G}_display.json', {'model': f'{NS}:gun/{G}_geo', 'texture': f'{NS}:gun/uv/{G}', 'hud': f'{NS}:gun/hud/{G}', 'slot': f'{NS}:gun/slot/{G}', 'animation': f'{NS}:{G}', 'use_default_animation': 'rifle',
  'state_machine': f'{NS}:{G}_state_machine', 'state_machine_param': {'bolt_shell_ejecting_time': .13}, 'player_animator_3rd': 'tacz:rifle_default.player_animation',
  'transform': {'scale': {'thirdperson': [.6]*3, 'ground': [.6]*3, 'fixed': [1.2]*3}}, 'iron_zoom': 1.2, 'model_fov': 60, 'zoom_model_fov': 50, 'muzzle_flash': {'texture': 'tacz:flash/common_muzzle_flash', 'scale': 1.1},
  'shell': {'initial_velocity': [-2, 5.5, 1], 'random_velocity': [.8, .8, .4], 'acceleration': [0, -14, 0], 'angular_velocity': [900, 200, 60], 'living_time': 1.2},
  'sounds': {'draw': 'tacz:m1866/m1866_draw', 'put_away': 'tacz:m1866/m1866_put_away', 'shoot': 'tacz:m1897/m1897_shoot', 'shoot_3p': 'tacz:m1897/m1897_shoot_3p', 'melee_push': 'tacz:melee_stock/melee_stock_02', 'melee_stock': 'tacz:melee_stock/melee_stock_03'},
  'offhand_show': {'pos': [2, 22, 3.5], 'rotate': [0, 0, 60], 'scale': [.5]*3}, 'hotbar_show': {'0': {'pos': [-2, 22, 3], 'rotate': [-180, 0, 120], 'scale': [.5]*3}}, 'controllable': {'semi': {'low_frequency': 1, 'high_frequency': 1, 'time': 220}}})

# akimbo: both guns in one item, twelve shells between them; every shell is counted in the magazine
AK = f'{G}_akimbo'; ageo = f'{A}/geo_models/gun/{AK}_geo.json'; akimbo.model().save(ageo, 'out/_twin.png'); shutil.copy(ageo, f'out/{AK}.geo.json')
AA = akimbo.finish(akimbo.animations(), ageo, tex); akimbo.dump(AA, f'{A}/animations/{AK}.animation.json'); shutil.copy(f'{A}/animations/{AK}.animation.json', f'out/{AK}.animation.json')
os.makedirs(f'{A}/player_animator', exist_ok=True); akimbo.player_pose(f'{A}/player_animator/akimbo.player_animation.json'); TA = lambda n: AA[n]['animation_length']
data = json.load(open(f'{D}/data/guns/{G}_data.json')); data.update(ammo_amount=12, extended_mag_ammo_amount=[12]*3, bolt='open_bolt', rpm=round(60/akimbo.SHOT), weight=5.6, movement_speed={'base': -.03, 'aim': -.18, 'reload': -.05},
  inaccuracy={'stand': 5.2, 'move': 5.8, 'sneak': 4.8, 'lie': 4.5, 'aim': 4.2}, draw_time=.6, aim_time=.2,
  script_param={'twin': 1, 'intro_loaded': TA('reload_intro_loaded_r'), 'intro_empty': TA('reload_intro_empty_r'), 'swap_loaded': TA('reload_swap_loaded_r'), 'swap_empty': TA('reload_swap_empty_r'), 'loop': TA('reload_loop_r'), 'loop_feed': .3, 'ending': TA('reload_end_r')})
w(f'{D}/index/guns/{AK}.json', {'name': f'{NS}.gun.{AK}.name', 'display': f'{NS}:{AK}_display', 'data': f'{NS}:{AK}_data', 'tooltip': f'{NS}.gun.{AK}.desc', 'type': 'shotgun', 'item_type': 'modern_kinetic', 'sort': 21}); w(f'{D}/data/guns/{AK}_data.json', data)
disp = json.load(open(f'{A}/display/guns/{G}_display.json')); back = {'pos': [1.2, 13, 3.8], 'rotate': [-90, -35, 90], 'scale': [.5]*3}; disp.pop('state_machine_param')
disp.update(model=f'{NS}:gun/{AK}_geo', hud=f'{NS}:gun/hud/{AK}', slot=f'{NS}:gun/slot/{AK}', animation=f'{NS}:{AK}', state_machine=f'{NS}:{AK}_state_machine', player_animator_3rd=f'{NS}:akimbo.player_animation', show_crosshair=True, offhand_show=back, hotbar_show={'0': back})
disp['shell']['initial_velocity'] = [-.4, 5.5, 1.5]; w(f'{A}/display/guns/{AK}_display.json', disp)
def pair(size, rot, dx, dy):                                    # icon: the same gun twice, the far one a little darker
    one = side.crop(side.getbbox()).rotate(rot, expand=True, resample=Image.BICUBIC); dx, dy = round(dx*one.width), round(dy*one.height); o = Image.new('RGBA', (one.width+abs(dx), one.height+abs(dy)))
    far = Image.merge('RGBA', [c.point(lambda v: int(v*.72)) for c in one.split()[:3]]+[one.getchannel('A')]); o.alpha_composite(far, (max(dx, 0), max(dy, 0))); o.alpha_composite(one, (max(-dx, 0), max(-dy, 0))); return crop(o, size)
pair((64, 64), -28, .2, -.3).save(f'{A}/textures/gun/slot/{AK}.png'); al = pair((180, 60), 0, .12, -.55); hud = Image.new('RGBA', al.size, (255, 255, 255, 0)); hud.putalpha(al.getchannel('A')); hud.save(f'{A}/textures/gun/hud/{AK}.png')

mat = lambda tag, n: {'item': {'tag': tag}, 'count': n}
w(f'{D}/recipes/gun/{G}.json', {'type': 'tacz:gun_smith_table_crafting', 'materials': [mat('forge:ingots/iron', 32), mat('minecraft:logs', 10), mat('forge:ingots/gold', 4), mat('forge:gems/lapis', 4)], 'result': {'type': 'gun', 'id': f'{NS}:{G}'}})
w(f'{D}/recipes/gun/{AK}.json', {'type': 'tacz:gun_smith_table_crafting', 'materials': [{'item': {'type': 'forge:partial_nbt', 'item': 'tacz:modern_kinetic_gun', 'nbt': {'GunId': f'{NS}:{G}'}}, 'count': 2}, mat('forge:leather', 4)], 'result': {'type': 'gun', 'id': f'{NS}:{AK}'}})
w(f'{A}/lang/en_us.json', {f'{NS}.gun.{AK}.name': 'Akimbo Winchester 1887s', f'{NS}.gun.{AK}.desc': 'One in each hand, twelve shells, and nobody left to hold the reins.', f'pack.{NS}.name': 'Winchester 1887', f'pack.{NS}.desc': 'A cut-down lever-action shotgun that cocks with a spin.', f'{NS}.gun.{G}.name': 'Winchester Model 1887', f'{NS}.gun.{G}.desc': 'Five in the tube, one in the chamber, and a spin to send them home.'})
w(f'{A}/gunpack_info.json', {'version': VER, 'name': f'pack.{NS}.name', 'desc': f'pack.{NS}.desc', 'license': 'All rights reserved', 'authors': ['stone'], 'date': '2026-12-24', 'logo': f'{NS}:textures/pack.png'})
w(f'{OUT}/gunpack.meta.json', {'namespace': NS, 'dependencies': {'tacz': '[1.2.0,1.3)'}})
L = Image.new('RGBA', (128, 128), (44, 52, 46, 255)); c = crop(side.rotate(-22, expand=True, resample=Image.BICUBIC), (120, 120)); L.paste(c, (4, 4), c); L.save(f'{A}/textures/pack.png')
# cross-references
for g_, an in ((geo, AN), (ageo, AA)):
    bones = {b['name'] for b in json.load(open(g_))['minecraft:geometry'][0]['bones']}
    for n, a in an.items():
        assert not set(a['bones']) - bones, n
        for b, ch in a['bones'].items():
            for k, v in ch.items(): assert not isinstance(v, dict) or max(map(float, v)) <= a['animation_length'] + 1e-3, (n, b, k)
z = f'winchester-1887-{VER}.zip'
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as Z:
    for r, _, fs in sorted(os.walk(OUT)):
        for f in sorted(fs): p = os.path.join(r, f); Z.write(p, os.path.relpath(p, OUT))
print(z, os.path.getsize(z))
