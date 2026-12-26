package stonesarsenal.mixin.swarm;

import com.mojang.blaze3d.vertex.PoseStack;
import com.tacz.guns.client.renderer.item.ExternalGunItemVboRenderer;
import com.tacz.guns.client.renderer.item.StaticGunRenderResult;
import stonesarsenal.swarm.SwarmLauncher;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** TaCZ bakes guns seen from outside into fixed meshes; the missiles in the tubes of the Swarm-32 are used up, so it is drawn live. */
@Mixin(value = ExternalGunItemVboRenderer.class, remap = false)
public abstract class ExternalGunItemVboRendererMixin {
    @Inject(method = "tryRender", at = @At("HEAD"), cancellable = true, remap = false)
    private static void swarm$drawLive(ItemStack stack, ItemDisplayContext context, boolean useLod, PoseStack pose, MultiBufferSource buffers,
                                      int light, int overlay, CallbackInfoReturnable<StaticGunRenderResult> info) {
        if (SwarmLauncher.isSwarm(stack)) {
            info.setReturnValue(StaticGunRenderResult.UNSUPPORTED);
        }
    }
}
