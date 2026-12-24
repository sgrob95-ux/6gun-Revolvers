# SIG M250 for TaCZ

A SIG Sauer M250 light machine gun for Timeless and Classics Zero 1.2 on Minecraft 1.20.1 (Forge).

## Install
Put `sig-m250-1.0.0.jar` in the `mods` folder, next to TaCZ. On a server, both the server and every player need it.

## What is in it
| Gun | Notes |
| --- | --- |
| SIG M250 Enhanced LMG | 100 rounds of TaCZ's own 6.8x51mm Fury, bipod, overheats, pushes you back |
| Akimbo SIG M250s | One in each hand, 200 rounds, no bipod |
| SIG M250 (Creative) and its akimbo pair | Never overheat, never push back, no recipe |

| Attachment (M250 only) | Slot |
| --- | --- |
| 5000-Round Twin Drums | magazine |
| 9999-Round Ammo Crate | magazine |
| Triple Barrel, 3x fire rate on AUTO | muzzle |

The bipod works by itself: crawl, or stand or crouch still right behind a block, slab or fence.
The strength of the push is `blowback` in `config/m250-client.toml` (1 = normal, 0 = off).

## Build
`source/model` holds the Python scripts that write the models, animations, stats, recipes and icons into `source/mod` (`python3 build.py`, needs numpy and Pillow).
`source/mod` is a normal Forge project. Put the TaCZ jar in `source/mod/libs` as `tacz-1.2.0.jar`, together with the three libraries bundled in its `META-INF/jarjar` that `build.gradle` names, then run `./gradlew build`.
`source/mod/src/testmod` is a driver for checks inside a running game. It is not part of the released jar.
