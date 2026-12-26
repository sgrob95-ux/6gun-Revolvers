package stonesarsenal.swarm.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import stonesarsenal.StonesArsenal;
import stonesarsenal.harness.HarnessWeapon;
import stonesarsenal.harness.client.HarnessClient;
import stonesarsenal.harness.client.HarnessModel;

/** The launcher on the harness: upright on the back, then up a mast and level over the head, where it turns with the wearer's view. */
public final class SwarmModel implements HarnessModel {
    private static final ResourceLocation TEXTURE = new ResourceLocation(StonesArsenal.ID, "textures/entity/gun_harness.png");
    /** The middle of the box in the gun's model, and the size it is drawn at. */
    private static final float X = -1.93F, Y = 8.93F, Z = -4;
    private static final float SCALE = 0.6F;
    /** All in pixels of the wearer's model: the middle of the box when it is down and when it is up, and the mast. */
    private static final float DOWN_Y = 6, DOWN_Z = 6.6F;
    private static final float UP_Y = -13;
    /** With another weapon at the right shoulder, box and mast sit this far to the left until the box is up. */
    private static final float ASIDE = 1.6F;
    private static final float MAST_Z = 3.5F;
    private static final float MAST_BOTTOM = 9;
    private static final float HALF_HEIGHT = 1.8F;
    /** It cannot tilt further than this without hitting the head or the mast. */
    private static final float MOST_UP = 40, MOST_DOWN = 30;
    private final ModelPart mast;

    private SwarmModel() {
        MeshDefinition mesh = new MeshDefinition();
        // one pixel high, stretched to the length it needs
        mesh.getRoot().addOrReplaceChild("rod", CubeListBuilder.create().texOffs(24, 0).addBox(-0.6F, 0, 0, 1.2F, 1, 1), PartPose.ZERO);
        this.mast = LayerDefinition.create(mesh, 64, 32).bakeRoot();
    }

    public static void register(HarnessWeapon weapon) {
        HarnessClient.add(weapon, new SwarmModel());
    }

    /** First it goes up, and once it is clear of the shoulders it swings level. */
    private static float lift(State state) {
        return smooth(state.raised() / 0.65F);
    }

    private static float swing(State state) {
        return smooth((state.raised() - 0.45F) / 0.55F);
    }

    private static float smooth(float part) {
        return (float) Mth.smoothstep(Mth.clamp(part, 0, 1));
    }

    @Override
    public void place(PoseStack pose, State state) {
        float swing = swing(state);
        pose.translate(state.shared() ? ASIDE * (1 - swing) / 16 : 0, Mth.lerp(lift(state), DOWN_Y, UP_Y) / 16, Mth.lerp(swing, DOWN_Z, 0) / 16);
        pose.mulPose(Axis.XP.rotationDegrees(-state.bodyPitch() * swing));
        pose.mulPose(Axis.YP.rotationDegrees(state.headYaw() * swing));
        pose.mulPose(Axis.XP.rotationDegrees(Mth.clamp(state.headPitch(), -MOST_UP, MOST_DOWN) * swing));
        pose.mulPose(Axis.ZP.rotationDegrees(180));
        pose.mulPose(Axis.XP.rotationDegrees(90 * (1 - swing)));
        pose.scale(SCALE, SCALE, SCALE);
        pose.translate(X / 16, -Y / 16, -Z / 16);
    }

    @Override
    public void drawHolder(PoseStack pose, MultiBufferSource buffers, int light, State state) {
        float top = Mth.lerp(lift(state), DOWN_Y, UP_Y) + HALF_HEIGHT;
        for (int side = -1; side <= 1; side += 2) {
            pose.pushPose();
            pose.translate((side * 1.6F + (state.shared() ? ASIDE * (1 - swing(state)) : 0)) / 16, top / 16, MAST_Z / 16);
            pose.scale(1, MAST_BOTTOM - top, 1);
            this.mast.render(pose, buffers.getBuffer(RenderType.armorCutoutNoCull(TEXTURE)), light, OverlayTexture.NO_OVERLAY);
            pose.popPose();
        }
    }

    @Override
    public String reloadSound(int tick) {
        return switch (tick) {
            case 4 -> "m249/m249_reload_empty_cover_open";
            case 20 -> "m249/m249_reload_empty_magout";
            case 58 -> "m249/m249_reload_empty_magin";
            case 74 -> "m249/m249_reload_empty_cover_close";
            default -> null;
        };
    }
}
