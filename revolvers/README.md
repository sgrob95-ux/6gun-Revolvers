# Sixgun Revolvers for TaCZ

A Peacemaker and a Raging Bull, single or akimbo, for Timeless and Classics Zero 1.1.8 to 1.2 on Minecraft 1.20.1 (Forge).

![Both akimbo pairs in-game](akimbo.png)

## Install
Put `sixgun-revolvers-1.1.2.zip` in the `tacz` folder of your game directory without unzipping it, then restart the game. If an older version is there, remove it.

## What is in it
| Gun | Notes |
| --- | --- |
| Peacemaker (.45 Colt) | SEMI is thumb-cocked. AUTO fans the hammer at 1100 rpm, six shots in about 0.3 s |
| Raging Bull (.44 Magnum) | Heavy single shots, speedloader reload |
| Akimbo Peacemakers | Both hands, one slot, 12 rounds, shots alternate, SEMI and AUTO |
| Akimbo Raging Bulls | Both hands, one slot, 12 rounds, shots alternate, SEMI and two-round BURST |

Each akimbo pair is crafted from two of the single gun and 4 leather. The akimbo arm pose in third person needs the optional Player Animator mod.

On TaCZ 1.1.8 the single Peacemaker reloads, but its round-by-round reload animation does not play.

## Build
`source` holds the Python scripts that write the models, textures, animations, stats, recipes and icons. The hand-written Lua is in `source/src`.

```
cd source
pip install -r requirements.txt
python3 build.py      # writes the pack zip
python3 check.py      # every name the pack refers to exists
python3 collide.py    # akimbo arms and guns never touch
python3 cross.py      # akimbo barrels never cross on screen
python3 luatest.py <path to TaCZ's unpacked tacz_default_gun pack>   # Peacemaker reload logic
```
