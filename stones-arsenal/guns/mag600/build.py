"""Writes every resource of the .600 Magnum revolver and its round into the Forge project."""
import json, os, sys; sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import arsenal
import guns, anims, akimbo
from geo import *
from view import Scene
from PIL import Image
NS = 'mag600'; A, D = arsenal.start(NS); w = arsenal.w
for d in ('geo_models/gun', 'geo_models/ammo', 'textures/gun/uv', 'textures/gun/hud', 'textures/gun/slot', 'textures/ammo/uv', 'textures/ammo/slot', 'animations'): os.makedirs(f'{A}/{d}', exist_ok=True)
def crop(im, size, pad=1):
    im = im.crop(im.getbbox()); W, H = size; k = min((W-2*pad)/im.width, (H-2*pad)/im.height); im = im.resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.LANCZOS)
    o = Image.new('RGBA', size); o.paste(im, ((W-im.width)//2, (H-im.height)//2)); return o

# ---- the revolver
geo, tex = f'{A}/geo_models/gun/mag600_geo.json', f'{A}/textures/gun/uv/mag600.png'
guns.mag600().save(geo, tex); anims.dump(f'{A}/animations/mag600.animation.json')
side = Scene(geo, tex).render([], eye=((0, 8, -6), (0, 90, 0)), size=(1300, 800), hands=False, only=lambda n: not n.startswith(('fresh', 'loader')), bg=(0, 0, 0), ortho=45); side = side.crop(side.getbbox())
crop(side.rotate(-30, expand=True, resample=Image.BICUBIC), (64, 64)).save(f'{A}/textures/gun/slot/mag600.png'); al = crop(side, (180, 60)); hud = Image.new('RGBA', al.size, (255, 255, 255, 0)); hud.putalpha(al.getchannel('A')); hud.save(f'{A}/textures/gun/hud/mag600.png')

T = lambda *v: [{'time': t, 'value': list(x)} for t, x in v]
# between the .44 Raging Bull (27) and the 2.500 Magnum (600)
w(f'{D}/data/guns/mag600_data.json', {
    'ammo': f'{NS}:600mag', 'ammo_amount': guns.SHOTS, 'extended_mag_ammo_amount': [guns.SHOTS]*3, 'bolt': 'open_bolt', 'rpm': 75, 'fire_mode': ['semi'],
    'bullet': {'life': 1.2, 'bullet_amount': 1, 'damage': 85, 'tracer_count_interval': 0, 'speed': 240, 'gravity': .15, 'knockback': .9, 'friction': .02, 'ignite': False, 'pierce': 4,
        'extra_damage': {'armor_ignore': .7, 'head_shot_multiplier': 2.0, 'damage_adjust': [{'distance': 40, 'damage': 85}, {'distance': 70, 'damage': 65}, {'distance': 'infinite', 'damage': 45}]}},
    'reload': {'type': 'magazine', 'feed': {'empty': 2.3, 'tactical': 2.55}, 'cooldown': {'empty': 3.45, 'tactical': 3.7}},
    'draw_time': .7, 'put_away_time': .48, 'aim_time': .22, 'sprint_time': .15, 'weight': 3, 'movement_speed': {'base': 0.0, 'aim': -.22, 'reload': -.05}, 'can_slide': False, 'allow_ammo_unload': True, 'force_aim_exit_on_reload': True, 'crawl_recoil_multiplier': .7,
    'recoil': {'pitch': T((0, (6.2, 6.8)), (.08, (6.3, 6.9)), (.18, (5.6, 6.1)), (.38, (.8, 1.1)), (.55, (-.3, -.3)), (.75, (0, 0))), 'yaw': T((0, (-2, .8)), (.08, (-1.9, .8)), (.25, (-.8, .4)), (.5, (0, 0)))},
    'inaccuracy': {'stand': 3.8, 'move': 5.8, 'sneak': 2.6, 'lie': 1.8, 'aim': .1},
    'allow_attachment_types': []})
w(f'{D}/index/guns/mag600.json', {'name': f'{NS}.gun.mag600.name', 'display': f'{NS}:mag600_display', 'data': f'{NS}:mag600_data', 'tooltip': f'{NS}.gun.mag600.desc', 'type': 'pistol', 'sort': 13})
back = {'pos': [-6, 14, -1], 'rotate': [-90, -35, 90], 'scale': [.45]*3}; v = lambda n: 'tacz:taurus500/taurus500_'+n
w(f'{A}/display/guns/mag600_display.json', {'ads_preset': 'tacz:renew', 'model': f'{NS}:gun/mag600_geo', 'texture': f'{NS}:gun/uv/mag600', 'hud': f'{NS}:gun/hud/mag600', 'slot': f'{NS}:gun/slot/mag600', 'animation': f'{NS}:mag600', 'use_default_animation': 'pistol',
    'state_machine': f'{NS}:mag600_state_machine', 'player_animator_3rd': 'tacz:pistol_default.player_animation', 'transform': {'scale': {'thirdperson': [.6]*3, 'ground': [.6]*3, 'fixed': [1.0]*3}}, 'iron_zoom': 1.4, 'model_fov': 60, 'zoom_model_fov': 45,
    'muzzle_flash': {'type': 'renew', 'texture': 'tacz:flash/common_muzzle_flash', 'scale': 2.3, 'smoke_scale': 2.2, 'initial_speed_scale': 2.6, 'smoke_particle_count': 36, 'smoke_directions': [{'plane_angle': 0, 'out_angle': 0}, {'plane_angle': 0, 'out_angle': -20}, {'plane_angle': 180, 'out_angle': -20}], 'smoke_spread_angle': 40},
    'sounds': {'draw': v('draw'), 'put_away': v('put_away'), 'shoot': v('shoot'), 'shoot_3p': v('shoot_3p')},
    'offhand_show': {**back, 'pos': [5, 14, -1]}, 'hotbar_show': {'0': back}, 'controllable': {'semi': {'low_frequency': 1, 'high_frequency': 1, 'time': 220}}})

# ---- akimbo: one item, two guns, ten rounds
G2 = 'mag600_akimbo'; geo2 = f'{A}/geo_models/gun/{G2}_geo.json'; os.makedirs('out', exist_ok=True); akimbo.model().save(geo2, 'out/_twin.png')
assert Image.open('out/_twin.png').tobytes() == Image.open(tex).tobytes(), 'the pair does not fit the texture of the single gun'
akimbo.dump(akimbo.finish(akimbo.animations(), geo2, tex), f'{A}/animations/{G2}.animation.json'); os.makedirs(f'{A}/player_animator', exist_ok=True); akimbo.player_pose(f'{A}/player_animator/akimbo.player_animation.json')
one = side.rotate(-24, expand=True, resample=Image.BICUBIC); pair = Image.new('RGBA', (one.width+one.width//5, one.height+one.height//3)); pair.alpha_composite(one, (one.width//5, 0)); pair.alpha_composite(one, (0, one.height//3))
crop(pair, (64, 64)).save(f'{A}/textures/gun/slot/{G2}.png'); al = crop(pair, (180, 60)); hud = Image.new('RGBA', al.size, (255, 255, 255, 0)); hud.putalpha(al.getchannel('A')); hud.save(f'{A}/textures/gun/hud/{G2}.png')
data = json.load(open(f'{D}/data/guns/mag600_data.json')); data.update(ammo_amount=2*guns.SHOTS, extended_mag_ammo_amount=[2*guns.SHOTS]*3, rpm=150, fire_mode=['semi', 'burst'], burst_data={'continuous_shoot': False, 'count': 2, 'bpm': 900, 'min_interval': .8}, weight=5.5,
    movement_speed={'base': -.04, 'aim': -.26, 'reload': -.08}, inaccuracy={'stand': 5.2, 'move': 7.4, 'sneak': 3.8, 'lie': 2.8, 'aim': 1.7}, reload={'type': 'magazine', 'feed': {'empty': 2.7, 'tactical': 2.7}, 'cooldown': {'empty': 3.55, 'tactical': 3.55}},
    recoil={a: [{'time': p['time'], 'value': [round(x*.8, 3) for x in p['value']]} for p in v] for a, v in data['recoil'].items()})      # ten in a row must stay controllable
w(f'{D}/data/guns/{G2}_data.json', data)
w(f'{D}/index/guns/{G2}.json', {'name': f'{NS}.gun.{G2}.name', 'display': f'{NS}:{G2}_display', 'data': f'{NS}:{G2}_data', 'tooltip': f'{NS}.gun.{G2}.desc', 'type': 'pistol', 'sort': 12})
disp = json.load(open(f'{A}/display/guns/mag600_display.json')); back2 = {'pos': [1.2, 14, 3.8], 'rotate': [-90, -35, 90], 'scale': [.45]*3}
disp.update(model=f'{NS}:gun/{G2}_geo', hud=f'{NS}:gun/hud/{G2}', slot=f'{NS}:gun/slot/{G2}', animation=f'{NS}:{G2}', state_machine=f'{NS}:{G2}_state_machine', player_animator_3rd=f'{NS}:akimbo.player_animation', show_crosshair=True, iron_zoom=1.2, offhand_show=back2, hotbar_show={'0': back2})
disp['controllable']['burst'] = {'low_frequency': 1, 'high_frequency': 1, 'time': 300}; w(f'{A}/display/guns/{G2}_display.json', disp)

# ---- its round
m = Model('ammo_600mag', dict(guns.MATS), 128); m.bone('root'); m.bone('round', 'root'); L = guns.Z1-guns.Z0-.5; guns.cartridge(m, 'round', 0, 0, L/2, 'bullet')
m.bone('positioning'); m.bone('ground', 'positioning', (0, -.7, 0)); m.bone('fixed', 'positioning', (0, 0, 0), (0, 90, 0)); m.bone('thirdperson_hand', 'positioning', (0, 0, 0))
g, t = f'{A}/geo_models/ammo/600mag.json', f'{A}/textures/ammo/uv/600mag.png'; m.save(g, t)
im = Scene(g, t).render([], eye=((0, 0, 0), (0, 90, 0)), size=(900, 900), hands=False, bg=(0, 0, 0), ortho=190); crop(im.crop(im.getbbox()).rotate(-45, expand=True, resample=Image.BICUBIC), (32, 32), 0).save(f'{A}/textures/ammo/slot/600mag.png')
w(f'{A}/display/ammo/600mag_display.json', {'model': f'{NS}:ammo/600mag', 'texture': f'{NS}:ammo/uv/600mag', 'slot': f'{NS}:ammo/slot/600mag', 'tracer_color': '#ffa24a', 'hit_block_particle_count': 14,
    'hit_surface_particles': [{'name': 'minecraft:cloud', 'count': 8, 'count_range': [6, 10], 'life_time': 18, 'color': '#8A8175', 'scale': 2.0, 'surface_offset': .1, 'random_offset': .15, 'normal_speed': .3, 'random_speed': .08, 'spread_angle': 32}],
    'transform': {'scale': {'thirdperson': [.6]*3, 'ground': [.7]*3, 'fixed': [2.0]*3}}})
w(f'{D}/index/ammo/600mag.json', {'name': f'{NS}.ammo.600mag.name', 'display': f'{NS}:600mag_display', 'stack_size': 30, 'sort': 4})

mat = lambda tag, k: {'item': {'tag': tag}, 'count': k}
rec = lambda path, mats, res: w(f'{D}/recipes/{path}.json', {'type': 'tacz:gun_smith_table_crafting', 'materials': mats, 'result': res})
rec('gun/mag600', [mat('forge:ingots/iron', 14), mat('forge:ingots/gold', 3), mat('forge:gems/diamond', 1), mat('forge:dyes/red', 1)], {'type': 'gun', 'id': f'{NS}:mag600'})
rec('gun/mag600_akimbo', [{'item': {'type': 'forge:partial_nbt', 'item': 'tacz:modern_kinetic_gun', 'nbt': {'GunId': f'{NS}:mag600'}}, 'count': 2}, mat('forge:leather', 1)], {'type': 'gun', 'id': f'{NS}:mag600_akimbo'})
rec('ammo/600mag', [mat('forge:ingots/copper', 6), mat('forge:ingots/iron', 1), mat('forge:gunpowder', 1)], {'type': 'ammo', 'group': 'tacz:lc_specialized', 'id': f'{NS}:600mag', 'count': 20})
w(f'{A}/lang/en_us.json', {f'pack.{NS}.name': arsenal.title('.600 Magnum'), f'pack.{NS}.desc': 'A five-shot hunting revolver for the .600 Magnum.',
  f'{NS}.gun.mag600.name': '.600 Magnum Revolver', f'{NS}.gun.mag600.desc': 'Five rounds that stop almost anything. Your wrist will remember each of them.', f'{NS}.gun.mag600_akimbo.name': 'Akimbo .600 Magnums', f'{NS}.gun.mag600_akimbo.desc': 'One in each hand. Switch to BURST to fire both at once.', f'{NS}.ammo.600mag.name': '§6.600 Magnum'})
arsenal.pack_info(NS)
P = Image.new('RGBA', (128, 128), (44, 34, 28, 255)); c = crop(side, (122, 66)); P.paste(c, (3, 10), c); im = Image.open(f'{A}/textures/ammo/slot/600mag.png').resize((44, 44), Image.LANCZOS); P.paste(im, (42, 78), im); P.save(f'{A}/textures/pack.png')
print('files', sum(len(f) for p in (A, D) for _, _, f in os.walk(p)))
