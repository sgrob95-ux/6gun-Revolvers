package stonesarsenal.ssiar;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.SectionPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.LongArrayTag;
import net.minecraft.network.protocol.game.ClientboundLevelChunkWithLightPacket;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.level.ThreadedLevelLightEngine;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.village.poi.PoiTypes;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LiquidBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.chunk.ChunkStatus;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.level.chunk.PalettedContainer;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.common.capabilities.Capability;
import net.minecraftforge.common.capabilities.CapabilityManager;
import net.minecraftforge.common.capabilities.CapabilityToken;
import net.minecraftforge.common.capabilities.ICapabilitySerializable;
import net.minecraftforge.common.capabilities.RegisterCapabilitiesEvent;
import net.minecraftforge.common.util.LazyOptional;
import net.minecraftforge.event.AttachCapabilitiesEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import stonesarsenal.ArsenalConfig;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.EnumSet;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * The hole that a white storm orb leaves: a bowl 1000 blocks across that goes down almost to the bottom of the world. Its floor is scorched stone, which also keeps out
 * the water and lava next to it. It would be far too much land to load at once, so every chunk is dug out when it is loaded, right after the blast or years later,
 * and only once: which craters a chunk has been through is saved with it. So whatever is built in there afterwards stays.
 */
public final class Crater {
    private static final double RADIUS = 500;
    /** Above the height of the land the walls go on outwards this steeply, so that mountains around it end in a slope. */
    private static final double SLOPE = 2;
    /** The height of the land is asked for in this many directions. */
    private static final int DIRECTIONS = 32;
    /** The floor stays this far above the bottom of the world, but in flat worlds there is not that much land. */
    private static final int BOTTOM = 8;
    private static final int CRUST = 3;
    /** Of every tick, for digging. One chunk takes about one or two. */
    private static final long NANOS = 20_000_000;
    private static final int LOOK_EVERY = 5;
    private static final Capability<Dug> DUG = CapabilityManager.get(new CapabilityToken<>() {
    });
    /** Ticks after the digging at which water and lava that has run in from chunks that were not dug yet is taken out again. */
    private static final int[] DRAIN = {40, 120, 300};
    private static final Map<ResourceKey<Level>, Set<Long>> TO_DIG = new HashMap<>();
    private static final List<Wet> WET = new ArrayList<>();

    private record Wet(ServerLevel level, LevelChunk chunk, Crater crater, long when) {
    }

    private final long id;
    private final double x, z;
    private final double bottom;
    /** Height of the land at the edge, going around. */
    private final int[] rim;

    private Crater(long id, double x, double z, double bottom, int[] rim) {
        this.id = id;
        this.x = x;
        this.z = z;
        this.bottom = bottom;
        this.rim = rim;
    }

    /** The craters that a chunk has been through. */
    private static final class Dug implements ICapabilitySerializable<LongArrayTag> {
        private final LazyOptional<Dug> self = LazyOptional.of(() -> this);
        private long[] ids = {};

        private boolean has(long id) {
            for (long one : this.ids) {
                if (one == id) {
                    return true;
                }
            }
            return false;
        }

        private void add(long id) {
            this.ids = java.util.Arrays.copyOf(this.ids, this.ids.length + 1);
            this.ids[this.ids.length - 1] = id;
        }

        @Override
        public <T> LazyOptional<T> getCapability(Capability<T> capability, @Nullable Direction side) {
            return DUG.orEmpty(capability, this.self);
        }

        @Override
        public LongArrayTag serializeNBT() {
            return new LongArrayTag(this.ids);
        }

        @Override
        public void deserializeNBT(LongArrayTag tag) {
            this.ids = tag.getAsLongArray();
        }
    }

    static void setup(IEventBus bus) {
        bus.addListener((RegisterCapabilitiesEvent event) -> event.register(Dug.class));
        MinecraftForge.EVENT_BUS.addGenericListener(LevelChunk.class, (AttachCapabilitiesEvent<LevelChunk> event) -> {
            if (event.getObject().getLevel() instanceof ServerLevel) {
                event.addCapability(new ResourceLocation(Ssiar.ID, "craters"), new Dug());
            }
        });
        MinecraftForge.EVENT_BUS.register(Crater.class);
    }

    CompoundTag save() {
        CompoundTag tag = new CompoundTag();
        tag.putLong("id", this.id);
        tag.putDouble("x", this.x);
        tag.putDouble("z", this.z);
        tag.putDouble("bottom", this.bottom);
        tag.putIntArray("rim", this.rim);
        return tag;
    }

    static Crater load(CompoundTag tag) {
        return new Crater(tag.getLong("id"), tag.getDouble("x"), tag.getDouble("z"), tag.getDouble("bottom"), tag.getIntArray("rim"));
    }

    /** Starts with the land that is loaded, from the middle outwards. Null if craters are switched off. */
    @Nullable
    static Crater dig(ServerLevel level, Vec3 at) {
        if (!ArsenalConfig.WHITE_CRATER.get()) {
            return null;
        }
        ChunkGenerator generator = level.getChunkSource().getGenerator();
        int[] rim = new int[DIRECTIONS];
        double lowest = level.getMaxBuildHeight();
        for (int i = 0; i < DIRECTIONS; i++) {
            double angle = Mth.TWO_PI * i / DIRECTIONS;
            int height = generator.getBaseHeight(Mth.floor(at.x + RADIUS * Math.cos(angle)), Mth.floor(at.z + RADIUS * Math.sin(angle)), Heightmap.Types.WORLD_SURFACE_WG, level, level.getChunkSource().randomState());
            // there may be nothing at all, like around an island in the End
            rim[i] = height <= level.getMinBuildHeight() ? Mth.clamp(Mth.floor(at.y), level.getMinBuildHeight() + 1, level.getMaxBuildHeight()) : height;
            lowest = Math.min(lowest, rim[i]);
        }
        double bottom = level.getMinBuildHeight() + Math.min(BOTTOM, (lowest - level.getMinBuildHeight()) / 4);
        Crater crater = new Crater(level.random.nextLong(), at.x, at.z, bottom, rim);
        Set<Long> queue = TO_DIG.computeIfAbsent(level.dimension(), key -> new LinkedHashSet<>());
        List<LevelChunk> chunks = new ArrayList<>(Aftermath.chunksBetween(level, at, 0, crater.end(level) + 12));
        chunks.sort(Comparator.comparingDouble(chunk -> Aftermath.distance(chunk.getPos(), at)));
        chunks.forEach(chunk -> queue.add(chunk.getPos().toLong()));
        return crater;
    }

    /** No land beyond this is touched, however high it is. */
    private double end(ServerLevel level) {
        return RADIUS * 1.06 + (level.getMaxBuildHeight() - this.bottom) / SLOPE;
    }

    /** The highest block that is left standing here. */
    private int floor(int x, int z) {
        double dx = x + 0.5 - this.x, dz = z + 0.5 - this.z;
        double angle = Math.atan2(dz, dx), way = Math.sqrt(dx * dx + dz * dz);
        double turn = (angle / Mth.TWO_PI + 1) % 1 * DIRECTIONS;
        int from = (int) turn % DIRECTIONS;
        double land = Mth.lerp(turn - Math.floor(turn), this.rim[from], this.rim[(from + 1) % DIRECTIONS]) - 1;
        // not quite round
        double phase = (this.id & 1023) / 100.0;
        double radius = RADIUS * (1 + 0.02 * Math.sin(3 * angle + phase) + 0.012 * Math.sin(7 * angle + 2 * phase) + 0.007 * Math.sin(17 * angle + 3 * phase));
        double height = way < radius ? this.bottom + (land - this.bottom) * Mth.square(way / radius) : land + (way - radius) * SLOPE;
        double bumps = Math.sin(x * 0.11 + phase) * Math.sin(z * 0.13 - phase) + 0.7 * Math.sin(x * 0.31 - z * 0.23) + noise(x, 0, z);
        return Math.max(Mth.floor(this.bottom), Mth.floor(height + bumps * Math.min(1, (land - this.bottom) / 20)));
    }

    /** From 0 to 1, always the same for the same block. */
    private static double noise(int x, int y, int z) {
        return (Mth.getSeed(x, y, z) >>> 16 & 0xFFFF) / 65536.0;
    }

    /** What the blast makes of a block that it lays bare: glowing in the middle, burnt farther out. */
    private BlockState scorch(int x, int y, int z, BlockState state) {
        boolean fluid = !state.getFluidState().isEmpty();
        if (!fluid && (!state.canOcclude() || state.is(BlockTags.LOGS) || state.is(BlockTags.LEAVES))) {
            // a tree or a plant in a dip near the edge
            return Blocks.AIR.defaultBlockState();
        }
        double share = Math.hypot(x - this.x, z - this.z) / RADIUS;
        double patch = 0.5 + 0.25 * Math.sin(x * 0.07 + 2 * Math.sin(z * 0.05)) + 0.25 * Math.sin(z * 0.09 + 2 * Math.sin(x * 0.06));
        double noise = noise(x, y, z);
        if (0.35 * patch + 0.65 * noise < 0.55 * (1 - 1.6 * share)) {
            return Blocks.MAGMA_BLOCK.defaultBlockState();
        }
        if (!fluid && share > 0.8 && noise < (share - 0.8) * 5) {
            return state;
        }
        double kind = 0.6 * patch + 0.4 * noise(z, y, x);
        return (kind < 0.3 ? Blocks.SMOOTH_BASALT : kind < 0.55 ? Blocks.BLACKSTONE : kind < 0.72 ? Blocks.DEEPSLATE : Blocks.TUFF).defaultBlockState();
    }

    private static boolean isUnbreakable(BlockState state) {
        return !state.isAir() && state.getFluidState().isEmpty() && state.getDestroySpeed(EmptyBlockGetter.INSTANCE, BlockPos.ZERO) < 0;
    }

    private static boolean isLit(BlockState state) {
        return state.getLightEmission() > 0;
    }

    /**
     * Straight in the sections of the chunk, as the game's own way for single blocks tells everything around about each of them and would take minutes.
     *
     * @param onlyFluids leaves everything else as it is, as somebody may have built something there by then
     * @return whether anything has changed
     */
    private boolean carve(ServerLevel level, LevelChunk chunk, boolean onlyFluids) {
        int minX = chunk.getPos().getMinBlockX(), minZ = chunk.getPos().getMinBlockZ();
        int[] floors = new int[256];
        int lowest = Integer.MAX_VALUE, highest = Integer.MIN_VALUE;
        for (int i = 0; i < 256; i++) {
            floors[i] = this.floor(minX + (i & 15), minZ + (i >> 4));
            lowest = Math.min(lowest, floors[i]);
            highest = Math.max(highest, floors[i]);
        }
        ThreadedLevelLightEngine light = level.getChunkSource().getLightEngine();
        List<BlockPos> lamps = new ArrayList<>();
        LevelChunkSection[] sections = chunk.getSections();
        boolean changed = false;
        for (int i = sections.length - 1; i >= 0; i--) {
            LevelChunkSection section = sections[i];
            int minY = SectionPos.sectionToBlockCoord(chunk.getSectionYFromSectionIndex(i));
            if (minY + 15 <= lowest - CRUST) {
                break;
            }
            if (section.hasOnlyAir() || onlyFluids && !section.maybeHas(state -> !state.getFluidState().isEmpty())) {
                continue;
            }
            if (!onlyFluids && minY > highest && !section.maybeHas(state -> isUnbreakable(state) || isLit(state) || PoiTypes.hasPoi(state))) {
                sections[i] = new LevelChunkSection(new PalettedContainer<>(Block.BLOCK_STATE_REGISTRY, Blocks.AIR.defaultBlockState(), PalettedContainer.Strategy.SECTION_STATES), section.getBiomes());
                changed = true;
            } else {
                changed |= this.carve(level, section, minX, minY, minZ, floors, lamps, onlyFluids);
            }
            if (sections[i].hasOnlyAir()) {
                light.updateSectionStatus(SectionPos.of(chunk.getPos(), chunk.getSectionYFromSectionIndex(i)), true);
            }
        }
        if (!changed) {
            return false;
        }
        for (BlockPos pos : List.copyOf(chunk.getBlockEntitiesPos())) {
            if (!chunk.getBlockState(pos).hasBlockEntity()) {
                chunk.removeBlockEntity(pos);
            }
        }
        Heightmap.primeHeightmaps(chunk, EnumSet.of(Heightmap.Types.MOTION_BLOCKING, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Heightmap.Types.OCEAN_FLOOR, Heightmap.Types.WORLD_SURFACE));
        chunk.initializeLightSources();
        lamps.forEach(light::checkBlock);
        return true;
    }

    private boolean carve(ServerLevel level, LevelChunkSection section, int minX, int minY, int minZ, int[] floors, List<BlockPos> lamps, boolean onlyFluids) {
        boolean changed = false;
        BlockState air = Blocks.AIR.defaultBlockState();
        for (int i = 0; i < 256; i++) {
            int x = i & 15, z = i >> 4;
            for (int y = Math.max(0, floors[i] - CRUST + 1 - minY); y < 16; y++) {
                BlockState old = section.getBlockState(x, y, z);
                if (old.isAir() || isUnbreakable(old) || onlyFluids && (minY + y <= floors[i] || !(old.getBlock() instanceof LiquidBlock))) {
                    continue;
                }
                BlockState now = minY + y > floors[i] ? air : this.scorch(minX + x, minY + y, minZ + z, old);
                if (now == old) {
                    continue;
                }
                section.setBlockState(x, y, z, now, false);
                changed = true;
                if (isLit(old) || isLit(now)) {
                    lamps.add(new BlockPos(minX + x, minY + y, minZ + z));
                }
                if (PoiTypes.hasPoi(old)) {
                    // or villagers would keep looking for their beds
                    level.onBlockStateChange(new BlockPos(minX + x, minY + y, minZ + z), old, now);
                }
            }
        }
        return changed;
    }

    /** Light is worked out in another thread, and the players only get the chunk after that. */
    private static void show(ServerLevel level, LevelChunk chunk) {
        level.getChunkSource().getLightEngine().lightChunk(chunk, false).thenRunAsync(() -> {
            ChunkPos pos = chunk.getPos();
            if (level.getChunkSource().getChunkNow(pos.x, pos.z) == chunk) {
                chunk.setUnsaved(true);
                for (ServerPlayer player : level.getChunkSource().chunkMap.getPlayers(pos, false)) {
                    player.connection.send(new ClientboundLevelChunkWithLightPacket(chunk, level.getLightEngine(), null, null));
                }
            }
        }, level.getServer());
    }

    private boolean reaches(ServerLevel level, ChunkPos chunk) {
        return Math.hypot(chunk.getMiddleBlockX() - this.x, chunk.getMiddleBlockZ() - this.z) < this.end(level) + 12;
    }

    /** Those of the loaded chunks that a crater has not got to yet. Some are not quite there yet while the game tells that they are loaded, so this looks again and again. */
    private static void findChunks(ServerLevel level, List<Crater> craters, Set<Long> queue) {
        for (Crater crater : craters) {
            for (LevelChunk chunk : Aftermath.chunksBetween(level, new Vec3(crater.x, 0, crater.z), 0, crater.end(level) + 12)) {
                chunk.getCapability(DUG).ifPresent(dug -> {
                    if (!dug.has(crater.id)) {
                        queue.add(chunk.getPos().toLong());
                    }
                });
            }
        }
    }

    @SubscribeEvent
    public static void onLevelTick(TickEvent.LevelTickEvent event) {
        if (event.phase != TickEvent.Phase.END || !(event.level instanceof ServerLevel level)) {
            return;
        }
        List<Crater> craters = DeadZones.craters(level);
        if (craters.isEmpty()) {
            return;
        }
        Set<Long> queue = TO_DIG.computeIfAbsent(level.dimension(), key -> new LinkedHashSet<>());
        if (level.getGameTime() % LOOK_EVERY == 0) {
            findChunks(level, craters, queue);
        }
        long start = System.nanoTime();
        WET.removeIf(wet -> {
            if (wet.level != level || level.getGameTime() < wet.when || System.nanoTime() - start > NANOS) {
                return false;
            }
            if (level.getChunkSource().getChunkNow(wet.chunk.getPos().x, wet.chunk.getPos().z) == wet.chunk && wet.crater.carve(level, wet.chunk, true)) {
                wet.chunk.setUnsaved(true);
                show(level, wet.chunk);
            }
            return true;
        });
        for (var chunks = queue.iterator(); chunks.hasNext() && System.nanoTime() - start < NANOS; ) {
            ChunkPos pos = new ChunkPos(chunks.next());
            chunks.remove();
            // if it is gone already, it is found again the next time it is loaded
            LevelChunk chunk = (LevelChunk) level.getChunkSource().getChunk(pos.x, pos.z, ChunkStatus.FULL, false);
            if (chunk == null) {
                continue;
            }
            chunk.getCapability(DUG).ifPresent(dug -> {
                boolean changed = false;
                for (Crater crater : craters) {
                    if (crater.reaches(level, pos) && !dug.has(crater.id)) {
                        changed |= crater.carve(level, chunk, false);
                        for (int ticks : DRAIN) {
                            WET.add(new Wet(level, chunk, crater, level.getGameTime() + ticks));
                        }
                        dug.add(crater.id);
                        chunk.setUnsaved(true);
                    }
                }
                if (changed) {
                    show(level, chunk);
                }
            });
        }
    }

    @SubscribeEvent
    public static void onServerStopped(ServerStoppedEvent event) {
        TO_DIG.clear();
        WET.clear();
    }
}
