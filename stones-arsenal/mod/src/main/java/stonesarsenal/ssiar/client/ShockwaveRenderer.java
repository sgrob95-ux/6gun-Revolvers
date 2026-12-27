package stonesarsenal.ssiar.client;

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
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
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

/** Draws the blast of a red orb: a ball of fire that swells and fades, and the front of the shockwave, a thin dome with a bright wall at its foot.
 * The screen trembles from the moment of the blast, and is shaken hard when the front comes past. The damage is done by {@link Shockwave}. */
public final class ShockwaveRenderer {
    private static final int AROUND = 72, UPWARDS = 12;
    private static final float[] HOT = {1, 0.78F, 0.6F};
    private static final float[] RED = {1, 0.12F, 0.06F};
    /** The fire: how long it takes to swell and to burn out, and how large it gets, both without and with the surge grip. */
    private static final int SWELL_TICKS = 18, SWELL_TICKS_GRIP = 45, FIRE_TICKS = 60, FIRE_TICKS_GRIP = 130;
    private static final float FIRE_RADIUS = 72, FIRE_RADIUS_GRIP = FIRE_RADIUS * 2 * 6;
    /** What is left of its color for somebody inside, who would see nothing else otherwise. */
    private static final float INSIDE = 0.4F;
    private static final float WALL_HEIGHT = 22;
    /** Lightning that jumps off the fire with the surge grip: how many arcs at once, and the ticks until one jumps somewhere else. The rest is in parts of the size of the fire. */
    private static final int ARCS = 18, ARC_TICKS = 5, ARC_PARTS = 16;
    private static final double ARC_WIDTH = 0.0065, ARC_JAG = 0.055;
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
        private int ticks;
        /** When the front reached the camera, -1 before that, and what was left of its force there. */
        private int hit = -1;
        private float force;

        private Wave(ClientLevel level, Blast blast) {
            this.level = level;
            this.blast = blast;
            this.at = blast.at();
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
            level.playLocalSound(at.x, at.y, at.z, Ssiar.RED_BURST.get(), SoundSource.PLAYERS, VOLUME * blast.power(), blast.power() > 1 ? 0.8F : 1, false);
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
            WAVES.removeIf(wave -> wave.level != minecraft.level || ++wave.ticks * wave.blast.speed() > wave.blast.reach() + JOLT_TICKS * wave.blast.speed());
            Vec3 camera = minecraft.gameRenderer.getMainCamera().getPosition();
            for (Wave wave : WAVES) {
                if (wave.blast.power() > 1 && wave.ticks < FIRE_TICKS_GRIP && wave.ticks % 3 == 0 && camera.distanceTo(wave.at) < wave.blast.reach()) {
                    crackle(wave.level, camera);
                }
                double front = wave.ticks * wave.blast.speed();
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
            most = Math.max(most, JOLT * 1.5F * wave.blast.power());
            float age = wave.ticks + (float) event.getPartialTick();
            if (event.getCamera().getPosition().distanceTo(wave.at) <= wave.blast.reach()) {
                swing += TREMBLE * wave.blast.power() * settle(age / TREMBLE_TICKS);
            }
            if (wave.hit >= 0) {
                swing += JOLT * wave.blast.power() * wave.force * settle((age - wave.hit) / JOLT_TICKS);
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
        VertexConsumer out = buffers.getBuffer(RenderType.lightning());
        Vec3 camera = event.getCamera().getPosition();
        PoseStack pose = event.getPoseStack();
        // the light of the fire goes through the fog in which the land ends
        float fogStart = RenderSystem.getShaderFogStart(), fogEnd = RenderSystem.getShaderFogEnd();
        FogRenderer.setupNoFog();
        // light only adds to what is behind it, and red would look pink before the sky, so the arcs cover it instead
        BufferBuilder bolts = Tesselator.getInstance().getBuilder();
        bolts.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_COLOR);
        for (Wave wave : WAVES) {
            float age = wave.ticks + event.getPartialTick();
            boolean grip = wave.blast.power() > 1;
            int burn = grip ? FIRE_TICKS_GRIP : FIRE_TICKS;
            if (age < burn) {
                float fade = 1 - age / burn;
                float fire = (grip ? FIRE_RADIUS_GRIP : FIRE_RADIUS) * (1 - (float) Math.pow(1 - Math.min(1, age / (grip ? SWELL_TICKS_GRIP : SWELL_TICKS)), 3));
                float away = (float) camera.distanceTo(wave.at);
                // the game draws nothing beyond a certain distance, so a fire that large is drawn smaller and nearer, which looks the same
                float nearer = Math.min(1, 0.9F * Minecraft.getInstance().gameRenderer.getDepthFar() / (away + fire));
                pose.pushPose();
                pose.translate((wave.at.x - camera.x) * nearer, (wave.at.y - camera.y) * nearer, (wave.at.z - camera.z) * nearer);
                pose.scale(nearer, nearer, nearer);
                Matrix4f around = pose.last().pose();
                fire(out, around, fire * 0.55F, HOT, 0.8F * fade, away);
                fire(out, around, fire * 0.8F, RED, 0.5F * fade, away);
                fire(out, around, fire, RED, 0.3F * fade, away);
                if (grip) {
                    arcs(bolts, around, wave, fire, camera.subtract(wave.at), Mth.sqrt(fade));
                }
                pose.popPose();
            }
        }
        buffers.endBatch(RenderType.lightning());
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        RenderSystem.disableCull();
        RenderSystem.enableDepthTest();
        RenderSystem.depthMask(false);
        RenderSystem.setShader(GameRenderer::getPositionColorShader);
        BufferUploader.drawWithShader(bolts.end());
        RenderSystem.depthMask(true);
        RenderSystem.enableCull();
        RenderSystem.disableBlend();
        RenderSystem.setShaderFogStart(fogStart);
        RenderSystem.setShaderFogEnd(fogEnd);
        out = buffers.getBuffer(RenderType.lightning());
        for (Wave wave : WAVES) {
            float age = wave.ticks + event.getPartialTick();
            pose.pushPose();
            pose.translate(wave.at.x - camera.x, wave.at.y - camera.y, wave.at.z - camera.z);
            Matrix4f matrix = pose.last().pose();
            float radius = (float) (age * wave.blast.speed());
            if (radius > wave.blast.reach()) {
                pose.popPose();
                continue;
            }
            float left = Mth.sqrt(Math.max(0, 1 - radius / (float) wave.blast.reach()));
            dome(out, matrix, radius, RED, 0.16F * left, false);
            wall(out, matrix, radius, HOT, 0.75F * left, WALL_HEIGHT * wave.blast.power() * 0.35F);
            wall(out, matrix, radius * 0.985F, RED, 0.6F * left, WALL_HEIGHT * wave.blast.power());
            pose.popPose();
        }
        buffers.endBatch(RenderType.lightning());
    }

    private static void fire(VertexConsumer out, Matrix4f matrix, float radius, float[] color, float alpha, float away) {
        dome(out, matrix, radius, color, away < radius ? alpha * INSIDE : alpha, true);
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
                StormOrbRenderer.ribbon(out, matrix, last, next, eye, w * 2.6F, StormOrbRenderer.RED, 0.55F * alpha);
                StormOrbRenderer.ribbon(out, matrix, last, next, eye, w, StormOrbRenderer.RED_WHITE, 0.95F * alpha);
                last = next;
            }
        }
    }

    /** The lower half of the fire is mostly under the ground. */
    private static Vec3 upwards(Random random) {
        Vec3 way = StormOrbRenderer.direction(random);
        return new Vec3(way.x, Math.abs(way.y), way.z);
    }

    private static void dome(VertexConsumer out, Matrix4f matrix, float radius, float[] color, float alpha, boolean whole) {
        for (int i = whole ? -UPWARDS : 0; i < UPWARDS; i++) {
            float low = Mth.HALF_PI * i / UPWARDS, high = Mth.HALF_PI * (i + 1) / UPWARDS;
            // the front fades towards its top
            float below = whole ? alpha : alpha * (1 - i / (float) UPWARDS), above = whole ? alpha : alpha * (1 - (i + 1) / (float) UPWARDS);
            band(out, matrix, Mth.cos(low) * radius, Mth.sin(low) * radius, below, Mth.cos(high) * radius, Mth.sin(high) * radius, above, color);
        }
    }

    /** Brightest at the height of the blast, and fading out above and below. */
    private static void wall(VertexConsumer out, Matrix4f matrix, float radius, float[] color, float alpha, float height) {
        band(out, matrix, radius, -height, 0, radius, 0, alpha, color);
        band(out, matrix, radius, 0, alpha, radius, height, 0, color);
    }

    /** A ring from one radius and height to another, seen from both sides. */
    private static void band(VertexConsumer out, Matrix4f matrix, float r0, float y0, float alpha0, float r1, float y1, float alpha1, float[] color) {
        for (int i = 0; i < AROUND; i++) {
            float a = Mth.TWO_PI * i / AROUND, b = Mth.TWO_PI * (i + 1) / AROUND;
            float ax = Mth.cos(a), az = Mth.sin(a), bx = Mth.cos(b), bz = Mth.sin(b);
            vertex(out, matrix, ax * r0, y0, az * r0, color, alpha0);
            vertex(out, matrix, bx * r0, y0, bz * r0, color, alpha0);
            vertex(out, matrix, bx * r1, y1, bz * r1, color, alpha1);
            vertex(out, matrix, ax * r1, y1, az * r1, color, alpha1);
            vertex(out, matrix, ax * r1, y1, az * r1, color, alpha1);
            vertex(out, matrix, bx * r1, y1, bz * r1, color, alpha1);
            vertex(out, matrix, bx * r0, y0, bz * r0, color, alpha0);
            vertex(out, matrix, ax * r0, y0, az * r0, color, alpha0);
        }
    }

    private static void vertex(VertexConsumer out, Matrix4f matrix, float x, float y, float z, float[] color, float alpha) {
        out.vertex(matrix, x, y, z).color(color[0], color[1], color[2], alpha).endVertex();
    }
}
