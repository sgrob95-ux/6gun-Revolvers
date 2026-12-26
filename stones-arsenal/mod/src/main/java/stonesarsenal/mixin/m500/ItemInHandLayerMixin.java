package stonesarsenal.mixin.m500;

import com.mojang.blaze3d.vertex.PoseStack;
import com.tacz.guns.client.renderer.other.HumanoidOffhandRender;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.layers.ItemInHandLayer;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import stonesarsenal.m500.M500;
import stonesarsenal.m500.MountEntity;

/**
 * A rifle that stands on its tripod is drawn there and not in the hands as well. The low priority puts this before the mod
 * "TaCZ First to Third" (900), which draws the held gun itself at the start of the same method.
 */
@Mixin(value = ItemInHandLayer.class, remap = false, priority = 500)
public abstract class ItemInHandLayerMixin {
    /** render, by the name it has in the released game. */
    @Inject(method = "m_6494_(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;ILnet/minecraft/world/entity/LivingEntity;FFFFFF)V",
            at = @At("HEAD"), cancellable = true, remap = false)
    private void m500$onTheTripod(PoseStack pose, MultiBufferSource buffers, int light, LivingEntity entity, float swing, float swingAmount, float partialTick,
                                  float age, float headYaw, float headPitch, CallbackInfo info) {
        if (entity.getVehicle() instanceof MountEntity && M500.isM500(entity.getMainHandItem())) {
            // the guns that TaCZ shows on the back come at the end of the method, so they have to be drawn here
            HumanoidOffhandRender.renderGun(entity, pose, buffers, light);
            info.cancel();
        }
    }
}
