"""Writes every resource of the mod (models, animations, scripts, stats, recipes, icons, text) into the Forge project."""
import json, os, shutil, sys
import guns, anims, akimbo, src_sm
from geo import *
from view import Scene
from PIL import Image
NS = 'm250'; VER = '1.0.0'; OUT = sys.argv[1] if len(sys.argv) > 1 else '../mod/src/main/resources'; A, D = f'{OUT}/assets/{NS}', f'{OUT}/data/{NS}'
def w(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True); json.dump(obj, open(path, 'w', encoding='utf8'), indent=2, ensure_ascii=False)
for d in (A, D): shutil.rmtree(d, ignore_errors=True)
for d in ('geo_models/gun','geo_models/attachment','textures/gun/uv','textures/gun/hud','textures/gun/slot','textures/attachment/uv','textures/attachment/slot','animations','scripts','player_animator'): os.makedirs(f'{A}/{d}', exist_ok=True)
os.makedirs('out', exist_ok=True)
def crop(im, size, pad=1):
    im = im.crop(im.getbbox()); W, H = size; k = min((W-2*pad)/im.width, (H-2*pad)/im.height); im = im.resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.LANCZOS)
    o = Image.new('RGBA', size); o.paste(im, ((W-im.width)//2, (H-im.height)//2)); return o
def icons(g, slot, hud):
    crop(slot, (64, 64)).save(f'{A}/textures/gun/slot/{g}.png'); al = crop(hud, (180, 60)); h = Image.new('RGBA', al.size, (255, 255, 255, 0)); h.putalpha(al.getchannel('A')); h.save(f'{A}/textures/gun/hud/{g}.png')

T0 = lambda *v: [{'time': t, 'value': list(x)} for t, x in v]
scaled = lambda r, k: {a: [{'time': p['time'], 'value': [round(x*k, 3) for x in p['value']]} for p in v] for a, v in r.items()}
RECOIL = {'pitch': T0((0,(.95,1.2)), (.06,(.95,1.2)), (.2,(.55,.75)), (.45,(-.2,-.2)), (.65,(0,0))), 'yaw': T0((0,(-.65,.75)), (.2,(-.4,.5)), (.5,(0,0)))}
SPREAD = {'stand': 5.0, 'move': 6.2, 'sneak': 3.4, 'lie': 2.6, 'aim': .45}
DATA = {
    'ammo': 'tacz:68x51fury', 'ammo_amount': 100, 'extended_mag_ammo_amount': [150, 200, 300], 'bolt': 'open_bolt', 'rpm': 800, 'fire_mode': ['auto', 'semi'],
    'bullet': {'life': 1.2, 'bullet_amount': 1, 'damage': 11, 'tracer_count_interval': 0, 'speed': 330, 'gravity': .12, 'knockback': .05, 'friction': .012, 'ignite': False, 'pierce': 2,
        'extra_damage': {'armor_ignore': .45, 'head_shot_multiplier': 1.6, 'damage_adjust': [{'distance': 45, 'damage': 11}, {'distance': 90, 'damage': 9}, {'distance': 'infinite', 'damage': 7}]}},
    'reload': {'type': 'magazine', 'feed': {'empty': 5.0, 'tactical': 4.15}, 'cooldown': {'empty': 5.95, 'tactical': 5.05}},
    'heat': {'max': 160, 'per_shot': 1, 'cooling_multiplier': 9, 'inventory_cooling_per_tick': 1.6, 'cooling_delay': 600, 'over_heat_time': 2600, 'min_inaccuracy': 1, 'max_inaccuracy': 1.6, 'min_rpm_mod': 1, 'max_rpm_mod': 1},
    'draw_time': .95, 'put_away_time': .6, 'aim_time': .28, 'sprint_time': .24, 'weight': 5.9, 'movement_speed': {'base': 0.0, 'aim': -.25, 'reload': -.2}, 'can_slide': False, 'allow_ammo_unload': True, 'force_aim_exit_on_reload': True,
    'crawl_recoil_multiplier': .5, 'recoil': RECOIL, 'inaccuracy': SPREAD,
    'melee': {'distance': 1, 'cooldown': .8, 'default': {'animation_type': 'melee_stock', 'distance': 0, 'range_angle': 30, 'damage': 5, 'knockback': .8, 'prep': .15}},
    'allow_attachment_types': ['scope', 'muzzle', 'stock', 'grip', 'laser', 'extended_mag'],
}
PAIR = {**DATA, 'ammo_amount': 200, 'extended_mag_ammo_amount': [300, 400, 600], 'rpm': 1200, 'reload': {'type': 'magazine', 'feed': {'empty': 4.25, 'tactical': 4.25}, 'cooldown': {'empty': 4.9, 'tactical': 4.9}},
    'heat': {**DATA['heat'], 'max': 240, 'cooling_multiplier': 13}, 'draw_time': 1.1, 'aim_time': .3, 'weight': 11.8, 'movement_speed': {'base': -.08, 'aim': -.28, 'reload': -.22}, 'recoil': scaled(RECOIL, .8),
    'inaccuracy': {'stand': 6.8, 'move': 8.4, 'sneak': 5.2, 'lie': 4.4, 'aim': 3.0}, 'melee': {**DATA['melee'], 'default': {**DATA['melee']['default'], 'animation_type': 'melee_push'}}}
def calm(d):          # the creative version: no heat, hardly any kick (its push is switched off in the mod)
    d = {k: v for k, v in d.items() if k != 'heat'}; d['recoil'] = scaled(d['recoil'], .12); d['inaccuracy'] = {k: round(v*.3, 3) for k, v in d['inaccuracy'].items()}; return d
GUNS = {'m250': (DATA, 40), 'm250_akimbo': (PAIR, 41), 'm250_creative': (calm(DATA), 42), 'm250_creative_akimbo': (calm(PAIR), 43)}
hide = lambda n: not n.startswith(('mag_ext', 'heat', 'sight_folded'))
sides = {}
akimbo.player_pose(f'{A}/player_animator/m250_akimbo.player_animation.json')
for g, (data, sort) in GUNS.items():
    cr, ak = 'creative' in g, 'akimbo' in g; base = 'm250_creative' if cr else 'm250'; geo, tex, an = f'{A}/geo_models/gun/{g}_geo.json', f'{A}/textures/gun/uv/{base}.png', f'{A}/animations/{g}.animation.json'
    if not ak:
        m = guns.m250(cr); m.save(geo, tex); anims.dump(an)
        s = sides[base] = Scene(geo, tex).render([], eye=((0, 8, -4), (0, 90, 0)), size=(1500, 700), hands=False, only=hide, bg=(0, 0, 0), ortho=30); s.crop(s.getbbox()).save(f'out/{base}_side.png'); icons(g, s, s)
        q = Scene(geo, tex).render([], eye=((-24, 17, 20), (20, -50, 0)), size=(1100, 1100), hands=False, only=hide, bg=(0, 0, 0), fov=62)
    else:
        json.dump(akimbo.model(cr).json(), open(geo, 'w'), separators=(',', ':')); akimbo.dump(geo, tex, an)
        im = sides[base].crop(sides[base].getbbox()); W, H = im.size; one = im.rotate(-20, expand=True, resample=Image.BICUBIC); pair = Image.new('RGBA', (one.width+W//7, one.height+H//2)); pair.alpha_composite(one, (W//7, 0)); pair.alpha_composite(one, (0, H//2)); icons(g, pair, pair)
    w(f'{D}/index/guns/{g}.json', {'name': f'{NS}.gun.{g}.name', 'display': f'{NS}:{g}_display', 'data': f'{NS}:{g}_data', 'tooltip': f'{NS}.gun.{g}.desc', 'type': 'mg', 'sort': sort})
    w(f'{D}/data/guns/{g}_data.json', data); w(f'{D}/tacz_tags/attachments/allow_attachments/{g}.json', [f'{NS}:mag_5000', f'{NS}:mag_9999', f'{NS}:triple_barrel', '#tacz:scope_scope', '#tacz:scope_sight', '#tacz:muzzle', '#tacz:extended_mag', '#tacz:grip', '#tacz:ar_laser'])
    v = lambda n: 'tacz:m249/m249_'+n; back = {'pos': [-4, 20, 4], 'rotate': [-90, -5, -90], 'scale': [.5]*3}
    w(f'{A}/display/guns/{g}_display.json', {'model': f'{NS}:gun/{g}_geo', 'texture': f'{NS}:gun/uv/{base}', 'hud': f'{NS}:gun/hud/{g}', 'slot': f'{NS}:gun/slot/{g}', 'animation': f'{NS}:{g}', 'use_default_animation': 'rifle', 'third_person_animation': 'default',
        'state_machine': f'{NS}:{g}_state_machine', 'player_animator_3rd': f'{NS}:m250_akimbo.player_animation' if ak else 'tacz:rifle_default.player_animation',
        'transform': {'scale': {'thirdperson': [.6]*3, 'ground': [.6]*3, 'fixed': [1.2]*3}}, 'iron_zoom': 1.33, 'model_fov': 60, 'zoom_model_fov': 40, 'show_crosshair': ak, 'muzzle_flash': {'texture': 'tacz:flash/common_muzzle_flash', 'scale': .95},
        'shell': {'initial_velocity': [3, .5, .25], 'random_velocity': [2, .5, .25], 'acceleration': [0, -10, 0], 'angular_velocity': [360, -3000, 90], 'living_time': 1.0},
        'sounds': {'shoot': v('shoot'), 'shoot_3p': v('shoot_3p'), 'silence': v('silence'), 'silence_3p': v('silence_3p'), 'draw': v('draw'), 'put_away': v('put_away'), 'melee_push': 'tacz:melee_stock/melee_stock_02', 'melee_stock': 'tacz:melee_stock/melee_stock_03'},
        'offhand_show': {**back, 'pos': [6, 20, 4]}, 'hotbar_show': {'0': back}, 'controllable': {'auto': {'low_frequency': .8, 'high_frequency': 1, 'time': 90}, 'semi': {'low_frequency': .8, 'high_frequency': 1, 'time': 90}}})
    lua = (src_sm.PAIR if ak else src_sm.SINGLE) % {'shot': 'shoot_calm' if cr else 'shoot', 'mounted': 'shoot_calm' if cr else 'shoot_bipod'}; open(f'{A}/scripts/{g}_state_machine.lua', 'w').write(lua)

barrel = {'weight': 3.2, 'ads': {'addend': .06}, 'rpm': {'multiplier': 3}, 'recoil': {'pitch': {'multiplier': .55}, 'yaw': {'multiplier': .6}}}
for f, typ, sort, data in ((guns.mag5000, 'extended_mag', 90, {'weight': 6, 'ads': {'addend': .12}, 'extended_mag_level': 0}), (guns.mag9999, 'extended_mag', 91, {'weight': 9, 'ads': {'addend': .18}, 'extended_mag_level': 0}), (guns.triple_barrel, 'muzzle', 90, barrel)):
    m = f(); n = m.name; m.save(f'{A}/geo_models/attachment/{n}_geo.json', f'{A}/textures/attachment/uv/{n}.png'); s = Scene(f'{A}/geo_models/attachment/{n}_geo.json', f'{A}/textures/attachment/uv/{n}.png')
    eye = ((7, 2.5, -7), (12, 135, 0)) if typ == 'muzzle' else ((14, 5, 17), (12, 40, 0))
    im = s.render([], eye=eye, size=(700, 700), hands=False, bg=(0, 0, 0), fov=60); crop(im, (64, 64)).save(f'{A}/textures/attachment/slot/{n}.png'); im.save(f'out/{n}.png')
    w(f'{D}/index/attachments/{n}.json', {'name': f'{NS}.attachment.{n}.name', 'tooltip': f'{NS}.attachment.{n}.desc', 'display': f'{NS}:{n}_display', 'data': f'{NS}:{n}_data', 'type': typ, 'sort': sort}); w(f'{D}/data/attachments/{n}_data.json', data)
    snd = 'extended_mag' if typ != 'muzzle' else 'attachment_general'
    w(f'{A}/display/attachments/{n}_display.json', {'slot': f'{NS}:attachment/slot/{n}', 'model': f'{NS}:attachment/{n}_geo', 'texture': f'{NS}:attachment/uv/{n}', 'sounds': {'install': f"tacz:attachments/{snd}{'_a' if typ == 'muzzle' else '_install'}", 'uninstall': f'tacz:attachments/{snd}_uninstall'}})

mat = lambda tag, n: {'item': {'tag': tag}, 'count': n}; item = lambda i, n: {'item': {'item': i}, 'count': n}
rec = lambda path, mats, res: w(f'{D}/recipes/{path}.json', {'type': 'tacz:gun_smith_table_crafting', 'materials': mats, 'result': res})
rec('gun/m250', [mat('forge:gems/diamond', 5), mat('forge:ingots/gold', 18), mat('forge:ingots/iron', 120), mat('forge:rods/blaze', 3)], {'type': 'gun', 'id': f'{NS}:m250'})
rec('gun/m250_akimbo', [{'item': {'type': 'forge:partial_nbt', 'item': 'tacz:modern_kinetic_gun', 'nbt': {'GunId': f'{NS}:m250'}}, 'count': 2}, mat('forge:leather', 6)], {'type': 'gun', 'id': f'{NS}:m250_akimbo'})
rec('attachments/mag_5000', [mat('forge:ingots/iron', 64), mat('forge:ingots/gold', 16), mat('forge:leather', 8), mat('forge:gems/diamond', 4)], {'type': 'attachment', 'id': f'{NS}:mag_5000'})
rec('attachments/mag_9999', [mat('forge:ingots/iron', 128), mat('forge:ingots/gold', 32), mat('forge:gems/diamond', 12), item('minecraft:netherite_ingot', 1)], {'type': 'attachment', 'id': f'{NS}:mag_9999'})
rec('attachments/triple_barrel', [mat('forge:ingots/iron', 72), mat('forge:ingots/gold', 12), mat('forge:rods/blaze', 6), mat('forge:gems/diamond', 4)], {'type': 'attachment', 'id': f'{NS}:triple_barrel'})
w(f'{A}/lang/en_us.json', {f'pack.{NS}.name': 'SIG M250', f'pack.{NS}.desc': 'The SIG Sauer M250 light machine gun, alone or one in each hand.',
  f'{NS}.gun.m250.name': 'SIG M250 Enhanced LMG', f'{NS}.gun.m250.desc': 'Rest it on a block or lie down to use the bipod. Fire it standing and it will throw you backwards.',
  f'{NS}.gun.m250_akimbo.name': 'Akimbo SIG M250s', f'{NS}.gun.m250_akimbo.desc': 'One in each hand. Mind what is behind you.',
  f'{NS}.gun.m250_creative.name': '§dSIG M250 (Creative)', f'{NS}.gun.m250_creative.desc': 'Never overheats and never pushes back.',
  f'{NS}.gun.m250_creative_akimbo.name': '§dAkimbo SIG M250s (Creative)', f'{NS}.gun.m250_creative_akimbo.desc': 'One in each hand. Never overheats and never pushes back.',
  f'{NS}.attachment.mag_5000.name': '§65000-Round Twin Drums', f'{NS}.attachment.mag_5000.desc': 'SIG M250 only.', f'{NS}.attachment.mag_9999.name': '§c9999-Round Ammo Crate', f'{NS}.attachment.mag_9999.desc': 'SIG M250 only.',
  f'{NS}.attachment.triple_barrel.name': '§6Triple Barrel', f'{NS}.attachment.triple_barrel.desc': 'SIG M250 only. Fires three times faster on AUTO, and heats up faster too.',
  f'{NS}.bipod.down': 'Bipod down', f'{NS}.bipod.up': 'Bipod up'})
w(f'{A}/gunpack_info.json', {'version': VER, 'name': f'pack.{NS}.name', 'desc': f'pack.{NS}.desc', 'license': 'All rights reserved', 'authors': ['stone'], 'date': '2026-12-24', 'logo': f'{NS}:textures/pack.png'})
L = Image.new('RGBA', (128, 128), (46, 42, 34, 255))
for b, y in (('m250', 8), ('m250_creative', 66)): c = crop(sides[b], (122, 54)); L.paste(c, (3, y), c)
L.save(f'{A}/textures/pack.png'); L.save(f'{OUT}/m250_logo.png')
print('files', sum(len(f) for _, _, f in os.walk(A))+sum(len(f) for _, _, f in os.walk(D)))
