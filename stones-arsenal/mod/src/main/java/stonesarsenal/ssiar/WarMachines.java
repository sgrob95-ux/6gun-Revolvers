package stonesarsenal.ssiar;

import com.mojang.logging.LogUtils;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.registries.ForgeRegistries;
import org.slf4j.Logger;

/**
 * The great machines of "Ground Zero - Tripods Of Apocalypse" (mod id tripode), which normal damage cannot finish: the shield of a tripod keeps everything out,
 * and a colossus keeps its last bit of health whatever hits it. Here the shield is broken first, and the colossus gets damage that
 * goes through invulnerability, which that mod takes like a hit from its own Singularity Cannon. Both then collapse the way that mod has it.
 * <p>
 * This mod does not depend on the other one: nothing here names its classes.
 */
final class WarMachines {
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final ResourceLocation COLOSSUS = new ResourceLocation("tripode", "colosse"), TRIPOD = new ResourceLocation("tripode", "tripode");
    /** What a colossus is doing when it is collapsing. */
    private static final int COLLAPSE = 3;

    /** Armor does not help against the blast, but other mods may take a part of it. */
    private static final float STRENGTH = 10;

    private WarMachines() {
    }

    static boolean is(Entity entity) {
        ResourceLocation type = ForgeRegistries.ENTITY_TYPES.getKey(entity.getType());
        return COLOSSUS.equals(type) || TRIPOD.equals(type);
    }

    static void bringDown(ServerLevel level, StormOrb orb, LivingEntity machine) {
        // struck again on its way down, it would just be gone
        if (isFalling(machine)) {
            return;
        }
        if (isColossus(machine)) {
            finish(machine);
            return;
        }
        // once its shield is down, a tripod dies like anything else, and leaves its wreck
        try {
            Class.forName("com.dadjo.tripode.entity.Shield").getMethod("bringDown", ServerLevel.class, machine.getClass(), Vec3.class, Entity.class)
                    .invoke(null, level, machine, machine.getEyePosition(), orb.getOwner());
            orb.blast(level, machine, STRENGTH * (machine.getHealth() + machine.getAbsorptionAmount() + 1));
        } catch (ReflectiveOperationException | RuntimeException e) {
            unknown(e);
        }
        if (machine.isAlive() && !isFalling(machine)) {
            finish(machine);
        }
    }

    private static void finish(LivingEntity machine) {
        machine.invulnerableTime = 0;
        machine.hurt(machine.damageSources().genericKill(), Float.MAX_VALUE);
    }

    private static boolean isColossus(Entity entity) {
        return COLOSSUS.equals(ForgeRegistries.ENTITY_TYPES.getKey(entity.getType()));
    }

    private static boolean isFalling(LivingEntity machine) {
        try {
            if (isColossus(machine)) {
                return (int) machine.getClass().getMethod("act").invoke(machine) == COLLAPSE;
            }
            return (boolean) machine.getClass().getMethod("dying").invoke(machine);
        } catch (ReflectiveOperationException | RuntimeException e) {
            unknown(e);
            return false;
        }
    }

    private static void unknown(Exception e) {
        LOGGER.warn("This version of the tripod mod is not known to Stone's Arsenal, so its machines may vanish instead of collapsing", e);
    }
}
