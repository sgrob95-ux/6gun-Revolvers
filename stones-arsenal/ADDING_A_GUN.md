# Adding a gun

Every new gun goes into this mod. There are no separate downloads any more.

1. **Make its folder.** Copy the closest existing one: `guns/mossberg-590` is the smallest, `guns/winchester-1887` has an akimbo pair, `guns/sig-m250` has attachments. Hand-written Lua goes in `src/assets/<namespace>/scripts` and `src/data/<namespace>/scripts` inside that folder.
2. **Pick a namespace** in its `build.py` (`NS`), one per gun, and keep it forever: guns in people's worlds are saved as `<namespace>:<gun>`. `sixgun`, `win1887`, `mossberg590` and `m250` are taken. `arsenal.start(NS)` empties and refills only that namespace, so guns cannot damage each other. Never edit files under `mod/src/main/resources/assets` or `data` by hand, because the next build overwrites them.
3. **Pick a free `sort` number.** It sets the place in the creative tab. Used so far: pistols 14 to 17, shotguns 20 to 22, machine guns 40 to 43. `guns/check.py` complains about a clash.
4. **Only if TaCZ cannot do it by itself, add Java:**
   - a package `stonesarsenal.<gun>` with a `setup()` method, called from `StonesArsenal`
   - settings as a new section in `ArsenalConfig`
   - mixins in `stonesarsenal.mixin.<gun>`, listed in `stonesarsenal.mixins.json`. Each one must first check that the gun is its own, so other guns stay as they are.
5. **Raise `mod_version`** in `mod/gradle.properties`, and set `DATE` in `guns/arsenal.py`.
6. **Build:** `python3 guns/build_all.py`, then `sh gradlew build` in `mod`.
7. **Test in the game**, the new gun and at least one old one.
8. **Release:** replace the jar and the zip in this folder, and update the gun table in `README.md` and the download link in the repository's main README.
