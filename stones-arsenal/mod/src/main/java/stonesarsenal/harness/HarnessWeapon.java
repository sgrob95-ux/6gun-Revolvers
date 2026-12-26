package stonesarsenal.harness;

import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

/**
 * A gun that fights from the harness instead of flying with it. Each press of the fire key runs one cycle: come up, fire a burst, go down, rest.
 * Holding the key repeats it. The harness keeps the gun, takes its rounds, reloads it and shows its ammo; the weapon says when and how it fires.
 * Register it with {@link HarnessWeapons#add} in the gun's setup(), and its looks with HarnessClient.add on the client.
 */
public interface HarnessWeapon {
    /** Short name in language keys (item.stonesarsenal.gun_harness.NAME), recipes and icons. */
    String name();

    /** Which picture the harness item shows with this gun. Every weapon needs a number of its own, from 2 to 99; 1 is the jetpack. Of two weapons on one harness, the lower number gets the first fire key. */
    int icon();

    boolean fits(ItemStack gun);

    /** A full gun for the creative tab. */
    ItemStack sample();

    int reloadTicks();

    /** Rounds per press of the key. */
    int burst();

    /** Ticks from one round of a burst to the next, at least 2. */
    int roundTicks();

    /** Ticks to come up before the first round, 0 for a weapon that does not move. */
    default int riseTicks() {
        return 0;
    }

    default int lowerTicks() {
        return 0;
    }

    /** Ticks it stays down after a burst before it can fire again. */
    int restTicks();

    /** Where round number shot (from 0) of a burst leaves, in the world. Both sides ask this. */
    Vec3 muzzle(Player player, int shot);

    /** Is there room to fire? Without it the weapon does not come up, and one that is up goes down again. */
    default boolean hasRoom(Player player) {
        Vec3 muzzle = this.muzzle(player, 0);
        return player.level().clip(new ClipContext(player.getEyePosition(), muzzle, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player)).getType() == HitResult.Type.MISS;
    }

    /** Why it cannot fire right now, in words for the player, or null when it can. The server asks before a burst and before every round of it. */
    @Nullable
    default Component refusal(Player player) {
        return this.hasRoom(player) ? null : Component.translatable("stonesarsenal.harness.no_room");
    }

    /** Server side: one round leaves. It is already taken out of the gun. */
    void fire(HarnessShot shot);
}
