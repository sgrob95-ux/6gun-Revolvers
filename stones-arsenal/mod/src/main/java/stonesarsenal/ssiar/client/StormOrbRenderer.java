package stonesarsenal.ssiar.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;
import stonesarsenal.ssiar.StormOrb;

import java.util.Random;

/** Draws a storm orb out of light alone: soft discs that face the camera, bolts that dance around it and bolts to whatever it strikes. */
public final class StormOrbRenderer extends EntityRenderer<StormOrb> {
    private static final int SIDES = 20;
    static final float[] WHITE = {0.88F, 0.96F, 1};
    static final float[] BLUE = {0.16F, 0.5F, 1};
    static final float[] RED_WHITE = {1, 0.8F, 0.72F};
    static final float[] RED = {1, 0.07F, 0.04F};
    /** Of the white orb, which goes over into plain white in the middle. */
    static final float[] PALE = {0.72F, 0.86F, 1}, BRIGHT = {1, 1, 1};
    /** Bolts to something far away have no more parts than this. */
    private static final int MOST_PARTS = 40;
    /** With the surge grip a red one goes from red to dark red, back and on to light red, in this many ticks: shades() in guns/ssiar/guns.py. */
    private static final int SHADE_TICKS = 40;
    private static final float[] DARK = {0.3F, 0, 0.01F}, DARK_CORE = {0.6F, 0.12F, 0.1F}, LIGHT = {1, 0.42F, 0.34F}, LIGHT_CORE = {1, 0.95F, 0.92F};
    /** Ticks from one shape of the lightning to the next. */
    private static final int FLICKER = 2;

    StormOrbRenderer(EntityRendererProvider.Context context) {
        super(context);
    }

    @Override
    public void render(StormOrb orb, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        super.render(orb, yaw, partialTick, pose, buffers, light);
        VertexConsumer out = buffers.getBuffer(RenderType.lightning());
        float age = orb.tickCount + partialTick;
        boolean red = orb.isRed(), white = orb.isWhite();
        float[] color = white ? PALE : red ? RED : BLUE;
        float[] core = white ? BRIGHT : red ? RED_WHITE : WHITE;
        if (red && !white && orb.strength() > 1) {
            float shade = Mth.sin(Mth.TWO_PI * age / SHADE_TICKS);
            color = mix(RED, shade > 0 ? DARK : LIGHT, Math.abs(shade));
            core = mix(RED_WHITE, shade > 0 ? DARK_CORE : LIGHT_CORE, Math.abs(shade));
        }
        // a red one is faster, so it can grow faster without getting into the shooter's eyes
        float size = Math.min(orb.size(), 0.45F + age * (white ? 5 : red ? 1.05F : 0.14F)) * (1 + 0.06F * Mth.sin(age * 1.3F));
        Vec3 center = orb.getPosition(partialTick).add(0, orb.getBbHeight() / 2, 0);
        Vec3 eye = this.entityRenderDispatcher.camera.getPosition().subtract(center);
        pose.pushPose();
        pose.translate(0, orb.getBbHeight() / 2, 0);
        Matrix4f matrix = pose.last().pose();
        Random random = new Random(orb.getId() * 31L + orb.tickCount / FLICKER);
        for (int i = 0; i < (white ? 40 : 6 + 6 * orb.power()); i++) {
            Vec3 a = direction(random).scale(0.3 * size);
            Vec3 b = direction(random).scale((0.6 + 0.35 * random.nextDouble()) * size);
            bolt(out, matrix, a, b, eye, 0.011F * size, 4, 0.16 * size, random, color, core);
        }
        for (LivingEntity target : orb.targets()) {
            Vec3 to = target.getPosition(partialTick).add(0, target.getBbHeight() * 0.55, 0).subtract(center);
            int parts = Mth.clamp((int) (to.length() * 1.5), 8, MOST_PARTS);
            for (int i = 0; i < 2; i++) {
                bolt(out, matrix, to.normalize().scale(0.25), to, eye, (white ? 0.15F : 0.035F) * (1 + 0.6F * orb.power()), parts, Math.max(0.28, 0.4 * to.length() / parts), random, color, core);
            }
        }
        pose.mulPose(this.entityRenderDispatcher.cameraOrientation());
        Matrix4f facing = pose.last().pose();
        if (white) {
            disc(out, facing, 2.2F * size, color, 0.35F, -0.02F);
        }
        disc(out, facing, 0.95F * size, color, white ? 0.8F : 0.42F, 0.00F);
        disc(out, facing, 0.55F * size, color, 0.75F, 0.02F);
        disc(out, facing, 0.34F * size, core, 1.0F, 0.04F);
        pose.popPose();
    }

    private static float[] mix(float[] from, float[] to, float part) {
        return new float[]{Mth.lerp(part, from[0], to[0]), Mth.lerp(part, from[1], to[1]), Mth.lerp(part, from[2], to[2])};
    }

    static Vec3 direction(Random random) {
        return new Vec3(random.nextGaussian(), random.nextGaussian(), random.nextGaussian()).normalize();
    }

    /** Bright in the middle and clear at the edge. */
    static void disc(VertexConsumer out, Matrix4f matrix, float radius, float[] color, float alpha, float z) {
        for (int i = 0; i < SIDES; i++) {
            float a = Mth.TWO_PI * i / SIDES;
            float b = Mth.TWO_PI * (i + 1) / SIDES;
            float ax = Mth.cos(a) * radius, ay = Mth.sin(a) * radius, bx = Mth.cos(b) * radius, by = Mth.sin(b) * radius;
            // from the middle to half way it fades slowly, from there to nothing
            vertex(out, matrix, 0, 0, z, color, alpha);
            vertex(out, matrix, 0, 0, z, color, alpha);
            vertex(out, matrix, bx / 2, by / 2, z, color, alpha * 0.55F);
            vertex(out, matrix, ax / 2, ay / 2, z, color, alpha * 0.55F);
            vertex(out, matrix, ax / 2, ay / 2, z, color, alpha * 0.55F);
            vertex(out, matrix, bx / 2, by / 2, z, color, alpha * 0.55F);
            vertex(out, matrix, bx, by, z, color, 0);
            vertex(out, matrix, ax, ay, z, color, 0);
        }
    }

    /** A jagged line of light from a to b, once wide and colored and once thin and almost white. */
    static void bolt(VertexConsumer out, Matrix4f matrix, Vec3 a, Vec3 b, Vec3 eye, float width, int parts, double jag, Random random, float[] color, float[] core) {
        Vec3 from = a;
        for (int i = 1; i <= parts; i++) {
            Vec3 to = a.lerp(b, i / (double) parts);
            if (i < parts) {
                to = to.add(direction(random).scale(jag * random.nextDouble()));
            }
            ribbon(out, matrix, from, to, eye, width * 2.6F, color, 0.5F);
            ribbon(out, matrix, from, to, eye, width, core, 0.95F);
            from = to;
        }
    }

    static void ribbon(VertexConsumer out, Matrix4f matrix, Vec3 a, Vec3 b, Vec3 eye, float width, float[] color, float alpha) {
        Vec3 side = b.subtract(a).cross(eye.subtract(a)).normalize().scale(width);
        vertex(out, matrix, a.subtract(side), color, alpha);
        vertex(out, matrix, a.add(side), color, alpha);
        vertex(out, matrix, b.add(side), color, alpha);
        vertex(out, matrix, b.subtract(side), color, alpha);
    }

    private static void vertex(VertexConsumer out, Matrix4f matrix, Vec3 p, float[] color, float alpha) {
        vertex(out, matrix, (float) p.x, (float) p.y, (float) p.z, color, alpha);
    }

    private static void vertex(VertexConsumer out, Matrix4f matrix, float x, float y, float z, float[] color, float alpha) {
        out.vertex(matrix, x, y, z).color(color[0], color[1], color[2], alpha).endVertex();
    }

    @Override
    protected int getBlockLightLevel(StormOrb orb, BlockPos pos) {
        return 15;
    }

    @Override
    public ResourceLocation getTextureLocation(StormOrb orb) {
        return TextureAtlas.LOCATION_BLOCKS;
    }
}
