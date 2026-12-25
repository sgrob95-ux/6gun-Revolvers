package stonesarsenal.m202;

import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.event.common.EntityHurtByGunEvent;
import com.tacz.guns.api.event.common.GunFireEvent;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.config.common.AmmoConfig;
import com.tacz.guns.config.sync.SyncConfig;
import com.tacz.guns.entity.EntityKineticBullet;
import com.tacz.guns.resource.pojo.data.gun.ExplosionData;
import com.tacz.guns.util.EntityUtil;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Explosion;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.entity.PartEntity;
import net.minecraftforge.event.level.ExplosionEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;

import stonesarsenal.mixin.m202.RocketRadius;

import java.util.HashMap;
import java.util.Map;

/**
 * The explosion of the M202's rockets. TaCZ does the direct hit and breaks the blocks, but its own blast damage does not fit this gun:
 * a direct hit never gets all of it, targets keep their short protection from the rocket before, and with 500 damage
 * its knockback would throw everything out of sight, rockets in flight included.
 */
public final class M202 {
    /** Namespace of its resources. Guns in existing worlds are saved under this name, so it must stay. */
    public static final String ID = "m202";
    public static final ResourceLocation LAUNCHER = new ResourceLocation(ID, "m202");
    /** Which entity a rocket has hit, in its persistent data. */
    private static final String HIT = "stonesarsenal:direct_hit";
    /** Push next to the explosion, in blocks per tick. */
    private static final double PUSH = 1.1;

    private M202() {
    }

    public static void setup() {
        MinecraftForge.EVENT_BUS.register(M202.class);
    }

    @SubscribeEvent
    public static void onHit(EntityHurtByGunEvent.Pre event) {
        if (event.getLogicalSide().isServer() && LAUNCHER.equals(event.getGunId()) && event.getBullet() != null && event.getHurtEntity() != null) {
            event.getBullet().getPersistentData().putInt(HIT, core(event.getHurtEntity()).getId());
        }
    }

    @SubscribeEvent(priority = EventPriority.LOW)
    public static void onExplode(ExplosionEvent.Detonate event) {
        Explosion explosion = event.getExplosion();
        if (!(explosion.getDirectSourceEntity() instanceof EntityKineticBullet rocket) || !LAUNCHER.equals(rocket.getGunId())) {
            return;
        }
        ExplosionData data = TimelessAPI.getCommonGunIndex(LAUNCHER).map(index -> index.getBulletData().getExplosionData()).orElse(null);
        if (data == null) {
            return;
        }
        float full = (float) (data.getDamage() * SyncConfig.DAMAGE_BASE_MULTIPLIER.get());
        // the rocket's own, because the blaze warheads make it larger than the gun's data says
        float radius = ((RocketRadius) rocket).stonesarsenal$explosionRadius();
        int hit = rocket.getPersistentData().contains(HIT) ? rocket.getPersistentData().getInt(HIT) : -1;
        Vec3 center = explosion.getPosition();
        // seen from just in front of the wall that was hit, or that wall would shield everything
        Vec3 eye = center.subtract(rocket.getDeltaMovement().normalize().scale(0.1));

        // a dragon is in the list once for every part, but is only hurt once
        Map<Entity, Double> strength = new HashMap<>();
        for (Entity entity : event.getAffectedEntities()) {
            Entity core = core(entity);
            if (entity.ignoreExplosion() || EntityUtil.isBulletDamageIgnored(entity) || entity instanceof Projectile) {
                continue;
            }
            double s = core.getId() == hit ? 1 : 1 - distance(entity.getBoundingBox(), center) / radius;
            if (s > 0 && (core.getId() == hit || isExposed(rocket, eye, entity))) {
                strength.merge(core, s, Math::max);
            }
        }
        event.getAffectedEntities().clear();
        strength.forEach((entity, s) -> {
            entity.invulnerableTime = 0;
            entity.hurt(explosion.getDamageSource(), (float) (full * s));
            if (AmmoConfig.EXPLOSIVE_AMMO_KNOCK_BACK.get()) {
                push(explosion, entity, center, s);
            }
        });
    }

    private static void push(Explosion explosion, Entity entity, Vec3 center, double strength) {
        double resistance = entity instanceof LivingEntity living ? living.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.KNOCKBACK_RESISTANCE) : 0;
        Vec3 push = entity.getBoundingBox().getCenter().subtract(center).normalize().scale(PUSH * strength * (1 - Math.min(1, resistance)));
        if (entity instanceof Player player) {
            // players move themselves, TaCZ sends them this with the explosion
            if (!player.isSpectator() && !(player.isCreative() && player.getAbilities().flying)) {
                explosion.getHitPlayers().put(player, push);
            }
        } else {
            entity.setDeltaMovement(entity.getDeltaMovement().add(push));
        }
    }

    private static Entity core(Entity entity) {
        return entity instanceof PartEntity<?> part ? part.getParent() : entity;
    }

    private static double distance(AABB box, Vec3 p) {
        double x = Math.max(0, Math.max(box.minX - p.x, p.x - box.maxX));
        double y = Math.max(0, Math.max(box.minY - p.y, p.y - box.maxY));
        double z = Math.max(0, Math.max(box.minZ - p.z, p.z - box.maxZ));
        return Math.sqrt(x * x + y * y + z * z);
    }

    /** Is there a free line to the feet, the middle or the head? */
    private static boolean isExposed(Entity rocket, Vec3 eye, Entity entity) {
        AABB box = entity.getBoundingBox();
        for (double part : new double[]{0.5, 0.95, 0.05}) {
            Vec3 to = new Vec3((box.minX + box.maxX) / 2, box.minY + (box.maxY - box.minY) * part, (box.minZ + box.maxZ) / 2);
            if (rocket.level().clip(new ClipContext(eye, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, rocket)).getType() == HitResult.Type.MISS) {
                return true;
            }
        }
        return false;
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
