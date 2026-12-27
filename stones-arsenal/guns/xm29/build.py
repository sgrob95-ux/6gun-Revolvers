"""Writes every resource of the XM29 (the gun with either of its two weapons in use, its fire control, the 20 mm round) into the Forge project."""
import os, sys; sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import arsenal
import guns, anims
from view import Scene
from PIL import Image
NS = 'xm29'; RIFLE, LAUNCHER = 'xm29', 'xm29_launcher'; AMMO = '20mm'; A, D = arsenal.start(NS); w = arsenal.w
for d in ('geo_models/gun', 'geo_models/attachment', 'geo_models/ammo', 'textures/gun/uv', 'textures/gun/hud', 'textures/gun/slot', 'textures/attachment/uv', 'textures/attachment/slot', 'textures/ammo/uv', 'textures/ammo/slot', 'animations'): os.makedirs(f'{A}/{d}', exist_ok=True)
def crop(im, size, pad=1):
    im = im.crop(im.getbbox()); W, H = size; k = min((W-2*pad)/im.width, (H-2*pad)/im.height); im = im.resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.LANCZOS)
    o = Image.new('RGBA', size); o.paste(im, ((W-im.width)//2, (H-im.height)//2)); return o

# ---- pictures, with the fire control on the gun
guns.xm29(True).save('out/xm29.geo.json', 'out/xm29.png'); S = Scene('out/xm29.geo.json', 'out/xm29.png')
side = S.render([], eye=((0, 6, -6), (0, 90, 0)), size=(1300, 620), hands=False, bg=(0, 0, 0), ortho=26); side = side.crop(side.getbbox())
icon = S.render([], eye=((25, 21, -38), (17, 143, 0)), size=(900, 900), hands=False, bg=(0, 0, 0), fov=50); al = crop(side, (180, 60)); hud = Image.new('RGBA', al.size, (255, 255, 255, 0)); hud.putalpha(al.getchannel('A'))

T = lambda *v: [{'time': t, 'value': list(x)} for t, x in v]
COMMON = {'bolt': 'open_bolt', 'draw_time': .65, 'put_away_time': .45, 'aim_time': .28, 'sprint_time': .22, 'weight': 6.8, 'movement_speed': {'base': -.02, 'aim': -.25, 'reload': -.12}, 'can_slide': False, 'allow_ammo_unload': True, 'crawl_recoil_multiplier': .5,
    'melee': {'distance': 1, 'cooldown': .8, 'default': {'animation_type': 'melee_push', 'distance': 1.0, 'range_angle': 30, 'damage': 5, 'knockback': .9, 'prep': .12}}, 'allow_attachment_types': ['muzzle', 'laser']}
DATA = {
 RIFLE: {'ammo': 'tacz:556x45', 'ammo_amount': 30, 'extended_mag_ammo_amount': [30, 30, 30], 'rpm': 850, 'fire_mode': ['auto', 'burst', 'semi'], 'burst_data': {'continuous_shoot': False, 'count': 2, 'bpm': 950, 'min_interval': .2}, 'builtin_attachments': {'scope': f'{NS}:fcs'},
    'bullet': {'life': 1, 'bullet_amount': 1, 'damage': 7.5, 'tracer_count_interval': 0, 'extra_damage': {'armor_ignore': .2, 'head_shot_multiplier': 1.5, 'damage_adjust': [{'distance': 40, 'damage': 7.5}, {'distance': 70, 'damage': 6.5}, {'distance': 'infinite', 'damage': 5.5}]}, 'speed': 300, 'gravity': .15, 'knockback': 0, 'friction': .015, 'ignite': False, 'pierce': 1},
    'reload': {'type': 'magazine', 'feed': {'empty': 1.75, 'tactical': 1.75}, 'cooldown': {'empty': 2.8, 'tactical': 2.2}},
    'recoil': {'pitch': T((0, (.42, .5)), (.15, (.42, .5)), (.3, (-.1, -.1)), (.45, (0, 0))), 'yaw': T((0, (-.2, .24)), (.2, (-.1, .1)), (.35, (0, 0)))}, 'inaccuracy': {'stand': 2.9, 'move': 3.5, 'sneak': 1.7, 'lie': 1.1, 'aim': .12}},
 # the 20 mm grenades fly fast and flat; stonesarsenal.xm29.Airburst aims them and lets them burst at the range that was locked. They blow themselves up after 8 seconds, as the real ones do
 LAUNCHER: {'ammo': f'{NS}:{AMMO}', 'ammo_amount': 6, 'extended_mag_ammo_amount': [6, 6, 6], 'rpm': 95, 'fire_mode': ['semi'], 'builtin_attachments': {'scope': f'{NS}:fcs_he'},
    'bullet': {'life': 9, 'bullet_amount': 1, 'damage': 12, 'extra_damage': {'armor_ignore': .2, 'head_shot_multiplier': 1.0}, 'speed': 140, 'gravity': .1, 'knockback': 0, 'friction': .01, 'ignite': False, 'pierce': 0,
        'explosion': {'explode': True, 'damage': 45, 'radius': 5, 'knockback': True, 'destroy_block': False, 'delay': 8}},
    'reload': {'type': 'magazine', 'feed': {'empty': 1.95, 'tactical': 1.95}, 'cooldown': {'empty': 3.4, 'tactical': 2.7}},
    'recoil': {'pitch': T((0, (2.0, 2.2)), (.2, (1.8, 2.0)), (.45, (-.4, -.4)), (.7, (0, 0))), 'yaw': T((0, (-.45, .45)), (.35, (0, 0)))}, 'inaccuracy': {'stand': 1.8, 'move': 2.6, 'sneak': 1.1, 'lie': .6, 'aim': .1}}}
MUZZLES = ['modularrifle:suppressor'] + ['tacz:muzzle_'+n for n in ('brake_cyclone_d2', 'compensator_trident', 'silencer_phantom_s1', 'silencer_ursus', 'silencer_knight_qd', 'silencer_socom_rc1', 'brake_cthulhu', 'brake_pioneer', 'brake_trex')]
back = {'pos': [-4.5, 22, 5], 'rotate': [-90, -5, -90], 'scale': [.5]*3}; G = 'tacz:g36k/g36k_shoot'
for g, d in DATA.items():
    he = g == LAUNCHER; guns.xm29(he=he).save(f'{A}/geo_models/gun/{g}_geo.json', f'{A}/textures/gun/uv/xm29.png'); anims.dump(he, f'{A}/animations/{g}.animation.json')
    if he: d['exclusive_attachments'] = {m: {'weight': .4} for m in MUZZLES}                  # they sit on the 5.56 mm barrel
    w(f'{D}/data/guns/{g}_data.json', {**d, **COMMON})
    # the launcher is only reached through the rifle: a type that TaCZ does not know keeps it out of the creative tabs
    w(f'{D}/index/guns/{g}.json', {'name': f'{NS}.gun.{g}.name', 'display': f'{NS}:{g}_display', 'data': f'{NS}:{g}_data', 'tooltip': f'{NS}.gun.{g}.desc', 'type': f'{NS}_launcher' if he else 'rifle', 'sort': 65 if he else 64})
    w(f'{D}/tacz_tags/attachments/allow_attachments/{g}.json', [*MUZZLES, '#tacz:ar_laser', '#tacz:pistol_laser'])
    crop(icon, (64, 64)).save(f'{A}/textures/gun/slot/{g}.png'); hud.save(f'{A}/textures/gun/hud/{g}.png')
    w(f'{A}/display/guns/{g}_display.json', {'ads_preset': 'tacz:renew', 'model': f'{NS}:gun/{g}_geo', 'texture': f'{NS}:gun/uv/xm29', 'hud': f'{NS}:gun/hud/{g}', 'slot': f'{NS}:gun/slot/{g}', 'animation': f'{NS}:{g}', 'use_default_animation': 'rifle', 'third_person_animation': 'default',
        'state_machine': 'tacz:default_state_machine', 'player_animator_3rd': 'tacz:rifle_default.player_animation', 'transform': {'scale': {'thirdperson': [.72]*3, 'ground': [.65]*3, 'fixed': [1.0]*3}}, 'iron_zoom': 1.33, 'model_fov': 60, 'zoom_model_fov': 45,
        'muzzle_flash': {'type': 'renew', 'texture': 'tacz:flash/common_muzzle_flash', 'scale': 1.1 if he else .8, 'smoke_scale': 2.2 if he else 1.5, 'initial_speed_scale': 1.6, 'smoke_spread_angle': 25},
        'shell': {'initial_velocity': [4, 1.6, 1] if he else [5, 2, 1], 'random_velocity': [1, 1, .25], 'acceleration': [0, -10, 0], 'angular_velocity': [360, -900, 90], 'living_time': 1.0},
        'sounds': {**(dict(shoot='tacz:m320/m320_shoot', shoot_3p='tacz:m320/m320_shoot') if he else dict(shoot=G, shoot_3p=G+'_3p', silence='tacz:g36k/g36k_silence', silence_3p='tacz:g36k/g36k_silence_3p')), 'dry_fire': 'tacz:dry_fire', 'fire_select': 'tacz:fire_select', 'head_hit': 'tacz:head_hit', 'flesh_hit': 'tacz:flesh_hit', 'kill': 'tacz:kill', 'melee_push': 'tacz:melee_stock/melee_stock_02'},
        'offhand_show': {**back, 'pos': [6, 22, 5]}, 'hotbar_show': {'0': back}, 'controllable': {m: {'low_frequency': .6 if he else .25, 'high_frequency': .7 if he else .4, 'time': 160 if he else 80} for m in d['fire_mode']}})

# ---- the fire control: a built-in scope, once for each weapon because their displays differ
guns.sight().save(f'{A}/geo_models/attachment/fcs_geo.json', f'{A}/textures/attachment/uv/fcs.png')
im = Scene(f'{A}/geo_models/attachment/fcs_geo.json', f'{A}/textures/attachment/uv/fcs.png').render([], eye=((9, 7, 11), (18, 40, 0)), size=(700, 700), hands=False, bg=(0, 0, 0), fov=60, only=lambda b: not b.startswith('div')); crop(im, (64, 64)).save(f'{A}/textures/attachment/slot/fcs.png')
GREEN = '#8cff8c'; text = lambda s, align, color=GREEN, **k: {'scale': .9, 'align': align, 'shadow': False, 'color': color, 'light': 15, 'text': s, **k}
for n, he in (('fcs', False), ('fcs_he', True)):
    w(f'{A}/display/attachments/{n}_display.json', {'slot': f'{NS}:attachment/slot/fcs', 'model': f'{NS}:attachment/fcs_geo', 'texture': f'{NS}:attachment/uv/fcs', 'zoom': [3], 'fov': 17, 'scope': True, 'idle_scope_height_adjust': 0,
        'text_show': {'rangefinder_text_show_pos': text('%m150_range%', 'right', rangefinder={'max_distance': 300, 'refresh_tick': 2, 'show_impact_prediction': not he, 'impact_prediction_color': '#ffd23c', 'impact_prediction_scale': 1.0}), 'vision_text_show_pos': text('%m150_vision%', 'left'),
            'module_text_show_pos': text('%xm29_module%', 'center'), **({'fuze_text_show_pos': text('%xm29_fuze%', 'center', '#ffd23c')} if he else {})},
        'scope_lens': {'distortion': .015, 'aberration': .003, 'edge_width': .2, 'vignette_strength': 1.0, 'vignette_width': .15, 'tint': '#ffffff', 'tint_strength': 0, 'vision_mode': 'THERMAL_WHITE_HOT', 'vision_noise': .015}, 'sounds': {}})
    w(f'{D}/index/attachments/{n}.json', {'name': f'{NS}.attachment.fcs.name', 'tooltip': f'{NS}.attachment.fcs.desc', 'display': f'{NS}:{n}_display', 'data': f'{NS}:{n}_data', 'type': 'scope', 'sort': 1030+he, 'hidden': True, 'builtin_attachment': True}); w(f'{D}/data/attachments/{n}_data.json', {'weight': 0})

# ---- the 20 mm round
for kind in ('', '_case', '_flying'):
    k = AMMO+kind; m = guns.ammo(kind)
    if not kind: m.bone('positioning'); m.bone('ground', 'positioning', (0, -1.0, -1)); m.bone('fixed', 'positioning', (0, 0, -.5), (0, 90, 0)); m.bone('thirdperson_hand', 'positioning', (0, 0, -.5))
    m.save(f'{A}/geo_models/ammo/{k}.json', f'{A}/textures/ammo/uv/{k}.png')
im = Scene(f'{A}/geo_models/ammo/{AMMO}.json', f'{A}/textures/ammo/uv/{AMMO}.png').render([], eye=((0, 0, -.3), (0, 90, 0)), size=(900, 900), hands=False, bg=(0, 0, 0), ortho=150); crop(im.crop(im.getbbox()).rotate(40, expand=True, resample=Image.BICUBIC), (32, 32), 0).save(f'{A}/textures/ammo/slot/{AMMO}.png')
w(f'{A}/display/ammo/{AMMO}_display.json', {'model': f'{NS}:ammo/{AMMO}', 'texture': f'{NS}:ammo/uv/{AMMO}', 'slot': f'{NS}:ammo/slot/{AMMO}', 'entity': {'model': f'{NS}:ammo/{AMMO}_flying', 'texture': f'{NS}:ammo/uv/{AMMO}_flying'}, 'particle': {'name': 'smoke', 'delta': [0, 0, 0], 'speed': 0, 'life_time': 24, 'count': 6}, 'shell': {'model': f'{NS}:ammo/{AMMO}_case', 'texture': f'{NS}:ammo/uv/{AMMO}_case'}, 'tracer_color': '#ffd27a', 'transform': {'scale': {'thirdperson': [.8]*3, 'ground': [.9]*3, 'fixed': [2.0]*3}}})
w(f'{D}/index/ammo/{AMMO}.json', {'name': f'{NS}.ammo.{AMMO}.name', 'tooltip': f'{NS}.ammo.{AMMO}.desc', 'display': f'{NS}:{AMMO}_display', 'stack_size': 24, 'sort': 1})

mat = lambda tag, k: {'item': {'tag': tag}, 'count': k}; rec = lambda path, mats, res: w(f'{D}/recipes/{path}.json', {'type': 'tacz:gun_smith_table_crafting', 'materials': mats, 'result': res})
rec(f'gun/{RIFLE}', [mat('forge:ingots/iron', 96), mat('forge:ingots/gold', 12), mat('forge:gems/diamond', 6), mat('forge:dusts/redstone', 32), mat('forge:gems/quartz', 16), mat('forge:dyes/green', 8)], {'type': 'gun', 'id': f'{NS}:{RIFLE}'})
rec(f'ammo/{AMMO}', [mat('forge:ingots/copper', 12), mat('forge:ingots/iron', 6), mat('forge:gunpowder', 8), mat('forge:dusts/redstone', 6)], {'type': 'ammo', 'group': 'tacz:lc_specialized', 'id': f'{NS}:{AMMO}', 'count': 12})
w(f'{A}/lang/en_us.json', {f'pack.{NS}.name': arsenal.title('XM29 OICW'), f'pack.{NS}.desc': 'A rifle and a 20 mm airburst launcher in one gun, with a computer sight.',
  f'{NS}.gun.{RIFLE}.name': 'XM29 OICW', f'{NS}.gun.{RIFLE}.desc': 'A 5.56 mm rifle below a 20 mm grenade launcher. B: change between them. The sight is built in, N: thermal.',
  f'{NS}.gun.{LAUNCHER}.name': 'XM29 OICW (20 mm)', f'{NS}.gun.{LAUNCHER}.desc': 'The grenade launcher is in use. J: lock the range you aim at, and the grenades burst there in the air. B: back to the rifle.', f'tacz.type.{NS}_launcher.name': 'Rifle',
  f'{NS}.attachment.fcs.name': 'XM29 Fire Control', f'{NS}.attachment.fcs.desc': '3x sight with thermal and a range finder. Part of the XM29.',
  f'{NS}.ammo.{AMMO}.name': '20mm Airburst Grenade', f'{NS}.ammo.{AMMO}.desc': 'For the XM29. Bursts where the sight tells it to.',
  f'{NS}.use.{RIFLE}': 'XM29: 5.56 mm rifle', f'{NS}.use.{LAUNCHER}': 'XM29: 20 mm launcher', f'{NS}.module.{RIFLE}': '5.56', f'{NS}.module.{LAUNCHER}': '20 MM', f'{NS}.fuze.impact': 'IMPACT', f'{NS}.fuze.air': 'AIRBURST %s m',
  f'{NS}.lock.on': 'Airburst at %s m', f'{NS}.lock.off': 'Airburst off: bursts on impact', f'{NS}.lock.none': 'Nothing in range to measure', f'{NS}.lock.near': 'Too close for an airburst', f'{NS}.lock.rifle': 'Press B for the 20 mm launcher first',
  f'key.{NS}.module': 'XM29: rifle/grenade launcher', f'key.{NS}.range': 'XM29: lock airburst range'})
arsenal.pack_info(NS)
L = Image.new('RGBA', (128, 128), (34, 40, 32, 255)); c = crop(side, (122, 70)); L.paste(c, (3, 8), c); c = Image.open(f'{A}/textures/ammo/slot/{AMMO}.png').resize((44, 44), Image.LANCZOS); L.paste(c, (74, 78), c); c = Image.open(f'{A}/textures/attachment/slot/fcs.png').resize((50, 50), Image.LANCZOS); L.paste(c, (10, 74), c); L.save(f'{A}/textures/pack.png')
print('files', sum(len(f) for p in (A, D) for _, _, f in os.walk(p)))
