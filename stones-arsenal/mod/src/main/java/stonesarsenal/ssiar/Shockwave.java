package stonesarsenal.ssiar;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * What an overcharged {@link StormOrb} leaves behind: a front that runs outwards from the blast. It kills everything alive up to BLAST blocks away
 * and throws everything alive up to REACH blocks away into the air, through walls too. It spares only whoever fired it and what they ride, and it leaves blocks whole. Behind it nothing spawns for a while, see {@link DeadZones}.
 * It does not load any land: what is not loaded when the front gets there is not hit.
 */
public final class Shockwave {
    public static final double REACH = 500;
    /** Blocks per tick. */
    public static final double SPEED = 8;
    private static final double BLAST = 300;
    /** At the middle, and less the farther away. */
    private static final float DAMAGE = 9000;
    /** Some creatures only take a part of what they are dealt, or save themselves once with a totem. */
    private static final int TRIES = 5;
    private static final double THROW_HEIGHT = 40;
    private static final double THROW_SPEED = throwSpeed(THROW_HEIGHT);
    private static final double THROW_OUTWARDS = 0.4;

    private static final List<Shockwave> WAVES = new ArrayList<>();

    private final ServerLevel level;
    private final StormOrb orb;
    private final Entity owner;
    private final Vec3 at;
    private final Set<Entity> reached = new HashSet<>();
    private double radius;

    private Shockwave(ServerLevel level, StormOrb orb, Vec3 at) {
        this.level = level;
        this.orb = orb;
        this.owner = orb.getOwner();
        this.at = at;
    }

    static void start(ServerLevel level, StormOrb orb, Vec3 at) {
        WAVES.add(new Shockwave(level, orb, at));
        DeadZones.add(level, at);
        SsiarNetwork.sendWave(level, at);
    }

    /** Upwards, for something alive to rise this high: a creature loses 0.08 and then 2% of its speed every tick, here counted back from the highest point. */
    private static double throwSpeed(double height) {
        double speed = 0;
        for (double risen = 0; risen < height; risen += speed) {
            speed = speed / 0.98 + 0.08;
        }
        return speed;
    }

    @SubscribeEvent
    public static void onLevelTick(TickEvent.LevelTickEvent event) {
        if (event.phase == TickEvent.Phase.END && !WAVES.isEmpty()) {
            WAVES.removeIf(wave -> wave.level == event.level && wave.tick());
        }
    }

    @SubscribeEvent
    public static void onServerStopped(ServerStoppedEvent event) {
        WAVES.clear();
    }

    private boolean tick() {
        this.radius = Math.min(REACH, this.radius + SPEED);
        List<LivingEntity> now = new ArrayList<>();
        for (Entity entity : this.level.getAllEntities()) {
            if (entity instanceof LivingEntity living && this.isTarget(living) && this.distance(living) <= this.radius && this.reached.add(living)) {
                now.add(living);
            }
        }
        for (LivingEntity target : now) {
            double strength = 1 - this.distance(target) / BLAST;
            if (strength > 0) {
                this.kill(target, (float) (DAMAGE * strength));
            }
            this.toss(target);
        }
        return this.radius >= REACH;
    }

    /** At the edge the damage alone would not be enough for the toughest, so it is never less than what the target has left. */
    private void kill(LivingEntity target, float damage) {
        for (int i = 0; i < TRIES && target.isAlive(); i++) {
            this.orb.blast(this.level, target, Math.max(damage, (i + 1) * (target.getHealth() + target.getAbsorptionAmount() + 1)));
        }
    }

    private double distance(Entity entity) {
        return entity.getBoundingBox().getCenter().distanceTo(this.at);
    }

    private boolean isTarget(LivingEntity entity) {
        return entity.isAlive() && !(entity instanceof ArmorStand) && !(entity instanceof Player player && (player.isCreative() || player.isSpectator()))
                && (this.owner == null || !entity.getUUID().equals(this.owner.getUUID()) && !entity.isPassengerOfSameVehicle(this.owner));
    }

    private void toss(LivingEntity entity) {
        // land that is loaded but not running would keep the throw until somebody comes near
        if (entity.isRemoved() || !this.level.isPositionEntityTicking(entity.blockPosition())) {
            return;
        }
        Vec3 away = entity.position().subtract(this.at).multiply(1, 0, 1);
        Vec3 out = away.lengthSqr() < 1.0E-4 ? Vec3.ZERO : away.normalize().scale(THROW_OUTWARDS);
        entity.stopRiding();
        entity.setOnGround(false);
        entity.setDeltaMovement(out.x, THROW_SPEED, out.z);
        // for players, whose own game moves them
        entity.hurtMarked = true;
    }
}
