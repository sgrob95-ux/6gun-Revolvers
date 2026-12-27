package stonesarsenal.ssiar;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ChunkPos;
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
 * What an overcharged {@link StormOrb} leaves behind: a front that runs outwards from the blast. It kills everything alive up to BLAST blocks away
 * and throws everything alive up to REACH blocks away into the air, through walls too. It spares only whoever fired it and what they ride, and of all blocks it breaks only glass.
 * Whoever fired it is thrown as well, but lands softly, see {@link SoftLanding}. Behind it nothing spawns for a while, see {@link DeadZones}.
 * It does not load any land. What is not loaded when the front gets there is found dead and broken later, see {@link Aftermath}.
 */
public final class Shockwave {
    public static final double REACH = 1300;
    /** Blocks per tick. */
    public static final double SPEED = 8;
    static final double BLAST = 700;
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
    private final List<ChunkPos> chunks;
    private int chunksDone;

    private Shockwave(ServerLevel level, StormOrb orb, Vec3 at) {
        this.level = level;
        this.orb = orb;
        this.owner = orb.getOwner();
        this.at = at;
        this.chunks = Aftermath.chunksAround(at);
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
            double strength = 1 - this.distance(target) / BLAST;
            if (strength > 0) {
                this.kill(target, (float) (DAMAGE * strength));
            }
            this.toss(target);
        }
        for (; this.chunksDone < this.chunks.size() && Aftermath.distance(this.chunks.get(this.chunksDone), this.at) <= this.radius; this.chunksDone++) {
            ChunkPos pos = this.chunks.get(this.chunksDone);
            LevelChunk chunk = this.level.getChunkSource().getChunkNow(pos.x, pos.z);
            if (chunk != null) {
                Aftermath.breakGlass(this.level, chunk, this.at, BLAST);
                // its date tells that the blast has been here
                chunk.setUnsaved(true);
            }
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

    /** Whoever fired it goes along for the ride, in creative mode too unless they are flying. */
    private boolean isRider(LivingEntity entity) {
        return entity instanceof ServerPlayer player && player.isAlive() && !player.isSpectator() && !player.getAbilities().flying
                && this.owner != null && player.getUUID().equals(this.owner.getUUID());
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
