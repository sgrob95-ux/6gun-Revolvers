# Mossberg 590 for TaCZ

A pump-action shotgun for Timeless and Classics Zero 1.2 on Minecraft 1.20.1 (Forge) where every shell is either live or a blank.

## Install
Put `mossberg-590-1.0.0.zip`, still zipped, in the `tacz` folder inside the Minecraft folder and restart.

## Live or blank
- Every shot is a separate 50/50 roll.
- A blank goes off like a live shell, with the same bang, flash, kick and empty shell, but no pellets.
- The roll happens on the server at the moment the gun fires. Nothing about the next shell is stored on the gun or sent to the player, so the ammo counter, the item, the reload and the inspect cannot give it away.
- To change the odds, set `blank_chance` in `data/mossberg590/data/guns/mb590_data.json` (0 = all live, 1 = all blanks), or `BLANK` in `build.py`.

## How it works
- Eight shells in the tube and one in the chamber, using TaCZ's own 12 gauge ammo.
- The pump is racked after every shot, and that is what throws out the empty shell.
- Reloading with a shell in the chamber feeds the tube from below and throws nothing out. Reloading an empty gun racks it open, drops one shell in through the side, shuts it and then fills the tube.
- A cancelled reload finishes the shell in hand.
- Inspecting cracks the action open to show the shell in the chamber. They all look alike.
- Crafted at the gun smith table from 36 iron, 8 logs, 8 redstone and 8 lapis.

Sounds are TaCZ's own.

## Build
`source` holds the Python scripts that write the model, texture, animations, stats and icons. `python3 build.py` makes the zip, `python3 collide.py` lists where arms touch the gun. Needs numpy and Pillow.
