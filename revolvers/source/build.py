import json, os, shutil, zipfile, math
import guns, anims, akimbo
from geo import *
from view import Scene
from PIL import Image, ImageFilter
NS, VER = 'sixgun', '1.1.2'
os.makedirs('out', exist_ok=True); OUT = 'pack'; A = f'{OUT}/assets/{NS}'; D = f'{OUT}/data/{NS}'
def w(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True); json.dump(obj, open(path, 'w', encoding='utf8'), indent=2, ensure_ascii=False)
shutil.rmtree(OUT, ignore_errors=True); shutil.copytree('src', OUT)
for d in ('geo_models/gun','geo_models/ammo','textures/gun/uv','textures/gun/hud','textures/gun/slot','textures/ammo/uv','textures/ammo/slot','animations'): os.makedirs(f'{A}/{d}', exist_ok=True)

def crop(im, size, pad=1):
    im = im.crop(im.getbbox()); W, H = size; k = min((W-2*pad)/im.width, (H-2*pad)/im.height); im = im.resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.LANCZOS)
    o = Image.new('RGBA', size); o.paste(im, ((W-im.width)//2, (H-im.height)//2)); return o

T0 = lambda *v: [{'time': t, 'value': list(x)} for t, x in v]
common = {'ammo_amount': 6, 'extended_mag_ammo_amount': [6, 6, 6], 'bolt': 'open_bolt', 'allow_ammo_unload': True, 'force_aim_exit_on_reload': True, 'crawl_recoil_multiplier': .75, 'can_slide': False, 'allow_attachment_types': []}
boom = {'explode': False, 'damage': 1, 'radius': 1, 'knockback': False, 'delay': 1}
GUNS = {
 'raging_bull': dict(ammo='44mag', sort=14, scale=.85, sound='rhino357/rhino_shoot', sound3='deagle/deagle_shoot_3p', data={
    'rpm': 170, 'bullet': {'life': .85, 'bullet_amount': 1, 'damage': 27, 'tracer_count_interval': 0, 'speed': 220, 'gravity': .15, 'knockback': .3, 'friction': .03, 'ignite': False, 'pierce': 2, 'explosion': boom,
        'extra_damage': {'armor_ignore': .4, 'head_shot_multiplier': 2, 'damage_adjust': [{'distance': 32, 'damage': 27}, {'distance': 48, 'damage': 21}, {'distance': 65, 'damage': 15}, {'distance': 'infinite', 'damage': 12}]}},
    'reload': {'type': 'magazine', 'feed': {'empty': 1.65, 'tactical': 1.65}, 'cooldown': {'empty': 2.5, 'tactical': 2.5}},
    'draw_time': .45, 'put_away_time': .4, 'aim_time': .18, 'sprint_time': .13, 'weight': 1.6, 'movement_speed': {'base': 0.0, 'aim': -.18, 'reload': 0}, 'fire_mode': ['semi'],
    'recoil': {'pitch': T0((0,(3.4,3.6)),(.08,(3.5,3.7)),(.16,(3.2,3.4)),(.35,(-.1,-.1)),(.5,(.15,.15)),(.7,(0,0))), 'yaw': T0((0,(-1.1,.3)),(.08,(-1.0,.4)),(.16,(-.9,.3)),(.4,(0,0)))},
    'inaccuracy': {'stand': 3.2, 'move': 5.2, 'sneak': 2.1, 'lie': 1.5, 'aim': .1}}),
 'peacemaker': dict(ammo='45colt', sort=15, scale=.6, sound='springfield1873/springfield1873_shoot', sound3='rhino357/rhino_shoot_3p', data={
    # SEMI: thumb-cocked at 170 rpm. AUTO: fanned at 170 + 930 = 1100 rpm, i.e. six shots in about 0.3 s.
    'rpm': 170, 'fire_mode': ['semi', 'auto'], 'fire_mode_adjust': {'auto': {'rpm': 930, 'aim_inaccuracy': 2.6, 'other_inaccuracy': 2.2}},
    'bullet': {'life': .85, 'bullet_amount': 1, 'damage': 14, 'tracer_count_interval': 0, 'speed': 160, 'gravity': .15, 'knockback': .08, 'friction': .03, 'ignite': False, 'pierce': 1, 'explosion': boom,
        'extra_damage': {'armor_ignore': .2, 'head_shot_multiplier': 2, 'damage_adjust': [{'distance': 20, 'damage': 14}, {'distance': 32, 'damage': 11.5}, {'distance': 48, 'damage': 9}, {'distance': 'infinite', 'damage': 7}]}},
    'reload': {'type': 'magazine', 'feed': {'empty': .97, 'tactical': .97}, 'cooldown': {'empty': 3.84, 'tactical': 3.84}},
    'script': f'{NS}:peacemaker_gun_logic', 'script_param': {'intro': .7, 'loop': .42, 'feed': .27, 'ending': .62},
    'draw_time': .38, 'put_away_time': .4, 'aim_time': .14, 'sprint_time': .09, 'weight': 1.05, 'movement_speed': {'base': 0.0, 'aim': -.12, 'reload': 0},
    'recoil': {'pitch': T0((0,(1.0,1.15)),(.05,(1.1,1.25)),(.12,(.9,1.0)),(.3,(0,0)),(.5,(0,0))), 'yaw': T0((0,(-.45,.45)),(.06,(-.45,.45)),(.2,(0,0)))},
    'inaccuracy': {'stand': 2.0, 'move': 3.0, 'sneak': 1.2, 'lie': 1.0, 'aim': .1}}),
}
SND = {'raging_bull': ('rhino357/rhino_draw', 'rhino357/rhino_put_away'), 'peacemaker': ('rhino357/rhino_draw', 'rhino357/rhino_put_away')}
hide = lambda n: not n.startswith(('loose', 'spent', 'fresh', 'loader'))
logo = None
for f in (guns.peacemaker, guns.raging_bull):
    m = f(); g = m.name; c = GUNS[g]
    m.save(f'{A}/geo_models/gun/{g}_geo.json', f'{A}/textures/gun/uv/{g}.png'); anims.dump(g, f'{A}/animations/{g}.animation.json')
    s = Scene(f'{A}/geo_models/gun/{g}_geo.json', f'{A}/textures/gun/uv/{g}.png')
    side = s.render([], eye=((0, 8, -2), (0, 90, 0)), size=(1200, 700), hands=False, only=hide, bg=(0, 0, 0), ortho=60)
    # hammer sits cocked in the hand, down in the icons
    crop(side, (64, 64)).save(f'{A}/textures/gun/slot/{g}.png'); al = crop(side, (180, 60)); hud = Image.new('RGBA', al.size, (255, 255, 255, 0)); hud.putalpha(al.getchannel('A')); hud.save(f'{A}/textures/gun/hud/{g}.png')
    side.crop(side.getbbox()).save(f'out/{g}_side.png')
    w(f'{D}/index/guns/{g}.json', {'name': f'{NS}.gun.{g}.name', 'display': f'{NS}:{g}_display', 'data': f'{NS}:{g}_data', 'tooltip': f'{NS}.gun.{g}.desc', 'type': 'pistol', 'sort': c['sort']})
    w(f'{D}/data/guns/{g}_data.json', {'ammo': f"{NS}:{c['ammo']}", **common, **c['data']})
    disp = {'model': f'{NS}:gun/{g}_geo', 'texture': f'{NS}:gun/uv/{g}', 'hud': f'{NS}:gun/hud/{g}', 'slot': f'{NS}:gun/slot/{g}', 'animation': f'{NS}:{g}', 'use_default_animation': 'pistol',
      'state_machine': f'{NS}:peacemaker_state_machine' if g == 'peacemaker' else 'tacz:default_state_machine', 'player_animator_3rd': 'tacz:pistol_default.player_animation',
      'transform': {'scale': {'thirdperson': [.6]*3, 'ground': [.6]*3, 'fixed': [1.2]*3}}, 'iron_zoom': 1.2, 'model_fov': 60, 'zoom_model_fov': 45,
      'muzzle_flash': {'texture': 'tacz:flash/common_muzzle_flash', 'scale': c['scale']},
      'sounds': {'draw': 'tacz:'+SND[g][0], 'put_away': 'tacz:'+SND[g][1], 'shoot': 'tacz:'+c['sound'], 'shoot_3p': 'tacz:'+c['sound3']},
      'offhand_show': {'pos': [4, 13, -2], 'rotate': [-90, -35, 90], 'scale': [.5]*3}, 'hotbar_show': {'0': {'pos': [-5, 13, -2], 'rotate': [-90, -35, 90], 'scale': [.5]*3}},
      'controllable': {'semi': {'low_frequency': 1, 'high_frequency': 1, 'time': 200}, 'auto': {'low_frequency': .8, 'high_frequency': 1, 'time': 90}}}
    w(f'{A}/display/guns/{g}_display.json', disp)

# ---- akimbo: one item, two guns, twelve rounds
TWIN = {
 'raging_bull': dict(sort=16, data={'rpm': 260, 'fire_mode': ['semi', 'burst'], 'burst_data': {'continuous_shoot': False, 'count': 2, 'bpm': 750, 'min_interval': .5},
    'reload': {'type': 'magazine', 'feed': {'empty': 2.8, 'tactical': 2.8}, 'cooldown': {'empty': 3.8, 'tactical': 3.8}}, 'weight': 3.2, 'movement_speed': {'base': -.04, 'aim': -.22, 'reload': -.06},
    'inaccuracy': {'stand': 4.6, 'move': 6.4, 'sneak': 3.4, 'lie': 2.6, 'aim': 1.7}}),
 'peacemaker': dict(sort=17, data={'rpm': 260, 'fire_mode': ['semi', 'auto'], 'fire_mode_adjust': {'auto': {'rpm': 840, 'aim_inaccuracy': 2.4, 'other_inaccuracy': 2.0}}, 'script': None, 'script_param': None,
    'reload': {'type': 'magazine', 'feed': {'empty': 3.0, 'tactical': 3.0}, 'cooldown': {'empty': 4.15, 'tactical': 4.15}}, 'weight': 2.1, 'movement_speed': {'base': 0.0, 'aim': -.14, 'reload': -.03},
    'inaccuracy': {'stand': 3.2, 'move': 4.4, 'sneak': 2.3, 'lie': 1.9, 'aim': 1.3}})}
os.makedirs(f'{A}/player_animator', exist_ok=True); akimbo.player_pose(f'{A}/player_animator/akimbo.player_animation.json')
for f in (guns.peacemaker, guns.raging_bull):
    b = f().name; g = b+'_akimbo'; c = GUNS[b]; m = akimbo.model(f); geo, tex = f'{A}/geo_models/gun/{g}_geo.json', f'{A}/textures/gun/uv/{b}.png'
    json.dump(m.json(), open(geo, 'w'), separators=(',', ':')); akimbo.dump(b, geo, tex, f'{A}/animations/{g}.animation.json')
    im = Image.open(f'out/{b}_side.png').convert('RGBA'); W, H = im.size; one = im.rotate(-24, expand=True, resample=Image.BICUBIC); pair = Image.new('RGBA', (one.width + W//5, one.height + H//3))
    pair.alpha_composite(one, (W//5, 0)); pair.alpha_composite(one, (0, H//3))
    crop(pair, (64, 64)).save(f'{A}/textures/gun/slot/{g}.png'); al = crop(pair, (180, 60)); hud = Image.new('RGBA', al.size, (255, 255, 255, 0)); hud.putalpha(al.getchannel('A')); hud.save(f'{A}/textures/gun/hud/{g}.png')
    data = {k: v for k, v in {**common, **c['data'], **TWIN[b]['data'], 'ammo_amount': 12, 'extended_mag_ammo_amount': [12, 12, 12]}.items() if v is not None}
    if b == 'raging_bull': data['recoil'] = {a: [{'time': p['time'], 'value': [round(x*.75, 3) for x in p['value']]} for p in v] for a, v in data['recoil'].items()}   # twelve in a row must stay controllable
    w(f'{D}/index/guns/{g}.json', {'name': f'{NS}.gun.{g}.name', 'display': f'{NS}:{g}_display', 'data': f'{NS}:{g}_data', 'tooltip': f'{NS}.gun.{g}.desc', 'type': 'pistol', 'sort': TWIN[b]['sort']})
    w(f'{D}/data/guns/{g}_data.json', {'ammo': f"{NS}:{c['ammo']}", **data})
    disp = json.load(open(f'{A}/display/guns/{b}_display.json')); disp.update(model=f'{NS}:gun/{g}_geo', hud=f'{NS}:gun/hud/{g}', slot=f'{NS}:gun/slot/{g}', animation=f'{NS}:{g}', state_machine=f'{NS}:akimbo_state_machine', player_animator_3rd=f'{NS}:akimbo.player_animation', show_crosshair=True)
    back = {'pos': [1.2, 13, 3.8], 'rotate': [-90, -35, 90], 'scale': [.5]*3}; disp.update(offhand_show=back, hotbar_show={'0': back})   # the pair rides across the lower back
    if b == 'raging_bull': disp['controllable']['burst'] = {'low_frequency': 1, 'high_frequency': 1, 'time': 260}
    w(f'{A}/display/guns/{g}_display.json', disp)

# ---- ammo
def ammo(name, tip, rnd, body):
    M = dict(guns.MATS); m = Model('ammo_'+name, M, 128); m.bone('root'); m.bone('rounds', 'root')
    for i in range(3):
        for j in range(2):
            x, z = (i-1)*1.5, (j-.5)*1.5; n = f'r{i}{j}'; m.bone(n, 'rounds', (x, 0, z), (0, 0, 0))
            m.box(n, (x-.5, 0, z-.5), (x+.5, body, z+.5), 'brass'); m.box(n, (x-.6, 0, z-.6), (x+.6, .22, z+.6), 'brass'); m.box(n, (x-.42, body, z-.42), (x+.42, body+.55, z+.42), tip)
            if rnd: m.box(n, (x-.28, body+.5, z-.28), (x+.28, body+.9, z+.28), tip)
    m.bone('positioning'); m.bone('ground', 'positioning', (0, 0, 0)); m.bone('fixed', 'positioning', (0, 1.8, 0)); m.bone('thirdperson_hand', 'positioning', (0, 0, 0))
    m.save(f'{A}/geo_models/ammo/{name}.json', f'{A}/textures/ammo/uv/{name}.png'); s = Scene(f'{A}/geo_models/ammo/{name}.json', f'{A}/textures/ammo/uv/{name}.png')
    crop(s.render([], eye=((0, 1.6, 0), (28, 35, 0)), size=(500, 500), bg=(0, 0, 0), ortho=70), (32, 32)).save(f'{A}/textures/ammo/slot/{name}.png')
    w(f'{A}/display/ammo/{name}_display.json', {'model': f'{NS}:ammo/{name}', 'texture': f'{NS}:ammo/uv/{name}', 'slot': f'{NS}:ammo/slot/{name}', 'tracer_color': '#ffe09e', 'transform': {'scale': {'thirdperson': [.5]*3, 'ground': [.5]*3, 'fixed': [1]*3}}})
    w(f'{D}/index/ammo/{name}.json', {'name': f'{NS}.ammo.{name}.name', 'display': f'{NS}:{name}_display', 'stack_size': 48, 'sort': 5})
ammo('44mag', 'copper', False, 2.6); ammo('45colt', 'lead', True, 2.4)

mat = lambda tag, n: {'item': {'tag': tag}, 'count': n}
rec = lambda path, mats, res: w(f'{D}/recipes/{path}.json', {'type': 'tacz:gun_smith_table_crafting', 'materials': mats, 'result': res})
rec('gun/raging_bull', [mat('forge:ingots/iron', 48), mat('forge:ingots/gold', 12), mat('forge:gems/diamond', 2), mat('forge:dyes/red', 4)], {'type': 'gun', 'id': f'{NS}:raging_bull'})
rec('gun/peacemaker', [mat('forge:ingots/iron', 28), mat('forge:ingots/gold', 4), mat('minecraft:logs', 6), mat('forge:gems/lapis', 4)], {'type': 'gun', 'id': f'{NS}:peacemaker'})
two = lambda g: {'item': {'type': 'forge:partial_nbt', 'item': 'tacz:modern_kinetic_gun', 'nbt': {'GunId': f'{NS}:{g}'}}, 'count': 2}
for g in GUNS: rec(f'gun/{g}_akimbo', [two(g), mat('forge:leather', 4)], {'type': 'gun', 'id': f'{NS}:{g}_akimbo'})
rec('ammo/44mag', [mat('forge:ingots/copper', 28), mat('forge:gunpowder', 7)], {'type': 'ammo', 'group': 'tacz:lc_specialized', 'id': f'{NS}:44mag', 'count': 48})
rec('ammo/45colt', [mat('forge:ingots/copper', 20), mat('forge:gunpowder', 5)], {'type': 'ammo', 'group': 'tacz:pd_cartridges', 'id': f'{NS}:45colt', 'count': 48})
w(f'{A}/lang/en_us.json', {f'pack.{NS}.name': 'Sixgun Revolvers', f'pack.{NS}.desc': 'Two revolvers for TaCZ: the Raging Bull and a Peacemaker you can fan.',
  f'{NS}.gun.raging_bull.name': 'Taurus Raging Bull .44', f'{NS}.gun.raging_bull.desc': 'Six .44 Magnums and a recoil pad you will be thankful for.',
  f'{NS}.gun.peacemaker.name': 'Colt Peacemaker', f'{NS}.gun.peacemaker.desc': 'Switch to AUTO to fan the hammer: six shots in a third of a second.',
  f'{NS}.gun.raging_bull_akimbo.name': 'Akimbo Raging Bulls .44', f'{NS}.gun.raging_bull_akimbo.desc': 'One in each hand. Switch to BURST to fire both at once.',
  f'{NS}.gun.peacemaker_akimbo.name': 'Akimbo Peacemakers', f'{NS}.gun.peacemaker_akimbo.desc': 'One in each hand. Switch to AUTO to empty all twelve in under a second.',
  f'{NS}.ammo.44mag.name': '§c.44 Magnum', f'{NS}.ammo.45colt.name': '§a.45 Colt'})
w(f'{A}/gunpack_info.json', {'version': VER, 'name': f'pack.{NS}.name', 'desc': f'pack.{NS}.desc', 'license': 'All rights reserved', 'authors': ['stone'], 'date': '2026-12-24', 'logo': f'{NS}:textures/pack.png'})
w(f'{OUT}/gunpack.meta.json', {'namespace': NS, 'dependencies': {'tacz': '[1.1.8,1.3)'}})
a, b = (Image.open(f'out/{g}_side.png') for g in ('raging_bull', 'peacemaker')); L = Image.new('RGBA', (128, 128), (62, 38, 30, 255))
for im, y in ((a, 10), (b, 68)): c = crop(im, (120, 52)); L.paste(c, (4, y), c)
L.save(f'{A}/textures/pack.png')
z = f'sixgun-revolvers-{VER}.zip'
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as Z:
    for r, _, fs in sorted(os.walk(OUT)):
        for f in sorted(fs): p = os.path.join(r, f); Z.write(p, os.path.relpath(p, OUT))
print(z, os.path.getsize(z))
