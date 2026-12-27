package stonesarsenal.ssiar.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.tacz.guns.api.client.gameplay.IClientPlayerGunOperator;
import com.tacz.guns.api.event.common.GunFireEvent;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import org.joml.Matrix4f;
import stonesarsenal.bipod.GunRest;
import stonesarsenal.ssiar.Cell;
import stonesarsenal.ssiar.LightningThrower;
import stonesarsenal.ssiar.LightningThrower.Landing;
import stonesarsenal.ssiar.Ssiar;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;

/** Draws what the cells of the SSIAR do besides bullets: the stream of the lightning thrower, its waves on the floor, and the beam of the lance cell. */
public final class LightningRenderer {
    /** Ticks that a stream goes on after its last pulse. Pulses are two ticks apart, but do not all arrive in time. */
    private static final int STREAM_TICKS = 4;
    private static final int BOLTS = 8;
    /** Blocks per tick when it starts. */
    private static final double GROWTH = 10;
    /** An arc is there this long: it leaps in the first ticks, and goes out in the last. */
    private static final float LEAP_TICKS = LightningThrower.HOP_TICKS, ARC_TICKS = 6;
    private static final int ARC_PARTS = 12;
    private static final int BEAM_TICKS = 7;
    private static final double BEAM_RANGE = 256;

    private static final Map<Integer, Stream> STREAMS = new HashMap<>();
    private static final List<Wave> WAVES = new ArrayList<>();
    private static final List<Beam> BEAMS = new ArrayList<>();

    private static final class Stream {
        private final LivingEntity shooter;
        private final StreamSound sound;
        private int age;
        private int left;

        private Stream(LivingEntity shooter) {
            this.shooter = shooter;
            this.sound = new StreamSound(shooter);
        }
    }

    private static final class Wave {
        private final List<List<Landing>> lanes;
        private final int seed = new Random().nextInt();
        private int age;

        private Wave(List<List<Landing>> lanes) {
            this.lanes = lanes;
        }
    }

    private static final class Beam {
        private final Vec3 from;
        private final Vec3 to;
        private int age;

        private Beam(Vec3 from, Vec3 to) {
            this.from = from;
            this.to = to;
        }
    }

    private LightningRenderer() {
    }

    public static void stream(int id) {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.level == null || !(minecraft.level.getEntity(id) instanceof LivingEntity shooter)) {
            return;
        }
        Stream stream = STREAMS.get(id);
        if (stream == null || stream.shooter != shooter) {
            stream = new Stream(shooter);
            STREAMS.put(id, stream);
            minecraft.getSoundManager().play(stream.sound);
        }
        stream.left = STREAM_TICKS;
    }

    public static void arcs(List<List<Landing>> lanes) {
        WAVES.add(new Wave(lanes));
        snap(lanes.get(0).get(0).at(), 0.35F);
    }

    private static void snap(Vec3 at, float volume) {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.level != null) {
            minecraft.level.playLocalSound(at.x, at.y, at.z, Ssiar.ARC.get(), SoundSource.PLAYERS, volume, 0.8F + 0.5F * minecraft.level.random.nextFloat(), false);
        }
    }

    /** Before Cell cancels the shot of the thrower. TaCZ fires the shooter's own shots in a thread of its own. */
    @SubscribeEvent(priority = EventPriority.HIGH)
    public static void onFire(GunFireEvent event) {
        LivingEntity shooter = event.getShooter();
        if (!event.getLogicalSide().isClient()) {
            return;
        }
        Minecraft minecraft = Minecraft.getInstance();
        Cell cell = Cell.of(event.getGunItemStack());
        if (cell == Cell.THROWER) {
            minecraft.tell(() -> {
                stream(shooter.getId());
                if (shooter instanceof LocalPlayer player) {
                    // the shake of a normal shot
                    SsiarClient.trigger(player, "shoot");
                }
            });
        } else if (cell == Cell.LANCE) {
            minecraft.tell(() -> beam(shooter));
        }
    }

    private static void beam(LivingEntity shooter) {
        Vec3 eye = shooter.getEyePosition();
        HitResult hit = shooter.level().clip(new ClipContext(eye, eye.add(shooter.getLookAngle().scale(BEAM_RANGE)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, shooter));
        BEAMS.add(new Beam(muzzle(shooter, 1), hit.getLocation()));
    }

    /** About where the tips of the fork are seen. */
    private static Vec3 muzzle(LivingEntity shooter, float partialTick) {
        Minecraft minecraft = Minecraft.getInstance();
        Vec3 look = shooter.getViewVector(partialTick);
        Vec3 right = Vec3.directionFromRotation(0, shooter.getViewYRot(partialTick) + 90);
        Vec3 up = right.cross(look);
        double forward, aside, down;
        if (shooter == minecraft.getCameraEntity() && minecraft.options.getCameraType().isFirstPerson()) {
            float aim = shooter instanceof LocalPlayer player ? IClientPlayerGunOperator.fromLocalPlayer(player).getClientAimingProgress(partialTick) : 0;
            forward = 1.5;
            aside = Mth.lerp(aim, 0.27, 0);
            down = Mth.lerp(aim, 0.3, 0.2);
        } else {
            forward = GunRest.of(shooter) != null ? 2.1 : 1.35;
            aside = 0.25;
            down = 0.15;
        }
        return shooter.getEyePosition(partialTick).add(look.scale(forward)).add(right.scale(aside)).subtract(up.scale(down));
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        Minecraft minecraft = Minecraft.getInstance();
        if (event.phase != TickEvent.Phase.END || minecraft.isPaused()) {
            return;
        }
        if (minecraft.level == null) {
            STREAMS.clear();
            WAVES.clear();
            BEAMS.clear();
            return;
        }
        STREAMS.values().removeIf(stream -> {
            stream.age++;
            if (--stream.left > 0 && !stream.shooter.isRemoved()) {
                sparks(stream);
                return false;
            }
            stream.sound.ending = true;
            return true;
        });
        WAVES.removeIf(wave -> {
            wave.age++;
            if (wave.age % LightningThrower.HOP_TICKS == 0) {
                int hop = wave.age / LightningThrower.HOP_TICKS;
                for (List<Landing> lane : wave.lanes) {
                    if (hop < lane.size()) {
                        Vec3 at = lane.get(hop).at();
                        for (int i = 0; i < 2; i++) {
                            minecraft.level.addParticle(ParticleTypes.ELECTRIC_SPARK, at.x, at.y + 0.1, at.z, minecraft.level.random.nextGaussian() * 0.5, 0.5, minecraft.level.random.nextGaussian() * 0.5);
                        }
                    }
                }
                List<Landing> lane = wave.lanes.get(minecraft.level.random.nextInt(wave.lanes.size()));
                // ten waves a second may start, so few of their landings are heard
                if (hop < lane.size() && minecraft.level.random.nextInt(6) == 0) {
                    snap(lane.get(hop).at(), 0.5F);
                }
            }
            return wave.age > ARC_TICKS + LightningThrower.HOP_TICKS * wave.lanes.stream().mapToInt(List::size).max().orElse(0);
        });
        BEAMS.removeIf(beam -> ++beam.age > BEAM_TICKS);
    }

    private static void sparks(Stream stream) {
        Vec3 at = LightningThrower.end(stream.shooter, stream.shooter.getLookAngle()).getLocation();
        var random = stream.shooter.getRandom();
        for (int i = 0; i < 3 && stream.age * GROWTH > LightningThrower.RANGE; i++) {
            stream.shooter.level().addParticle(ParticleTypes.ELECTRIC_SPARK, at.x + random.nextGaussian() * 0.4, at.y + random.nextGaussian() * 0.4, at.z + random.nextGaussian() * 0.4, random.nextGaussian(), random.nextGaussian(), random.nextGaussian());
        }
    }

    @SubscribeEvent
    public static void onRender(RenderLevelStageEvent event) {
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_PARTICLES || STREAMS.isEmpty() && WAVES.isEmpty() && BEAMS.isEmpty()) {
            return;
        }
        MultiBufferSource.BufferSource buffers = Minecraft.getInstance().renderBuffers().bufferSource();
        VertexConsumer out = buffers.getBuffer(RenderType.lightning());
        Vec3 camera = event.getCamera().getPosition();
        PoseStack pose = event.getPoseStack();
        float partialTick = event.getPartialTick();
        for (Stream stream : STREAMS.values()) {
            draw(stream, out, pose, camera, partialTick, event);
        }
        // everything else is drawn as seen from the camera, as large coordinates would make it tremble
        Matrix4f matrix = pose.last().pose();
        for (Wave wave : WAVES) {
            draw(wave, out, matrix, camera, partialTick);
        }
        for (Beam beam : BEAMS) {
            float age = beam.age + partialTick;
            float left = 1 - age / (BEAM_TICKS + 1);
            Vec3 a = beam.from.subtract(camera), b = beam.to.subtract(camera);
            StormOrbRenderer.ribbon(out, matrix, a, b, Vec3.ZERO, 0.09F * left, StormOrbRenderer.BLUE, 0.6F * left);
            StormOrbRenderer.ribbon(out, matrix, a, b, Vec3.ZERO, 0.03F * left, StormOrbRenderer.WHITE, left);
            StormOrbRenderer.bolt(out, matrix, a, b, Vec3.ZERO, 0.02F * left, Mth.clamp((int) (a.distanceTo(b) * 0.7), 4, 120), 0.2 + 0.08 * age, new Random(beam.hashCode() + beam.age), StormOrbRenderer.BLUE, StormOrbRenderer.WHITE);
        }
        buffers.endBatch(RenderType.lightning());
    }

    private static void draw(Stream stream, VertexConsumer out, PoseStack pose, Vec3 camera, float partialTick, RenderLevelStageEvent event) {
        LivingEntity shooter = stream.shooter;
        Vec3 look = shooter.getViewVector(partialTick);
        Vec3 eye = shooter.getEyePosition(partialTick);
        double length = LightningThrower.end(shooter, look).getLocation().distanceTo(shooter.getEyePosition());
        double reach = Math.min(length, 2 + (stream.age + partialTick) * GROWTH);
        Vec3 from = muzzle(shooter, partialTick).subtract(camera);
        Vec3 end = eye.add(look.scale(reach)).subtract(camera);
        Random random = new Random(shooter.getId() * 31L + shooter.tickCount);
        Matrix4f matrix = pose.last().pose();
        for (int i = 0; i < BOLTS; i++) {
            Vec3 to = end.add(StormOrbRenderer.direction(random).scale(random.nextDouble() * (0.15 + 0.06 * reach)));
            fan(out, matrix, from, to, i == 0 ? 1.7F : 1, random);
        }
        if (reach == length) {
            for (LivingEntity target : LightningThrower.targets(shooter, look, eye.add(look.scale(length)))) {
                Vec3 to = target.getPosition(partialTick).add((random.nextDouble() - 0.5) * target.getBbWidth(), target.getBbHeight() * (0.3 + 0.6 * random.nextDouble()), (random.nextDouble() - 0.5) * target.getBbWidth()).subtract(camera);
                fan(out, matrix, from, to, 1.3F, random);
            }
        }
        glow(out, pose, from, 0.1F + 0.03F * random.nextFloat(), event);
        if (length < LightningThrower.RANGE - 0.1 && reach == length) {
            glow(out, pose, end.subtract(look.scale(0.15)), 0.6F + 0.3F * random.nextFloat(), event);
        }
    }

    private static void glow(VertexConsumer out, PoseStack pose, Vec3 at, float size, RenderLevelStageEvent event) {
        pose.pushPose();
        pose.translate(at.x, at.y, at.z);
        pose.mulPose(event.getCamera().rotation());
        StormOrbRenderer.disc(out, pose.last().pose(), size, StormOrbRenderer.BLUE, 0.5F, 0);
        StormOrbRenderer.disc(out, pose.last().pose(), size * 0.45F, StormOrbRenderer.WHITE, 0.9F, 0.01F);
        pose.popPose();
    }

    /** A bolt that is thin at the muzzle and gets wider and wilder on its way. */
    private static void fan(VertexConsumer out, Matrix4f matrix, Vec3 from, Vec3 to, float size, Random random) {
        int parts = Math.max(5, (int) (from.distanceTo(to) * 1.5));
        Vec3 bend = StormOrbRenderer.direction(random).scale(0.05 * from.distanceTo(to) * random.nextDouble());
        // so that the far end of a long one can still be seen
        float wide = size * Math.max(1, (float) from.distanceTo(to) / 14);
        Vec3 last = from;
        for (int i = 1; i <= parts; i++) {
            double part = i / (double) parts;
            Vec3 next = from.lerp(to, part).add(bend.scale(4 * part * (1 - part)));
            if (i < parts) {
                next = next.add(StormOrbRenderer.direction(random).scale(random.nextDouble() * (0.03 + 0.3 * part)));
            }
            float width = 0.004F * size + 0.022F * wide * (float) part;
            StormOrbRenderer.ribbon(out, matrix, last, next, Vec3.ZERO, width * 2.8F, StormOrbRenderer.BLUE, 0.5F);
            StormOrbRenderer.ribbon(out, matrix, last, next, Vec3.ZERO, width, StormOrbRenderer.WHITE, 0.95F);
            last = next;
        }
    }

    private static void draw(Wave wave, VertexConsumer out, Matrix4f matrix, Vec3 camera, float partialTick) {
        for (int l = 0; l < wave.lanes.size(); l++) {
            List<Landing> lane = wave.lanes.get(l);
            for (int hop = 0; hop + 1 < lane.size(); hop++) {
                float age = wave.age + partialTick - hop * LightningThrower.HOP_TICKS;
                if (age < 0 || age > ARC_TICKS) {
                    continue;
                }
                float head = Math.min(1, age / LEAP_TICKS);
                float fade = Math.min(1, (ARC_TICKS - age) / (ARC_TICKS - LEAP_TICKS)) * (1 - 0.5F * hop / LightningThrower.HOPS);
                Random random = new Random(wave.seed + 97L * l + 13L * hop + 7919L * wave.age);
                for (int strand = 0; strand < 2; strand++) {
                    Vec3 last = lane.get(hop).at().subtract(camera);
                    for (int i = 1; i <= ARC_PARTS && last != null; i++) {
                        double part = i / (double) ARC_PARTS;
                        boolean tip = part >= head;
                        Vec3 next = LightningThrower.point(lane.get(hop), lane.get(hop + 1), tip ? head : part).subtract(camera);
                        if (i < ARC_PARTS) {
                            next = next.add(StormOrbRenderer.direction(random).scale(0.2 * random.nextDouble()));
                        }
                        float width = (strand == 0 ? 0.03F : 0.017F) * (0.5F + 0.5F * fade);
                        StormOrbRenderer.ribbon(out, matrix, last, next, Vec3.ZERO, width * 2.8F, StormOrbRenderer.BLUE, 0.55F * fade);
                        StormOrbRenderer.ribbon(out, matrix, last, next, Vec3.ZERO, width, StormOrbRenderer.WHITE, 0.95F * fade);
                        last = tip ? null : next;
                    }
                }
            }
        }
    }
}
