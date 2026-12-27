package stonesarsenal.mixin.m500;

import com.tacz.guns.compat.playeranimator.animation.AnimationManager;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
import stonesarsenal.m500.MountEntity;

/** With the mod playerAnimator TaCZ sits down whoever rides something. Behind the tripod they stand. */
@Mixin(value = AnimationManager.class, remap = false)
public abstract class AnimationManagerMixin {
    /** getVehicle, by the name it has in the released game. */
    @Redirect(method = "playLowerAnimation", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/player/AbstractClientPlayer;m_20202_()Lnet/minecraft/world/entity/Entity;"), remap = false)
    private static Entity m500$standing(AbstractClientPlayer player) {
        Entity vehicle = player.getVehicle();
        return vehicle instanceof MountEntity ? null : vehicle;
    }
}
