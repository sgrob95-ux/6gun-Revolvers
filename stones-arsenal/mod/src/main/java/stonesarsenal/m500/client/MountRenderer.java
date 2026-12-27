package stonesarsenal.m500.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import com.tacz.guns.client.model.bedrock.BedrockModel;
import com.tacz.guns.client.model.bedrock.BedrockPart;
import com.tacz.guns.client.model.functional.MuzzleFlashRender;
import com.tacz.guns.client.model.functional.ShellRender;
import com.tacz.guns.client.particle.ThirdPersonMuzzleParticleManager;
import com.tacz.guns.client.resource.ClientAssetsManager;
import com.tacz.guns.client.resource.pojo.model.BedrockModelPOJO;
import com.tacz.guns.client.resource.pojo.model.BedrockVersion;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import stonesarsenal.m500.M500;
import stonesarsenal.m500.Mount;
import stonesarsenal.m500.MountEntity;
import stonesarsenal.mg3.Mg3;
import stonesarsenal.ssiar.Ssiar;

/** Draws the tripod and the rifle on it, also while somebody holds it: see ItemInHandLayerMixin. The model is made by guns/m500/tripod.py. */
public final class MountRenderer extends EntityRenderer<MountEntity> {
    private static final ResourceLocation MODEL = new ResourceLocation(M500.ID, "tripod");
    private static final ResourceLocation TEXTURE = new ResourceLocation(M500.ID, "textures/entity/tripod.png");
    /** Size of the rifle, the same as in a player's hands, and the place in its model that sits in the cradle. */
    private static final float SCALE = 0.75F;
    private static final float BORE = 8.5F, BORE_SSIAR = 9.6F, BORE_MG3 = 9.4F;
    private static final float TRUNNION = -6.5F, TRUNNION_SSIAR = -14.2F, TRUNNION_MG3 = -12.5F;
    /** The column rises when the rifle points up, so that the stock stays near the shoulder. */
    private static final float LIFT = 0.9F;
    private static final float LIFT_MIN = -0.12F;
    private static final float LIFT_MAX = 0.6F;
    private BedrockModelPOJO source;
    private BedrockModel model;

    MountRenderer(EntityRendererProvider.Context context) {
        super(context);
        this.shadowRadius = 0.6F;
    }

    @Override
    public void render(MountEntity mount, float entityYaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        super.render(mount, entityYaw, partialTick, pose, buffers, light);
        float yaw = mount.aimYaw(partialTick);
        float pitch = mount.aimPitch(partialTick);
        float lift = Mth.clamp(-LIFT * Mth.sin(pitch * Mth.DEG_TO_RAD), LIFT_MIN, LIFT_MAX);
        Player shooter = mount.shooter();
        Minecraft minecraft = Minecraft.getInstance();
        // in first person the rifle is in the shooter's own view already, and an empty fork would only stand in front of the scope
        boolean ownView = shooter != null && shooter == minecraft.getCameraEntity() && minecraft.options.getCameraType().isFirstPerson();
        BedrockModel model = this.model();
        if (model != null) {
            pose.pushPose();
            pose.mulPose(Axis.YP.rotationDegrees(180 - mount.getYRot()));
            pose.translate(0, 1.5F, 0);
            pose.scale(-1, -1, 1);
            BedrockPart head = model.getNode("head");
            BedrockPart cradle = model.getNode("cradle");
            model.getNode("column").offsetY = -lift;
            head.visible = !ownView;
            head.additionalQuaternion.set(Axis.YP.rotationDegrees(yaw - mount.getYRot()));
            cradle.additionalQuaternion.set(Axis.XP.rotationDegrees(pitch));
            model.render(pose, ItemDisplayContext.NONE, RenderType.entityCutoutNoCull(TEXTURE), light, OverlayTexture.NO_OVERLAY);
            pose.popPose();
        }
        ItemStack rifle = shooter != null ? shooter.getMainHandItem() : mount.rifle();
        if (ownView || !Mount.fits(rifle)) {
            return;
        }
        pose.pushPose();
        pose.translate(0, MountEntity.PIVOT + lift, 0);
        pose.mulPose(Axis.YP.rotationDegrees(180 - yaw));
        pose.mulPose(Axis.XP.rotationDegrees(-pitch));
        pose.scale(SCALE, SCALE, SCALE);
        boolean ssiar = Ssiar.isSsiar(rifle);
        boolean mg3 = Mg3.isMg3(rifle);
        pose.translate(0, -(ssiar ? BORE_SSIAR : mg3 ? BORE_MG3 : BORE) / 16, -(ssiar ? TRUNNION_SSIAR : mg3 ? TRUNNION_MG3 : TRUNNION) / 16);
        // TaCZ keeps the time of the last shot, for the flash at the muzzle, with the one who holds the gun
        ThirdPersonMuzzleParticleManager.currentEntity = shooter;
        MuzzleFlashRender.isSelf = ShellRender.isSelf = shooter != null && shooter == minecraft.player;
        minecraft.getItemRenderer().renderStatic(shooter, rifle, ItemDisplayContext.NONE, false, pose, buffers, mount.level(), light, OverlayTexture.NO_OVERLAY, mount.getId());
        ThirdPersonMuzzleParticleManager.currentEntity = null;
        MuzzleFlashRender.isSelf = ShellRender.isSelf = false;
        pose.popPose();
    }

    /** Built again after the resources were reloaded. */
    private BedrockModel model() {
        BedrockModelPOJO now = ClientAssetsManager.INSTANCE.getBedrockModelPOJO(MODEL);
        if (now != this.source) {
            this.source = now;
            this.model = now == null ? null : new BedrockModel(now, BedrockVersion.NEW);
        }
        return this.model;
    }

    @Override
    public ResourceLocation getTextureLocation(MountEntity mount) {
        return TEXTURE;
    }
}
