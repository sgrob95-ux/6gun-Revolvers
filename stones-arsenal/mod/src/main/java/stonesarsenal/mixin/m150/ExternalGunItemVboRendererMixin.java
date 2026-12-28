package stonesarsenal.mixin.m150;

import com.mojang.blaze3d.vertex.PoseStack;
import com.tacz.guns.client.renderer.item.ExternalGunItemVboRenderer;
import com.tacz.guns.client.renderer.item.StaticGunRenderResult;
import stonesarsenal.m150.M150;
import stonesarsenal.m500.M500;
import stonesarsenal.mg3.Mg3;
import stonesarsenal.ssiar.Ssiar;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** TaCZ bakes guns seen from outside into fixed meshes; the legs of the bipod move, so the M150, the M500, the MG3 and the SSIAR are drawn live. */
@Mixin(value = ExternalGunItemVboRenderer.class, remap = false)
public abstract class ExternalGunItemVboRendererMixin {
    @Inject(method = "tryRender", at = @At("HEAD"), cancellable = true, remap = false)
    private static void m150$drawLive(ItemStack stack, ItemDisplayContext context, boolean useLod, PoseStack pose, MultiBufferSource buffers,
                                      int light, int overlay, CallbackInfoReturnable<StaticGunRenderResult> info) {
        if (M150.isM150(stack) || M500.isM500(stack) || Mg3.isMg3(stack) || Ssiar.isSsiar(stack)) {
            info.setReturnValue(StaticGunRenderResult.UNSUPPORTED);
        }
    }
}
