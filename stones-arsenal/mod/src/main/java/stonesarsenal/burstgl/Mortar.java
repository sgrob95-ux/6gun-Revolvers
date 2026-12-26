package stonesarsenal.burstgl;

import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.entity.IGunOperator;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.entity.EntityKineticBullet;
import com.tacz.guns.resource.modifier.AttachmentCacheProperty;
import com.tacz.guns.resource.pojo.data.gun.GunData;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;
import stonesarsenal.mixin.burstgl.MortarFlight;

/** The launcher as a mortar: a grenade goes high up and comes down on the spot the player looks at. */
public final class Mortar {
    /** How far away a target can be, in blocks. A server that simulates less than this has the last word. */
    public static final int RANGE = 128;
    /** The highest point of the path above the muzzle, and at least this far above the target. */
    private static final double CLIMB = 50;
    private static final double ABOVE_TARGET = 30;
    /** Blocks per tick, per tick. There is no friction, so the path can be worked out exactly. */
    private static final double GRAVITY = 0.15;
    /** The grenades of a burst come down this far around the target. */
    private static final double SCATTER = 1.5;

    /** Velocity at the muzzle, and the tick at which the grenade arrives. */
    record Path(Vec3 velocity, int ticks) {
    }

    private Mortar() {
    }

    static int range(ServerPlayer player) {
        // grenades stand still in chunks that are loaded but not simulated
        return Math.min(RANGE, player.server.getPlayerList().getSimulationDistance() * 16 - 8);
    }

    /** What the player looks at: the feet of a creature or a spot on a block. Null if there is nothing within range. */
    @Nullable
    static Vec3 target(ServerPlayer player) {
        Vec3 eye = player.getEyePosition();
        Vec3 end = eye.add(player.getLookAngle().scale(range(player)));
        BlockHitResult block = player.level().clip(new ClipContext(eye, end, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
        Vec3 seen = block.getType() == HitResult.Type.MISS ? end : block.getLocation();
        EntityHitResult creature = ProjectileUtil.getEntityHitResult(player.level(), player, eye, seen, player.getBoundingBox().expandTowards(seen.subtract(eye)).inflate(1),
                entity -> entity instanceof LivingEntity && entity.isAlive() && !entity.isSpectator() && !entity.isPassengerOfSameVehicle(player), 0.3F);
        if (creature != null) {
            return creature.getEntity().position();
        }
        // just in front of a wall, or the grenade would come down on top of it
        return block.getType() == HitResult.Type.MISS ? null : seen.add(Vec3.atLowerCornerOf(block.getDirection().getNormal()).multiply(0.5, 0, 0.5));
    }

    /** TaCZ moves a grenade first and pulls it down afterwards, so after n ticks it has fallen GRAVITY * n * (n - 1) / 2. */
    static Path path(Vec3 from, Vec3 to) {
        double rise = to.y - from.y;
        double up = Math.sqrt(2 * GRAVITY * Math.max(CLIMB, rise + ABOVE_TARGET));
        double b = up + GRAVITY / 2;
        int ticks = Math.max(1, (int) Math.round((b + Math.sqrt(b * b - 2 * GRAVITY * rise)) / GRAVITY));
        return new Path(new Vec3((to.x - from.x) / ticks, (rise + GRAVITY * ticks * (ticks - 1) / 2) / ticks, (to.z - from.z) / ticks), ticks);
    }

    /** Is there nothing in the way until the grenade has reached its highest point? */
    static boolean hasClearSky(Entity shooter, Vec3 from, Path path) {
        Vec3 at = from;
        for (Vec3 speed = path.velocity(); speed.y > 0; speed = speed.subtract(0, GRAVITY, 0)) {
            Vec3 next = at.add(speed);
            if (shooter.level().clip(new ClipContext(at, next, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, shooter)).getType() != HitResult.Type.MISS) {
                return false;
            }
            at = next;
        }
        return true;
    }

    /** Sends one grenade on its way. The stack is the launcher it comes from; its rounds are not touched. */
    static void launch(ServerPlayer player, ItemStack launcher, Vec3 from, Vec3 target) {
        IGun gun = IGun.getIGunOrNull(launcher);
        GunData data = TimelessAPI.getCommonGunIndex(gun.getGunId(launcher)).map(index -> index.getGunData()).orElse(null);
        if (data == null) {
            return;
        }
        double angle = player.getRandom().nextDouble() * Math.PI * 2;
        double off = Math.sqrt(player.getRandom().nextDouble()) * SCATTER;
        Path path = path(from, target.add(Math.cos(angle) * off, 0, Math.sin(angle) * off));
        AttachmentCacheProperty stats = new AttachmentCacheProperty();
        stats.eval(launcher, data);
        // a grenade takes its damage from the gun in the shooter's hand, and that hand is empty
        IGunOperator operator = IGunOperator.fromLivingEntity(player);
        AttachmentCacheProperty held = operator.getCacheProperty();
        operator.updateCacheProperty(stats);
        try {
            EntityKineticBullet grenade = new EntityKineticBullet(player.level(), player, launcher, data.getAmmoId(), gun.getGunId(launcher), gun.getGunDisplayId(launcher), false, data, data.getBulletData());
            MortarFlight flight = (MortarFlight) grenade;
            flight.stonesarsenal$setGravity((float) GRAVITY);
            flight.stonesarsenal$setFriction(0);
            flight.stonesarsenal$setLife(path.ticks() + 100);
            grenade.moveTo(from.x, from.y, from.z);
            grenade.shoot(path.velocity().x, path.velocity().y, path.velocity().z, (float) path.velocity().length(), 0);
            player.level().addFreshEntity(grenade);
        } finally {
            operator.updateCacheProperty(held);
        }
    }
}
