package stonesarsenal.ssiar;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.raid.Raider;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.entity.living.MobSpawnEvent;
import net.minecraftforge.event.level.LevelEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Where a red or white storm orb went off nothing spawns for a while, as far as its {@link Shockwave} reached and at every height, so in the caves below too.
 * What somebody does on purpose still works: spawn eggs, commands, buckets, breeding and curing. The zones are saved with the world,
 * and stay there once they are over, as {@link Aftermath} needs to know where a blast has been.
 */
public final class DeadZones extends SavedData {
    /** 10 minutes of the game running, and ten times as long after a white one. Sleeping does not make it shorter. */
    static final int TICKS = 10 * 60 * 20;
    private static final String FILE = Ssiar.ID + "_dead_zones";

    /** What counts right now, by dimension. New land is made on other threads, which ask here too, so the lists in it are never changed. */
    private static final Map<ResourceKey<Level>, List<Zone>> ACTIVE = new ConcurrentHashMap<>();

    /** The blasts of older versions have no height: they only keep things from spawning. */
    private record Zone(double x, double y, double z, long until, int power, double deadly, @Nullable Crater crater) {
        private boolean isBlast() {
            return !Double.isNaN(this.y);
        }

        private Blast blast() {
            return new Blast(new Vec3(this.x, this.y, this.z), this.power, this.crater != null, this.deadly);
        }

        private long start() {
            return this.until - this.blast().deadTicks();
        }
    }

    private List<Zone> zones = List.of();

    private DeadZones() {
    }

    private static DeadZones load(CompoundTag tag) {
        DeadZones data = new DeadZones();
        List<Zone> zones = new ArrayList<>();
        for (Tag entry : tag.getList("zones", Tag.TAG_COMPOUND)) {
            CompoundTag zone = (CompoundTag) entry;
            int power = zone.contains("power") ? zone.getInt("power") : 1;
            zones.add(new Zone(zone.getDouble("x"), zone.contains("y") ? zone.getDouble("y") : Double.NaN, zone.getDouble("z"), zone.getLong("until"), power, zone.contains("deadly") ? zone.getDouble("deadly") : Blast.radius(power, false),
                    zone.contains("crater") ? Crater.load(zone.getCompound("crater")) : null));
        }
        data.zones = List.copyOf(zones);
        return data;
    }

    @Override
    public CompoundTag save(CompoundTag tag) {
        ListTag list = new ListTag();
        for (Zone zone : this.zones) {
            CompoundTag entry = new CompoundTag();
            entry.putDouble("x", zone.x);
            if (zone.isBlast()) {
                entry.putDouble("y", zone.y);
            }
            entry.putDouble("z", zone.z);
            entry.putLong("until", zone.until);
            entry.putInt("power", zone.power);
            entry.putDouble("deadly", zone.deadly);
            if (zone.crater != null) {
                entry.put("crater", zone.crater.save());
            }
            list.add(entry);
        }
        tag.put("zones", list);
        return tag;
    }

    static void add(ServerLevel level, Blast blast, @Nullable Crater crater) {
        DeadZones data = level.getDataStorage().computeIfAbsent(DeadZones::load, DeadZones::new, FILE);
        long now = level.getGameTime();
        List<Zone> zones = new ArrayList<>(data.zones);
        zones.removeIf(zone -> !zone.isBlast() && zone.until <= now);
        zones.add(new Zone(blast.at().x, blast.at().y, blast.at().z, now + blast.deadTicks(), blast.power(), blast.deadly(), crater));
        data.zones = List.copyOf(zones);
        data.setDirty();
        ACTIVE.put(level.dimension(), data.zones);
    }

    @SubscribeEvent
    public static void onLoad(LevelEvent.Load event) {
        if (event.getLevel() instanceof ServerLevel level) {
            DeadZones data = level.getDataStorage().get(DeadZones::load, FILE);
            ACTIVE.put(level.dimension(), data == null ? List.of() : data.zones);
        }
    }

    /** The blasts that this chunk has not seen yet, as it was last saved before they got there. A chunk that is made while a zone is still dead has lastSaved -1. */
    static List<Blast> missedBlasts(ServerLevel level, ChunkPos chunk, long lastSaved) {
        List<Blast> missed = new ArrayList<>();
        for (Zone zone : ACTIVE.getOrDefault(level.dimension(), List.of())) {
            Blast blast = zone.blast();
            double distance = Aftermath.distance(chunk, blast.at());
            if (zone.isBlast() && distance <= blast.deadly() && (lastSaved < 0 ? level.getGameTime() < zone.until : lastSaved < zone.start() + distance / blast.speed())) {
                missed.add(blast);
            }
        }
        return missed;
    }

    static List<Crater> craters(ServerLevel level) {
        return ACTIVE.getOrDefault(level.dimension(), List.of()).stream().map(Zone::crater).filter(Objects::nonNull).toList();
    }

    private static boolean isDead(ServerLevel level, double x, double z) {
        for (Zone zone : ACTIVE.getOrDefault(level.dimension(), List.of())) {
            double dx = x - zone.x, dz = z - zone.z, reach = zone.blast().reach();
            if (dx * dx + dz * dz <= reach * reach && level.getGameTime() < zone.until) {
                return true;
            }
        }
        return false;
    }

    @SubscribeEvent
    public static void onSpawn(MobSpawnEvent.FinalizeSpawn event) {
        boolean blocked = switch (event.getSpawnType()) {
            case NATURAL, CHUNK_GENERATION, SPAWNER, JOCKEY, REINFORCEMENT, PATROL, TRIGGERED, MOB_SUMMONED -> true;
            // a raid would wait for its missing raiders for a very long time
            case EVENT -> !(event.getEntity() instanceof Raider);
            // not while land is made, or a village or temple there would stay without its mobs for good
            case STRUCTURE -> event.getLevel() instanceof ServerLevel;
            default -> false;
        };
        if (blocked && isDead(event.getLevel().getLevel(), event.getX(), event.getZ())) {
            event.setSpawnCancelled(true);
        }
    }
}
