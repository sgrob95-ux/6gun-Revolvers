"""Writes every resource of the SSIAR (rifle, its pulse charges, its sounds) into the Forge project."""
import shutil
import os, sys; sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import arsenal
import guns, anims, sounds
from geo import *
from view import Scene
NS = G = 'ssiar'; A, D = arsenal.start(NS); w = arsenal.w; COST = 10                    # rounds per charged shot, see Ssiar.COST
for d in ('geo_models/gun', 'geo_models/ammo', 'textures/gun/uv', 'textures/gun/hud', 'textures/gun/slot', 'textures/ammo/uv', 'textures/ammo/slot', 'textures/flash', 'animations'): os.makedirs(f'{A}/{d}', exist_ok=True)
def crop(im, size, pad=1):
    im = im.crop(im.getbbox()); W, H = size; k = min((W-2*pad)/im.width, (H-2*pad)/im.height); im = im.resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.LANCZOS)
    o = Image.new('RGBA', size); o.paste(im, ((W-im.width)//2, (H-im.height)//2)); return o

# ---- the rifle
geo, tex = f'{A}/geo_models/gun/{G}_geo.json', f'{A}/textures/gun/uv/{G}.png'; guns.ssiar().save(geo, tex); shutil.copy(geo, 'out/ssiar.geo.json'); shutil.copy(tex, 'out/ssiar.png'); anims.dump(f'{A}/animations/{G}.animation.json')
S = Scene(geo, tex); bare = lambda n: not n.startswith('orb'); side = S.render([], eye=((0, 7, -4), (0, 90, 0)), size=(1000, 480), hands=False, bg=(0, 0, 0), ortho=26, only=bare)
crop(S.render([], eye=((22, 18, -30), (15, 143, 0)), size=(900, 900), hands=False, bg=(0, 0, 0), fov=50, only=bare), (64, 64)).save(f'{A}/textures/gun/slot/{G}.png'); al = crop(side, (180, 60)); hud = Image.new('RGBA', al.size, (255, 255, 255, 0)); hud.putalpha(al.getchannel('A')); hud.save(f'{A}/textures/gun/hud/{G}.png')
K = lambda *v: [{'time': t, 'value': list(x)} for t, x in v]
w(f'{D}/index/guns/{G}.json', {'name': f'{NS}.gun.{G}.name', 'display': f'{NS}:{G}_display', 'data': f'{NS}:{G}_data', 'tooltip': f'{NS}.gun.{G}.desc', 'type': 'rifle', 'sort': 63})
w(f'{D}/data/guns/{G}_data.json', {'ammo': f'{NS}:pulse_charge', 'ammo_amount': 60, 'extended_mag_ammo_amount': [60, 60, 60], 'bolt': 'open_bolt', 'rpm': 750, 'fire_mode': ['auto', 'semi'], 'allow_ammo_unload': True, 'crawl_recoil_multiplier': .6,
  'bullet': {'life': 1.2, 'bullet_amount': 1, 'damage': 9, 'tracer_count_interval': 0, 'speed': 220, 'gravity': 0, 'knockback': 0, 'friction': 0, 'ignite': False, 'pierce': 1,
     'extra_damage': {'armor_ignore': .4, 'head_shot_multiplier': 1.5, 'damage_adjust': [{'distance': 40, 'damage': 9}, {'distance': 80, 'damage': 7.5}, {'distance': 'infinite', 'damage': 6}]}},
  'reload': {'type': 'magazine', 'feed': {'empty': 1.45, 'tactical': 1.45}, 'cooldown': {'empty': 2.5, 'tactical': 2.05}},
  'draw_time': .55, 'put_away_time': .4, 'aim_time': .2, 'sprint_time': .15, 'weight': 4.2, 'movement_speed': {'base': 0.0, 'aim': -.15, 'reload': -.05}, 'can_slide': False,
  'recoil': {'pitch': K((0,(.42,.5)),(.1,(.38,.45)),(.25,(-.05,-.05)),(.4,(0,0))), 'yaw': K((0,(-.22,.22)),(.15,(-.1,.1)),(.3,(0,0)))},
  'inaccuracy': {'stand': 3.0, 'move': 3.8, 'sneak': 1.8, 'lie': 1.2, 'aim': .15},
  'melee': {'distance': 1, 'cooldown': .8, 'default': {'animation_type': 'melee_push', 'distance': 1.0, 'range_angle': 30, 'damage': 4, 'knockback': .8, 'prep': .12}},
  'allow_attachment_types': ['scope']})
w(f'{D}/tacz_tags/attachments/allow_attachments/{G}.json', ['m150:scope_1_48x', '#tacz:scope', '#tacz:scope_scope', '#tacz:scope_sight'])
back = {'pos': [-4.5, 21, 5], 'rotate': [-90, -5, -90], 'scale': [.5]*3}; s = lambda n: f'{NS}:{n}'
w(f'{A}/display/guns/{G}_display.json', {'ads_preset': 'tacz:renew', 'model': f'{NS}:gun/{G}_geo', 'texture': f'{NS}:gun/uv/{G}', 'hud': f'{NS}:gun/hud/{G}', 'slot': f'{NS}:gun/slot/{G}', 'animation': f'{NS}:{G}', 'use_default_animation': 'rifle', 'third_person_animation': 'default',
  'state_machine': f'{NS}:{G}_state_machine', 'player_animator_3rd': 'tacz:rifle_default.player_animation', 'transform': {'scale': {'thirdperson': [.75]*3, 'ground': [.7]*3, 'fixed': [1.1]*3}}, 'iron_zoom': 1.3, 'model_fov': 60, 'zoom_model_fov': 45,
  'muzzle_flash': {'texture': f'{NS}:flash/pulse', 'scale': .8}, 'text_show': {'ammo_text': {'scale': .8, 'align': 'center', 'shadow': False, 'color': '#9FD4FF', 'light': 15, 'text': '%ammo_count%'}},
  'sounds': {'shoot': s('shoot'), 'shoot_3p': s('shoot_3p'), 'dry_fire': s('dry_fire'), 'melee_push': 'tacz:melee_stock/melee_stock_02'},
  'offhand_show': {**back, 'pos': [6, 21, 5]}, 'hotbar_show': {'0': back}, 'controllable': {'auto': {'low_frequency': .2, 'high_frequency': .4, 'time': 60}, 'semi': {'low_frequency': .2, 'high_frequency': .4, 'time': 60}}})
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

# ---- sounds and damage of the charged shot, which is an entity of the mod and not a TaCZ bullet
sounds.write(f'{A}/sounds', sounds.WORLD)
w(f'{A}/sounds.json', {n: {'subtitle': f'subtitles.{NS}.{n}', 'sounds': [{'name': f'{NS}:{x}', 'attenuation_distance': far} for x in files]} for n, files, far in (('charge', ['charge'], 24), ('charge_full', ['charge_full'], 24), ('alarm', ['alarm'], 48), ('surge', ['surge'], 48), ('arc', ['arc_1', 'arc_2', 'arc_3', 'arc_4'], 32), ('red_burst', ['red_burst'], 80), ('orb_launch', ['orb_launch'], 64), ('orb_zap', ['orb_zap_1', 'orb_zap_2', 'orb_zap_3'], 32), ('orb_burst', ['orb_burst'], 80))})
w(f'{D}/damage_type/storm_orb.json', {'message_id': f'{NS}.storm_orb', 'scaling': 'never', 'exhaustion': .1})
w(f'{D}/damage_type/red_blast.json', {'message_id': f'{NS}.red_blast', 'scaling': 'never', 'exhaustion': .1})            # goes through armor and effects, see src/data/minecraft/tags

mat = lambda tag, k: {'item': {'tag': tag}, 'count': k}; item = lambda i, k: {'item': {'item': i}, 'count': k}
rec = lambda path, mats, res: w(f'{D}/recipes/{path}.json', {'type': 'tacz:gun_smith_table_crafting', 'materials': mats, 'result': res})
rec(f'gun/{G}', [mat('forge:ingots/iron', 48), mat('forge:ingots/copper', 32), mat('forge:gems/diamond', 4), mat('forge:gems/amethyst', 24), mat('forge:dusts/redstone', 32), item('minecraft:lightning_rod', 2)], {'type': 'gun', 'id': f'{NS}:{G}'})
rec('ammo/pulse_charge', [mat('forge:gems/amethyst', 4), mat('forge:ingots/copper', 4), mat('forge:dusts/redstone', 8)], {'type': 'ammo', 'id': f'{NS}:pulse_charge', 'count': 60})
w(f'{A}/lang/en_us.json', {f'pack.{NS}.name': arsenal.title('SSIAR'), f'pack.{NS}.desc': "Stone's Standard Issue Automatic Rifle and its pulse charges.", f'{NS}.gun.{G}.name': 'SSIAR', f'{NS}.gun.{G}.desc': f"Stone's Standard Issue Automatic Rifle. Hold B to charge up a storm orb for {COST} rounds and let go to launch it.",
  f'{NS}.ammo.pulse_charge.name': 'Pulse Charge', f'entity.{NS}.storm_orb': 'Storm Orb', f'key.{NS}.charge': 'SSIAR: charged shot (hold)', f'{NS}.charge.empty': f'The charged shot needs {COST} rounds',
  f'subtitles.{NS}.charge': 'SSIAR charges up', f'subtitles.{NS}.charge_full': 'SSIAR is fully charged', f'subtitles.{NS}.alarm': 'SSIAR warns of an overcharge', f'subtitles.{NS}.surge': 'SSIAR overcharges', f'subtitles.{NS}.arc': 'SSIAR crackles', f'subtitles.{NS}.red_burst': 'Red storm orb explodes', f'subtitles.{NS}.orb_launch': 'Storm orb launches', f'subtitles.{NS}.orb_zap': 'Storm orb crackles', f'subtitles.{NS}.orb_burst': 'Storm orb bursts',
  f'death.attack.{NS}.storm_orb': '%1$s was struck by a storm orb', f'death.attack.{NS}.storm_orb.player': '%1$s was struck by a storm orb from %2$s', f'death.attack.{NS}.red_blast': '%1$s was wiped out by a red storm orb', f'death.attack.{NS}.red_blast.player': '%1$s was wiped out by a red storm orb from %2$s'})
arsenal.pack_info(NS); L = Image.new('RGBA', (128, 128), (150, 158, 170, 255)); c = crop(side, (122, 60)); L.paste(c, (3, 12), c); im = Image.open(f'{A}/textures/ammo/slot/pulse_charge.png').resize((48, 48), Image.LANCZOS); L.paste(im, (40, 72), im); L.save(f'{A}/textures/pack.png')
print('files', sum(len(f) for p in (A, D) for _, _, f in os.walk(p)))
