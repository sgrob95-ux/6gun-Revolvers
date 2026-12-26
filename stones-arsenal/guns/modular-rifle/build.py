"""Writes every resource of the modular rifle (the gun in its three modes, its four attachments) into the Forge project."""
import json, os, sys; sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import arsenal
import guns, anims
from geo import *
from view import Scene
from PIL import Image, ImageDraw
NS = 'modularrifle'; A, D = arsenal.start(NS); w = arsenal.w
for d in ('geo_models/gun', 'geo_models/attachment', 'textures/gun/uv', 'textures/gun/hud', 'textures/gun/slot', 'textures/attachment/uv', 'textures/attachment/slot', 'textures/gui', 'animations'): os.makedirs(f'{A}/{d}', exist_ok=True)
def crop(im, size, pad=1):
    im = im.crop(im.getbbox()); W, H = size; k = min((W-2*pad)/im.width, (H-2*pad)/im.height); im = im.resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.LANCZOS)
    o = Image.new('RGBA', size); o.paste(im, ((W-im.width)//2, (H-im.height)//2)); return o

# ---- one model for all modes; stonesarsenal.modular.client.RifleParts shows what is fitted
geo, tex = f'{A}/geo_models/gun/rifle_geo.json', f'{A}/textures/gun/uv/rifle.png'
guns.modular().save(geo, tex); S = Scene(geo, tex); LONG = {'bones': {'front': {'position': [0, 0, -guns.EXT]}}}
HIDE = {'rifle': ('ub_', 'front_long', 'front_rail', 'flash'), 'rifle_shotgun': ('ub_launcher', 'ub_tube', 'ub_shell', 'ub_grenade', 'flash'), 'rifle_launcher': ('ub_shotgun', 'ub_pump', 'ub_shell', 'ub_grenade', 'flash')}
def picture(g, eye, size, ortho=None, fov=50): im = S.render([(LONG, 0, False)] if g != 'rifle' else [], eye=eye, size=size, hands=False, bg=(0, 0, 0), ortho=ortho, fov=fov, only=lambda n: not n.startswith(HIDE[g])); return im.crop(im.getbbox())

T = lambda *v: [{'time': t, 'value': list(x)} for t, x in v]
def dmg(d, *more): return [{'distance': r, 'damage': v} for r, v in more] or [{'distance': 'infinite', 'damage': d}]
COMMON = {'bolt': 'open_bolt', 'fire_mode': ['semi'], 'draw_time': .55, 'put_away_time': .4, 'aim_time': .24, 'sprint_time': .2, 'weight': 5.2, 'movement_speed': {'base': 0.0, 'aim': -.2, 'reload': -.1}, 'can_slide': False, 'allow_ammo_unload': True, 'crawl_recoil_multiplier': .5,
    'melee': {'distance': 1, 'cooldown': .8, 'default': {'animation_type': 'melee_push', 'distance': 1.0, 'range_angle': 30, 'damage': 4, 'knockback': .8, 'prep': .12}},
    'allow_attachment_types': ['scope', 'muzzle', 'stock', 'grip', 'laser']}
DATA = {
 'rifle': {'ammo': 'tacz:308', 'ammo_amount': 20, 'extended_mag_ammo_amount': [20, 20, 20], 'rpm': 450,
    'bullet': {'life': 1, 'bullet_amount': 1, 'damage': 15, 'tracer_count_interval': 0, 'extra_damage': {'armor_ignore': .5, 'head_shot_multiplier': 1.6, 'damage_adjust': dmg(0, (45, 15), (90, 12), ('infinite', 10))}, 'speed': 340, 'gravity': .15, 'knockback': 0, 'friction': .02, 'ignite': False, 'pierce': 2},
    'reload': {'type': 'magazine', 'feed': {'empty': 2.25, 'tactical': 1.76}, 'cooldown': {'empty': 2.7, 'tactical': 2.1}},
    'recoil': {'pitch': T((0, (.95, 1.05)), (.15, (.9, 1.0)), (.35, (-.15, -.15)), (.5, (0, 0))), 'yaw': T((0, (-.25, .25)), (.25, (-.15, .15)), (.4, (0, 0)))}, 'inaccuracy': {'stand': 3.22, 'move': 3.78, 'sneak': 1.68, 'lie': 1.05, 'aim': .07}},
 'rifle_shotgun': {'ammo': 'tacz:12g', 'ammo_amount': 4, 'extended_mag_ammo_amount': [4, 4, 4], 'rpm': 70,
    'bullet': {'life': .6, 'bullet_amount': 9, 'damage': 32, 'tracer_count_interval': 0, 'extra_damage': {'armor_ignore': .25, 'head_shot_multiplier': 1.33, 'damage_adjust': dmg(0, (16, 32), (28, 24), ('infinite', 15))}, 'speed': 150, 'gravity': .15, 'knockback': .15, 'friction': .05, 'ignite': False, 'pierce': 1},
    'reload': {'type': 'magazine', 'feed': {'empty': 2.65, 'tactical': 1.6}, 'cooldown': {'empty': 2.95, 'tactical': 2.35}},
    'recoil': {'pitch': T((0, (4.6, 4.8)), (.1, (4.0, 4.2)), (.35, (-.4, -.4)), (.6, (0, 0))), 'yaw': T((0, (-1.0, 1.0)), (.15, (-.6, .6)), (.5, (0, 0)))}, 'inaccuracy': {'stand': 4.0, 'move': 4.2, 'sneak': 3.9, 'lie': 3.8, 'aim': 3.8}},
 'rifle_launcher': {'ammo': 'tacz:40mm', 'ammo_amount': 1, 'extended_mag_ammo_amount': [1, 1, 1], 'rpm': 100,
    'bullet': {'life': 5, 'bullet_amount': 1, 'damage': 10, 'extra_damage': {'armor_ignore': 0.0, 'head_shot_multiplier': 1.0}, 'speed': 60, 'gravity': .15, 'knockback': 0, 'friction': .05, 'ignite': False, 'pierce': 0, 'explosion': {'explode': True, 'damage': 50, 'radius': 6, 'knockback': True, 'delay': 30}},
    'reload': {'type': 'magazine', 'feed': {'empty': 1.98, 'tactical': 1.98}, 'cooldown': {'empty': 2.75, 'tactical': 2.75}},
    'recoil': {'pitch': T((0, (2.5, 2.7)), (.25, (2.2, 2.4)), (.5, (-.5, -.5)), (.8, (0, 0))), 'yaw': T((0, (-.4, .4)), (.4, (0, 0)))}, 'inaccuracy': {'stand': 1.6, 'move': 2.5, 'sneak': 1, 'lie': .5, 'aim': .2}}}
# a suppressor sits on the rifle's own barrel, so it does nothing for the weapon below it
MUZZLES = [f'{NS}:suppressor'] + ['tacz:muzzle_'+n for n in ('brake_cyclone_d2', 'compensator_trident', 'silencer_phantom_s1', 'silencer_ursus', 'silencer_knight_qd', 'silencer_socom_rc1', 'brake_cthulhu', 'brake_pioneer', 'brake_trex')]
for g, d in DATA.items():
    if g != 'rifle': d['exclusive_attachments'] = {m: {'weight': .4} for m in MUZZLES}
    w(f'{D}/data/guns/{g}_data.json', {**d, **COMMON})
    # the two others are only ever reached through the rifle: a type that TaCZ does not know keeps them out of the creative tabs
    w(f'{D}/index/guns/{g}.json', {'name': f'{NS}.gun.{g}.name', 'display': f'{NS}:{g}_display', 'data': f'{NS}:{g}_data', 'tooltip': f'{NS}.gun.{g}.desc', 'type': 'rifle' if g == 'rifle' else f'{NS}_underbarrel', 'sort': 60+list(DATA).index(g)})
    w(f'{D}/tacz_tags/attachments/allow_attachments/{g}.json', [f'{NS}:suppressor', f'{NS}:flashlight', f'{NS}:underbarrel_shotgun', f'{NS}:underbarrel_launcher', 'm150:scope_1_48x', '#tacz:scope', '#tacz:muzzle', '#tacz:ar_laser', '#tacz:pistol_laser'])
    anims.dump({'rifle': 'rifle', 'rifle_shotgun': 'shotgun', 'rifle_launcher': 'launcher'}[g], f'{A}/animations/{g}.animation.json')
    side = picture(g, ((0, 6, -6), (0, 90, 0)), (1300, 520), ortho=26); crop(picture(g, ((24, 20, -34) if g == 'rifle' else (26, 20, -42), (17, 143, 0)), (900, 900)), (64, 64)).save(f'{A}/textures/gun/slot/{g}.png')
    al = crop(side, (180, 60)); hud = Image.new('RGBA', al.size, (255, 255, 255, 0)); hud.putalpha(al.getchannel('A')); hud.save(f'{A}/textures/gun/hud/{g}.png')

back = {'pos': [-4.5, 22, 5], 'rotate': [-90, -5, -90], 'scale': [.5]*3}
snd = {'rifle': dict(shoot='tacz:scar_h/scar_h_shoot', shoot_3p='tacz:scar_h/scar_h_shoot_3p', silence='tacz:scar_h/scar_h_silence', silence_3p='tacz:scar_h/scar_h_silence_3p'),
    'rifle_shotgun': dict(shoot='tacz:m870/m870_shoot', shoot_3p='tacz:m870/m870_shoot_3p'), 'rifle_launcher': dict(shoot='tacz:m320/m320_shoot', shoot_3p='tacz:m320/m320_shoot')}
for g in DATA:
    w(f'{A}/display/guns/{g}_display.json', {'ads_preset': 'tacz:renew', 'model': f'{NS}:gun/rifle_geo', 'texture': f'{NS}:gun/uv/rifle', 'hud': f'{NS}:gun/hud/{g}', 'slot': f'{NS}:gun/slot/{g}', 'animation': f'{NS}:{g}', 'use_default_animation': 'rifle', 'third_person_animation': 'default',
        **({'state_machine': 'tacz:default_state_machine'} if g == 'rifle' else {'state_machine': f'{NS}:underbarrel_state_machine', 'state_machine_param': {'eject_time': .34 if g == 'rifle_shotgun' else -1}}), 'player_animator_3rd': 'tacz:rifle_default.player_animation',
        'transform': {'scale': {'thirdperson': [.75]*3, 'ground': [.7]*3, 'fixed': [1.1]*3}}, 'iron_zoom': 1.33, 'model_fov': 60, 'zoom_model_fov': 45,
        'muzzle_flash': {'type': 'renew', 'texture': 'tacz:flash/common_muzzle_flash', 'scale': {'rifle': .9, 'rifle_shotgun': 1.2, 'rifle_launcher': .8}[g], 'smoke_scale': 1.8, 'initial_speed_scale': 1.7, 'smoke_spread_angle': 25},
        'shell': {'initial_velocity': [5, 2, 1], 'random_velocity': [1, 1, .25], 'acceleration': [0, -10, 0], 'angular_velocity': [360, -1200, 90], 'living_time': 1.0},
        'sounds': {**snd[g], 'dry_fire': 'tacz:dry_fire', 'fire_select': 'tacz:fire_select', 'head_hit': 'tacz:head_hit', 'flesh_hit': 'tacz:flesh_hit', 'kill': 'tacz:kill', 'melee_push': 'tacz:melee_stock/melee_stock_02'},
        'offhand_show': {**back, 'pos': [6, 22, 5]}, 'hotbar_show': {'0': back}, 'controllable': {'semi': {'low_frequency': .3, 'high_frequency': .4, 'time': 90}}})

# ---- attachments
icons = {}
for n, kind, typ, sort, data, extra in (
    ('suppressor', 'suppressor', 'muzzle', 90, {'weight': .5, 'flash_hider': .2, 'ads': {'addend': .04}, 'aim_inaccuracy': {'multiplier': .75}, 'recoil': {'pitch': {'multiplier': .8}}, 'silence': {'distance_addend': -20, 'use_silence_sound': True}}, {'muzzle_flash_offset': 10}),
    ('flashlight', 'flashlight', 'stock', 91, {'weight': .3}, {}),
    ('underbarrel_shotgun', 'shotgun', 'grip', 92, {'weight': 1.6, 'ads': {'addend': .04}, 'recoil': {'pitch': {'multiplier': .9}}}, {}),
    ('underbarrel_launcher', 'launcher', 'grip', 93, {'weight': 1.5, 'ads': {'addend': .04}, 'recoil': {'pitch': {'multiplier': .9}}}, {})):
    g, t = f'{A}/geo_models/attachment/{n}_geo.json', f'{A}/textures/attachment/uv/{n}.png'; guns.part(kind).save(g, t); z = -5 if kind == 'suppressor' else 0
    im = Scene(g, t).render([], eye=((9, 6, z+11), (18, 40, 0)) if kind == 'flashlight' else ((12, 7, z-12), (20, 135, 0)), size=(700, 700), hands=False, bg=(0, 0, 0), fov=65); im = icons[n] = im.crop(im.getbbox()); crop(im, (64, 64)).save(f'{A}/textures/attachment/slot/{n}.png')
    s = {'install': 'tacz:attachments/muzzle_general', 'uninstall': 'tacz:attachments/muzzle_general'} if typ == 'muzzle' else {'install': 'tacz:attachments/attachment_general_b', 'uninstall': 'tacz:attachments/attachment_general_uninstall'}
    w(f'{A}/display/attachments/{n}_display.json', {'slot': f'{NS}:attachment/slot/{n}', 'model': f'{NS}:attachment/{n}_geo', 'texture': f'{NS}:attachment/uv/{n}', 'sounds': s, **extra})
    w(f'{D}/index/attachments/{n}.json', {'name': f'{NS}.attachment.{n}.name', 'tooltip': f'{NS}.attachment.{n}.desc', 'display': f'{NS}:{n}_display', 'data': f'{NS}:{n}_data', 'type': typ, 'sort': sort}); w(f'{D}/data/attachments/{n}_data.json', data)
# icons of the empty slots, laid out like TaCZ's refit_slot_icons.png: only grip (first) and stock (fifth) are looked at
strip = Image.new('RGBA', (224, 32))
def grey(im, size): im = crop(im, size, 2); l = im.convert('L').point(lambda v: min(255, 90+v)); return Image.merge('RGBA', (l, l, l, im.getchannel('A')))
def flat(kind, ortho): p = f'out/{kind}'; guns.part(kind).save(p+'.json', p+'.png'); im = Scene(p+'.json', p+'.png').render([], eye=((0, 0, 0), (0, 90, 0)), size=(900, 500), hands=False, bg=(0, 0, 0), ortho=ortho); return im.crop(im.getbbox())
strip.paste(grey(flat('launcher', 60), (32, 32)), (0, 0)); strip.paste(grey(flat('flashlight', 80), (32, 32)), (128, 0)); strip.save(f'{A}/textures/gui/refit_slot_icons.png')

mat = lambda tag, k: {'item': {'tag': tag}, 'count': k}; item = lambda i, k: {'item': {'item': i}, 'count': k}
rec = lambda path, mats, res: w(f'{D}/recipes/{path}.json', {'type': 'tacz:gun_smith_table_crafting', 'materials': mats, 'result': res}); att = lambda n: {'type': 'attachment', 'id': f'{NS}:{n}'}
rec('gun/rifle', [mat('forge:ingots/iron', 64), mat('forge:ingots/gold', 8), mat('forge:gems/diamond', 2), mat('forge:dyes/green', 8), mat('forge:dusts/redstone', 16)], {'type': 'gun', 'id': f'{NS}:rifle'})
rec('attachments/suppressor', [mat('forge:ingots/iron', 16), item('minecraft:white_wool', 4), mat('forge:dyes/green', 2)], att('suppressor'))
rec('attachments/flashlight', [mat('forge:ingots/iron', 8), mat('forge:glass_panes', 2), item('minecraft:glowstone', 2), mat('forge:dusts/redstone', 8)], att('flashlight'))
rec('attachments/underbarrel_shotgun', [mat('forge:ingots/iron', 32), mat('forge:ingots/gold', 4), mat('forge:dyes/green', 2)], att('underbarrel_shotgun'))
rec('attachments/underbarrel_launcher', [mat('forge:ingots/iron', 40), mat('forge:ingots/gold', 6), mat('forge:gems/diamond', 1), mat('forge:dyes/green', 2)], att('underbarrel_launcher'))
w(f'{A}/lang/en_us.json', {f'pack.{NS}.name': arsenal.title('Modular Rifle'), f'pack.{NS}.desc': 'A green and grey rifle with a sideways magazine, and everything that can be mounted on it.',
  f'{NS}.gun.rifle.name': 'Modular Rifle', f'{NS}.gun.rifle.desc': 'Semi-automatic, with its magazine and handle out to the left. B: under-barrel weapon, J: flashlight.',
  f'{NS}.gun.rifle_shotgun.name': 'Modular Rifle (Shotgun)', f'{NS}.gun.rifle_shotgun.desc': 'The shotgun below the barrel is in use. Press B to go back to the rifle.',
  f'{NS}.gun.rifle_launcher.name': 'Modular Rifle (Grenade Launcher)', f'{NS}.gun.rifle_launcher.desc': 'The grenade launcher below the barrel is in use. Press B to go back to the rifle.', f'tacz.type.{NS}_underbarrel.name': 'Rifle',
  f'{NS}.attachment.suppressor.name': 'Modular Suppressor', f'{NS}.attachment.suppressor.desc': 'The long green barrel of the modular rifle. Quieter and steadier.',
  f'{NS}.attachment.flashlight.name': 'Modular Flashlight', f'{NS}.attachment.flashlight.desc': 'Goes below the grips of the modular rifle. Press J to turn it on and off.',
  f'{NS}.attachment.underbarrel_shotgun.name': 'Under-Barrel Shotgun', f'{NS}.attachment.underbarrel_shotgun.desc': 'For the modular rifle. Holds four 12 gauge shells. Press B to use it.',
  f'{NS}.attachment.underbarrel_launcher.name': 'Under-Barrel Grenade Launcher', f'{NS}.attachment.underbarrel_launcher.desc': 'For the modular rifle. Fires one 40 mm grenade at a time. Press B to use it.',
  f'{NS}.slot.flashlight': 'Flashlight', f'{NS}.slot.underbarrel': 'Under the Barrel', f'{NS}.use.rifle': 'Rifle', f'{NS}.use.rifle_shotgun': 'Under-barrel shotgun', f'{NS}.use.rifle_launcher': 'Under-barrel grenade launcher',
  f'{NS}.use.none': 'Nothing is mounted under the barrel', f'{NS}.light.none': 'No flashlight is mounted', f'key.{NS}.underbarrel': 'Modular rifle: rifle/under-barrel weapon', f'key.{NS}.flashlight': 'Modular rifle: flashlight on/off'})
arsenal.pack_info(NS)
L = Image.new('RGBA', (128, 128), (34, 40, 32, 255)); q = crop(picture('rifle_shotgun', ((0, 6, -6), (0, 90, 0)), (1300, 520), ortho=26), (122, 60)); L.paste(q, (3, 8), q)
for i, n in enumerate(('suppressor', 'flashlight', 'underbarrel_launcher')): q = crop(icons[n], (40, 46)); L.paste(q, (3+41*i, 74), q)
L.save(f'{A}/textures/pack.png'); print('files', sum(len(f) for p in (A, D) for _, _, f in os.walk(p)))
