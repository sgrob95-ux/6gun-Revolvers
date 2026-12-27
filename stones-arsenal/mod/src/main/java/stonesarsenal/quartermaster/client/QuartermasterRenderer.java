package stonesarsenal.quartermaster.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.HumanoidMobRenderer;
import net.minecraft.client.renderer.entity.layers.EyesLayer;
import net.minecraft.resources.ResourceLocation;
import stonesarsenal.quartermaster.Quartermaster;
import stonesarsenal.quartermaster.QuartermasterFight;

/** The gun in his hands comes from TaCZ, and HarnessClient adds the harness on his back. */
public final class QuartermasterRenderer extends HumanoidMobRenderer<Quartermaster, QuartermasterModel> {
    private static final ResourceLocation TEXTURE = new ResourceLocation(QuartermasterFight.ID, "textures/entity/quartermaster.png");
    private static final RenderType GLOW = RenderType.eyes(new ResourceLocation(QuartermasterFight.ID, "textures/entity/quartermaster_glow.png"));
    private static final float SCALE = 1.14F;

    public QuartermasterRenderer(EntityRendererProvider.Context context) {
        super(context, new QuartermasterModel(context.bakeLayer(QuartermasterModel.LAYER)), 0.6F);
        this.addLayer(new EyesLayer<>(this) {
            @Override
            public RenderType renderType() {
                return GLOW;
            }
        });
    }

    @Override
    public ResourceLocation getTextureLocation(Quartermaster boss) {
        return TEXTURE;
    }

    @Override
    protected void scale(Quartermaster boss, PoseStack pose, float partialTick) {
        pose.scale(SCALE, SCALE, SCALE);
    }
}
