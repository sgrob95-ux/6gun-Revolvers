package stonesarsenal.jetpack.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.item.IGun;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.EntityModelSet;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.ElytraLayer;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import org.joml.Matrix4f;
import stonesarsenal.StonesArsenal;
import stonesarsenal.harness.HarnessWeapon;
import stonesarsenal.harness.HarnessWeapons;
import stonesarsenal.harness.client.HarnessClient;
import stonesarsenal.jetpack.JetpackItem;
import stonesarsenal.m250.M250;

/** The harness on the back: straps, frame, the two guns with their real attachments, and the muzzle flashes. */
public final class JetpackLayer<T extends LivingEntity, M extends HumanoidModel<T>> extends RenderLayer<T, M> {
    static final ModelLayerLocation PLAIN = new ModelLayerLocation(new ResourceLocation(StonesArsenal.ID, "gun_harness"), "main");
    static final ModelLayerLocation WINGED = new ModelLayerLocation(new ResourceLocation(StonesArsenal.ID, "gun_harness_elytra"), "main");
    private static final ResourceLocation TEXTURE = new ResourceLocation(StonesArsenal.ID, "textures/entity/gun_harness.png");
    /** Size of the guns, and where their bores and muzzles are in the gun model. */
    private static final float SCALE = 0.5F;
    private static final float BORE = 9.4F;
    private static final float MUZZLE = 27.6F;
    /** All in pixels of the player model: bores this far from the spine, muzzles this far below the shoulders. */
    private static final float APART = 3.1F;
    private static final float REACH = 17.5F;
    private static final float DEPTH = 4.3F;
    /** Folded wings slope away from the back, so there the guns hang further out and follow the slope. */
    private static final float WINGED_DEPTH = 7.2F;
    private static final float WING_SLOPE = 15F;
    private static final long FLASH_MS = 60;
    private final ModelPart plain;
    private final ModelPart winged;

    JetpackLayer(RenderLayerParent<T, M> parent, EntityModelSet models) {
        super(parent);
        this.plain = models.bakeLayer(PLAIN);
        this.winged = models.bakeLayer(WINGED);
    }

    static LayerDefinition harness(boolean winged) {
        MeshDefinition mesh = new MeshDefinition();
        var root = mesh.getRoot();
        root.addOrReplaceChild("straps", CubeListBuilder.create().texOffs(0, 0).addBox(-4, 0, -2, 8, 12, 4, new CubeDeformation(0.32F)), PartPose.ZERO);
        root.addOrReplaceChild("plate", CubeListBuilder.create().texOffs(0, 16).addBox(-2.5F, 1, 2.3F, 5, 9, 1), PartPose.ZERO);
        float depth = winged ? WINGED_DEPTH - 4.0F : 0.9F;
        PartPose pose = winged ? PartPose.offsetAndRotation(0, 0, 3.2F, WING_SLOPE * (float) Math.PI / 180, 0, 0) : PartPose.offset(0, 0, 3.2F);
        var frame = root.addOrReplaceChild("frame", CubeListBuilder.create().texOffs(24, 0).addBox(-0.75F, 1.5F, 0, 1.5F, 8, depth), pose);
        for (int i = 0; i < 2; i++) {
            float y = i == 0 ? 2 : 7.5F;
            frame.addOrReplaceChild("bar" + i, CubeListBuilder.create().texOffs(24, 16).addBox(-4.6F, y, depth - 0.4F, 9.2F, 1.2F, 0.8F), PartPose.ZERO);
            frame.addOrReplaceChild("clamps" + i, CubeListBuilder.create().texOffs(24, 20).addBox(-4.4F, y - 0.4F, depth, 2.6F, 2, 2.4F).texOffs(36, 20).addBox(1.8F, y - 0.4F, depth, 2.6F, 2, 2.4F), PartPose.ZERO);
        }
        return LayerDefinition.create(mesh, 64, 32);
    }

    @Override
    public void render(PoseStack pose, MultiBufferSource buffers, int light, T wearer, float swing, float swingAmount, float partialTick, float age, float headYaw, float headPitch) {
        ItemStack pack = JetpackItem.worn(wearer);
        if (pack.isEmpty() || wearer.isInvisible()) {
            return;
        }
        boolean winged = ((JetpackItem) pack.getItem()).isWinged();
        pose.pushPose();
        this.getParentModel().body.translateAndRotate(pose);
        (winged ? this.winged : this.plain).render(pose, buffers.getBuffer(RenderType.armorCutoutNoCull(TEXTURE)), light, OverlayTexture.NO_OVERLAY);
        ItemStack guns = JetpackItem.guns(pack);
        String variant = M250.variant(guns);
        HarnessWeapon weapon = HarnessWeapons.of(guns);
        if (weapon != null) {
            float bodyPitch = this.getParentModel().body.xRot * 180 / (float) Math.PI;
            for (ItemStack mount : JetpackItem.mounts(pack)) {
                ItemStack gun = JetpackItem.guns(mount);
                HarnessWeapon its = HarnessWeapons.of(gun);
                if (its != null) {
                    HarnessClient.render(pose, buffers, light, wearer, mount, gun, its, JetpackItem.isDouble(pack), partialTick, headYaw, headPitch, bodyPitch);
                }
            }
        } else if (variant != null) {
            // the pair is one item; on the back it is drawn as two single guns, which carry the same attachments
            IGun.getIGunOrNull(guns).setGunId(guns, new ResourceLocation(M250.ID, M250.isCreative(variant) ? "m250_creative" : "m250"));
            JetpackClient.Track track = JetpackClient.track(wearer);
            long sinceShot = track == null ? Long.MAX_VALUE : System.currentTimeMillis() - track.shotAt;
            if (winged) {
                pose.translate(0, 0, (WINGED_DEPTH - DEPTH) / 16);
                pose.mulPose(Axis.XP.rotationDegrees(WING_SLOPE));
            }
            for (int side = -1; side <= 1; side += 2) {
                boolean flash = sinceShot < FLASH_MS && track.left == side > 0;
                gun(pose, buffers, light, wearer, guns, side, flash);
            }
        }
        pose.popPose();
    }

    /** Barrel down, sight rail towards the spine and magazine outwards. side is 1 for the wearer's left. */
    private static void gun(PoseStack pose, MultiBufferSource buffers, int light, LivingEntity wearer, ItemStack gun, int side, boolean flash) {
        pose.pushPose();
        pose.translate(APART * side / 16, REACH / 16, DEPTH / 16);
        pose.mulPose(Axis.ZP.rotationDegrees(90 * side));
        pose.mulPose(Axis.YP.rotationDegrees(-90 * side));
        pose.scale(SCALE, SCALE, SCALE);
        // now the barrel points to -z and the origin is the muzzle
        pose.pushPose();
        pose.translate(0, -BORE / 16, MUZZLE / 16);
        Minecraft.getInstance().getItemRenderer().renderStatic(wearer, gun, ItemDisplayContext.NONE, false, pose, buffers, wearer.level(), light, OverlayTexture.NO_OVERLAY, wearer.getId());
        pose.popPose();
        if (flash) {
            TimelessAPI.getGunDisplay(gun).ifPresent(display -> {
                if (display.getMuzzleFlash() != null && display.getMuzzleFlash().getTexture() != null) {
                    flash(pose, buffers.getBuffer(RenderType.energySwirl(display.getMuzzleFlash().getTexture(), 0, 0)), wearer.getRandom().nextFloat());
                }
            });
        }
        pose.popPose();
    }

    /** A star around the muzzle and two long tongues of fire crossing along the barrel. */
    private static void flash(PoseStack pose, VertexConsumer buffer, float random) {
        pose.mulPose(Axis.ZP.rotationDegrees(random * 90));
        float star = 0.4F + 0.2F * random;
        Matrix4f at = pose.last().pose();
        quad(buffer, pose, at, -star, -star, -0.05F, star, -star, -0.05F, star, star, -0.05F, -star, star, -0.05F);
        float wide = 0.3F;
        float near = 0.35F;
        float far = -1.3F - 0.5F * random;
        quad(buffer, pose, at, -wide, 0, near, wide, 0, near, wide, 0, far, -wide, 0, far);
        quad(buffer, pose, at, 0, -wide, near, 0, wide, near, 0, wide, far, 0, -wide, far);
    }

    private static void quad(VertexConsumer buffer, PoseStack pose, Matrix4f at, float... p) {
        for (int i = 0; i < 4; i++) {
            buffer.vertex(at, p[i * 3], p[i * 3 + 1], p[i * 3 + 2]).color(1F, 1F, 1F, 1F).uv(i == 0 || i == 3 ? 0 : 1, i < 2 ? 0 : 1)
                    .overlayCoords(OverlayTexture.NO_OVERLAY).uv2(LightTexture.FULL_BRIGHT).normal(pose.last().normal(), 0, 1, 0).endVertex();
        }
    }

    /** The wings of the winged harness are the ones of a normal elytra, including a cape's own wing texture. */
    static final class Wings<T extends LivingEntity, M extends HumanoidModel<T>> extends ElytraLayer<T, M> {
        Wings(RenderLayerParent<T, M> parent, EntityModelSet models) {
            super(parent, models);
        }

        @Override
        public boolean shouldRender(ItemStack stack, T wearer) {
            return stack.getItem() instanceof JetpackItem item && item.isWinged();
        }
    }
}
