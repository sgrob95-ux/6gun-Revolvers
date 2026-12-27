package stonesarsenal.ssiar;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.living.LivingFallEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;

/** Whoever is thrown into the air by their own {@link Shockwave} takes no damage from that one fall. It is saved with the player, so leaving the game in the air is safe too. */
public final class SoftLanding {
    private static final String TAG = Ssiar.ID + "_soft_landing";
    /** Ticks after the throw in which nothing counts as a landing: until the player's game knows of it, it goes on telling the server that they are on the ground. */
    private static final int TAKE_OFF = 40;
    /** And after the landing, as the damage can come a little later than that. Counted below zero. */
    private static final int LANDED = 10;

    private SoftLanding() {
    }

    static void give(ServerPlayer player) {
        player.getPersistentData().putInt(TAG, TAKE_OFF);
    }

    @SubscribeEvent(priority = EventPriority.HIGH)
    public static void onFall(LivingFallEvent event) {
        if (event.getEntity() instanceof ServerPlayer player && player.getPersistentData().contains(TAG)) {
            event.setCanceled(true);
        }
    }

    /** Lasts until shortly after the feet are on something again, or in water. */
    @SubscribeEvent
    public static void onPlayerTick(TickEvent.PlayerTickEvent event) {
        if (event.phase != TickEvent.Phase.END || !(event.player instanceof ServerPlayer player)) {
            return;
        }
        CompoundTag data = player.getPersistentData();
        if (!data.contains(TAG)) {
            return;
        }
        int left = data.getInt(TAG);
        if (left > 0) {
            data.putInt(TAG, left - 1);
        } else if (left <= -LANDED) {
            data.remove(TAG);
        } else if (left < 0 || player.onGround() || player.isInWater() || player.onClimbable() || player.isPassenger() || player.getAbilities().flying) {
            data.putInt(TAG, left - 1);
        }
    }
}
