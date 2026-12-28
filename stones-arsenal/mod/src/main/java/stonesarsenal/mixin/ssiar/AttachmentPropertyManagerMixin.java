package stonesarsenal.mixin.ssiar;

import com.tacz.guns.resource.modifier.AttachmentPropertyManager;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import stonesarsenal.ssiar.Ssiar;

/** TaCZ unloads a gun when its magazine changes, but does not expect that taking off a grip makes the magazine smaller. */
@Mixin(value = AttachmentPropertyManager.class, remap = false)
public abstract class AttachmentPropertyManagerMixin {
    @Inject(method = "postChangeEvent", at = @At("HEAD"), remap = false)
    private static void ssiar$giveBack(LivingEntity shooter, ItemStack gun, CallbackInfo info) {
        if (shooter instanceof ServerPlayer player && Ssiar.isSsiar(gun)) {
            Ssiar.giveBackExtraRounds(player, gun);
        }
    }
}
