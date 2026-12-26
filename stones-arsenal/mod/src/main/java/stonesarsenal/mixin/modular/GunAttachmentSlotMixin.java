package stonesarsenal.mixin.modular;

import com.tacz.guns.api.item.attachment.AttachmentType;
import com.tacz.guns.client.gui.components.refit.GunAttachmentSlot;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import stonesarsenal.modular.Modular;

/** On the modular rifle the stock slot holds the flashlight and the grip slot the under-barrel weapon, so they get their own names and icons. */
@Mixin(value = GunAttachmentSlot.class, remap = false)
public abstract class GunAttachmentSlotMixin {
    private static final ResourceLocation MODULAR$ICONS = new ResourceLocation(Modular.ID, "textures/gui/refit_slot_icons.png");

    @Shadow @Final private AttachmentType type;
    @Shadow @Final private Inventory inventory;
    @Shadow @Final private int gunItemIndex;

    /** renderWidget, translatable and blit, by the names they have in the released game. */
    @ModifyArg(method = "m_87963_", at = @At(value = "INVOKE", target = "Lnet/minecraft/network/chat/Component;m_237115_(Ljava/lang/String;)Lnet/minecraft/network/chat/MutableComponent;"), index = 0, remap = false)
    private String modular$name(String key) {
        return modular$renamed() ? Modular.ID + ".slot." + (type == AttachmentType.STOCK ? "flashlight" : "underbarrel") : key;
    }

    @ModifyArg(method = "m_87963_", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/gui/GuiGraphics;m_280411_(Lnet/minecraft/resources/ResourceLocation;IIIIFFIIII)V"), index = 0, remap = false)
    private ResourceLocation modular$icon(ResourceLocation texture) {
        return modular$renamed() ? MODULAR$ICONS : texture;
    }

    private boolean modular$renamed() {
        return (type == AttachmentType.STOCK || type == AttachmentType.GRIP) && Modular.isModular(inventory.getItem(gunItemIndex));
    }
}
