package stonesarsenal.ssiar.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import org.joml.Matrix4f;
import stonesarsenal.ssiar.WhiteArcs;

import java.util.List;
import java.util.Random;

/** Draws a white charge while it is held: arcs that jump off the rifle to whoever stands around, to the ground and into the air, and the glare around the ball itself. */
public final class WhiteArcsRenderer {
    private static final float[] EDGE = {0.72F, 0.86F, 1}, CORE = {1, 1, 1};
    private static final int LOOSE = 9, FLICKER = 3;
    /** The sky lights up like in a thunderstorm, once in about this many ticks. */
    private static final int FLASH_EVERY = 14;
    private static final float GLARE = 2.6F, GLARE_OWN = 1.7F;
    /** Blocks from the camera at which a bolt is as wide as it should be. */
    private static final double FULL_WIDTH = 5;

    private WhiteArcsRenderer() {
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        Minecraft minecraft = Minecraft.getInstance();
        if (event.phase == TickEvent.Phase.END && minecraft.level != null && !minecraft.isPaused() && !ChargeHum.whites().isEmpty() && minecraft.level.random.nextInt(FLASH_EVERY) == 0) {
            minecraft.level.setSkyFlashTime(2);
        }
    }

    @SubscribeEvent
    public static void onRender(RenderLevelStageEvent event) {
        Minecraft minecraft = Minecraft.getInstance();
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_PARTICLES || minecraft.level == null) {
            return;
        }
        List<LivingEntity> shooters = ChargeHum.whites();
        if (shooters.isEmpty()) {
            return;
        }
        MultiBufferSource.BufferSource buffers = minecraft.renderBuffers().bufferSource();
        VertexConsumer out = buffers.getBuffer(RenderType.lightning());
        Vec3 camera = event.getCamera().getPosition();
        PoseStack pose = event.getPoseStack();
        Matrix4f matrix = pose.last().pose();
        for (LivingEntity shooter : shooters) {
            if (shooter.level() != minecraft.level) {
                continue;
            }
            boolean own = shooter == minecraft.getCameraEntity() && minecraft.options.getCameraType().isFirstPerson();
            Vec3 muzzle = ball(shooter, own, event.getPartialTick());
            Vec3 from = muzzle.subtract(camera);
            Random random = new Random(shooter.getId() * 31L + shooter.tickCount / FLICKER);
            for (LivingEntity target : WhiteArcs.targets(shooter)) {
                Vec3 to = target.getPosition(event.getPartialTick()).add(0, target.getBbHeight() * 0.55, 0).subtract(camera);
                for (int i = 0; i < 3; i++) {
                    bolt(out, matrix, from, to, 0.03F, random);
                }
            }
            for (int i = 0; i < LOOSE; i++) {
                Vec3 end = muzzle.add(StormOrbRenderer.direction(random).scale(WhiteArcs.REACH * (0.4 + 0.6 * random.nextDouble())));
                HitResult hit = minecraft.level.clip(new ClipContext(muzzle, end, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, shooter));
                bolt(out, matrix, from, hit.getLocation().subtract(camera), 0.018F, random);
            }
            float glare = own ? GLARE_OWN : GLARE;
            pose.pushPose();
            pose.translate(from.x, from.y, from.z);
            pose.mulPose(event.getCamera().rotation());
            Matrix4f facing = pose.last().pose();
            StormOrbRenderer.disc(out, facing, glare, EDGE, 0.5F, 0);
            StormOrbRenderer.disc(out, facing, glare * 0.55F, CORE, 0.9F, 0.02F);
            StormOrbRenderer.disc(out, facing, glare * 0.3F, CORE, 1, 0.04F);
            pose.popPose();
        }
        buffers.endBatch(RenderType.lightning());
    }

    /** Where the ball is seen: the shooter holds the rifle high and to the side. */
    private static Vec3 ball(LivingEntity shooter, boolean own, float partialTick) {
        if (!own) {
            return LightningRenderer.muzzle(shooter, partialTick);
        }
        Vec3 look = shooter.getViewVector(partialTick), right = Vec3.directionFromRotation(0, shooter.getViewYRot(partialTick) + 90);
        return shooter.getEyePosition(partialTick).add(look.scale(1.5)).add(right.scale(0.85)).add(right.cross(look).scale(0.4));
    }

    /** Like the bolts of the orb, but thinner near the camera, or those right in front of the shooter's eyes would cover the picture. */
    private static void bolt(VertexConsumer out, Matrix4f matrix, Vec3 from, Vec3 to, float width, Random random) {
        int parts = Math.max(5, (int) (from.distanceTo(to) * 2.2));
        Vec3 last = from;
        for (int i = 1; i <= parts; i++) {
            Vec3 next = from.lerp(to, i / (double) parts);
            if (i < parts) {
                next = next.add(StormOrbRenderer.direction(random).scale(0.32 * random.nextDouble()));
            }
            float thin = width * (float) Mth.clamp(last.add(next).length() / 2 / FULL_WIDTH, 0.12, 1);
            StormOrbRenderer.ribbon(out, matrix, last, next, Vec3.ZERO, thin * 2.6F, EDGE, 0.5F);
            StormOrbRenderer.ribbon(out, matrix, last, next, Vec3.ZERO, thin, CORE, 0.95F);
            last = next;
        }
    }
}
