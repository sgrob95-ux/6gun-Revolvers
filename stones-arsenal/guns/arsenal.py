"""Shared by the build script of every gun: where the mod keeps its resources and what the whole mod has in common."""
import json, os, re, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, '..', 'mod')
OUT = os.path.join(MOD, 'src', 'main', 'resources')
VERSION = re.search(r'^mod_version=(\S+)', open(os.path.join(MOD, 'gradle.properties'), encoding='utf8').read(), re.M)[1]
DATE = '2026-12-26'
NAME = "Stone's Arsenal"

def w(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True); json.dump(obj, open(path, 'w', encoding='utf8'), indent=2, ensure_ascii=False)

def start(ns):
    """Empties the gun's own folders, copies its hand-written files from src and returns the asset and data folder."""
    a, d = f'{OUT}/assets/{ns}', f'{OUT}/data/{ns}'
    for p in (a, d): shutil.rmtree(p, ignore_errors=True)
    if os.path.isdir('src'): shutil.copytree('src', OUT, dirs_exist_ok=True)
    os.makedirs('out', exist_ok=True)
    return a, d

def title(gun):
    """Text for pack.<ns>.name. The gun comes first because the pack filter cuts long names off."""
    return f'{gun} ({NAME})'

def pack_info(ns):
    """TaCZ shows this next to the gun and in the pack filter of the gun smith table. The name is the lang key pack.<ns>.name."""
    w(f'{OUT}/assets/{ns}/gunpack_info.json', {'version': VERSION, 'name': f'pack.{ns}.name', 'desc': f'pack.{ns}.desc', 'license': 'All rights reserved', 'authors': ['stone'], 'date': DATE, 'logo': f'{ns}:textures/pack.png'})
