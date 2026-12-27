package stonesarsenal.ssiar;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * What an overcharged {@link StormOrb} leaves behind: a front that runs outwards from the blast. It kills everything alive within the radius of the {@link Blast}
 * and throws everything alive within its reach into the air. With the surge grip it is deadly for mobs all the way, through walls too. It spares only whoever fired it and what they ride, and of all blocks it breaks only glass, but a white one leaves a {@link Crater}.
 * Whoever fired it is thrown as well, but lands softly, see {@link SoftLanding}. Behind it nothing spawns for a while, see {@link DeadZones}.
 * It does not load any land. What is not loaded when the front gets there is found dead and broken later, see {@link Aftermath}.
 */
public final class Shockwave {
    /** At the middle, and less the farther away. */
    private static final float DAMAGE = 9000;
    /** To mobs that the shockwave gets to beyond the blast, with the surge grip. */
    private static final float WAVE_DAMAGE = 5000;
    /** Some creatures only take a part of what they are dealt, or save themselves once with a totem. */
    private static final int TRIES = 5;
    private static final double THROW_HEIGHT = 40;
    /** Blocks per tick to the side at most. The game looks at every block on the way of what flies, which would take too long for the front of a white one. */
    private static final double THROW_SPEED = 24;

    private static final List<Shockwave> WAVES = new ArrayList<>();

    private final ServerLevel level;
    private final StormOrb orb;
    private final Entity owner;
    private final Blast blast;
    private final double throwSpeed;
    private final Set<Entity> reached = new HashSet<>();
    private double radius;

    private Shockwave(ServerLevel level, StormOrb orb, Blast blast) {
        this.level = level;
        this.orb = orb;
        this.owner = orb.getOwner();
        this.blast = blast;
        this.throwSpeed = throwSpeed(THROW_HEIGHT * blast.power() * Blast.times(blast.white()));
    }

    static void start(ServerLevel level, StormOrb orb, Blast blast) {
        WAVES.add(new Shockwave(level, orb, blast));
        DeadZones.add(level, blast, blast.white() ? Crater.dig(level, blast.at()) : null);
        SsiarNetwork.sendWave(level, blast);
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
        double before = this.radius;
        this.radius = Math.min(this.blast.reach(), this.radius + this.blast.speed());
        List<LivingEntity> now = new ArrayList<>();
        for (Entity entity : this.level.getAllEntities()) {
            if (entity instanceof LivingEntity living && (this.isTarget(living) || this.isRider(living)) && this.distance(living) <= this.radius && this.reached.add(living)) {
                now.add(living);
            }
        }
        for (LivingEntity target : now) {
            if (this.isRider(target)) {
                SoftLanding.give((ServerPlayer) target);
                this.toss(target);
                continue;
            }
            if ((this.blast.power() > 1 || this.blast.white()) && WarMachines.is(target)) {
                WarMachines.bringDown(this.level, this.orb, target);
                continue;
            }
            double strength = 1 - this.distance(target) / this.blast.radius();
            if (strength > 0) {
                this.kill(target, (float) (DAMAGE * this.blast.power() * Blast.times(this.blast.white()) * strength));
            } else if (this.distance(target) <= this.blast.deadly() && !(target instanceof Player)) {
                this.orb.blast(this.level, target, WAVE_DAMAGE * Blast.times(this.blast.white()));
            }
            if (target.isAlive() || !this.blast.white()) {
                this.toss(target);
            }
        }
        for (LevelChunk chunk : Aftermath.chunksBetween(this.level, this.blast.at(), before, Math.min(this.radius, this.blast.deadly()))) {
            Aftermath.breakGlass(this.level, chunk, this.blast.at(), this.blast.radius());
            // its date tells that the blast has been here
            chunk.setUnsaved(true);
        }
        return this.radius >= this.blast.reach();
    }

    /** At the edge the damage alone would not be enough for the toughest, so it is never less than what the target has left. */
    private void kill(LivingEntity target, float damage) {
        for (int i = 0; i < TRIES && target.isAlive(); i++) {
            this.orb.blast(this.level, target, Math.max(damage, (i + 1) * (target.getHealth() + target.getAbsorptionAmount() + 1)));
        }
    }

    private double distance(Entity entity) {
        return entity.getBoundingBox().getCenter().distanceTo(this.blast.at());
    }

    private boolean isTarget(LivingEntity entity) {
        return entity.isAlive() && !(entity instanceof ArmorStand) && !(entity instanceof Player player && (player.isCreative() || player.isSpectator()))
                && (this.owner == null || !entity.getUUID().equals(this.owner.getUUID()) && !entity.isPassengerOfSameVehicle(this.owner));
    }

    /** Whoever fired it goes along for the ride, in creative mode too unless they are flying. */
    private boolean isRider(LivingEntity entity) {
        return entity instanceof ServerPlayer player && player.isAlive() && !player.isSpectator() && !player.getAbilities().flying
                && this.owner != null && player.getUUID().equals(this.owner.getUUID());
    }

    private void toss(LivingEntity entity) {
        // land that is loaded but not running would keep the throw until somebody comes near
        if (entity.isRemoved() || WarMachines.is(entity) || !this.level.isPositionEntityTicking(entity.blockPosition())) {
            return;
        }
        Vec3 away = entity.position().subtract(this.blast.at()).multiply(1, 0, 1);
        // as fast as the front itself, until the air stops it after about 11 times as many blocks
        Vec3 out = away.lengthSqr() < 1.0E-4 ? Vec3.ZERO : away.normalize().scale(Math.min(THROW_SPEED, this.blast.speed()));
        entity.stopRiding();
        entity.setOnGround(false);
        entity.setDeltaMovement(out.x, this.throwSpeed, out.z);
        if (entity instanceof ServerPlayer player) {
            // their own game moves them, and the game's packet for that stops at 3.9 blocks per tick
            SsiarNetwork.sendThrow(player);
        }
    }
}
