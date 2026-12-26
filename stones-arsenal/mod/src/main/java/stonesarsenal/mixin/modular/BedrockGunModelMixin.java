package stonesarsenal.mixin.modular;

import com.mojang.blaze3d.vertex.PoseStack;
import com.tacz.guns.client.model.BedrockAnimatedModel;
import com.tacz.guns.client.model.BedrockGunModel;
import com.tacz.guns.client.resource.pojo.model.BedrockModelPOJO;
import com.tacz.guns.client.resource.pojo.model.BedrockVersion;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import stonesarsenal.modular.client.RifleParts;

@Mixin(value = BedrockGunModel.class, remap = false)
public abstract class BedrockGunModelMixin extends BedrockAnimatedModel {
    /** Null for every gun but the modular rifle. */
    @Unique
    private RifleParts modular$parts;

    private BedrockGunModelMixin(BedrockModelPOJO pojo, BedrockVersion version) {
        super(pojo, version);
    }

    @Inject(method = "<init>", at = @At("TAIL"), remap = false)
    private void modular$install(BedrockModelPOJO pojo, BedrockVersion version, CallbackInfo info) {
        if (this.modelMap.containsKey(RifleParts.MARK)) {
            this.modular$parts = new RifleParts(name -> this.modelMap.get(name).getModelRenderer());
        }
    }

    @Inject(method = "render(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/world/item/ItemStack;Lnet/minecraft/world/item/ItemDisplayContext;Lnet/minecraft/client/renderer/RenderType;IIFFFFLnet/minecraft/client/renderer/MultiBufferSource;)V",
            at = @At("HEAD"), remap = false)
    private void modular$prepare(PoseStack pose, ItemStack stack, ItemDisplayContext context, RenderType type, int light, int overlay,
                                 float red, float green, float blue, float alpha, MultiBufferSource buffers, CallbackInfo info) {
        if (this.modular$parts != null) {
            this.modular$parts.prepare(stack, context.firstPerson());
        }
    }
}
