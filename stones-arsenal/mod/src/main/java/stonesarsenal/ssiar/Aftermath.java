package stonesarsenal.ssiar;

import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.AbstractGlassBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.StainedGlassPaneBlock;
import net.minecraft.world.level.block.TintedGlassBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.Tags;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.event.level.ChunkDataEvent;
import net.minecraftforge.event.level.ChunkEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import stonesarsenal.quartermaster.Quartermaster;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * What the blast of a red storm orb does to land. Most of what it reaches is not loaded, as the game only runs the land around the players.
 * So whenever a chunk is loaded that was last saved before the blast, its glass breaks and what lived there is gone, as if it had been there all along.
 */
final class Aftermath {
    /** Pieces of glass per chunk that are heard and seen to break. More would only be noise. */
    private static final int SHOWN = 10;

    private record Place(ResourceKey<Level> level, long chunk) {
    }

    /** Read from the disk and older than a blast, but not yet part of the world. */
    private static final Map<Place, List<Blast>> MISSED = new ConcurrentHashMap<>();
    /** Part of the world, but its creatures come a little later. */
    private static final Map<Place, List<Blast>> WAITING = new HashMap<>();
    /** Blocks can't change while a chunk is being loaded, so that is done in the next tick. */
    private static final Map<Place, List<Blast>> TO_BREAK = new HashMap<>();

    private Aftermath() {
    }

    /** From the blast to the middle of the chunk, as seen from above. */
    static double distance(ChunkPos chunk, Vec3 at) {
        return Math.hypot(chunk.getMiddleBlockX() - at.x, chunk.getMiddleBlockZ() - at.z);
    }

    /** The loaded chunks whose middle is farther away than one distance, but not than the other. */
    static List<LevelChunk> chunksBetween(ServerLevel level, Vec3 at, double from, double to) {
        List<LevelChunk> chunks = new ArrayList<>();
        // counted in chunks, from the middle of the one at x = 0, z = 0
        double x0 = (at.x - 8) / 16, z0 = (at.z - 8) / 16;
        for (int x = Mth.ceil(x0 - to / 16); x <= x0 + to / 16; x++) {
            double outer = Math.sqrt(Mth.square(to / 16) - Mth.square(x - x0));
            double inner = Math.sqrt(Math.max(0, Mth.square(from / 16) - Mth.square(x - x0)));
            for (int z = Mth.ceil(z0 - outer); z <= z0 + outer; z++) {
                if (Math.abs(z - z0) < inner) {
                    // the hole in the middle of the ring
                    z = Math.max(z, Mth.ceil(z0 + inner) - 1);
                    continue;
                }
                LevelChunk chunk = level.getChunkSource().getChunkNow(x, z);
                if (chunk != null) {
                    chunks.add(chunk);
                }
            }
        }
        return chunks;
    }

    /** Tinted glass is strong enough. */
    private static boolean isGlass(BlockState state) {
        Block block = state.getBlock();
        return (state.is(Tags.Blocks.GLASS) || state.is(Tags.Blocks.GLASS_PANES) || block instanceof AbstractGlassBlock || block instanceof StainedGlassPaneBlock)
                && !state.is(Tags.Blocks.GLASS_TINTED) && !(block instanceof TintedGlassBlock);
    }

    /** Everything within a smaller burst, in land that is loaded. */
    static void breakGlass(ServerLevel level, Vec3 at, double radius) {
        ChunkPos.rangeClosed(new ChunkPos(BlockPos.containing(at)), Mth.ceil(radius / 16)).forEach(pos -> {
            LevelChunk chunk = level.getChunkSource().getChunkNow(pos.x, pos.z);
            if (chunk != null) {
                breakGlass(level, chunk, at, radius);
            }
        });
    }

    static void breakGlass(ServerLevel level, LevelChunk chunk, Vec3 at, double radius) {
        if (distance(chunk.getPos(), at) > radius + 12) {
            return;
        }
        List<BlockPos> glass = new ArrayList<>();
        LevelChunkSection[] sections = chunk.getSections();
        for (int i = 0; i < sections.length; i++) {
            // most of the world has none, and this tells without a look at every block
            if (sections[i].hasOnlyAir() || !sections[i].maybeHas(Aftermath::isGlass)) {
                continue;
            }
            BlockPos corner = new BlockPos(chunk.getPos().getMinBlockX(), SectionPos.sectionToBlockCoord(chunk.getSectionYFromSectionIndex(i)), chunk.getPos().getMinBlockZ());
            for (BlockPos pos : BlockPos.betweenClosed(corner, corner.offset(15, 15, 15))) {
                if (isGlass(sections[i].getBlockState(pos.getX() & 15, pos.getY() & 15, pos.getZ() & 15)) && pos.closerToCenterThan(at, radius)) {
                    glass.add(pos.immutable());
                }
            }
        }
        int every = Math.max(1, glass.size() / SHOWN);
        for (int i = 0; i < glass.size(); i++) {
            BlockPos pos = glass.get(i);
            BlockState state = level.getBlockState(pos);
            if (i % every == 0) {
                level.levelEvent(2001, pos, Block.getId(state));
            }
            // water stays if there was some in it
            level.setBlock(pos, state.getFluidState().createLegacyBlock(), Block.UPDATE_ALL);
        }
    }

    @SubscribeEvent
    public static void onChunkRead(ChunkDataEvent.Load event) {
        if (event.getLevel() instanceof ServerLevel level) {
            List<Blast> missed = DeadZones.missedBlasts(level, event.getChunk().getPos(), event.getData().getLong("LastUpdate"));
            if (!missed.isEmpty()) {
                MISSED.put(new Place(level.dimension(), event.getChunk().getPos().toLong()), missed);
            }
        }
    }

    @SubscribeEvent
    public static void onChunkLoad(ChunkEvent.Load event) {
        if (event.getLevel() instanceof ServerLevel level) {
            Place place = new Place(level.dimension(), event.getChunk().getPos().toLong());
            List<Blast> missed = MISSED.remove(place);
            if (missed == null && event.isNewChunk()) {
                missed = DeadZones.missedBlasts(level, event.getChunk().getPos(), -1);
            }
            if (missed != null && !missed.isEmpty()) {
                TO_BREAK.put(place, missed);
                WAITING.put(place, missed);
            }
        }
    }

    /** What was saved in such a chunk did not survive. */
    @SubscribeEvent
    public static void onJoin(EntityJoinLevelEvent event) {
        if (event.loadedFromDisk() && !WAITING.isEmpty() && event.getLevel() instanceof ServerLevel level) {
            List<Blast> missed = WAITING.get(new Place(level.dimension(), event.getEntity().chunkPosition().toLong()));
            if (missed != null && isVictim(event.getEntity(), missed)) {
                event.setCanceled(true);
            }
        }
    }

    private static boolean isVictim(Entity entity, List<Blast> blasts) {
        return entity instanceof LivingEntity && !(entity instanceof ArmorStand) && !(entity instanceof Player) && !(entity instanceof Quartermaster) && blasts.stream().anyMatch(blast -> entity.position().closerThan(blast.at(), blast.deadly()));
    }

    @SubscribeEvent
    public static void onLevelTick(TickEvent.LevelTickEvent event) {
        if (event.phase != TickEvent.Phase.END || WAITING.isEmpty() || !(event.level instanceof ServerLevel level)) {
            return;
        }
        for (Place place : List.copyOf(TO_BREAK.keySet())) {
            if (place.level != level.dimension()) {
                continue;
            }
            List<Blast> missed = TO_BREAK.remove(place);
            ChunkPos pos = new ChunkPos(place.chunk);
            LevelChunk chunk = level.getChunkSource().getChunkNow(pos.x, pos.z);
            if (chunk == null) {
                continue;
            }
            for (Blast blast : missed) {
                breakGlass(level, chunk, blast.at(), blast.radius());
            }
            // the creatures of new land are there at once
            AABB column = new AABB(pos.getMinBlockX(), level.getMinBuildHeight(), pos.getMinBlockZ(), pos.getMaxBlockX() + 1, level.getMaxBuildHeight(), pos.getMaxBlockZ() + 1);
            if (chunk.getInhabitedTime() == 0) {
                level.getEntitiesOfClass(LivingEntity.class, column, entity -> entity.tickCount <= 1 && isVictim(entity, missed)).forEach(Entity::discard);
            }
            chunk.setUnsaved(true);
        }
        for (Iterator<Place> places = WAITING.keySet().iterator(); places.hasNext(); ) {
            Place place = places.next();
            if (place.level == level.dimension() && !TO_BREAK.containsKey(place) && (level.areEntitiesLoaded(place.chunk) || !level.hasChunk(ChunkPos.getX(place.chunk), ChunkPos.getZ(place.chunk)))) {
                places.remove();
            }
        }
    }

    @SubscribeEvent
    public static void onServerStopped(ServerStoppedEvent event) {
        MISSED.clear();
        WAITING.clear();
        TO_BREAK.clear();
    }
}
