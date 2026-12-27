package stonesarsenal.ssiar.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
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

/** Draws the blast of a red orb: a ball of fire that swells and fades, and the front of the shockwave, a thin dome with a bright wall at its foot.
 * The screen trembles from the moment of the blast, and is shaken hard when the front comes past. The damage is done by {@link Shockwave}. */
public final class ShockwaveRenderer {
    private static final int AROUND = 72, UPWARDS = 12;
    private static final float[] HOT = {1, 0.78F, 0.6F};
    private static final float[] RED = {1, 0.12F, 0.06F};
    private static final int FIRE_TICKS = 60;
    private static final float FIRE_RADIUS = 72;
    private static final float WALL_HEIGHT = 22;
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
                double front = wave.ticks * wave.blast.speed();
                if (wave.hit < 0 && front <= wave.blast.reach() && camera.distanceTo(wave.at) <= front) {
                    wave.hit = wave.ticks;
                    wave.force = 1 - 0.7F * (float) (front / wave.blast.reach());
                }
            }
        }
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
        for (Wave wave : WAVES) {
            float age = wave.ticks + event.getPartialTick();
            pose.pushPose();
            pose.translate(wave.at.x - camera.x, wave.at.y - camera.y, wave.at.z - camera.z);
            Matrix4f matrix = pose.last().pose();
            if (age < FIRE_TICKS) {
                float fade = 1 - age / FIRE_TICKS;
                float fire = FIRE_RADIUS * wave.blast.power() * (1 - (float) Math.pow(1 - Math.min(1, age / 18), 3));
                dome(out, matrix, fire * 0.55F, HOT, 0.8F * fade, true);
                dome(out, matrix, fire * 0.8F, RED, 0.5F * fade, true);
                dome(out, matrix, fire, RED, 0.3F * fade, true);
            }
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
