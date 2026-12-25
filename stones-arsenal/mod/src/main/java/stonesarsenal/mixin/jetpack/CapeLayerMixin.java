package stonesarsenal.mixin.jetpack;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.layers.CapeLayer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import stonesarsenal.jetpack.JetpackItem;

/** A cape would hang right through the guns, so it is left out, as Minecraft does for the elytra. */
@Mixin(value = CapeLayer.class, remap = false)
public abstract class CapeLayerMixin {
    /** render, by the name it has in the released game. */
    @Inject(method = "m_6494_(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;ILnet/minecraft/client/player/AbstractClientPlayer;FFFFFF)V",
            at = @At("HEAD"), cancellable = true, remap = false)
    private void jetpack$noCape(PoseStack pose, MultiBufferSource buffers, int light, AbstractClientPlayer player, float swing, float swingAmount, float partialTick,
                                float age, float headYaw, float headPitch, CallbackInfo info) {
        if (!JetpackItem.worn(player).isEmpty()) {
            info.cancel();
        }
    }
}
