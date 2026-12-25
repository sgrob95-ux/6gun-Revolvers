# Mossberg 590 for TaCZ

A pump-action shotgun for Timeless and Classics Zero 1.2 on Minecraft 1.20.1 (Forge) where every shell is either live or a blank.

## Install
Put `mossberg-590-1.1.0.jar` in the `mods` folder, not the `tacz` folder, and restart. On a server, the server and every player need it.

If you used version 1.0.0, delete `mossberg-590-1.0.0.zip` from the `tacz` folder first. Guns you already have keep working.

## Live or blank
- Every shell is a separate 50/50 roll, made when it goes into the chamber.
- A live shell fires as normal. A blank only clicks: no bang, flash, kick, smoke or pellets. It is still used up, and the pump throws it out.
- Until you pull the trigger, nothing tells you which one is loaded. The ammo counter, the item, the reload and the inspect look the same for both.
- To change the odds, set `blankChance` in `config/mossberg590-common.toml` (0 = all live, 1 = all blanks). On a server, the server's setting counts.

The gun does carry a random serial number for the chambered shell, because the shooter's game has to know the result the instant the trigger is pulled. The answer is scrambled inside it, so looking at the item's data with commands does not show it either. Someone who writes their own code could work it out.

## How it works
- Eight shells in the tube and one in the chamber, using TaCZ's own 12 gauge ammo.
- The pump is racked after every shot, and that is what throws out the empty shell.
- Reloading with a shell in the chamber feeds the tube from below and throws nothing out. Reloading an empty gun racks it open, drops one shell in through the side, shuts it and then fills the tube.
- A cancelled reload finishes the shell in hand.
- Inspecting cracks the action open to show the shell in the chamber. They all look alike.
- Crafted at the gun smith table from 36 iron, 8 logs, 8 redstone and 8 lapis.

Sounds are TaCZ's own.

## Build
- `source/model`: Python scripts that write the model, texture, animations, stats and icons into the mod. Run `python3 build.py` there. `python3 collide.py` lists where arms touch the gun. Needs numpy and Pillow.
- `source/mod`: the Forge mod. Put the TaCZ jar in `source/mod/libs` as `tacz-1.2.0.jar`, together with the libraries from its `META-INF/jarjar` that `build.gradle` names, then run `./gradlew build` with Java 17.
