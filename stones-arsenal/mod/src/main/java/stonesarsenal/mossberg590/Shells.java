package stonesarsenal.mossberg590;

import com.tacz.guns.api.entity.IGunOperator;
import com.tacz.guns.api.event.common.GunFireEvent;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.sound.SoundManager;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import stonesarsenal.ArsenalConfig;

import java.security.SecureRandom;

/**
 * Decides whether the shell in the chamber is live or a blank.
 * The shooter's game has to know the answer the instant the trigger is pulled, or every shot would lag. So the server gives each
 * chambered shell a random serial number that is synced with the gun, and the answer is hidden in a scrambled bit of it.
 * The number is always there and says nothing to anyone who looks at it.
 */
public final class Shells {
    private static final String SERIAL = "Mb590Shell";
    private static final int CLICK_DISTANCE = 16;
    /** Not the player's own random source: Minecraft draws from that at a steady pace, which made the shells follow patterns. */
    private static final SecureRandom RANDOM = new SecureRandom();

    private Shells() {
    }

    /** True if the chambered shell is a blank. A shell without a serial number counts as live on both sides. */
    public static boolean isBlank(ItemStack stack) {
        CompoundTag tag = stack.getTag();
        return tag != null && tag.contains(SERIAL, Tag.TAG_LONG) && isBlank(tag.getLong(SERIAL));
    }

    private static boolean isBlank(long serial) {
        long z = (serial ^ (serial >>> 30)) * 0xBF58476D1CE4E5B9L;
        z = (z ^ (z >>> 27)) * 0x94D049BB133111EBL;
        return ((z ^ (z >>> 31)) & 1L) == 1L;
    }

    private static void roll(ItemStack stack) {
        boolean blank = RANDOM.nextDouble() < ArsenalConfig.BLANK_CHANCE.get();
        long serial;
        do {
            serial = RANDOM.nextLong();
        } while (isBlank(serial) != blank);
        stack.getOrCreateTag().putLong(SERIAL, serial);
    }

    /** Every newly chambered shell gets its own roll, and an empty chamber keeps none. */
    @SubscribeEvent
    public static void onPlayerTick(TickEvent.PlayerTickEvent event) {
        if (event.phase != TickEvent.Phase.END || event.player.level().isClientSide) {
            return;
        }
        ItemStack stack = event.player.getMainHandItem();
        IGun gun = Mossberg590.gun(stack);
        if (gun == null) {
            return;
        }
        boolean rolled = stack.getOrCreateTag().contains(SERIAL, Tag.TAG_LONG);
        if (gun.hasBulletInBarrel(stack) && !rolled) {
            roll(stack);
        } else if (!gun.hasBulletInBarrel(stack) && rolled) {
            stack.removeTagKey(SERIAL);
        }
    }

    /** Server side of a shot. A blank is used up, but the shot is called off before it makes pellets, a bang or a flash. */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void onFire(GunFireEvent event) {
        ItemStack stack = event.getGunItemStack();
        IGun gun = Mossberg590.gun(stack);
        if (gun == null || event.getLogicalSide().isClient()) {
            return;
        }
        LivingEntity shooter = event.getShooter();
        if (!(shooter instanceof Player) && !stack.getOrCreateTag().contains(SERIAL, Tag.TAG_LONG)) {
            roll(stack);           // mobs with a gun have no shell rolled ahead of time
        }
        boolean blank = isBlank(stack);
        stack.removeTagKey(SERIAL);
        if (!blank) {
            return;
        }
        if (IGunOperator.fromLivingEntity(shooter).consumesAmmoOrNot()) {
            gun.setBulletInBarrel(stack, false);
        }
        SoundManager.sendSoundToNearby(shooter, CLICK_DISTANCE, gun.getGunId(stack), gun.getGunDisplayId(stack), SoundManager.DRY_FIRE_SOUND, 1.0F, 1.0F);
        event.setCanceled(true);
    }
}
