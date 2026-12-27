package stonesarsenal.burstgl;

import com.tacz.guns.api.item.builder.GunItemBuilder;
import com.tacz.guns.api.item.gun.FireMode;
import com.tacz.guns.entity.EntityKineticBullet;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;
import stonesarsenal.harness.HarnessShot;
import stonesarsenal.harness.HarnessWeapon;
import stonesarsenal.harness.HarnessItem;
import stonesarsenal.mixin.burstgl.MortarFlight;

import java.util.Map;
import java.util.WeakHashMap;

/** The launcher as a mortar: a grenade goes high up and comes down on the spot the player looks at. */
public final class Mortar implements HarnessWeapon {
    /** How far away a target can be, in blocks. A server that simulates less than this has the last word. */
    public static final int RANGE = 128;
    /** The highest point of the path above the muzzle, and at least this far above the target. */
    private static final double CLIMB = 50;
    private static final double ABOVE_TARGET = 30;
    /** Blocks per tick, per tick. There is no friction, so the path can be worked out exactly. */
    private static final double GRAVITY = 0.15;
    /** The grenades of a burst come down this far around the target. */
    private static final double SCATTER = 1.5;

    private static final int BURST = 3;
    private static final int ROUND_TICKS = 3;

    /** Velocity at the muzzle, and the tick at which the grenade arrives. */
    record Path(Vec3 velocity, int ticks) {
    }

    /** Where the burst that is running goes: all of it to the spot that was aimed at when it started. */
    private record Aim(Vec3 target, long until) {
    }

    private final Map<LivingEntity, Aim> aims = new WeakHashMap<>();

    @Override
    public String name() {
        return "mortar";
    }

    @Override
    public int icon() {
        return 3;
    }

    @Override
    public boolean fits(ItemStack gun) {
        return BurstLauncher.is(gun);
    }

    @Override
    public ItemStack sample() {
        return GunItemBuilder.create().setId(BurstLauncher.LAUNCHER).setFireMode(FireMode.BURST).setAmmoCount(12).build();
    }

    /** As long as in the hands. */
    @Override
    public int reloadTicks() {
        return 72;
    }

    @Override
    public int burst() {
        return BURST;
    }

    @Override
    public int roundTicks() {
        return ROUND_TICKS;
    }

    @Override
    public int restTicks() {
        return 24;
    }

    /** Above and behind the right shoulder, see MortarModel. */
    @Override
    public Vec3 muzzle(LivingEntity player, int shot) {
        // a wearer larger than a player carries it higher
        double size = player instanceof Player ? 1 : player.getBbHeight() / 1.8;
        Vec3 right = Vec3.directionFromRotation(0, player.yBodyRot + 90).scale(HarnessItem.isDouble(HarnessItem.worn(player)) ? 0.33 : 0.18);
        Vec3 back = Vec3.directionFromRotation(0, player.yBodyRot).scale(player.isCrouching() ? -0.6 : -0.42);
        return player.position().add(right.add(back).add(0, player.isCrouching() ? 1.8 : 2.1, 0).scale(size));
    }

    @Override
    public Component refusal(LivingEntity player) {
        if (player.level().isClientSide) {
            return null;
        }
        Aim aim = this.aims.get(player);
        Vec3 target = aim != null && player.level().getGameTime() < aim.until() ? aim.target() : target(player);
        if (target == null) {
            return Component.translatable("burstgl.mortar.no_target", range(player));
        }
        Vec3 from = this.muzzle(player, 0);
        return this.hasRoom(player) && hasClearSky(player, from, path(from, target)) ? null : Component.translatable("burstgl.mortar.roof");
    }

    static int range(LivingEntity player) {
        // grenades stand still in chunks that are loaded but not simulated
        return Math.min(RANGE, player.getServer().getPlayerList().getSimulationDistance() * 16 - 8);
    }

    /** What the player looks at: the feet of a creature or a spot on a block. For a mob it is whom it fights. Null if there is nothing within range. */
    @Nullable
    static Vec3 target(LivingEntity player) {
        if (player instanceof Mob mob) {
            LivingEntity enemy = mob.getTarget();
            return enemy == null || enemy.distanceTo(mob) > range(mob) ? null : enemy.position();
        }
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

    @Override
    public void fire(HarnessShot shot) {
        LivingEntity player = shot.shooter();
        long now = player.level().getGameTime();
        Vec3 target = shot.shot() == 0 ? target(player) : null;
        if (target != null) {
            this.aims.put(player, new Aim(target, now + BURST * ROUND_TICKS));
        } else if (this.aims.containsKey(player)) {
            target = this.aims.get(player).target();
        } else {
            return;
        }
        double angle = player.getRandom().nextDouble() * Math.PI * 2;
        double off = Math.sqrt(player.getRandom().nextDouble()) * SCATTER;
        Vec3 from = this.muzzle(player, shot.shot());
        Path path = path(from, target.add(Math.cos(angle) * off, 0, Math.sin(angle) * off));
        EntityKineticBullet grenade = shot.round();
        MortarFlight flight = (MortarFlight) grenade;
        flight.stonesarsenal$setGravity((float) GRAVITY);
        flight.stonesarsenal$setFriction(0);
        flight.stonesarsenal$setLife(path.ticks() + 100);
        grenade.moveTo(from.x, from.y, from.z);
        grenade.shoot(path.velocity().x, path.velocity().y, path.velocity().z, (float) path.velocity().length(), 0);
        player.level().addFreshEntity(grenade);
    }
}
