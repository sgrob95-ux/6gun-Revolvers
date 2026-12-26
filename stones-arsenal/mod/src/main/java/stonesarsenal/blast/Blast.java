package stonesarsenal.blast;

import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.event.common.EntityHurtByGunEvent;
import com.tacz.guns.config.common.AmmoConfig;
import com.tacz.guns.config.sync.SyncConfig;
import com.tacz.guns.entity.EntityKineticBullet;
import com.tacz.guns.resource.pojo.data.gun.ExplosionData;
import com.tacz.guns.util.EntityUtil;
import net.minecraft.resources.ResourceLocation;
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
 * The explosions of our own rockets, missiles and grenades. TaCZ does the direct hit and breaks the blocks, but its own blast damage does not fit them:
 * a direct hit never gets all of it, targets keep their short protection from the round before, so of a burst only the first would count,
 * and with much damage its knockback would throw everything out of sight, rockets in flight included.
 */
public final class Blast {
    /** Which entity a round has hit, in its persistent data. */
    private static final String HIT = "stonesarsenal:direct_hit";
    /** Push next to the explosion in blocks per tick, by gun. */
    private static final Map<ResourceLocation, Double> GUNS = new HashMap<>();

    private Blast() {
    }

    public static void setup() {
        MinecraftForge.EVENT_BUS.register(Blast.class);
    }

    /** From now on this gun's explosions are handled here. Their damage and radius are the ones in the gun's data. */
    public static void add(ResourceLocation gun, double push) {
        GUNS.put(gun, push);
    }

    public static boolean isOurs(ResourceLocation gun) {
        return GUNS.containsKey(gun);
    }

    @SubscribeEvent
    public static void onHit(EntityHurtByGunEvent.Pre event) {
        if (event.getLogicalSide().isServer() && isOurs(event.getGunId()) && event.getBullet() != null && event.getHurtEntity() != null) {
            event.getBullet().getPersistentData().putInt(HIT, core(event.getHurtEntity()).getId());
        }
    }

    @SubscribeEvent(priority = EventPriority.LOW)
    public static void onExplode(ExplosionEvent.Detonate event) {
        Explosion explosion = event.getExplosion();
        if (!(explosion.getDirectSourceEntity() instanceof EntityKineticBullet rocket) || !isOurs(rocket.getGunId())) {
            return;
        }
        ExplosionData data = TimelessAPI.getCommonGunIndex(rocket.getGunId()).map(index -> index.getBulletData().getExplosionData()).orElse(null);
        if (data == null) {
            return;
        }
        float full = (float) (data.getDamage() * SyncConfig.DAMAGE_BASE_MULTIPLIER.get());
        // the rocket's own, because an attachment like the blaze warheads can make it larger than the gun's data says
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
                push(explosion, entity, center, s * GUNS.get(rocket.getGunId()));
            }
        });
    }

    private static void push(Explosion explosion, Entity entity, Vec3 center, double strength) {
        double resistance = entity instanceof LivingEntity living ? living.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.KNOCKBACK_RESISTANCE) : 0;
        Vec3 push = entity.getBoundingBox().getCenter().subtract(center).normalize().scale(strength * (1 - Math.min(1, resistance)));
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
}
