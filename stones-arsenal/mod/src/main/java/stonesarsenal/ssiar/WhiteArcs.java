package stonesarsenal.ssiar;

import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/** A white charge does not even spare those around the shooter while it is held: its arcs jump off the rifle to anyone alive within a few blocks, friends too. */
public final class WhiteArcs {
    public static final double REACH = 9;
    private static final float DAMAGE = 40;
    private static final int EVERY = 5;

    private WhiteArcs() {
    }

    /** Whom the arcs go for right now. The renderer asks the same. */
    public static List<LivingEntity> targets(LivingEntity shooter) {
        Vec3 from = shooter.getEyePosition();
        return shooter.level().getEntitiesOfClass(LivingEntity.class, shooter.getBoundingBox().inflate(REACH), entity -> entity != shooter && entity.isAlive() && !entity.isSpectator()
                && !(entity instanceof ArmorStand) && !(entity instanceof Player player && player.isCreative()) && !entity.isPassengerOfSameVehicle(shooter)
                && entity.getBoundingBox().getCenter().distanceTo(from) < REACH + entity.getBbWidth() / 2 && shooter.hasLineOfSight(entity));
    }

    static void tick(ServerPlayer shooter) {
        if (shooter.tickCount % EVERY != 0) {
            return;
        }
        DamageSource source = new DamageSource(shooter.level().registryAccess().registryOrThrow(Registries.DAMAGE_TYPE).getHolderOrThrow(StormOrb.DAMAGE), shooter);
        for (LivingEntity target : targets(shooter)) {
            target.invulnerableTime = 0;
            target.hurt(source, DAMAGE);
        }
    }
}
