# Adding a gun

Every new gun goes into this mod. There are no separate downloads any more.

1. **Make its folder.** Copy the closest existing one: `guns/mossberg-590` is the smallest, `guns/winchester-1887` has an akimbo pair, `guns/usp-match` is a pistol with a magazine and a moving slide, `guns/sig-m250` has attachments, `guns/m150` has a scope, a magazine attachment and its own ammo, `guns/m202` fires rockets that explode, `guns/swarm32` fires bursts and also works from the harness, `guns/modular-rifle` changes between three guns that share one model, `guns/ssiar` makes its own sounds and has a charged shot that is an entity of the mod. Hand-written Lua goes in `src/assets/<namespace>/scripts` and `src/data/<namespace>/scripts` inside that folder.
2. **Pick a namespace** in its `build.py` (`NS`), one per gun, and keep it forever: guns in people's worlds are saved as `<namespace>:<gun>`. `sixgun`, `win1887`, `mossberg590`, `m250`, `m150`, `m500`, `m202`, `modularrifle`, `burstgl`, `swarm32`, `uspmatch` and `ssiar` are taken. `arsenal.start(NS)` empties and refills only that namespace, so guns cannot damage each other. Never edit files under `mod/src/main/resources/assets` or `data` by hand, because the next build overwrites them.
3. **Pick a free `sort` number.** It sets the place in the creative tab. Used so far: pistols 14 to 18, shotguns 20 to 22, machine guns 40 to 43, sniper rifles 30 and 31, rocket launchers and other launchers 50 to 52, rifles 60 (the modular rifle's under-barrel modes use 61 and 62 in a type of their own) and 63. `guns/check.py` complains about a clash.
4. **Only if TaCZ cannot do it by itself, add Java:**
   - a package `stonesarsenal.<gun>` with a `setup()` method, called from `StonesArsenal`
   - settings as a new section in `ArsenalConfig`
   - mixins in `stonesarsenal.mixin.<gun>`, listed in `stonesarsenal.mixins.json`. Each one must first check that the gun is its own, so other guns stay as they are.
   - for a bipod there is nothing to write: call `BipodHandler.add` in `setup()`, name the leg bones like the M150 does, and handle `<namespace>_bipod_down` and `_up` in the state machine
   - something that holds the gun for the player, like the M500's tripod: let the entity the player rides implement `GunRest`, and handle `<namespace>_rest` in the state machine. See `Mount` and `MountEntity` in `stonesarsenal.m500`
   - to work together with another mod without needing it: see `stonesarsenal.m500`. `M500` loads `TripodCompat` only if that mod is installed, and that class calls the other mod by name, so its jar is not needed to build either
   - for rounds that explode: call `Blast.add(gunId, push)` in `setup()`. Then every round of a burst does its full blast damage and the push stays small
   - for a gun that also fights from the harness: implement `stonesarsenal.harness.HarnessWeapon`, see `SwarmLauncher` or `burstgl.Mortar`. Register it with `HarnessWeapons.add` in `setup()` and its looks with `HarnessClient.add` on the client, and add a line to `WEAPONS` in `guns/harness/build.py` for icon, recipe and names. Fire key, ammo, reload and display are done by the harness. Each weapon needs an icon number of its own: 2 is the Swarm-32 and 3 the mortar. A harness can carry two different weapons. `HarnessItem.mounts` gives the harness once for each of them, and the lower icon number gets the first fire key. `HarnessModel.State.shared` tells a model to make room for the other one
   - an item that is not a TaCZ gun, like the harness: package `stonesarsenal.harness` for the code, `guns/harness/build.py` for textures, models, recipes and names. It uses the mod's own namespace `stonesarsenal` and its own creative tab.
5. **Raise `mod_version`** in `mod/gradle.properties`, and set `DATE` in `guns/arsenal.py`.
6. **Build:** `python3 guns/build_all.py`, then `sh gradlew build` in `mod`.
7. **Test in the game**, only what was added or changed.
8. **Release:** replace the jar and the zip in this folder, and update the gun table in `README.md` and the download link in the repository's main README.
