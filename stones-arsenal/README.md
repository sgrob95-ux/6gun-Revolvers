# Stone's Arsenal

One mod with every gun in it, for Timeless and Classics Zero 1.2 on Minecraft 1.20.1 (Forge).

## Install
1. Remove the separate versions if you have them:
   - from the `tacz` folder: `sixgun-revolvers-….zip`, `winchester-1887-….zip` and `mossberg-590-1.0.0.zip`
   - from the `mods` folder: `sig-m250-….jar` and `mossberg-590-….jar`
2. Put `stones-arsenal-1.41.0.jar` in the `mods` folder, next to TaCZ, and restart.

To update from an older version, delete the old `stones-arsenal-….jar` first, so that only one is left in `mods`.

On a server, the server and every player need it. Guns, ammo and attachments you already have in a world keep working.

If an old jar is still in `mods`, the game stops on an error screen that names it. An old zip left in `tacz` does no harm, but it is not used.

## What is in it
In creative mode, the tab "Stone's Arsenal" has all of it: the guns, their attachments, the ammo, the harness, the tripod and the totem that calls [the boss](#boss-the-quartermaster). The guns are also still in TaCZ's own tabs.

| Gun | Akimbo pair | Notes |
| --- | --- | --- |
| Colt Peacemaker (.45 Colt) | yes | AUTO fans the hammer |
| Taurus Raging Bull (.44 Magnum) | yes | the pair can fire both at once on BURST |
| .600 Magnum Revolver | yes | five rounds; 85 damage, 170 to the head; dark red with a long barrel and a black grip with a light blue strap and gold spots; the pair can fire both at once on BURST |
| 2.500 Magnum Revolver (2.5 inch) | yes | five rounds; 600 damage, 1200 to the head; throws you back with every shot; the pair can fire both at once on BURST |
| USP Match (9 mm) | no | semi-automatic, 18 rounds; 30 damage, 48 to the head; the compensator is part of the barrel and halves the kick |
| Winchester Model 1887 (12 gauge) | yes | cocks and reloads with a spin |
| Mossberg 590 (12 gauge) | no | every shell is live or a blank, and a blank only clicks |
| SIG M250 Enhanced LMG (6.8x51mm) | yes | bipod on blocks or while crawling, overheats, pushes you back |
| SIG M250 (Creative) | yes | never overheats or pushes back, no recipe |
| MG3 (.308) | no | fully automatic, up to 1300 rounds a minute from a 120-round belt drum; bipod on blocks or while crawling, and it fits the M500's tripod; the hot barrel is changed for a new one |
| M150 Sniper Rifle (150 caliber) | no | one round, then reload, or 8 with the sideways magazine; bipod on blocks or while crawling; 200 damage, 500 to the head |
| M500 Anti-Tripod Rifle (500 caliber) | no | one shell, then a 5 second reload; bipod, and a tripod to set it up on; 1200 damage, 2400 to the head; brings down a Ground Zero tripod with two hits |
| Modular Rifle (.308) | no | semi-automatic, 20 rounds from the side; takes a shotgun or grenade launcher under the barrel, and a flashlight |
| XM29 OICW (5.56x45mm and 20 mm) | no | assault rifle, 30 rounds, with a 6-round grenade launcher above it; the grenades burst in the air at the range you lock; computer sight with thermal built in |
| SSIAR (pulse charges) | no | fully automatic energy rifle, 60 rounds; bipod on blocks or while crawling, and it fits the M500's tripod; hold B to charge up a storm orb that strikes everything it passes; cells for the ammo slot make it a shotgun, a sniper rifle or a lightning thrower, a drum holds 360 rounds, a grip makes the orbs charge faster and hit harder, and with every attachment on it a white charge digs a crater 1000 blocks across |
| M202 Quad Rocket Launcher (66 mm) | no | fully automatic, 8 rockets in four tubes; 1000 damage plus 500 from the explosion; breaks blocks |
| Swarm-32 Missile Launcher | no | 32 missiles, eight in every burst; also fires from the harness on your back; 90 damage plus 60 from the explosion per missile; keeps blocks whole unless you fit an attachment |
| BGL-3 Burst Grenade Launcher (40 mm) | no | bursts of 3, 12 rounds or 24 with the drum; also works as a mortar on the Gun Harness; does not break blocks |

Attachments for the M250: 5000-Round Twin Drums, 9999-Round Ammo Crate and Triple Barrel. The M250 also takes every other attachment.

### .600 Magnum Revolver
A big hunting revolver in the style of the Raging Bull .500 from Daffa's Arsenal. The model, the texture and the animations are our own, and Daffa's Arsenal is not needed.

- **Damage:** 85 up to 40 blocks, 65 up to 70 and 45 beyond, twice as much to the head. It ignores 70% of armor and goes through up to 4 targets in a row.
- **Shooting:** single shots, up to 75 a minute. The gun is thrown up hard, drops back, and the thumb cocks it for the next round.
- **Reload:** the cylinder swings out, the cases are thrown out and a loader puts five new rounds in at once. 3.45 seconds empty, 3.7 with rounds left.
- **Inspecting:** a look at the cylinder and both sides, or a twirl around the finger when it is empty.
- **Akimbo pair:** one in each hand, ten rounds. SEMI fires them in turn, up to 150 shots a minute, and BURST fires both at once. Every round does the same as from the single gun, but the pair is less accurate and slows you down a little. A reload takes 3.55 seconds. Made from two of the revolvers and a leather.
- It takes no attachments.
- Made at the gun smith table from 14 iron, 3 gold, a diamond and red dye. Twenty .600 Magnum rounds take 6 copper, an iron and a gunpowder at the ammo workbench.

### 2.500 Magnum Revolver
A revolver for a made-up round two and a half inches wide, half the caliber of the M500.

- **Damage:** 600 up to 48 blocks, 450 up to 80 and 300 beyond, twice as much to the head. It ignores armor and goes through up to 8 targets in a row.
- **Blocks:** every round breaks up to 10 blocks in a line and flies on, so it also hits what stands behind a wall. The blocks drop as items, except in creative mode. Bedrock stops it. The Quartermaster's rounds don't break blocks. You can change the number in the [settings](#settings).
- **Kick:** the gun flies up and every shot pushes you back, less while you sneak and not at all while you crawl. From the hip it misses a lot, so aim.
- **Shooting:** single shots, up to 70 a minute.
- **Reload:** the cylinder swings out, the five cases are thrown out and a loader puts five new rounds in at once. 4.2 seconds.
- **Akimbo pair:** one in each hand, ten rounds. SEMI fires them in turn, up to 130 shots a minute, and BURST fires both at once. Every round does the same as from the single gun, but the pair is less accurate, slows you down more and takes 4.9 seconds to reload. Made from two of the revolvers and a leather.
- It takes no attachments.
- Made at the gun smith table from 18 iron, 3 gold, 2 diamonds and a log. Five 2.500 Magnum rounds take 8 copper, 2 iron and 3 gunpowder at the ammo workbench.

### USP Match
- **Compensator:** the block in front of the slide is built in and always there, so there is no muzzle slot. Flash and smoke leave through its ports, and the pistol kicks up about half as much as TaCZ's M9A4.
- **Shooting:** semi-automatic, up to 450 rounds a minute, 30 damage up to 25 blocks, 24 up to 55 and 19 beyond, 1.6 times as much to the head.
- **Magazines:** 18 rounds of TaCZ's own 9mm, or 22, 26 and 30 with TaCZ's extended magazines for light weapons. The slide stays open after the last round. A reload takes 1.75 seconds, 2.05 when empty.
- It takes TaCZ's pistol sights.
- Made at the gun smith table from 7 iron and 1 gold.

### MG3
The German machine gun, with the belt drum on the left and a bipod that folds back under the barrel.

- **Firing:** fully automatic only, up to 1300 rounds a minute. 9 damage up to 50 blocks and less beyond, 1.5 times as much to the head, through up to 2 targets. TaCZ's own .308 rounds. From the hip it scatters a lot, so rest it on something.
- **Bipod:** built in. Lie down, or stand or crouch still behind a block that the legs can stand on. It then is four times as accurate and has about a fifth of the recoil.
- **Tripod:** right-click the [tripod of the M500](#m500-anti-tripod-rifle) with the MG3 in your hand. Its spread is ten times smaller there.
- **Barrel:** it gets hot and starts to glow. After 100 rounds without a pause it is too hot to go on, and it is pulled out and changed for a new one, which takes 3.7 seconds. Short bursts let it cool down by itself.
- **Reload:** 120 rounds, or 150, 200 and 300 with TaCZ's extended magazines. The cover goes up and a new drum is hung on. 4.65 seconds, or 6 when empty.
- It takes the M150's 1-48x Thermal Scope and TaCZ's scopes and sights.
- Made at the gun smith table from 36 iron, 4 gold, a diamond, 2 coal and a log.

### M150 Sniper Rifle
- **Bipod:** built in. Lie down, or stand or crouch still behind a block that the legs can stand on. It then is three times as accurate (200% more), kicks less and does not push you back.
- **1-48x Thermal Scope:** an attachment that also fits the M500 and the Modular Rifle. 1x, 2x, 4x, 8x, 16x, 20x, 32x and 48x. While aiming, the mouse wheel zooms in and out, and TaCZ's zoom key (V) goes to the next step. N switches thermal on and off, which can be changed under Controls. The lens shows the distance in blocks, the zoom and the mode.
- **Sideways Magazine:** an attachment that sticks out of the left side and holds 8 rounds. The bolt is worked by itself after every shot, about 37 shots a minute, and you can keep aiming meanwhile. Reloading changes the whole magazine. Without it the rifle takes one round at a time as before.
- Mobs stay visible through the scope beyond the usual 65 blocks. Minecraft itself only sends monsters to the player up to about 128 blocks away.
- The rifle is made at the gun smith table, the scope and the magazine at the attachment workbench and the 150 caliber rounds at the ammo workbench.

### M500 Anti-Tripod Rifle
A rifle for five-inch shells, made to bring down the tripods of the mod "Ground Zero - Tripods Of Apocalypse". That mod is **not needed**: without it, this is a normal gun.

- **Against a tripod:** the first hit bursts its shield and does half damage, 600 of its 1000 health. The second hit kills it. The shield stays down for 25 to 30 seconds, and a reload takes about 5. Hits on the legs count too. No other gun in this mod gets through the shield.
- **One shot instead of two:** set `shieldLoss` to 0, see [Settings](#settings).
- **The Colossus** can be hurt, but only that mod's own Singularity Cannon finishes it, as its maker intended. That and the [SSIAR](#ssiar), with an overcharged shot with the Surge Grip or a white one.
- **Against everything else:** 1200 damage, 2400 to the head, through any armor and through up to 20 targets in a row.
- **Tripod:** an item of its own, made at a normal crafting table from an iron block above 5 iron ingots (three in the middle row, two in the corners below). It is in the creative tab "Stone's Arsenal". It takes a tripod to kill a tripod.
  - Sneak and right-click the floor to set it up.
  - Right-click it with the M500, the [SSIAR](#ssiar) or the [MG3](#mg3) in your hand to stand behind it. You turn around it in a full circle, aim, fire and reload as usual. The spread is ten times smaller, there is little recoil and nothing pushes you back.
  - Sneak to step away. The rifle stays on the tripod, loaded as it was. Right-click with an empty hand, or with a free place in your hotbar, to get behind it again.
  - Sneak and right-click it to take the rifle off, and once more to pick up the tripod.
  - Enough damage breaks it, and both drop. If you die behind it, the rifle drops with your other things.
- **Bipod:** built in and works like the M150's. Without it or the tripod the rifle pushes you back. Firing from the hip misses a lot, so aim.
- It takes the M150's 1-48x Thermal Scope and TaCZ's scopes and sights.
- The rifle is made at the gun smith table from 64 iron, 12 gold, 4 diamonds and 3 leather. Two 500 Caliber shells take 16 copper, 8 iron and 8 gunpowder at the ammo workbench.

Made for Ground Zero 0.6.3. If another version of it changes how its shield works, the rifle stays a normal gun and the game's log says so.

### Modular Rifle
Green and grey, with the magazine and a handle sticking out to the left. Both are part of the rifle. Everything else is an attachment:

| Place | Fits |
| --- | --- |
| On top | the M150's 1-48x Thermal Scope, and TaCZ's scopes and sights |
| Front | Modular Suppressor, and TaCZ's suppressors and muzzle brakes for rifles |
| Right side | TaCZ's lasers |
| Below the grips | Modular Flashlight |
| Under the barrel | Under-Barrel Shotgun or Under-Barrel Grenade Launcher. The front of the rifle gets longer for them |

- **Under-barrel weapons:** press B to change between the rifle and the weapon below it. Then the trigger, R and the ammo counter belong to that weapon. The shotgun holds four 12 gauge shells, the launcher one 40 mm grenade, both TaCZ's own ammo. Each part remembers what is loaded in it. Taking the weapon off gives you its rounds back.
- **Flashlight:** press J to turn it on and off. It lights up the world where you point it, up to 40 blocks away, and players nearby who have the mod see that too. The light is only for the eyes: it does not keep monsters from spawning.
- B and J can be changed under Controls.
- The rifle is made at the gun smith table, its attachments at the attachment workbench. In TaCZ's lists the flashlight is under stocks and the under-barrel weapons are under grips.

### XM29 OICW
The prototype of the 1990s that joins an assault rifle and a 20 mm airburst launcher in one gun. Press B to change between the two. The trigger, R and the ammo counter then belong to that one, and each remembers what is loaded in it.

- **Rifle:** automatic, bursts of 2 or single shots, 850 rounds a minute, 30 rounds of TaCZ's 5.56x45mm. 7.5 damage up to 40 blocks and less beyond, 1.5 times as much to the head.
- **Grenade launcher:** semi-automatic, 6 rounds from the magazine in the stock, 95 a minute. 12 damage for a direct hit and up to 45 from the explosion, which reaches 5 blocks. It leaves blocks whole but hurts you too.
- **Airburst:** press J to lock the distance to what you look at, from 8 to 300 blocks. From then on every grenade bursts in the air at that distance, or earlier if it hits something. To get somebody behind a wall, lock the wall and aim just over it. While you aim, the mouse wheel moves the burst nearer or farther. J once more goes back to bursting on impact.
- **Sight:** built in, 3x, with the distance in blocks. N switches thermal on and off. While you aim, the launcher allows for the drop of the grenade, so it goes where the cross points.
- **Attachments:** TaCZ's suppressors and muzzle brakes for rifles and the Modular Suppressor on the rifle's barrel, and TaCZ's lasers.
- **Reloads:** 2.2 seconds for the rifle, 2.8 when empty. 2.7 and 3.4 for the launcher.
- B, J and N can be changed under Controls.
- The gun is made at the gun smith table from 24 iron, 3 gold, a diamond, 4 copper and 2 green dye. 12 20mm Airburst Grenades take 3 copper, 1 iron and 2 gunpowder at the ammo workbench.

### SSIAR
Stone's Standard Issue Automatic Rifle, an energy rifle of our own design with its own model, animations and sounds.

- **Automatic fire:** up to 1050 rounds a minute, 9 damage up to 40 blocks and less beyond, 1.5 times as much to the head. The rounds do not drop.
- **Bursts:** the fire mode key goes from automatic to single shots and then to bursts of 7 rounds, all within a third of a second, up to two bursts a second. With a cell in the ammo slot there are only the first two.
- **Charged shot:** hold B and let go to launch a storm orb. It is ready after 0.8 seconds and grows for 3 more while you hold on; a chime tells when it is full, and you can keep holding it. A tap launches the smallest one. Any size takes 10 of the 60 rounds, so a full cell is good for six.
  - It flies slowly, up to 300 blocks in 31 seconds. On its way, lightning strikes up to 40 monsters or players within 20 blocks, 12 damage four times a second. With a full charge it is 40 damage eight times a second.
  - It bursts at the first thing it touches: 80 damage there, less for others up to 17.5 blocks away, or 28 with a full charge. It breaks all glass in that range except tinted glass.
  - It never hurts you, your pets or your team unless it is overcharged, and it leaves all other blocks whole. The burst does hurt animals and villagers.
  - **Overcharge:** hold a full charge for 4 more seconds and it turns red and twice as large. The rifle pulses red, a buzzer sounds and small arcs crackle off it.
    - It flies six times as fast as an uncharged orb, 300 blocks in 5 seconds. Its lightning does 40 damage 24 times a second and goes for everything alive: animals, villagers, your pets and your friends too.
    - It explodes with a radius of 700 blocks and kills everything alive in it except [the Quartermaster](#boss-the-quartermaster): 9000 damage in the middle, less farther out but always enough. Walls, armor, effects and totems do not help. It also breaks all glass that far, except tinted glass. A shockwave runs out to 1300 blocks in every direction, seen as a red shell with lightning on it that grows from the blast, and throws everything alive about 40 blocks into the air and, starting as fast as the shockwave itself, 90 blocks back. The screen shakes hard as it passes; `screenShake` in `config/stonesarsenal-client.toml` sets how hard, 0 turns it off. After that no mobs spawn within those 1300 blocks for 10 minutes of playing, not even from spawners or in caves. Spawn eggs, commands, breeding, raids and players respawning still work.
    - Only you and what you ride are spared. The shockwave throws you into the air as well, unless you are flying, but you land without fall damage. All blocks but glass stay whole.
    - Most of that land is too far away for the game to run it. It is hit all the same: when somebody gets there later, whatever lived there within 700 blocks is gone and the glass is broken.
  - Changing to another item or opening a screen while you hold it calls it off, and no rounds are lost.
- B can be changed under Controls. The modular rifle uses the same key for its under-barrel weapon. Each only reacts to its own gun, so they do not get in each other's way.
- The counter at the rear shows the rounds that are left. A reload takes 2.05 seconds, 2.5 when empty.
- **Cells:** attachments for the ammo slot that turn it into another weapon. The charged shot works with all of them.
  - **Scatter Cell**, a shotgun: ten pulses per shot, 80 damage together up to 10 blocks and less beyond, 162 shots a minute, 4 rounds each.
  - **Lance Cell**, a sniper rifle: 140 damage up to 200 blocks, 2.5 times as much to the head, goes through up to 4 targets, 144 shots a minute, 6 rounds each.
  - **Lightning Thrower Cell**, 120 rounds, ten a second: a stream of lightning that goes through everything alive within 42 blocks, 8 damage with every round, and slows it down. The floor does not end it. Every shot at the floor sends out a wave of arcs that jump off it and land again farther on, ten times over about 44 blocks, 10 damage per wave. Aimed flat they run ahead of you, straight down they spread all around. They climb walls and steps. It never hurts you, your pets or your team.
- **Pulse Drum:** also for the ammo slot, a big drum magazine. The rifle stays as it is but holds 360 rounds instead of 60. A reload takes just as long.
- **Gyro Stock:** an attachment for the stock slot. No recoil, and next to no spread even from the hip, but you move 30% slower. The Scatter Cell still spreads with it, less than half as much.
- **Guidance Laser:** an attachment for the laser slot. Storm orbs keep steering to where you point until they burst, for as long as you hold the rifle. They even turn around. An overcharged one is so fast that it makes wide turns, about 20 blocks in radius.
- **Surge Grip:** an attachment for the grip slot, mostly for charged shots.
  - Whatever is in the ammo slot holds five times as many rounds: 300 instead of 60, 600 with the Lightning Thrower Cell and 1800 with the Pulse Drum. A reload fills it as far as your Pulse Charges go. Take the grip off and what no longer fits goes back to your inventory, or to the ground if that is full.
  - A tap launches a small one at once. Held, they charge 5.6 times as fast: full after 0.7 seconds and red after 1.4.
  - Damage, radius and speed are doubled. Lightning does 24 to 80 damage within 40 blocks, and the burst 160 damage and reaches 35 blocks, or 56 with a full charge.
  - An overcharged one does 18000 damage in the middle and kills everything within 1400 blocks. The fireball swells to 864 blocks instead of 72, and red lightning jumps off it. The shockwave runs out to 5000 blocks at twice the speed and does 5000 damage to every mob it reaches, pets, villagers and farm animals too. With the mod "Ground Zero - Tripods Of Apocalypse" it also brings down every tripod, shield or not, and every Colossus. It throws everything about 80 blocks into the air and 180 blocks back, other players as well, and shakes the screen twice as hard. Nothing spawns within those 5000 blocks for 10 minutes. As without the grip, land that is not loaded is hit all the same when somebody gets there. While you hold it, it goes slowly from red to dark red, back and on to light red.
  - A charged shot costs 1 round instead of 10.
  - Every orb flies up to 3000 blocks. Over land that has never been visited it has to wait for the game to make it, so it is slower there.
- **Storm Scope:** an attachment for the scope slot, made for this rifle only. 1, 2, 4, 5, 6, 8, 10, 12, 16, 20, 24, 28, 34, 56, 64, 72, 78, 82 and 96x. The mouse wheel zooms while aiming, V goes to the next step and N switches thermal on and off, as with the M150's scope. The lens shows the distance, the zoom, the mode, the rounds left and what the fire control is doing.
  - **Lock on:** aim at something alive and press J. Orange corners mark it, and bullets and storm orbs go to where it will be when they arrive, as long as the crosshair is within 5 degrees of it. J on something else changes the lock, J away from everything lets go of it.
  - **Set the distance:** with nothing alive near the crosshair, J takes the distance you look at, from 8 to 1000 blocks. Storm orbs then burst there by themselves, in the air too. The mouse wheel moves it by a tenth while you sneak, and J clears it.
  - J can be changed under Controls. The game only sends mobs to you up to about 128 blocks away, so beyond that there is nothing to see or lock.
- **Quiet Storm:** an attachment for the muzzle, made for this rifle only.
  - It silences the shots, so they carry 48 blocks less far.
  - It halves the time that charges take, on top of the Surge Grip: with both they charge 11.2 times as fast.
  - **White charge:** it takes a rifle with everything on it: the Storm Scope, Quiet Storm, Gyro Stock, Guidance Laser and Surge Grip, and the Lightning Thrower Cell in the ammo slot. Then keep holding a red charge for 1.8 more seconds and it turns glaring white. With any of them missing, or another cell or scope, it stays red. An air raid siren and synth music start and the buzzer gets louder. It costs no more rounds than any other charge.
    - While you hold it, white arcs jump off the rifle and hit anyone alive within 9 blocks who is not behind a wall, 40 damage four times a second. That includes your friends and pets, but not you.
    - It is ten times a red charge with the grip: speed, lightning damage and reach, 180000 damage in the middle, everything dead within 14000 blocks, a shockwave out to 50000 blocks that throws everything about 800 blocks up, and no spawns there for 100 minutes. Only the screen shake (twice as hard, three times as long), the throw to the side (about 270 blocks) and the range of the orb (3000 blocks) stay below ten times.
    - It brings down the tripods and Colossi of "Ground Zero - Tripods Of Apocalypse" as well.
    - **Crater:** it digs a crater 1000 blocks across, down to the bottom of the world, with everything built there. **That is permanent, so make a backup of the world first.** Land that is not loaded is dug when somebody gets there. Bedrock stays. In a flat world the crater is only as deep as the ground. `whiteCrater` in `config/stonesarsenal-common.toml` turns it off.
    - As with the red one, you and what you ride are spared, and you land without fall damage.
- **Bipod:** built in and works like the M150's: lie down, or stand or crouch still behind a block that the legs can stand on. It then is three times as accurate and has about a third of the recoil. It takes no attachment slot, and charged shots work with it.
- **On a tripod:** it fits the [M500's tripod](#m500-anti-tripod-rifle), with a tenth of the spread and little recoil.
- It also takes TaCZ's scopes and sights and the M150's 1-48x Thermal Scope.
- The Pulse Drum is made at the attachment workbench from 8 iron and 16 copper, the Storm Scope from 6 iron, 8 copper, a diamond, 2 glass and a compass, the Quiet Storm from 6 iron, 12 copper, a diamond and a lightning rod.
- The cells, the stock and the laser are made at the attachment workbench from copper, iron, diamonds, lightning rods or a compass.
- The rifle is made at the gun smith table from 12 iron, 14 copper, a diamond and a lightning rod. 60 Pulse Charges take 3 copper at the ammo workbench.

### M202 Quad Rocket Launcher
- **Firing:** 8 rockets, two behind each other in each of the four tubes. Hold the trigger and all of them are gone in 2 seconds. The fire mode key switches to single shots.
- **Damage:** 1000 for the rocket that hits, whatever armor the target wears, and 500 from the explosion on top. The explosion also hurts everything within 6 blocks, less the farther away it is. Armor helps against that part.
- **Blocks:** the explosion breaks them, a bit more than TNT does. To keep blocks whole, set `ExplosiveAmmoDestroysBlock` to `false` in TaCZ's `tacz-common.toml`. That counts for TaCZ's own rockets as well.
- **Blaze Warheads:** an attachment for the ammo slot, made from 4 TNT and 12 coal at the attachment workbench. Its explosions reach four times as far, 24 blocks instead of 6. The damage stays the same.
- **Keep your distance.** Your own explosion hurts you too, and up close it kills.
- **Reload:** the whole pack of rockets is pulled out at the rear and a new one pushed in, 4.3 seconds. Rockets that were still in it are kept.
- It takes TaCZ's scopes and sights, on the rail on its left. The launcher is made at the gun smith table, the 66mm Rockets at the ammo workbench.

### Swarm-32 Missile Launcher
- **Firing:** every pull of the trigger sends 8 missiles in less than a second. 32 missiles make four bursts, and a reload takes 4.3 seconds.
- **Flight:** the missiles fly straight and do not drop.
- **Damage:** 90 for the missile that hits and up to 60 from its explosion, which reaches 3.5 blocks. Your own explosions hurt you too.
- **Blocks:** its explosions leave them whole.
- **Swarm Seeker:** an attachment for the laser slot. The missiles home in on the target closest to your crosshair, monsters and players first, up to 128 blocks away. If one missile group is more than a target needs, the rest look for other targets near it.
- **Breaching Warheads:** an attachment for the ammo slot. The explosions break blocks and reach 30% further. TaCZ's setting `ExplosiveAmmoDestroysBlock` has to be on for it, which it is unless you changed it.
- **On the harness:** put the Gun Harness and the launcher in a crafting grid together and wear it. The launcher keeps its attachments and missiles, and both attachments work there as well.
  - Press X, or hold it to keep firing, whatever you have in your hand. The launcher comes up, fires its 8 missiles over your head at what you look at, and goes down again. It stays down for 2 seconds before it can come up for the next burst.
  - R reloads it from your inventory while there is no gun in your hand.
  - It needs room above your head.
  - X can be changed under Controls. Put the harness in a crafting grid alone to get the launcher back.
- The launcher is made at the gun smith table, its attachments at the attachment workbench and 32 Micro Missiles at a time at the ammo workbench.

### BGL-3 Burst Grenade Launcher
- **In the hands:** every pull of the trigger fires 3 grenades, hold it for more bursts. The fire mode key switches to single shots.
- **Magazines:** 12 grenades, or 24 with the Grenade Drum, an attachment for the magazine slot. It uses TaCZ's own 40mm grenades. A reload takes 2.8 seconds, 3.6 when empty.
- **Damage:** each grenade does 10 where it hits and 50 at the center of its explosion, less the farther away something is, up to 6 blocks. All three of a burst count. The explosions do not break blocks, but they hurt you too.
- It takes TaCZ's scopes and sights.
- The launcher is made at the gun smith table from 24 iron, 3 gold and a diamond, the drum at the attachment workbench from 12 iron and 2 gold.

**As a mortar:** put the launcher and a Gun Harness together at a crafting table and wear it.

- Look at a target and press **X** (can be changed under Controls), or hold it for more bursts. Your hands stay free for another gun. The 3 grenades climb about 50 blocks and come down on that spot from above after 2.7 seconds.
- They go where the target was when you fired. Something that runs has time to get away.
- The range is 128 blocks, or less if the simulation distance is set below 9 chunks. The sky above you has to be open, and there has to be something to aim at. If not, a message says so and no round is wasted.
- R reloads with no gun in your hand, from the 40mm grenades in your inventory. The drum works here too.
- Alone in the crafting grid, the harness gives the launcher back.

### Both launchers on one harness
Put a harness that already carries the Swarm-32 or the BGL-3 in a crafting grid with the other one. It does not matter which was first.

- **X** fires the missiles and **Y** the mortar, also both at the same time. A harness with only one launcher fires it with X, whichever it is. Both keys can be changed under Controls.
- Each launcher keeps its own ammo, attachments and pause between bursts, and the corner of the screen shows both.
- R reloads both side by side, with no gun in your hand.
- Alone in the crafting grid, the harness first gives the BGL-3 back, then the Swarm-32.

### Gun Harness
A harness for the chest slot. It carries the [Swarm-32](#swarm-32-missile-launcher), the [BGL-3](#bgl-3-burst-grenade-launcher) or [both of them](#both-launchers-on-one-harness). It is made at a normal crafting table from 4 leather in the corners, 2 iron ingots left and right and a chain in the middle. It gives no armor.

**The gun-jetpack is gone since 1.12.0.** If you still have one, take it into your inventory: the harness, the M250s with their attachments and rounds, and the elytra come back as separate items.

Third-person arms of the akimbo pairs need the optional Player Animator mod. The sounds are TaCZ's own, except those of the SSIAR.

## Boss: The Quartermaster
He carries every gun of this mod and fights you with all of them.

**Calling him:** make a **Netherite Totem** at a normal crafting table: a diamond block in the middle of the top row as its head, three netherite ingots across the middle row and one below the middle. Right-click the ground with it, somewhere with open sky. He does not come on peaceful difficulty, or while another one is within 160 blocks. He needs a few seconds to go through all of his guns before he starts, and takes no damage until then.

- **Guns:** he scrolls to one that suits the distance to you: shotguns up close, then revolvers, the USP Match, the M250s, the MG3, the modular rifle and the SSIAR, and the M202, the M150 and the M500 from far away. He keeps moving nearer and farther away, so all of them come up. The bar at the top of the screen names the gun and the attachment he has just changed.
- **Attachments:** he changes them in the middle of the fight: sights, muzzles, grips, magazines, the under-barrel weapons, and the cells of the SSIAR. The launchers on his back change theirs as well.
- **On his back** he wears the Gun Harness with the Swarm-32 and the mortar, and fires them while he shoots. An orange ring on the ground shows where the mortar comes down. Hiding behind a wall makes him use it more.
- **Red line and a beep:** he takes aim with a sniper rifle, the M202 or an M250. The line stops following you just before the shot, so step aside then.
- **Storm orbs:** he launches small blue ones with the SSIAR, never a red or white one.
- **Three phases:** he has 1000 health. At two thirds and at one third he stops to refit for two seconds, takes no damage meanwhile and then fires missiles and mortar at once. He gets faster each time.
- **What hurts him:** all guns do, at a quarter of their damage, and never more than 45 health in a second. A red overcharge takes 250, a quarter of his health, and throws him into the air. So it takes several to finish him, not one.
- **What he does to you:** no single hit kills a player with full health. Netherite armor and golden apples are a good idea all the same.
- **The world stays whole:** his weapons break no blocks and no glass and start no fires.
- **Reward:** the gun he holds as he falls, with every attachment on it, and 500 experience points.
- If nobody alive has been near him for two minutes, he leaves and drops the totem, so you can try again. He waits as long as that part of the world is not loaded.
- [Settings](#settings) make him stronger or weaker.

## Compass and attachment workbench without redstone
The seeker of the Swarm-32, the scopes of the M150 and the SSIAR and the SSIAR's laser are made with a compass. Besides Minecraft's own recipe, a compass can be made at a normal crafting table from a stick in the middle and 4 iron ingots above, below, left and right of it.

TaCZ's attachment workbench can also be made with a normal torch in place of the redstone torch: glass, torch, glass in the top row, glass left and right in the middle row, and iron ingot, chest, iron ingot in the bottom row.

## Settings
| File in `config` | Setting | Meaning |
| --- | --- | --- |
| `stonesarsenal-common.toml` | `blankChance` | chance that a Mossberg 590 shell is a blank, 0 to 1. On a server, the server's setting counts |
| `stonesarsenal-common.toml` | `shieldLoss` | part of the M500's damage that a tripod's shield takes away as it bursts. 0.5 = two shots per tripod, 0 = one shot. On a server, the server's setting counts |
| `stonesarsenal-common.toml` | `blocksPerRound` | how many blocks in a line a round of the 2.500 Magnum breaks, 0 to 100. 0 = none. On a server, the server's setting counts |
| `stonesarsenal-common.toml` | `bossDamage` | damage the Quartermaster does, 1 = normal, 2 = twice as much, 0 = none. On a server, the server's setting counts |
| `stonesarsenal-common.toml` | `bossToughness` | how much the Quartermaster can take, 1 = normal, 2 = twice as much. On a server, the server's setting counts |
| `stonesarsenal-common.toml` | `whiteCrater` | whether the SSIAR's white charge digs its crater, true or false. On a server, the server's setting counts |
| `stonesarsenal-client.toml` | `blowback` | push of the M250, 1 = normal, 0 = off |
| `stonesarsenal-client.toml` | `screenShake` | screen shake of the SSIAR's red and white blasts, 1 = normal, 0 = off |

These replace `mossberg590-common.toml` and `m250-client.toml`. If you changed a value there, set it again here.

## Build
- `guns/<gun>` holds the Python scripts that write a gun's models, textures, animations, stats, recipes and icons into the mod. `python3 guns/build_all.py` rebuilds all of them and checks that nothing refers to a missing file. Needs `pip install -r guns/requirements.txt`.
- `mod` is the Forge project. Put the TaCZ jar in `mod/libs` as `tacz-1.2.0.jar`, together with the libraries from its `META-INF/jarjar` that `mod/build.gradle` names, then run `sh gradlew build` there with Java 17. The mod is written to `mod/build/libs`.
- `mod/src/testmod` is a driver for checks inside a running game (`sh gradlew testmodJar`). It is not part of the released jar.

To add a gun, see [ADDING_A_GUN.md](ADDING_A_GUN.md).
