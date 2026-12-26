package stonesarsenal.m202;

import com.tacz.guns.api.event.common.GunFireEvent;
import com.tacz.guns.api.item.IGun;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import stonesarsenal.blast.Blast;

/** The M202. Its explosions are in stonesarsenal.blast.Blast. */
public final class M202 {
    /** Namespace of its resources. Guns in existing worlds are saved under this name, so it must stay. */
    public static final String ID = "m202";
    public static final ResourceLocation LAUNCHER = new ResourceLocation(ID, "m202");
    /** Push next to the explosion, in blocks per tick. */
    private static final double PUSH = 1.1;

    private M202() {
    }

    public static void setup() {
        Blast.add(LAUNCHER, PUSH);
        MinecraftForge.EVENT_BUS.register(M202.class);
    }

    /** Smoke out of the rear end. The shooter stands in front of it and does not see it in first person. */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onFire(GunFireEvent event) {
        LivingEntity shooter = event.getShooter();
        IGun gun = IGun.getIGunOrNull(event.getGunItemStack());
        if (event.isCanceled() || gun == null || !LAUNCHER.equals(gun.getGunId(event.getGunItemStack())) || !(shooter.level() instanceof ServerLevel level)) {
            return;
        }
        Vec3 look = shooter.getLookAngle();
        Vec3 side = Vec3.directionFromRotation(0, shooter.getYRot() + 90).scale(0.35);
        Vec3 rear = shooter.getEyePosition().add(side).subtract(look.scale(1.1)).subtract(0, 0.25, 0);
        for (int i = 0; i < 6; i++) {
            double speed = 0.15 + 0.09 * i;
            level.sendParticles(ParticleTypes.CLOUD, rear.x, rear.y, rear.z, 0, -look.x * speed, -look.y * speed, -look.z * speed, 1);
        }
        level.sendParticles(ParticleTypes.FLAME, rear.x, rear.y, rear.z, 3, 0.08, 0.08, 0.08, 0.02);
    }
}
