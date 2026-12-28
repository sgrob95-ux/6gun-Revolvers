"""Writes every resource of the SSIAR (rifle, its pulse charges, its sounds) into the Forge project."""
import shutil
import os, sys; sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import arsenal
import guns, anims, sounds
from geo import *
from view import Scene
NS = G = 'ssiar'; A, D = arsenal.start(NS); w = arsenal.w; COST = 10                    # rounds per charged shot, see Ssiar.COST
for d in ('geo_models/gun', 'geo_models/ammo', 'textures/gun/uv', 'textures/gun/hud', 'textures/gun/slot', 'textures/ammo/uv', 'textures/ammo/slot', 'geo_models/attachment', 'textures/attachment/uv', 'textures/attachment/slot', 'textures/flash', 'animations'): os.makedirs(f'{A}/{d}', exist_ok=True)
def crop(im, size, pad=1):
    im = im.crop(im.getbbox()); W, H = size; k = min((W-2*pad)/im.width, (H-2*pad)/im.height); im = im.resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.LANCZOS)
    o = Image.new('RGBA', size); o.paste(im, ((W-im.width)//2, (H-im.height)//2)); return o

# what can be put on it. What TaCZ does not let an attachment change is in Cell.java: the ten pellets, the rounds per shot, and that the thrower fires no bullets
PARTS = {'scatter_cell': 'mag_extended_1', 'lance_cell': 'mag_extended_2', 'thrower_cell': 'mag_extended_3', 'pulse_drum': 'mag_drum', 'precision_stock': None, 'guidance_laser': None, 'surge_grip': None, 'storm_scope': None, 'quiet_storm': None}

# ---- the rifle
geo, tex = f'{A}/geo_models/gun/{G}_geo.json', f'{A}/textures/gun/uv/{G}.png'; guns.ssiar().save(geo, tex); shutil.copy(geo, 'out/ssiar.geo.json'); shutil.copy(tex, 'out/ssiar.png'); anims.dump(f'{A}/animations/{G}.animation.json')
S = Scene(geo, tex); bare = lambda n: not n.startswith(('orb', 'mag_ext', 'cell_scatter', 'cell_lance', 'cell_thrower', 'mag_drum', 'cell_drum')); side = S.render([], eye=((0, 7, -4), (0, 90, 0)), size=(1000, 480), hands=False, bg=(0, 0, 0), ortho=26, only=bare)
crop(S.render([], eye=((22, 18, -30), (15, 143, 0)), size=(900, 900), hands=False, bg=(0, 0, 0), fov=50, only=bare), (64, 64)).save(f'{A}/textures/gun/slot/{G}.png'); al = crop(side, (180, 60)); hud = Image.new('RGBA', al.size, (255, 255, 255, 0)); hud.putalpha(al.getchannel('A')); hud.save(f'{A}/textures/gun/hud/{G}.png')
K = lambda *v: [{'time': t, 'value': list(x)} for t, x in v]
w(f'{D}/index/guns/{G}.json', {'name': f'{NS}.gun.{G}.name', 'display': f'{NS}:{G}_display', 'data': f'{NS}:{G}_data', 'tooltip': f'{NS}.gun.{G}.desc', 'type': 'rifle', 'sort': 63})
w(f'{D}/data/guns/{G}_data.json', {'ammo': f'{NS}:pulse_charge', 'ammo_amount': 60, 'extended_mag_ammo_amount': [60, 60, 120], 'bolt': 'open_bolt', 'rpm': 1050, 'fire_mode': ['auto', 'semi', 'burst'], 'burst_data': {'continuous_shoot': False, 'count': 7, 'bpm': 1200, 'min_interval': .5}, 'allow_ammo_unload': True, 'crawl_recoil_multiplier': .6,
  'bullet': {'life': 1.2, 'bullet_amount': 1, 'damage': 9, 'tracer_count_interval': 0, 'speed': 220, 'gravity': 0, 'knockback': 0, 'friction': 0, 'ignite': False, 'pierce': 1,
     'extra_damage': {'armor_ignore': .4, 'head_shot_multiplier': 1.5, 'damage_adjust': [{'distance': 40, 'damage': 9}, {'distance': 80, 'damage': 7.5}, {'distance': 'infinite', 'damage': 6}]}},
  'reload': {'type': 'magazine', 'feed': {'empty': 1.45, 'tactical': 1.45}, 'cooldown': {'empty': 2.5, 'tactical': 2.05}},
  'draw_time': .55, 'put_away_time': .4, 'aim_time': .2, 'sprint_time': .15, 'weight': 4.2, 'movement_speed': {'base': 0.0, 'aim': -.15, 'reload': -.05}, 'can_slide': False,
  'recoil': {'pitch': K((0,(.42,.5)),(.1,(.38,.45)),(.25,(-.05,-.05)),(.4,(0,0))), 'yaw': K((0,(-.22,.22)),(.15,(-.1,.1)),(.3,(0,0)))},
  'inaccuracy': {'stand': 3.0, 'move': 3.8, 'sneak': 1.8, 'lie': 1.2, 'aim': .15},
  'melee': {'distance': 1, 'cooldown': .8, 'default': {'animation_type': 'melee_push', 'distance': 1.0, 'range_angle': 30, 'damage': 4, 'knockback': .8, 'prep': .12}},
  'allow_attachment_types': ['scope', 'muzzle', 'stock', 'extended_mag', 'laser', 'grip']})
w(f'{D}/tacz_tags/attachments/allow_attachments/{G}.json', ['m150:scope_1_48x', '#tacz:scope', '#tacz:scope_scope', '#tacz:scope_sight', *(f'{NS}:{n}' for n in PARTS)])
back = {'pos': [-4.5, 21, 5], 'rotate': [-90, -5, -90], 'scale': [.5]*3}; s = lambda n: f'{NS}:{n}'
w(f'{A}/display/guns/{G}_display.json', {'ads_preset': 'tacz:renew', 'model': f'{NS}:gun/{G}_geo', 'texture': f'{NS}:gun/uv/{G}', 'hud': f'{NS}:gun/hud/{G}', 'slot': f'{NS}:gun/slot/{G}', 'animation': f'{NS}:{G}', 'use_default_animation': 'rifle', 'third_person_animation': 'default',
  'state_machine': f'{NS}:{G}_state_machine', 'player_animator_3rd': 'tacz:rifle_default.player_animation', 'transform': {'scale': {'thirdperson': [.75]*3, 'ground': [.7]*3, 'fixed': [1.1]*3}}, 'iron_zoom': 1.3, 'model_fov': 60, 'zoom_model_fov': 45,
  'muzzle_flash': {'texture': f'{NS}:flash/pulse', 'scale': .8}, 'text_show': {'ammo_text': {'scale': .6, 'align': 'center', 'shadow': False, 'color': '#9FD4FF', 'light': 15, 'text': '%ammo_count%'}},
  'sounds': {'shoot': s('shoot'), 'shoot_3p': s('shoot_3p'), **{n: s(n) for n in ('silence', 'silence_3p', *(f'{k}_{c}{p}' for k in ('shoot', 'silence') for c in ('scatter', 'lance') for p in ('', '_3p')))}, 'dry_fire': s('dry_fire'), 'melee_push': 'tacz:melee_stock/melee_stock_02'},
  'offhand_show': {**back, 'pos': [6, 21, 5]}, 'hotbar_show': {'0': back}, 'controllable': {'auto': {'low_frequency': .2, 'high_frequency': .4, 'time': 60}, 'semi': {'low_frequency': .2, 'high_frequency': .4, 'time': 60}, 'burst': {'low_frequency': .2, 'high_frequency': .4, 'time': 60}}})
sounds.write(f'{A}/tacz_sounds', sounds.GUN)
# the blue star at the tips of the fork
N = 304; y, x = np.mgrid[0:N, 0:N]; x = (x-N/2+.5)/(N/2); y = (y-N/2+.5)/(N/2); r = np.hypot(x, y); a = np.arctan2(y, x)
ray = .34+.3*np.abs(np.cos(2*a))**14+.2*np.abs(np.cos(3*a+.7))**20; v = np.clip(1-r/ray, 0, 1); core = np.clip(1-r/.2, 0, 1)**.7; f = np.zeros((N, N, 4)); f[..., :3] = np.array([40, 130, 255])+(np.array([235, 247, 255])-np.array([40, 130, 255]))*np.clip(core+v**3, 0, 1)[..., None]; f[..., 3] = 255*np.clip(v**.8*1.2+core, 0, 1); Image.fromarray(f.astype(np.uint8)).save(f'{A}/textures/flash/pulse.png')

# ---- its ammo: a glass rod between two copper caps
def rod(name):
    m = Model(name, dict(guns.MATS), 256); m.bone('root'); m.bone('rod', 'root', (0, 0, 0)); m.bone('rod_illuminated', 'rod', (0, 0, 0)); m.cyl('rod_illuminated', 0, 0, .55, -1.7, 1.7, 'glow', 8); m.cyl('rod_illuminated', 0, 0, .3, -1.75, 1.75, 'core', 8)
    for z in (-2.3, 1.5): m.cyl('rod', 0, 0, .78, z, z+.8, 'copper', 8)
    m.cyl('rod', 0, 0, .64, -.25, .25, 'copper2', 8); m.cyl('rod', 0, 0, .45, -2.6, 2.6, 'frame', 8); return m
m = rod('ammo_pulse_charge'); m.bone('positioning'); m.bone('ground', 'positioning', (0, -1.0, 0)); m.bone('fixed', 'positioning', (0, 0, 0), (0, 90, 0)); m.bone('thirdperson_hand', 'positioning', (0, 0, 0)); g, t = f'{A}/geo_models/ammo/pulse_charge.json', f'{A}/textures/ammo/uv/pulse_charge.png'; m.save(g, t)
im = Scene(g, t).render([], eye=((0, 0, 0), (0, 90, 0)), size=(700, 700), hands=False, bg=(0, 0, 0), ortho=90); crop(im.crop(im.getbbox()).rotate(40, expand=True, resample=Image.BICUBIC), (32, 32), 0).save(f'{A}/textures/ammo/slot/pulse_charge.png')
w(f'{A}/display/ammo/pulse_charge_display.json', {'model': f'{NS}:ammo/pulse_charge', 'texture': f'{NS}:ammo/uv/pulse_charge', 'slot': f'{NS}:ammo/slot/pulse_charge', 'tracer_color': '#4AA3FF', 'transform': {'scale': {'thirdperson': [.7]*3, 'ground': [.8]*3, 'fixed': [1.4]*3}}})
w(f'{D}/index/ammo/pulse_charge.json', {'name': f'{NS}.ammo.pulse_charge.name', 'display': f'{NS}:pulse_charge_display', 'stack_size': 60, 'sort': 10})

# ---- the cells, which are parts of the rifle's own model, and the stock
def icon(m, n, eye, fov=32): g, t = f'out/{n}.geo.json', f'out/{n}.png'; m.save(g, t); crop(Scene(g, t).render([], eye=eye, size=(900, 900), hands=False, bg=(0, 0, 0), fov=fov), (64, 64)).save(f'{A}/textures/attachment/slot/{n}.png')
for n, b in PARTS.items():
    if b: m = guns.Gun(n, dict(guns.MATS), 512); m.bone('root'); m.bone('cell', 'root', guns.CELL); guns.cell(m, 'cell', guns.CELL); guns.core(m, b, 'cell'); icon(m, n, ((18, 8, -9), (14, 131, 0)) if n != 'pulse_drum' else ((22, 6.5, -11), (14, 131, 0)))
m = guns.precision_stock(); m.save(f'{A}/geo_models/attachment/precision_stock_geo.json', f'{A}/textures/attachment/uv/precision_stock.png'); icon(m, 'precision_stock', ((17, 6, -11), (17, 129, 0)))
m = guns.guidance_laser(); m.save(f'{A}/geo_models/attachment/guidance_laser_geo.json', f'{A}/textures/attachment/uv/guidance_laser.png'); icon(m, 'guidance_laser', ((7, 1.5, -9.5), (12, 143, 0)))
m = guns.surge_grip(); m.save(f'{A}/geo_models/attachment/surge_grip_geo.json', f'{A}/textures/attachment/uv/surge_grip.png'); icon(m, 'surge_grip', ((9, 1.5, -11.5), (14, 142, 0)))
m = guns.quiet_storm(); m.save(f'{A}/geo_models/attachment/quiet_storm_geo.json', f'{A}/textures/attachment/uv/quiet_storm.png'); icon(m, 'quiet_storm', ((14, 8, -18), (18, 140, 0)))
m = guns.storm_scope(); m.save(f'{A}/geo_models/attachment/storm_scope_geo.json', f'{A}/textures/attachment/uv/storm_scope.png'); crop(Scene(f'{A}/geo_models/attachment/storm_scope_geo.json', f'{A}/textures/attachment/uv/storm_scope.png').render([], eye=((11, 6, 11), (16, 45, 0)), size=(900, 900), hands=False, bg=(0, 0, 0), fov=60, only=lambda b: not b.startswith(('div', 'posts'))), (64, 64)).save(f'{A}/textures/attachment/slot/storm_scope.png')
ZOOM = [1, 2, 4, 5, 6, 8, 10, 12, 16, 20, 24, 28, 34, 56, 64, 72, 78, 82, 96]
def attach(n, kind, sort, data, display={}, sound='extended_mag'):
    w(f'{A}/display/attachments/{n}_display.json', {'slot': f'{NS}:attachment/slot/{n}', **display, 'sounds': {'install': f'tacz:attachments/{sound}_install' if kind == 'extended_mag' else 'tacz:attachments/attachment_general_a', 'uninstall': f'tacz:attachments/{sound}_uninstall' if kind == 'extended_mag' else 'tacz:attachments/attachment_general_uninstall'}})
    w(f'{D}/index/attachments/{n}.json', {'name': f'{NS}.attachment.{n}.name', 'tooltip': f'{NS}.attachment.{n}.desc', 'display': f'{NS}:{n}_display', 'data': f'{NS}:{n}_data', 'type': kind, 'sort': sort}); w(f'{D}/data/attachments/{n}_data.json', data)
kick = lambda k: {'pitch': {'multiplier': k}, 'yaw': {'multiplier': k}}; m = lambda k: {'multiplier': k}
# ten pellets share the damage: 80 at up to 10 blocks
attach('scatter_cell', 'extended_mag', 1020, {'weight': .5, 'extended_mag_level': 1, 'rpm': m(162.5/1050), 'damage': m(80/9), 'effective_range': m(.25), 'inaccuracy': m(1.4), 'recoil': kick(4)})
attach('lance_cell', 'extended_mag', 1021, {'weight': .5, 'extended_mag_level': 2, 'rpm': m(144.5/1050), 'damage': m(140/9), 'effective_range': m(5), 'ammo_speed': m(3), 'inaccuracy': m(1.2), 'aim_inaccuracy': m(.1), 'armor_ignore': {'addend': .4}, 'head_shot': {'addend': 1}, 'pierce': {'addend': 3}, 'recoil': kick(6)})
attach('thrower_cell', 'extended_mag', 1022, {'weight': 1, 'extended_mag_level': 3, 'rpm': m(600.5/1050)})
attach('pulse_drum', 'extended_mag', 1028, {'weight': 2.5, 'extended_mag_level': 4})        # its 360 rounds are Ssiar.DRUM_ROUNDS
attach('precision_stock', 'stock', 1023, {'inaccuracy': m(.04), 'sneak_inaccuracy': m(.05), 'lie_inaccuracy': m(.05), 'aim_inaccuracy': m(.2), 'recoil': kick(0), 'movement_speed': {'base': -.3, 'aim': -.3, 'reload': -.3}}, {'model': f'{NS}:attachment/precision_stock_geo', 'texture': f'{NS}:attachment/uv/precision_stock'})
attach('guidance_laser', 'laser', 1024, {'weight': .3}, {'model': f'{NS}:attachment/guidance_laser_geo', 'texture': f'{NS}:attachment/uv/guidance_laser', 'laser': {'default_color': '0x3A9BFF', 'can_edit': True, 'length': 75, 'width': .008}})
attach('surge_grip', 'grip', 1025, {'weight': .4}, {'model': f'{NS}:attachment/surge_grip_geo', 'texture': f'{NS}:attachment/uv/surge_grip'})

attach('quiet_storm', 'muzzle', 1027, {'weight': .4, 'flash_hider': .2, 'silence': {'distance_addend': -48, 'use_silence_sound': True}}, {'model': f'{NS}:attachment/quiet_storm_geo', 'texture': f'{NS}:attachment/uv/quiet_storm'})
text = lambda s, align, color='#5CBCFF', **k: {'scale': .9, 'align': align, 'shadow': True, 'color': color, 'light': 15, 'text': s, **k}
attach('storm_scope', 'scope', 1026, {'weight': 1.2, 'ads': {'addend': .05}}, {'model': f'{NS}:attachment/storm_scope_geo', 'texture': f'{NS}:attachment/uv/storm_scope', 'zoom': ZOOM, 'fov': 18, 'scope': True, 'idle_scope_height_adjust': .75,
    'text_show': {'rangefinder_text_show_pos': text('%m150_range%', 'right', rangefinder={'max_distance': 999, 'refresh_tick': 2, 'show_impact_prediction': False}), 'zoom_text_show_pos': text('%m150_zoom%', 'left'), 'vision_text_show_pos': text('%m150_vision%', 'left'), 'ammo_text_show_pos': text('%ssiar_ammo%', 'right'), 'fire_text_show_pos': text('%ssiar_fire_control%', 'center', '#FFC46A')},
    'scope_lens': {'distortion': .02, 'aberration': .003, 'edge_width': .2, 'vignette_strength': 1.0, 'vignette_width': .15, 'tint': '#ffffff', 'tint_strength': 0, 'vision_mode': 'THERMAL_WHITE_HOT', 'vision_noise': .015}})

# ---- sounds and damage of the charged shot, which is an entity of the mod and not a TaCZ bullet
sounds.write(f'{A}/sounds', sounds.WORLD)
w(f'{A}/sounds.json', {n: {'subtitle': f'subtitles.{NS}.{n}', 'sounds': [{'name': f'{NS}:{x}', 'attenuation_distance': far} for x in files]} for n, files, far in (('stream', ['stream'], 48), ('charge', ['charge'], 24), ('charge_full', ['charge_full'], 24), ('alarm', ['alarm'], 48), ('surge', ['surge'], 48), ('arc', ['arc_1', 'arc_2', 'arc_3', 'arc_4'], 32), ('white_alarm', ['white_alarm'], 48), ('siren', ['siren'], 64), ('synth', ['synth'], 32), ('white_surge', ['white_surge'], 64), ('white_burst', ['white_burst'], 80), ('red_burst', ['red_burst'], 80), ('orb_launch', ['orb_launch'], 64), ('orb_zap', ['orb_zap_1', 'orb_zap_2', 'orb_zap_3'], 32), ('orb_burst', ['orb_burst'], 80))})
w(f'{D}/damage_type/storm_orb.json', {'message_id': f'{NS}.storm_orb', 'scaling': 'never', 'exhaustion': .1})
w(f'{D}/damage_type/thrower.json', {'message_id': f'{NS}.thrower', 'scaling': 'never', 'exhaustion': .1})
w(f'{D}/damage_type/red_blast.json', {'message_id': f'{NS}.red_blast', 'scaling': 'never', 'exhaustion': .1})            # goes through armor and effects, see src/data/minecraft/tags

mat = lambda tag, k: {'item': {'tag': tag}, 'count': k}; item = lambda i, k: {'item': {'item': i}, 'count': k}
rec = lambda path, mats, res: w(f'{D}/recipes/{path}.json', {'type': 'tacz:gun_smith_table_crafting', 'materials': mats, 'result': res})
rec(f'gun/{G}', [mat('forge:ingots/iron', 48), mat('forge:ingots/copper', 56), mat('forge:gems/diamond', 4), mat('forge:dusts/redstone', 32), item('minecraft:lightning_rod', 2)], {'type': 'gun', 'id': f'{NS}:{G}'})
rec('ammo/pulse_charge', [mat('forge:ingots/copper', 12)], {'type': 'ammo', 'id': f'{NS}:pulse_charge', 'count': 60})
for n, mats in {'scatter_cell': [mat('forge:ingots/copper', 40), mat('forge:dusts/redstone', 16)], 'lance_cell': [mat('forge:ingots/copper', 40), mat('forge:gems/diamond', 2)],
    'thrower_cell': [mat('forge:ingots/copper', 72), item('minecraft:lightning_rod', 4)], 'pulse_drum': [mat('forge:ingots/iron', 32), mat('forge:ingots/copper', 64)], 'precision_stock': [mat('forge:ingots/iron', 24), mat('forge:ingots/copper', 12), mat('forge:gems/diamond', 1)],
    'guidance_laser': [mat('forge:ingots/iron', 8), mat('forge:ingots/copper', 20), item('minecraft:ender_eye', 1)], 'surge_grip': [mat('forge:ingots/copper', 48), mat('forge:dusts/redstone', 32), item('minecraft:lightning_rod', 2)],
    'quiet_storm': [mat('forge:ingots/iron', 24), mat('forge:ingots/copper', 48), mat('forge:gems/diamond', 4), item('minecraft:lightning_rod', 4)],
    'storm_scope': [mat('forge:ingots/iron', 24), mat('forge:ingots/copper', 34), mat('forge:gems/diamond', 2), item('minecraft:glass', 8), item('minecraft:ender_eye', 1)]}.items(): rec(f'attachments/{n}', mats, {'type': 'attachment', 'id': f'{NS}:{n}'})
w(f'{A}/lang/en_us.json', {
  f'{NS}.attachment.scatter_cell.name': 'Scatter Cell', f'{NS}.attachment.scatter_cell.desc': 'Turns the SSIAR into a shotgun: ten pulses per shot for 4 rounds.',
  f'{NS}.attachment.lance_cell.name': 'Lance Cell', f'{NS}.attachment.lance_cell.desc': 'Turns the SSIAR into a sniper rifle: one heavy beam per shot for 6 rounds.',
  f'{NS}.attachment.thrower_cell.name': 'Lightning Thrower Cell', f'{NS}.attachment.thrower_cell.desc': 'Turns the SSIAR into a lightning thrower with 120 rounds. Point it at the floor and every shot sends lightning running on along it.',
  f'{NS}.attachment.pulse_drum.name': 'Pulse Drum', f'{NS}.attachment.pulse_drum.desc': 'For the SSIAR. Holds 360 rounds instead of 60 and changes nothing else.',
  f'{NS}.attachment.precision_stock.name': 'Gyro Stock', f'{NS}.attachment.precision_stock.desc': 'For the SSIAR. No recoil, and it hits where it points even from the hip, but you walk 30%% slower.',
  f'{NS}.attachment.guidance_laser.name': 'Guidance Laser', f'{NS}.attachment.guidance_laser.desc': 'For the SSIAR. Storm orbs keep steering to where you point, for as long as you hold the rifle.',
  f'{NS}.attachment.surge_grip.name': 'Surge Grip', f'{NS}.attachment.surge_grip.desc': 'For the SSIAR. A tap launches a storm orb at once, and orbs charge up and overcharge 5.6 times as fast. They hurt, reach and fly twice as much, go ten times as far and cost 1 round. Every magazine holds five times as many rounds.',
  f'{NS}.attachment.storm_scope.name': 'Storm Scope (1-96x)', f'{NS}.attachment.storm_scope.desc': 'For the SSIAR. 1x to 96x in 19 steps with range finder, thermal, ammo counter and fire control. While aiming, scroll to zoom, N for thermal, J to lock on.',
  f'{NS}.attachment.quiet_storm.name': 'Quiet Storm (Silencer)', f'{NS}.attachment.quiet_storm.desc': 'For the SSIAR. Quiet shots, and storm orbs charge up twice as fast, on top of the Surge Grip. With the Storm Scope, Gyro Stock, Guidance Laser, Surge Grip and Lightning Thrower Cell on the rifle as well, a red charge that you keep holding turns white: ten times the blast, and a crater 1000 blocks across. Its arcs hit anyone within 9 blocks of you.',
  **{f'subtitles.{NS}.{k}': v for k, v in {'white_alarm': 'SSIAR is about to burst', 'siren': 'Air raid siren wails', 'synth': 'Synth music plays', 'white_surge': 'SSIAR turns white', 'white_burst': 'White storm orb explodes'}.items()},
  f'{NS}.bipod.down': 'Bipod down', f'{NS}.bipod.up': 'Bipod up',
  f'key.{NS}.lock': 'Storm Scope: lock on / let go', f'{NS}.fire.ready': 'FIRE CONTROL READY', f'{NS}.fire.target': 'LOCK %s  %s m', f'{NS}.fire.burst': 'ORB BURSTS AT %s m', f'{NS}.fire.ammo': 'AMMO %s', f'{NS}.fire.nothing': 'Nothing in range to lock on to',
  f'subtitles.{NS}.stream': 'Lightning thrower roars', f'death.attack.{NS}.thrower': '%1$s was fried by a lightning thrower', f'death.attack.{NS}.thrower.player': '%1$s was fried by %2$s',
  f'pack.{NS}.name': arsenal.title('SSIAR'), f'pack.{NS}.desc': "Stone's Standard Issue Automatic Rifle and its pulse charges.", f'{NS}.gun.{G}.name': 'SSIAR', f'{NS}.gun.{G}.desc': f"Stone's Standard Issue Automatic Rifle with a 7-round burst mode. Hold B to charge up a storm orb for {COST} rounds and let go to launch it.",
  f'{NS}.ammo.pulse_charge.name': 'Pulse Charge', f'entity.{NS}.storm_orb': 'Storm Orb', f'key.{NS}.charge': 'SSIAR: charged shot (hold)', f'{NS}.charge.empty': 'Too few rounds. A charged shot takes %s',
  f'subtitles.{NS}.charge': 'SSIAR charges up', f'subtitles.{NS}.charge_full': 'SSIAR is fully charged', f'subtitles.{NS}.alarm': 'SSIAR warns of an overcharge', f'subtitles.{NS}.surge': 'SSIAR overcharges', f'subtitles.{NS}.arc': 'SSIAR crackles', f'subtitles.{NS}.red_burst': 'Red storm orb explodes', f'subtitles.{NS}.orb_launch': 'Storm orb launches', f'subtitles.{NS}.orb_zap': 'Storm orb crackles', f'subtitles.{NS}.orb_burst': 'Storm orb bursts',
  f'death.attack.{NS}.storm_orb': '%1$s was struck by a storm orb', f'death.attack.{NS}.storm_orb.player': '%1$s was struck by a storm orb from %2$s', f'death.attack.{NS}.red_blast': '%1$s was wiped out by a red storm orb', f'death.attack.{NS}.red_blast.player': '%1$s was wiped out by a red storm orb from %2$s'})
arsenal.pack_info(NS); L = Image.new('RGBA', (128, 128), (150, 158, 170, 255)); c = crop(side, (122, 60)); L.paste(c, (3, 12), c); im = Image.open(f'{A}/textures/ammo/slot/pulse_charge.png').resize((48, 48), Image.LANCZOS); L.paste(im, (40, 72), im); L.save(f'{A}/textures/pack.png')
print('files', sum(len(f) for p in (A, D) for _, _, f in os.walk(p)))
