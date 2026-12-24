# Winchester 1887 for TaCZ

A cut-down Winchester Model 1887 lever-action shotgun, single or as an akimbo pair, for Timeless and Classics Zero 1.2 on Minecraft 1.20.1 (Forge).

## Install
Put `winchester-1887-1.2.0.zip`, still zipped, in the `tacz` folder inside the Minecraft folder and restart.

## How it works
- Five shells in the tube and one in the chamber, using TaCZ's own 12 gauge ammo.
- Firing from the hip spins the gun around its lever to chamber the next shell. While aiming, the lever is worked at the shoulder.
- Reloading opens the lever once, feeds shells one at a time through the open breech, and ends with a single spin that shuts the action and chambers a shell. Opening the lever throws out what is in the chamber: a spent shell flies off, a live one is caught and goes back in first. It can be cancelled, and the shell in hand still goes in.
- Inspecting with a loaded chamber flips the shell out, catches it, puts it back and twirls the gun.
- Crafted at the gun smith table from 32 iron, 10 logs, 4 gold and 4 lapis.

## Akimbo Winchester 1887s
- One item in one slot, a gun in each hand, twelve shells between them.
- The guns fire in turn, and each one spins itself ready while the other shoots. Flash, pellets and spent shells come from the gun that fired.
- To reload, one gun is lowered and that hand loads the other gun the same way as the single one. A spin shuts it and the hands trade places.
- Inspecting lowers the left gun. The right gun throws its shell, the free hand catches it and feeds it back, then both guns twirl. The shell flies under real gravity.
- Crafted from two single guns and 4 leather.
- In third person the arms are held level only with the Player Animator mod installed.

Sounds are TaCZ's own.

## Build
`source` holds the Python scripts that write the model, texture, animations, stats and icons. `python3 build.py` makes the zip, `python3 collide.py` lists where arms touch the gun, `python3 collide.py ak` does the same for the pair. Needs numpy and Pillow.
