package stonesarsenal.quartermaster.client;

import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.resources.ResourceLocation;
import stonesarsenal.quartermaster.Quartermaster;
import stonesarsenal.quartermaster.QuartermasterFight;

/** A man in a long coat with a peaked cap, a breathing mask and one lens. The texture is painted in guns/quartermaster/build.py, which has the same boxes at the same places. */
public final class QuartermasterModel extends HumanoidModel<Quartermaster> {
    static final ModelLayerLocation LAYER = new ModelLayerLocation(new ResourceLocation(QuartermasterFight.ID, "quartermaster"), "main");

    QuartermasterModel(ModelPart root) {
        super(root);
    }

    /** He is fast, and at full swing his feet would leave the ground. */
    @Override
    public void setupAnim(Quartermaster boss, float walked, float speed, float age, float headYaw, float headPitch) {
        super.setupAnim(boss, walked, Math.min(speed, 0.55F), age, headYaw, headPitch);
    }

    static LayerDefinition create() {
        MeshDefinition mesh = HumanoidModel.createMesh(CubeDeformation.NONE, 0);
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("hat", CubeListBuilder.create(), PartPose.ZERO);
        PartDefinition head = root.addOrReplaceChild("head", CubeListBuilder.create().texOffs(0, 0).addBox(-4, -8, -4, 8, 8, 8), PartPose.ZERO);
        head.addOrReplaceChild("cap", CubeListBuilder.create().texOffs(64, 0).addBox(-4.5F, -10, -4.5F, 9, 3, 9, new CubeDeformation(0.1F)).texOffs(64, 14).addBox(-4.5F, -7.7F, -7.3F, 9, 1, 3), PartPose.rotation(-0.06F, 0, 0));
        head.addOrReplaceChild("mask", CubeListBuilder.create().texOffs(64, 20).addBox(0.4F, -5.9F, -4.9F, 3, 3, 1).texOffs(76, 20).addBox(-2.5F, -3, -5.6F, 5, 3, 2), PartPose.ZERO);
        PartDefinition body = root.addOrReplaceChild("body", CubeListBuilder.create().texOffs(16, 16).addBox(-4, 0, -2, 8, 12, 4, new CubeDeformation(0.2F)), PartPose.ZERO);
        body.addOrReplaceChild("collar", CubeListBuilder.create().texOffs(64, 66).addBox(-4.5F, -1.4F, -2.5F, 9, 3, 5), PartPose.ZERO);
        CubeListBuilder belt = CubeListBuilder.create();
        for (float x : new float[]{-4, -1.9F, 1.9F}) {
            belt.texOffs(64, 56).addBox(x, 9.4F, -3.1F, 2, 3, 1);
        }
        for (float x : new float[]{-5.3F, 3.3F}) {
            belt.texOffs(72, 56).addBox(x, 9.5F, -1, 2, 5, 2);
        }
        body.addOrReplaceChild("belt", belt, PartPose.ZERO);
        CubeDeformation coat = new CubeDeformation(0.1F);
        root.addOrReplaceChild("right_arm", CubeListBuilder.create().texOffs(40, 16).addBox(-3, -2, -2, 4, 12, 4, coat).texOffs(64, 44).addBox(-3.7F, -2.9F, -2.5F, 5, 4, 5), PartPose.offset(-5, 2, 0));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create().texOffs(32, 48).addBox(-1, -2, -2, 4, 12, 4, coat).texOffs(84, 44).addBox(-1.3F, -2.9F, -2.5F, 5, 4, 5), PartPose.offset(5, 2, 0));
        CubeDeformation skirt = new CubeDeformation(0.35F);
        root.addOrReplaceChild("right_leg", CubeListBuilder.create().texOffs(0, 16).addBox(-2, 0, -2, 4, 12, 4).texOffs(64, 28).addBox(-2, -0.3F, -2, 4, 8, 4, skirt), PartPose.offset(-1.9F, 12, 0));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create().texOffs(16, 48).addBox(-2, 0, -2, 4, 12, 4).texOffs(84, 28).addBox(-2, -0.3F, -2, 4, 8, 4, skirt), PartPose.offset(1.9F, 12, 0));
        return LayerDefinition.create(mesh, 128, 128);
    }
}
