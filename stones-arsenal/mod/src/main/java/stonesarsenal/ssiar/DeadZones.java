package stonesarsenal.ssiar;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.raid.Raider;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.entity.living.MobSpawnEvent;
import net.minecraftforge.event.level.LevelEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Where a red storm orb went off nothing spawns for a while, as far as its {@link Shockwave} reached and at every height, so in the caves below too.
 * What somebody does on purpose still works: spawn eggs, commands, buckets, breeding and curing. The zones are saved with the world.
 */
public final class DeadZones extends SavedData {
    /** 10 minutes of the game running. Sleeping does not make it shorter. */
    private static final int TICKS = 10 * 60 * 20;
    private static final String FILE = Ssiar.ID + "_dead_zones";

    /** What counts right now, by dimension. New land is made on other threads, which ask here too, so the lists in it are never changed. */
    private static final Map<ResourceKey<Level>, List<Zone>> ACTIVE = new ConcurrentHashMap<>();

    private record Zone(double x, double z, long until) {
    }

    private List<Zone> zones = List.of();

    private DeadZones() {
    }

    private static DeadZones load(CompoundTag tag) {
        DeadZones data = new DeadZones();
        List<Zone> zones = new ArrayList<>();
        for (Tag entry : tag.getList("zones", Tag.TAG_COMPOUND)) {
            CompoundTag zone = (CompoundTag) entry;
            zones.add(new Zone(zone.getDouble("x"), zone.getDouble("z"), zone.getLong("until")));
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
            entry.putDouble("z", zone.z);
            entry.putLong("until", zone.until);
            list.add(entry);
        }
        tag.put("zones", list);
        return tag;
    }

    static void add(ServerLevel level, Vec3 at) {
        DeadZones data = level.getDataStorage().computeIfAbsent(DeadZones::load, DeadZones::new, FILE);
        long now = level.getGameTime();
        List<Zone> zones = new ArrayList<>(data.zones);
        zones.removeIf(zone -> zone.until <= now);
        zones.add(new Zone(at.x, at.z, now + TICKS));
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

    private static boolean isDead(ServerLevel level, double x, double z) {
        for (Zone zone : ACTIVE.getOrDefault(level.dimension(), List.of())) {
            double dx = x - zone.x, dz = z - zone.z;
            if (dx * dx + dz * dz <= Shockwave.REACH * Shockwave.REACH && level.getGameTime() < zone.until) {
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
