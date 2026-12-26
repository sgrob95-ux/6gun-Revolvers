"""Writes every resource of the Swarm-32 (launcher, its missile and its two attachments) into the Forge project."""
import os, sys; sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import arsenal
import guns, anims
from geo import *
from view import Scene
from PIL import Image
NS = 'swarm32'; SEEKER, BREACH = 'seeker', 'breaching_warheads'; A, D = arsenal.start(NS); w = arsenal.w
for d in ('geo_models/gun', 'geo_models/ammo', 'geo_models/ammo_entity', 'textures/gun/uv', 'textures/gun/hud', 'textures/gun/slot', 'textures/ammo/uv', 'textures/ammo/slot', 'textures/ammo_entity', 'textures/attachment/slot', 'animations'): os.makedirs(f'{A}/{d}', exist_ok=True)
def crop(im, size, pad=1):
    im = im.crop(im.getbbox()); W, H = size; k = min((W-2*pad)/im.width, (H-2*pad)/im.height); im = im.resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.LANCZOS)
    o = Image.new('RGBA', size); o.paste(im, ((W-im.width)//2, (H-im.height)//2)); return o

# ---- the launcher. The pictures show it without attachments
geo, tex = f'{A}/geo_models/gun/swarm32_geo.json', f'{A}/textures/gun/uv/swarm32.png'; bare = lambda n: not n.startswith(('swarm_breach', 'seeker'))
guns.swarm32().save(geo, tex); anims.dump(f'{A}/animations/swarm32.animation.json'); S = Scene(geo, tex)
side = S.render([], eye=((0, 7, -4), (0, 90, 0)), size=(1000, 480), hands=False, bg=(0, 0, 0), ortho=26, only=bare); side = side.crop(side.getbbox())
crop(S.render([], eye=((20, 22, -34), (22, 145, 0)), size=(900, 900), hands=False, bg=(0, 0, 0), fov=50, only=bare), (64, 64)).save(f'{A}/textures/gun/slot/swarm32.png'); al = crop(side, (180, 60)); hud = Image.new('RGBA', al.size, (255, 255, 255, 0)); hud.putalpha(al.getchannel('A')); hud.save(f'{A}/textures/gun/hud/swarm32.png')

T = lambda *v: [{'time': t, 'value': list(x)} for t, x in v]
w(f'{D}/data/guns/swarm32_data.json', {
    'ammo': f'{NS}:micro_missile', 'ammo_amount': 32, 'extended_mag_ammo_amount': [32, 32, 32], 'bolt': 'open_bolt', 'rpm': 600, 'fire_mode': ['burst'],
    'burst_data': {'continuous_shoot': False, 'count': 8, 'bpm': 600, 'min_interval': 1.9},
    # 90 for the missile that hits and 60 from the explosion, which stonesarsenal.blast.Blast hands out
    'bullet': {'life': 8, 'bullet_amount': 1, 'damage': 90, 'tracer_count_interval': -1, 'speed': 44, 'gravity': .006, 'knockback': .1, 'friction': .002, 'ignite': False, 'pierce': 1,
        'extra_damage': {'armor_ignore': .5, 'head_shot_multiplier': 1.0, 'damage_adjust': [{'distance': 'infinite', 'damage': 90}]},
        'explosion': {'explode': True, 'damage': 60, 'radius': 3.5, 'knockback': False, 'destroy_block': False, 'delay': 30}},
    'reload': {'type': 'magazine', 'feed': {'empty': 1.75, 'tactical': 1.75}, 'cooldown': {'empty': 4.3, 'tactical': 4.3}},
    'draw_time': 1.1, 'put_away_time': .8, 'aim_time': .35, 'sprint_time': .3, 'weight': 14.0, 'movement_speed': {'base': -.08, 'aim': -.38, 'reload': -.28}, 'can_slide': False, 'allow_ammo_unload': True, 'crawl_recoil_multiplier': .5,
    'recoil': {'pitch': T((0, (.35, .45)), (.1, (.3, .4)), (.25, (.1, .1)), (.45, (0, 0))), 'yaw': T((0, (-.3, .3)), (.2, (-.1, .1)), (.4, (0, 0)))},
    'inaccuracy': {'stand': 2.8, 'move': 3.6, 'sneak': 2.0, 'lie': 1.6, 'aim': .9},
    'melee': {'distance': 1, 'cooldown': 1.1, 'default': {'animation_type': 'melee_push', 'distance': 1.0, 'range_angle': 30, 'damage': 7, 'knockback': 1.2, 'prep': .15}},
    'allow_attachment_types': ['scope', 'extended_mag', 'laser']})
w(f'{D}/index/guns/swarm32.json', {'name': f'{NS}.gun.swarm32.name', 'display': f'{NS}:swarm32_display', 'data': f'{NS}:swarm32_data', 'tooltip': f'{NS}.gun.swarm32.desc', 'type': 'rpg', 'sort': 51})
w(f'{D}/tacz_tags/attachments/allow_attachments/swarm32.json', [f'{NS}:{SEEKER}', f'{NS}:{BREACH}', '#tacz:scope', '#tacz:scope_scope', '#tacz:scope_sight'])
back = {'pos': [-5.5, 20, 6.5], 'rotate': [-90, -5, -90], 'scale': [.5]*3}
w(f'{A}/display/guns/swarm32_display.json', {'model': f'{NS}:gun/swarm32_geo', 'texture': f'{NS}:gun/uv/swarm32', 'hud': f'{NS}:gun/hud/swarm32', 'slot': f'{NS}:gun/slot/swarm32', 'animation': f'{NS}:swarm32', 'use_default_animation': 'rifle', 'third_person_animation': 'default',
    'state_machine': 'tacz:default_state_machine', 'player_animator_3rd': 'tacz:rifle_default.player_animation',
    'transform': {'scale': {'thirdperson': [.75]*3, 'ground': [.7]*3, 'fixed': [1.1]*3}}, 'iron_zoom': 1.25, 'model_fov': 60, 'zoom_model_fov': 50,
    'muzzle_flash': {'texture': 'tacz:flash/common_muzzle_flash', 'scale': 1.1},
    'sounds': {'shoot': 'tacz:m320/m320_shoot', 'shoot_3p': 'tacz:m320/m320_shoot', 'melee_push': 'tacz:melee_stock/melee_stock_02'},
    'offhand_show': {**back, 'pos': [6.5, 20, 6.5]}, 'hotbar_show': {'0': back}, 'controllable': {'burst': {'low_frequency': .7, 'high_frequency': .6, 'time': 120}}})

# ---- the missile, as an item and in flight
c = -guns.RL/2
def missile(name, **k): m = Model(name, dict(guns.MATS), 512); m.bone('root'); m.bone('rocket', 'root', (0, 0, 0)); guns.missile(m, 'rocket', 0, 0, c, **k); return m
def picture(m, name, size, front=False):
    m.save(f'out/{name}.geo.json', f'out/{name}.png'); im = Scene(f'out/{name}.geo.json', f'out/{name}.png').render([], eye=((0, 0, 0), (0, 90, 0)), size=(1000, 300), hands=False, bg=(0, 0, 0), ortho=70); im = im.crop(im.getbbox())
    if front: im = im.crop((0, 0, im.width*2//5, im.height))
    return crop(im.rotate(-45, expand=True, resample=Image.BICUBIC), size, 0)
picture(missile('missile'), 'missile', (32, 32)).save(f'{A}/textures/ammo/slot/micro_missile.png')
m = missile('ammo_micro_missile'); m.bone('positioning'); m.bone('ground', 'positioning', (0, -1.0, 0)); m.bone('fixed', 'positioning', (0, 0, 0), (0, 90, 0)); m.bone('thirdperson_hand', 'positioning', (0, 0, 0)); m.save(f'{A}/geo_models/ammo/micro_missile.json', f'{A}/textures/ammo/uv/micro_missile.png')
m = missile('ammo_entity_micro_missile'); m.bone('positioning'); m.bone('ground', 'positioning', (0, 0, 0)); m.save(f'{A}/geo_models/ammo_entity/micro_missile.json', f'{A}/textures/ammo_entity/micro_missile.png')
w(f'{A}/display/ammo/micro_missile_display.json', {'model': f'{NS}:ammo/micro_missile', 'texture': f'{NS}:ammo/uv/micro_missile', 'slot': f'{NS}:ammo/slot/micro_missile', 'entity': {'model': f'{NS}:ammo_entity/micro_missile', 'texture': f'{NS}:ammo_entity/micro_missile'},
    'particle': {'name': 'campfire_cosy_smoke', 'delta': [.02, .02, .02], 'speed': .003, 'life_time': 14, 'count': 2}, 'transform': {'scale': {'thirdperson': [.7]*3, 'ground': [.8]*3, 'fixed': [1.2]*3}}})
w(f'{D}/index/ammo/micro_missile.json', {'name': f'{NS}.ammo.micro_missile.name', 'display': f'{NS}:micro_missile_display', 'stack_size': 32, 'sort': 8})

# ---- attachments. Both are parts of the launcher's own model (see SwarmParts.java), so in TaCZ they are only an icon
im = S.render([], eye=((guns.CX+6, 16.5, -24), (18, 148, 0)), size=(900, 900), hands=False, bg=(0, 0, 0), fov=40, only=lambda n: n == 'seeker'); crop(im, (64, 64)).save(f'{A}/textures/attachment/slot/{SEEKER}.png')
picture(missile('breach', he=True), 'breach', (64, 64), True).save(f'{A}/textures/attachment/slot/{BREACH}.png')
for n, kind, sort, data in ((SEEKER, 'laser', 1010, {'weight': .8}), (BREACH, 'extended_mag', 1011, {'weight': 1.2, 'explosion': {'explode': True, 'radius': {'multiplier': 1.3}, 'destroy_block': True}})):
    w(f'{A}/display/attachments/{n}_display.json', {'slot': f'{NS}:attachment/slot/{n}', 'sounds': {'install': 'tacz:attachments/attachment_general_a', 'uninstall': 'tacz:attachments/attachment_general_uninstall'}})
    w(f'{D}/index/attachments/{n}.json', {'name': f'{NS}.attachment.{n}.name', 'tooltip': f'{NS}.attachment.{n}.desc', 'display': f'{NS}:{n}_display', 'data': f'{NS}:{n}_data', 'type': kind, 'sort': sort})
    w(f'{D}/data/attachments/{n}_data.json', data)

mat = lambda tag, k: {'item': {'tag': tag}, 'count': k}; item = lambda i, k: {'item': {'item': i}, 'count': k}
rec = lambda path, mats, res: w(f'{D}/recipes/{path}.json', {'type': 'tacz:gun_smith_table_crafting', 'materials': mats, 'result': res})
rec('gun/swarm32', [mat('forge:ingots/iron', 160), mat('forge:ingots/gold', 24), mat('forge:gems/diamond', 8), item('minecraft:netherite_ingot', 1), mat('forge:dusts/redstone', 48)], {'type': 'gun', 'id': f'{NS}:swarm32'})
rec('ammo/micro_missile', [mat('forge:ingots/iron', 8), mat('forge:ingots/copper', 16), item('minecraft:tnt', 2)], {'type': 'ammo', 'group': 'explosives', 'id': f'{NS}:micro_missile', 'count': 16})
rec('attachments/'+SEEKER, [item('minecraft:ender_eye', 8), mat('forge:dusts/redstone', 32), mat('forge:glass', 8), mat('forge:ingots/gold', 8)], {'type': 'attachment', 'id': f'{NS}:{SEEKER}'})
rec('attachments/'+BREACH, [item('minecraft:tnt', 16), mat('forge:ingots/iron', 16), mat('forge:rods/blaze', 8)], {'type': 'attachment', 'id': f'{NS}:{BREACH}'})
w(f'{A}/lang/en_us.json', {f'pack.{NS}.name': arsenal.title('Swarm-32 Launcher'), f'pack.{NS}.desc': 'A launcher with 32 small missiles for the shoulder or the harness, and its missiles.',
  f'{NS}.gun.swarm32.name': 'Swarm-32 Missile Launcher', f'{NS}.gun.swarm32.desc': '32 missiles, eight in every burst. Also fits on the Gun-Jetpack Harness, where it comes up over your head to fire.', f'{NS}.ammo.micro_missile.name': '§6Micro Missile',
  f'{NS}.attachment.{SEEKER}.name': '§6Swarm Seeker', f'{NS}.attachment.{SEEKER}.desc': 'For the Swarm-32. Its missiles home in on the target closest to your crosshair, monsters and players first.',
  f'{NS}.attachment.{BREACH}.name': '§6Breaching Warheads', f'{NS}.attachment.{BREACH}.desc': 'For the Swarm-32. Its explosions break blocks, which they do not do without these, and reach a little further.'})
arsenal.pack_info(NS)
L = Image.new('RGBA', (128, 128), (36, 42, 50, 255)); q = crop(side, (122, 60)); L.paste(q, (3, 8), q); im = Image.open(f'{A}/textures/ammo/slot/micro_missile.png').resize((56, 56), Image.LANCZOS); L.paste(im, (36, 68), im); L.save(f'{A}/textures/pack.png')
print('files', sum(len(f) for p in (A, D) for _, _, f in os.walk(p)))
