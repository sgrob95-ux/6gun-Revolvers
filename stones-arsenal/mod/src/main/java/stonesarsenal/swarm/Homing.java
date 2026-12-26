package stonesarsenal.swarm;

import com.tacz.guns.entity.EntityKineticBullet;
import com.tacz.guns.util.HitboxHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.HashMap;
import java.util.Map;
import java.util.function.Predicate;

/** Missiles that turn towards a target. All of it happens on the server, which tells the players' games every new direction. */
public final class Homing {
    private static final String TARGET = "stonesarsenal:homing_target";
    /** Degrees around the crosshair in which a target is found, and how far away it may be. */
    private static final double LOCK_ANGLE = 20;
    private static final double LOCK_RANGE = 128;
    /** The same for a missile in flight that has lost its target. */
    private static final double SEEK_ANGLE = 50;
    private static final double SEEK_RANGE = 48;
    /** An animal has to be this much closer to the crosshair than a monster to be chosen. */
    private static final double PEACEFUL_PENALTY = 14;
    /** Ticks straight ahead first, so that a missile is clear of the shooter. */
    private static final int BOOST_TICKS = 2;
    private static final double TURN = Math.toRadians(11);
    /** What one missile does to a target at least, for working out how many of them it takes. */
    private static final float DAMAGE = 100;
    /** This close to the target it turns as fast as it has to, or it could circle forever. */
    private static final double TERMINAL = 5;

    private Homing() {
    }

    /** Makes this missile home in on whatever is closest to the shooter's crosshair now. */
    static void arm(EntityKineticBullet missile, LivingEntity shooter) {
        Vec3 eye = shooter.getEyePosition();
        Vec3 look = shooter.getLookAngle();
        // a target that enough missiles are on their way to is left out, so that a burst takes care of a whole group
        Map<Integer, Integer> inbound = new HashMap<>();
        for (EntityKineticBullet other : shooter.level().getEntitiesOfClass(EntityKineticBullet.class, shooter.getBoundingBox().inflate(LOCK_RANGE), b -> b.getPersistentData().contains(TARGET))) {
            inbound.merge(other.getPersistentData().getInt(TARGET), 1, Integer::sum);
        }
        LivingEntity target = find(shooter.level(), shooter, eye, look, LOCK_ANGLE, LOCK_RANGE, true, e -> e.getHealth() + e.getAbsorptionAmount() > inbound.getOrDefault(e.getId(), 0) * DAMAGE);
        if (target == null) {
            target = find(shooter.level(), shooter, eye, look, LOCK_ANGLE, LOCK_RANGE, true, e -> true);
        }
        missile.getPersistentData().putInt(TARGET, target == null ? -1 : target.getId());
    }

    /** Called for every bullet of TaCZ in every tick. */
    public static void steer(EntityKineticBullet missile) {
        if (!SwarmLauncher.GUN.equals(missile.getGunId()) || !(missile.level() instanceof ServerLevel level)) {
            return;
        }
        CompoundTag data = missile.getPersistentData();
        if (!data.contains(TARGET) || missile.tickCount <= BOOST_TICKS) {
            return;
        }
        Entity shooter = missile.getOwner();
        Vec3 at = missile.position();
        Vec3 speed = missile.getDeltaMovement();
        LivingEntity target = level.getEntity(data.getInt(TARGET)) instanceof LivingEntity living && isTarget(living, shooter) ? living : null;
        if (target == null) {
            // the first missiles of a burst often finish the target, and the rest go on to the next one
            target = find(level, shooter, at, speed.normalize(), SEEK_ANGLE, SEEK_RANGE, false, e -> true);
            data.putInt(TARGET, target == null ? -1 : target.getId());
            if (target == null) {
                return;
            }
        }
        // TaCZ moves the box that can be hit back to where the shooter still sees the target, several ticks behind a running one
        Vec3 way = HitboxHelper.getFixedBoundingBox(target, shooter).getCenter().subtract(at);
        double distance = way.length();
        // where it will be when the missile gets there. Its own speed is not reliable for players, the way it has really gone is
        Vec3 moving = new Vec3(target.getX() - target.xOld, 0, target.getZ() - target.zOld);
        way = way.add(moving.scale(Math.min(10, (int) (distance / Math.max(0.1, speed.length())))));
        Vec3 turned = turn(speed, way, distance < TERMINAL ? Math.PI : TURN);
        missile.setDeltaMovement(turned);
        level.getChunkSource().broadcast(missile, new ClientboundSetEntityMotionPacket(missile));
    }

    /** speed, turned towards way by at most this angle. */
    private static Vec3 turn(Vec3 speed, Vec3 way, double most) {
        Vec3 from = speed.normalize();
        Vec3 to = way.normalize();
        double angle = Math.acos(Math.max(-1, Math.min(1, from.dot(to))));
        if (angle <= most) {
            return to.scale(speed.length());
        }
        Vec3 side = to.subtract(from.scale(from.dot(to)));
        if (side.lengthSqr() < 1.0E-8) {
            // exactly behind it: any way round will do
            side = from.cross(Math.abs(from.y) < 0.9 ? new Vec3(0, 1, 0) : new Vec3(1, 0, 0));
        }
        return from.scale(Math.cos(most)).add(side.normalize().scale(Math.sin(most))).scale(speed.length());
    }

    @Nullable
    private static LivingEntity find(Level level, @Nullable Entity shooter, Vec3 eye, Vec3 look, double angle, double range, boolean peaceful, Predicate<LivingEntity> wanted) {
        LivingEntity best = null;
        double least = angle;
        AABB cone = new AABB(eye, eye.add(look.scale(range))).inflate(range * Math.sin(Math.toRadians(angle)));
        for (LivingEntity entity : level.getEntitiesOfClass(LivingEntity.class, cone, e -> isTarget(e, shooter) && wanted.test(e))) {
            Vec3 way = entity.getBoundingBox().getCenter().subtract(eye);
            double distance = way.length();
            double off = Math.toDegrees(Math.acos(Math.max(-1, Math.min(1, way.scale(1 / Math.max(1.0E-4, distance)).dot(look)))));
            if (!isHostile(entity, shooter)) {
                if (!peaceful) {
                    continue;
                }
                off += PEACEFUL_PENALTY;
            }
            if (off < least && distance <= range && isVisible(level, eye, entity, shooter)) {
                least = off;
                best = entity;
            }
        }
        return best;
    }

    private static boolean isHostile(LivingEntity entity, @Nullable Entity shooter) {
        return entity instanceof Enemy || entity instanceof Player || entity instanceof Mob mob && mob.getTarget() != null && mob.getTarget() == shooter;
    }

    private static boolean isTarget(LivingEntity entity, @Nullable Entity shooter) {
        if (!entity.isAlive() || entity == shooter || !entity.isAttackable() || entity.isInvulnerable() || entity.isSpectator() || entity instanceof ArmorStand) {
            return false;
        }
        if (shooter == null) {
            return true;
        }
        if (entity instanceof Player player && (player.getAbilities().invulnerable || shooter instanceof Player other && !other.canHarmPlayer(player))) {
            return false;
        }
        boolean pet = entity instanceof OwnableEntity owned && shooter.getUUID().equals(owned.getOwnerUUID());
        return !pet && !entity.isPassengerOfSameVehicle(shooter) && !shooter.isAlliedTo(entity);
    }

    private static boolean isVisible(Level level, Vec3 eye, LivingEntity entity, @Nullable Entity shooter) {
        for (Vec3 point : new Vec3[]{entity.getBoundingBox().getCenter(), entity.getEyePosition()}) {
            if (level.clip(new ClipContext(eye, point, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, shooter)).getType() == HitResult.Type.MISS) {
                return true;
            }
        }
        return false;
    }
}
