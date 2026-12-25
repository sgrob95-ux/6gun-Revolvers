# Stone's Arsenal

One mod with every gun in it, for Timeless and Classics Zero 1.2 on Minecraft 1.20.1 (Forge).

## Install
1. Remove the separate versions if you have them:
   - from the `tacz` folder: `sixgun-revolvers-….zip`, `winchester-1887-….zip` and `mossberg-590-1.0.0.zip`
   - from the `mods` folder: `sig-m250-….jar` and `mossberg-590-….jar`
2. Put `stones-arsenal-1.1.0.jar` in the `mods` folder, next to TaCZ, and restart.

To update from an older version, delete the old `stones-arsenal-….jar` first, so that only one is left in `mods`.

On a server, the server and every player need it. Guns, ammo and attachments you already have in a world keep working.

If an old jar is still in `mods`, the game stops on an error screen that names it. An old zip left in `tacz` does no harm, but it is not used.

## What is in it
| Gun | Akimbo pair | Notes |
| --- | --- | --- |
| Colt Peacemaker (.45 Colt) | yes | AUTO fans the hammer |
| Taurus Raging Bull (.44 Magnum) | yes | the pair can fire both at once on BURST |
| Winchester Model 1887 (12 gauge) | yes | cocks and reloads with a spin |
| Mossberg 590 (12 gauge) | no | every shell is live or a blank, and a blank only clicks |
| SIG M250 Enhanced LMG (6.8x51mm) | yes | bipod on blocks or while crawling, overheats, pushes you back |
| SIG M250 (Creative) | yes | never overheats or pushes back, no recipe |
| M150 Sniper Rifle (150 caliber) | no | one round, then reload; bipod on blocks or while crawling; 200 damage, 500 to the head |

Attachments for the M250: 5000-Round Twin Drums, 9999-Round Ammo Crate and Triple Barrel. The M250 also takes every other attachment.

### M150 Sniper Rifle
- **Bipod:** built in. Lie down, or stand or crouch still behind a block that the legs can stand on. It then is three times as accurate (200% more), kicks less and does not push you back.
- **1-48x Thermal Scope:** an attachment. 1x, 2x, 4x, 8x, 16x, 20x, 32x and 48x. While aiming, the mouse wheel zooms in and out, and TaCZ's zoom key (V) goes to the next step. N switches thermal on and off, which can be changed under Controls. The lens shows the distance in blocks, the zoom and the mode.
- Mobs stay visible through the scope beyond the usual 65 blocks. Minecraft itself only sends monsters to the player up to about 128 blocks away.
- The rifle is made at the gun smith table, the scope at the attachment workbench and the 150 caliber rounds at the ammo workbench.

Third-person arms of the akimbo pairs need the optional Player Animator mod. The sounds are TaCZ's own.

## Settings
| File in `config` | Setting | Meaning |
| --- | --- | --- |
| `stonesarsenal-common.toml` | `blankChance` | chance that a Mossberg 590 shell is a blank, 0 to 1. On a server, the server's setting counts |
| `stonesarsenal-client.toml` | `blowback` | push of the M250, 1 = normal, 0 = off |

These replace `mossberg590-common.toml` and `m250-client.toml`. If you changed a value there, set it again here.

## Build
- `guns/<gun>` holds the Python scripts that write a gun's models, textures, animations, stats, recipes and icons into the mod. `python3 guns/build_all.py` rebuilds all of them and checks that nothing refers to a missing file. Needs `pip install -r guns/requirements.txt`.
- `mod` is the Forge project. Put the TaCZ jar in `mod/libs` as `tacz-1.2.0.jar`, together with the libraries from its `META-INF/jarjar` that `mod/build.gradle` names, then run `sh gradlew build` there with Java 17. The mod is written to `mod/build/libs`.
- `mod/src/testmod` is a driver for checks inside a running game (`sh gradlew testmodJar`). It is not part of the released jar.

To add a gun, see [ADDING_A_GUN.md](ADDING_A_GUN.md).
