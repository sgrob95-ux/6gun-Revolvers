package stonesarsenal.harness.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.EntityModelSet;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import stonesarsenal.StonesArsenal;
import stonesarsenal.harness.HarnessItem;
import stonesarsenal.harness.HarnessWeapon;
import stonesarsenal.harness.HarnessWeapons;

/** The harness on the back: straps and frame. HarnessClient draws the weapons on it. */
public final class HarnessLayer<T extends LivingEntity, M extends HumanoidModel<T>> extends RenderLayer<T, M> {
    static final ModelLayerLocation HARNESS = new ModelLayerLocation(new ResourceLocation(StonesArsenal.ID, "gun_harness"), "main");
    private static final ResourceLocation TEXTURE = new ResourceLocation(StonesArsenal.ID, "textures/entity/gun_harness.png");
    private final ModelPart harness;

    HarnessLayer(RenderLayerParent<T, M> parent, EntityModelSet models) {
        super(parent);
        this.harness = models.bakeLayer(HARNESS);
    }

    static LayerDefinition harness() {
        MeshDefinition mesh = new MeshDefinition();
        var root = mesh.getRoot();
        root.addOrReplaceChild("straps", CubeListBuilder.create().texOffs(0, 0).addBox(-4, 0, -2, 8, 12, 4, new CubeDeformation(0.32F)), PartPose.ZERO);
        root.addOrReplaceChild("plate", CubeListBuilder.create().texOffs(0, 16).addBox(-2.5F, 1, 2.3F, 5, 9, 1), PartPose.ZERO);
        float depth = 0.9F;
        var frame = root.addOrReplaceChild("frame", CubeListBuilder.create().texOffs(24, 0).addBox(-0.75F, 1.5F, 0, 1.5F, 8, depth), PartPose.offset(0, 0, 3.2F));
        for (int i = 0; i < 2; i++) {
            float y = i == 0 ? 2 : 7.5F;
            frame.addOrReplaceChild("bar" + i, CubeListBuilder.create().texOffs(24, 16).addBox(-4.6F, y, depth - 0.4F, 9.2F, 1.2F, 0.8F), PartPose.ZERO);
            frame.addOrReplaceChild("clamps" + i, CubeListBuilder.create().texOffs(24, 20).addBox(-4.4F, y - 0.4F, depth, 2.6F, 2, 2.4F).texOffs(36, 20).addBox(1.8F, y - 0.4F, depth, 2.6F, 2, 2.4F), PartPose.ZERO);
        }
        return LayerDefinition.create(mesh, 64, 32);
    }

    @Override
    public void render(PoseStack pose, MultiBufferSource buffers, int light, T wearer, float swing, float swingAmount, float partialTick, float age, float headYaw, float headPitch) {
        ItemStack pack = HarnessItem.worn(wearer);
        if (pack.isEmpty() || wearer.isInvisible()) {
            return;
        }
        pose.pushPose();
        this.getParentModel().body.translateAndRotate(pose);
        this.harness.render(pose, buffers.getBuffer(RenderType.armorCutoutNoCull(TEXTURE)), light, OverlayTexture.NO_OVERLAY);
        float bodyPitch = this.getParentModel().body.xRot * 180 / (float) Math.PI;
        for (ItemStack mount : HarnessItem.mounts(pack)) {
            ItemStack gun = HarnessItem.guns(mount);
            HarnessWeapon weapon = HarnessWeapons.of(gun);
            if (weapon != null) {
                HarnessClient.render(pose, buffers, light, wearer, mount, gun, weapon, HarnessItem.isDouble(pack), partialTick, headYaw, headPitch, bodyPitch);
            }
        }
        pose.popPose();
    }
}
