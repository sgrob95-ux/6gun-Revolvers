package stonesarsenal.ssiar.client;

import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.blaze3d.vertex.VertexFormat;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.FogRenderer;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.event.RenderGuiEvent;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.client.event.ViewportEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import org.joml.Matrix4f;
import stonesarsenal.ArsenalConfig;
import stonesarsenal.ssiar.Blast;
import stonesarsenal.ssiar.Shockwave;
import stonesarsenal.ssiar.Ssiar;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** Draws the blast of a red or white orb: a ball of fire that swells and fades, and the front of the shockwave, a thin shell all around it with a bright wall where it runs over the ground.
 * The screen trembles from the moment of the blast, and is shaken hard when the front comes past. The damage is done by {@link Shockwave}. */
public final class ShockwaveRenderer {
    private static final int AROUND = 72, UPWARDS = 12;
    /** Of the front, which gets much larger. */
    private static final int FRONT_AROUND = 120, FRONT_NEAR = 16, FRONT_FAR = 32;
    /** How well the front covers what is behind it, where one looks straight at it and where one looks along it. */
    private static final float FRONT_THIN = 0.13F, FRONT_EDGE = 0.75F;
    private static final float[] HOT = {1, 0.78F, 0.6F};
    private static final float[] RED = {1, 0.12F, 0.06F};
    private static final float[] WHITE = {1, 1, 1}, PALE = {0.8F, 0.91F, 1};
    /** A white blast is larger by this much, lasts longer by the other, and blinds whoever it reaches for this many ticks. */
    private static final float WHITE_SIZE = 10, WHITE_TIME = 2;
    private static final int BLIND_TICKS = 70;
    private static final double BLIND_RANGE = 3000;
    /** The screen would turn over with ten times the shake, so it is only twice as much, but for longer. */
    private static final float WHITE_SHAKE = 2, WHITE_SHAKE_TIME = 3;
    /** The fire: how long it takes to swell and to burn out, and how large it gets, both without and with the surge grip. */
    private static final int SWELL_TICKS = 18, SWELL_TICKS_GRIP = 45, FIRE_TICKS = 60, FIRE_TICKS_GRIP = 130;
    private static final float FIRE_RADIUS = 72, FIRE_RADIUS_GRIP = FIRE_RADIUS * 2 * 6;
    /** What is left of its color for somebody inside, who would see nothing else otherwise. */
    private static final float INSIDE = 0.4F;
    private static final float WALL_HEIGHT = 22;
    /** Lightning that jumps off the fire with the surge grip: how many arcs at once, and the ticks until one jumps somewhere else. The rest is in parts of the size of the fire. */
    private static final int ARCS = 18, ARC_TICKS = 5, ARC_PARTS = 16;
    private static final double ARC_WIDTH = 0.0065, ARC_JAG = 0.055;
    /** The same on the front of the shockwave, where their size goes by how far the front is from the camera, but is never less than this many blocks. Every second one is wherever on the front. */
    private static final int FRONT_ARCS = 36;
    private static final double FRONT_ARC_SMALLEST = 50, FRONT_ARC_WIDTH = 0.005;
    /** In blocks between the front and the camera. */
    private static final double FRONT_HEARD = 300;
    /** How far the screen swings at most, in degrees, and how many ticks it takes to settle. */
    private static final float TREMBLE = 1.6F, JOLT = 11;
    private static final int TREMBLE_TICKS = 70, JOLT_TICKS = 55;
    /** Heard about 16 blocks farther for every 1. */
    private static final float VOLUME = 8;

    private static final List<Wave> WAVES = new ArrayList<>();

    private static final class Wave {
        private final ClientLevel level;
        private final Blast blast;
        private final Vec3 at;
        /** How far below the blast the ground is. */
        private final double drop;
        private int ticks;
        /** When the front reached the camera, -1 before that, and what was left of its force there. */
        private int hit = -1;
        private float force;

        private Wave(ClientLevel level, Blast blast) {
            this.level = level;
            this.blast = blast;
            this.at = blast.at();
            this.drop = Math.max(0, this.at.y - ground(level, this.at));
        }

        /** Under the blast, or under the camera if that land is too far away to be known. */
        private static double ground(ClientLevel level, Vec3 at) {
            BlockPos under = BlockPos.containing(at);
            if (!level.hasChunkAt(under)) {
                under = Minecraft.getInstance().gameRenderer.getMainCamera().getBlockPosition();
            }
            return level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, under.getX(), under.getZ());
        }

        private float[] hot() {
            return this.blast.white() ? WHITE : HOT;
        }

        private float[] color() {
            return this.blast.white() ? PALE : RED;
        }

        private float[] bolt() {
            return this.blast.white() ? StormOrbRenderer.PALE : StormOrbRenderer.RED;
        }

        private float[] boltCore() {
            return this.blast.white() ? StormOrbRenderer.BRIGHT : StormOrbRenderer.RED_WHITE;
        }

        private float time() {
            return this.blast.white() ? WHITE_TIME : 1;
        }

        private float size() {
            return this.blast.white() ? WHITE_SIZE : 1;
        }

        private float burnTicks() {
            return (this.blast.power() > 1 ? FIRE_TICKS_GRIP : FIRE_TICKS) * this.time();
        }

        /** Lightning jumps off the fire. */
        private boolean hasArcs() {
            return this.blast.power() > 1 || this.blast.white();
        }

        private float shake() {
            return this.blast.power() * (this.blast.white() ? WHITE_SHAKE : 1);
        }

        private float shakeTime() {
            return this.blast.white() ? WHITE_SHAKE_TIME : 1;
        }

        /** Of the front, or -1 once it is through. */
        private double radius(float partialTick) {
            double radius = (this.ticks + partialTick) * this.blast.speed();
            return radius > this.blast.reach() ? -1 : radius;
        }

        /** It gets weaker on its way, but can be seen until just before its end. */
        private float left(double radius) {
            double share = radius / this.blast.reach();
            return (float) (Math.min(1, (1 - share) * 8) * (1 - 0.5 * share));
        }
    }

    private ShockwaveRenderer() {
    }

    public static void start(Blast blast) {
        ClientLevel level = Minecraft.getInstance().level;
        if (level != null) {
            WAVES.add(new Wave(level, blast));
            level.setSkyFlashTime(4);
            Vec3 at = blast.at();
            level.playLocalSound(at.x, at.y, at.z, (blast.white() ? Ssiar.WHITE_BURST : Ssiar.RED_BURST).get(), SoundSource.PLAYERS, VOLUME * blast.power() * (blast.white() ? WHITE_SIZE : 1), blast.power() > 1 ? 0.8F : 1, false);
        }
    }

    public static void throwPlayer(Vec3 motion) {
        Player player = Minecraft.getInstance().player;
        if (player != null) {
            player.setOnGround(false);
            player.setDeltaMovement(motion);
        }
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        Minecraft minecraft = Minecraft.getInstance();
        if (event.phase == TickEvent.Phase.END && !WAVES.isEmpty() && !minecraft.isPaused()) {
            WAVES.removeIf(wave -> wave.level != minecraft.level || ++wave.ticks * wave.blast.speed() > wave.blast.reach() + JOLT_TICKS * wave.shakeTime() * wave.blast.speed() && wave.ticks > wave.burnTicks());
            Vec3 camera = minecraft.gameRenderer.getMainCamera().getPosition();
            for (Wave wave : WAVES) {
                if (wave.hasArcs() && wave.ticks < wave.burnTicks() && wave.ticks % 3 == 0 && camera.distanceTo(wave.at) < wave.blast.reach()) {
                    crackle(wave.level, camera);
                }
                double front = wave.ticks * wave.blast.speed();
                if (front <= wave.blast.reach() && Math.abs(camera.distanceTo(wave.at) - front) < FRONT_HEARD) {
                    crackle(wave.level, camera);
                }
                if (wave.hit < 0 && front <= wave.blast.reach() && camera.distanceTo(wave.at) <= front) {
                    wave.hit = wave.ticks;
                    wave.force = 1 - 0.7F * (float) (front / wave.blast.reach());
                }
            }
        }
    }

    /** Somewhere around the camera, as the arcs themselves are too far away to be heard. */
    private static void crackle(ClientLevel level, Vec3 camera) {
        RandomSource random = level.random;
        Vec3 at = camera.add((random.nextDouble() - 0.5) * 16, random.nextDouble() * 8, (random.nextDouble() - 0.5) * 16);
        level.playLocalSound(at.x, at.y, at.z, Ssiar.ARC.get(), SoundSource.PLAYERS, 0.5F + 0.4F * random.nextFloat(), 0.5F + 0.3F * random.nextFloat(), false);
    }

    /** Only turns the picture, not the player, so it does not spoil anybody's aim. */
    @SubscribeEvent
    public static void onCamera(ViewportEvent.ComputeCameraAngles event) {
        float swing = 0, most = 0;
        for (Wave wave : WAVES) {
            most = Math.max(most, JOLT * 1.5F * wave.shake());
            float age = wave.ticks + (float) event.getPartialTick();
            if (event.getCamera().getPosition().distanceTo(wave.at) <= wave.blast.reach()) {
                swing += TREMBLE * wave.shake() * settle(age / TREMBLE_TICKS / wave.shakeTime());
            }
            if (wave.hit >= 0) {
                swing += JOLT * wave.shake() * wave.force * settle((age - wave.hit) / JOLT_TICKS / wave.shakeTime());
            }
        }
        swing = Math.min(swing, most) * ArsenalConfig.SCREEN_SHAKE.get().floatValue();
        if (swing > 0) {
            float time = (Minecraft.getInstance().level.getGameTime() % 24000) + (float) event.getPartialTick();
            event.setPitch(event.getPitch() + swing * 0.7F * noise(time, 2.3F, 3.7F));
            event.setYaw(event.getYaw() + swing * 0.6F * noise(time + 40, 1.9F, 3.1F));
            event.setRoll(event.getRoll() + swing * 0.8F * noise(time + 90, 1.4F, 2.6F));
        }
    }

    /** A white blast blinds everybody who is near it, and the picture comes back slowly. */
    @SubscribeEvent
    public static void onGui(RenderGuiEvent.Pre event) {
        float blind = 0;
        Vec3 camera = Minecraft.getInstance().gameRenderer.getMainCamera().getPosition();
        for (Wave wave : WAVES) {
            float left = 1 - (wave.ticks + event.getPartialTick()) / BLIND_TICKS;
            if (wave.blast.white() && left > 0) {
                blind = Math.max(blind, Math.min(1, 1.6F * left) * (float) Mth.clamp(2 - camera.distanceTo(wave.at) / BLIND_RANGE, 0, 1));
            }
        }
        if (blind > 0) {
            event.getGuiGraphics().fill(0, 0, event.getWindow().getGuiScaledWidth(), event.getWindow().getGuiScaledHeight(), (int) (255 * blind) << 24 | 0xFFFFFF);
        }
    }

    private static float settle(float share) {
        return share >= 1 ? 0 : (1 - share) * (1 - share);
    }

    private static float noise(float time, float slow, float fast) {
        return 0.65F * Mth.sin(time * slow) + 0.35F * Mth.sin(time * fast);
    }

    @SubscribeEvent
    public static void onRender(RenderLevelStageEvent event) {
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_PARTICLES || WAVES.isEmpty()) {
            return;
        }
        MultiBufferSource.BufferSource buffers = Minecraft.getInstance().renderBuffers().bufferSource();
        Vec3 camera = event.getCamera().getPosition();
        PoseStack pose = event.getPoseStack();
        // the light of the fire goes through the fog in which the land ends
        float fogStart = RenderSystem.getShaderFogStart(), fogEnd = RenderSystem.getShaderFogEnd();
        FogRenderer.setupNoFog();
        // light only adds to what is behind it, and red would look pink before the sky, so the arcs cover it instead
        BufferBuilder bolts = Tesselator.getInstance().getBuilder();
        // the front goes first, so that it does not dim the fire
        bolts.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_COLOR);
        for (Wave wave : WAVES) {
            double radius = wave.radius(event.getPartialTick());
            if (radius > 0) {
                front(bolts, pose.last().pose(), wave.at.subtract(camera), radius, wave.left(radius), wave.color());
                frontArcs(bolts, pose.last().pose(), wave, wave.at.subtract(camera), radius, wave.left(radius));
            }
        }
        cover(bolts, false);
        bolts.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_COLOR);
        fires(bolts, pose, camera, event.getPartialTick(), false);
        cover(bolts, true);
        bolts.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_COLOR);
        fires(bolts, pose, camera, event.getPartialTick(), true);
        cover(bolts, false);
        VertexConsumer out = buffers.getBuffer(RenderType.lightning());
        for (Wave wave : WAVES) {
            double radius = wave.radius(event.getPartialTick());
            // in the sky it has not reached the ground yet
            if (radius > wave.drop) {
                Vec3 middle = wave.at.subtract(camera).subtract(0, wave.drop, 0);
                double foot = Math.sqrt(radius * radius - wave.drop * wave.drop);
                // once it is past the camera it fades beyond the land that can be seen, or it would hang in the empty sky there
                double land = Minecraft.getInstance().gameRenderer.getRenderDistance(), past = radius - camera.distanceTo(wave.at);
                float left = wave.left(radius) * (float) Mth.clamp(2 - past / land, 0, 1);
                wall(out, pose.last().pose(), middle, foot, wave.hot(), 0.75F * left, WALL_HEIGHT * wave.size() * wave.blast.power() * 0.35F);
                wall(out, pose.last().pose(), middle, foot * 0.985, wave.color(), 0.6F * left, WALL_HEIGHT * wave.size() * wave.blast.power());
            }
        }
        buffers.endBatch(RenderType.lightning());
        RenderSystem.setShaderFogStart(fogStart);
        RenderSystem.setShaderFogEnd(fogEnd);
    }

    /** The fire itself, or the lightning that jumps off it. */
    private static void fires(VertexConsumer out, PoseStack pose, Vec3 camera, float partialTick, boolean lightning) {
        for (Wave wave : WAVES) {
            float age = wave.ticks + partialTick;
            boolean grip = wave.blast.power() > 1;
            float burn = wave.burnTicks();
            if (age >= burn || lightning && !wave.hasArcs()) {
                continue;
            }
            float fade = 1 - age / burn;
            float fire = wave.size() * (grip ? FIRE_RADIUS_GRIP : FIRE_RADIUS) * (1 - (float) Math.pow(1 - Math.min(1, age / wave.time() / (grip ? SWELL_TICKS_GRIP : SWELL_TICKS)), 3));
            float away = (float) camera.distanceTo(wave.at);
            // the game draws nothing beyond a certain distance, so a fire that large is drawn smaller and nearer, which looks the same
            float nearer = Math.min(1, 0.9F * Minecraft.getInstance().gameRenderer.getDepthFar() / (away + fire));
            pose.pushPose();
            pose.translate((wave.at.x - camera.x) * nearer, (wave.at.y - camera.y) * nearer, (wave.at.z - camera.z) * nearer);
            pose.scale(nearer, nearer, nearer);
            Matrix4f around = pose.last().pose();
            if (lightning) {
                arcs(out, around, wave, fire, camera.subtract(wave.at), Mth.sqrt(fade));
            } else {
                fire(out, around, fire * 0.55F, wave.hot(), 0.8F * fade, away);
                fire(out, around, fire * 0.8F, wave.color(), 0.5F * fade, away);
                fire(out, around, fire, wave.color(), 0.3F * fade, away);
            }
            pose.popPose();
        }
    }

    /**
     * Draws what is in there without hiding what comes after it.
     *
     * @param glow adds to what is behind it, and is seen from the front only. Otherwise it covers what is behind it and is seen from both sides.
     */
    private static void cover(BufferBuilder shapes, boolean glow) {
        RenderSystem.enableBlend();
        if (glow) {
            RenderSystem.blendFunc(GlStateManager.SourceFactor.SRC_ALPHA, GlStateManager.DestFactor.ONE);
            RenderSystem.enableCull();
        } else {
            RenderSystem.defaultBlendFunc();
            RenderSystem.disableCull();
        }
        RenderSystem.enableDepthTest();
        RenderSystem.depthMask(false);
        RenderSystem.setShader(GameRenderer::getPositionColorShader);
        BufferUploader.drawWithShader(shapes.end());
        RenderSystem.depthMask(true);
        RenderSystem.enableCull();
        RenderSystem.defaultBlendFunc();
        RenderSystem.disableBlend();
    }

    /**
     * The whole shell of the shockwave, brightest where one looks along it, like the edge of a soap bubble. It is made of rings around the line from its middle to
     * the camera, close together near the camera and at the edge, so that it stays smooth however large it is and however near it comes.
     *
     * @param middle seen from the camera
     */
    private static void front(VertexConsumer out, Matrix4f matrix, Vec3 middle, double radius, float strength, float[] color) {
        double away = middle.length();
        Vec3 axis = away < 1.0E-3 ? new Vec3(0, 1, 0) : middle.scale(-1 / away);
        Vec3 side = axis.cross(Math.abs(axis.y) > 0.9 ? new Vec3(1, 0, 0) : new Vec3(0, 1, 0)).normalize(), other = axis.cross(side);
        // from outside, the angle at which its edge is seen
        double edge = away > radius ? Math.acos(radius / away) : 0;
        Vec3[] last = null;
        float[] lastAlpha = null;
        for (int i = edge > 0 ? 0 : FRONT_NEAR; i <= FRONT_NEAR + FRONT_FAR; i++) {
            double beyond = Math.max(0, i - FRONT_NEAR) / (double) FRONT_FAR;
            double angle = i < FRONT_NEAR ? edge * Math.sin(Math.PI / 2 * i / FRONT_NEAR) : edge + (Math.PI - edge) * beyond * beyond;
            Vec3[] ring = new Vec3[FRONT_AROUND + 1];
            float[] alpha = new float[FRONT_AROUND + 1];
            for (int k = 0; k <= FRONT_AROUND; k++) {
                double turn = Math.PI * 2 * (k % FRONT_AROUND) / FRONT_AROUND;
                Vec3 way = axis.scale(Math.cos(angle)).add(side.scale(Math.sin(angle) * Math.cos(turn))).add(other.scale(Math.sin(angle) * Math.sin(turn)));
                Vec3 at = middle.add(way.scale(radius));
                double along = 1 - Math.abs(at.normalize().dot(way));
                ring[k] = at;
                alpha[k] = strength * ripple(way) * (float) (FRONT_THIN + (FRONT_EDGE - FRONT_THIN) * along * along * along);
            }
            for (int k = 0; last != null && k < FRONT_AROUND; k++) {
                far(out, matrix, last[k], color, lastAlpha[k]);
                far(out, matrix, last[k + 1], color, lastAlpha[k + 1]);
                far(out, matrix, ring[k + 1], color, alpha[k + 1]);
                far(out, matrix, ring[k], color, alpha[k]);
            }
            last = ring;
            lastAlpha = alpha;
        }
    }

    /** Lightning that runs along the front and bows off it. */
    private static void frontArcs(VertexConsumer out, Matrix4f matrix, Wave wave, Vec3 middle, double radius, float strength) {
        double away = middle.length();
        Vec3 near = away < 1.0E-3 ? new Vec3(0, 1, 0) : middle.scale(-1 / away);
        double close = Mth.clamp(Math.abs(away - radius), Math.min(FRONT_ARC_SMALLEST, radius), radius);
        for (int i = 0; i < FRONT_ARCS; i++) {
            Random random = new Random(((wave.ticks + i) / ARC_TICKS) * 341873128712L + i * 132897987541L + (long) wave.at.z);
            boolean anywhere = i % 2 == 0;
            double size = anywhere ? Math.min(radius, close * 3) : close;
            Vec3 from = StormOrbRenderer.direction(random);
            if (!anywhere) {
                from = near.add(from.scale(1.6 * size / radius)).normalize();
            }
            Vec3 to = from.add(StormOrbRenderer.direction(random).scale((0.4 + 0.5 * random.nextDouble()) * size / radius)).normalize();
            double height = (0.05 + 0.15 * random.nextDouble()) * size;
            double width = FRONT_ARC_WIDTH * size * (0.6 + 0.8 * random.nextDouble());
            Vec3 last = middle.add(from.scale(radius));
            for (int k = 1; k <= ARC_PARTS; k++) {
                double part = k / (double) ARC_PARTS;
                Vec3 next = middle.add(from.lerp(to, part).normalize().scale(radius + height * 4 * part * (1 - part)));
                if (k < ARC_PARTS) {
                    next = next.add(StormOrbRenderer.direction(random).scale(0.045 * size * random.nextDouble()));
                }
                double nearer = nearer(next);
                Vec3 a = last.scale(nearer(last)), b = next.scale(nearer);
                StormOrbRenderer.ribbon(out, matrix, a, b, Vec3.ZERO, (float) (width * nearer * 2.6), wave.bolt(), 0.6F * strength);
                StormOrbRenderer.ribbon(out, matrix, a, b, Vec3.ZERO, (float) (width * nearer), wave.boltCore(), 0.95F * strength);
                last = next;
            }
        }
    }

    /** Uneven patches, so that one can see it move. */
    private static float ripple(Vec3 way) {
        return (float) (0.8 + 0.2 * Math.sin(way.x * 17 + 3 * Math.sin(way.y * 11)) * Math.sin(way.z * 19 + 3 * Math.sin(way.x * 7)));
    }

    /** The game draws nothing beyond a certain distance. What is farther away is moved nearer on the line to the camera, which looks the same. */
    private static void far(VertexConsumer out, Matrix4f matrix, Vec3 at, float[] color, float alpha) {
        double nearer = nearer(at);
        vertex(out, matrix, (float) (at.x * nearer), (float) (at.y * nearer), (float) (at.z * nearer), color, alpha);
    }

    private static void fire(VertexConsumer out, Matrix4f matrix, float radius, float[] color, float alpha, float away) {
        ball(out, matrix, radius, color, away < radius ? alpha * INSIDE : alpha, away < radius);
    }

    /** From one place on the fire to another in a high bow, and every third one straight away from it. */
    private static void arcs(VertexConsumer out, Matrix4f matrix, Wave wave, float fire, Vec3 eye, float alpha) {
        for (int i = 0; i < ARCS; i++) {
            // not all of them at the same time
            Random random = new Random(((wave.ticks + i) / ARC_TICKS) * 341873128712L + i * 132897987541L + (long) wave.at.x);
            Vec3 from = upwards(random), way = StormOrbRenderer.direction(random);
            boolean away = i % 3 == 0;
            Vec3 to = away ? from.add(way.scale(0.4)).normalize() : from.add(way.scale(0.55 + 0.5 * random.nextDouble())).normalize();
            double height = away ? 0.35 + 0.45 * random.nextDouble() : 0.15 + 0.4 * random.nextDouble();
            float width = (float) (ARC_WIDTH * fire * (0.6 + 0.8 * random.nextDouble()));
            Vec3 last = from.scale(fire);
            for (int k = 1; k <= ARC_PARTS; k++) {
                double part = k / (double) ARC_PARTS;
                double above = away ? height * part : height * 4 * part * (1 - part);
                Vec3 next = from.lerp(to, part).normalize().scale(1 + above);
                if (k < ARC_PARTS || away) {
                    next = next.add(StormOrbRenderer.direction(random).scale(ARC_JAG * random.nextDouble()));
                }
                next = next.scale(fire);
                // thinner towards the loose end
                float w = away ? width * (float) (1.1 - part) : width;
                StormOrbRenderer.ribbon(out, matrix, last, next, eye, w * 2.6F, wave.bolt(), 0.55F * alpha);
                StormOrbRenderer.ribbon(out, matrix, last, next, eye, w, wave.boltCore(), 0.95F * alpha);
                last = next;
            }
        }
    }

    /** The lower half of the fire is mostly under the ground. */
    private static Vec3 upwards(Random random) {
        Vec3 way = StormOrbRenderer.direction(random);
        return new Vec3(way.x, Math.abs(way.y), way.z);
    }

    private static double nearer(Vec3 at) {
        return Math.min(1, 0.9 * Minecraft.getInstance().gameRenderer.getDepthFar() / Math.max(1, at.length()));
    }

    /** Only the side that is seen, so that every spot of the picture gets its color once. */
    private static void ball(VertexConsumer out, Matrix4f matrix, float radius, float[] color, float alpha, boolean inside) {
        for (int i = -UPWARDS; i < UPWARDS; i++) {
            float low = Mth.HALF_PI * i / UPWARDS, high = Mth.HALF_PI * (i + 1) / UPWARDS;
            float r0 = Mth.cos(low) * radius, y0 = Mth.sin(low) * radius, r1 = Mth.cos(high) * radius, y1 = Mth.sin(high) * radius;
            for (int k = 0; k < AROUND; k++) {
                float a = Mth.TWO_PI * k / AROUND, b = Mth.TWO_PI * (k + 1) / AROUND;
                float ax = Mth.cos(a), az = Mth.sin(a), bx = Mth.cos(b), bz = Mth.sin(b);
                if (inside) {
                    vertex(out, matrix, ax * r0, y0, az * r0, color, alpha);
                    vertex(out, matrix, bx * r0, y0, bz * r0, color, alpha);
                    vertex(out, matrix, bx * r1, y1, bz * r1, color, alpha);
                    vertex(out, matrix, ax * r1, y1, az * r1, color, alpha);
                } else {
                    vertex(out, matrix, ax * r1, y1, az * r1, color, alpha);
                    vertex(out, matrix, bx * r1, y1, bz * r1, color, alpha);
                    vertex(out, matrix, bx * r0, y0, bz * r0, color, alpha);
                    vertex(out, matrix, ax * r0, y0, az * r0, color, alpha);
                }
            }
        }
    }

    /** Brightest at the ground, and fading out above and below. Seen from both sides. */
    private static void wall(VertexConsumer out, Matrix4f matrix, Vec3 middle, double radius, float[] color, float alpha, float height) {
        for (int k = 0; k < FRONT_AROUND; k++) {
            double a = Math.PI * 2 * k / FRONT_AROUND, b = Math.PI * 2 * (k + 1) / FRONT_AROUND;
            Vec3 from = middle.add(Math.cos(a) * radius, 0, Math.sin(a) * radius), to = middle.add(Math.cos(b) * radius, 0, Math.sin(b) * radius);
            for (int up = -1; up <= 1; up += 2) {
                Vec3 fromEnd = from.add(0, up * height, 0), toEnd = to.add(0, up * height, 0);
                far(out, matrix, from, color, alpha);
                far(out, matrix, to, color, alpha);
                far(out, matrix, toEnd, color, 0);
                far(out, matrix, fromEnd, color, 0);
                far(out, matrix, fromEnd, color, 0);
                far(out, matrix, toEnd, color, 0);
                far(out, matrix, to, color, alpha);
                far(out, matrix, from, color, alpha);
            }
        }
    }

    private static void vertex(VertexConsumer out, Matrix4f matrix, float x, float y, float z, float[] color, float alpha) {
        out.vertex(matrix, x, y, z).color(color[0], color[1], color[2], alpha).endVertex();
    }
}
