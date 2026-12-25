package stonesarsenal.mossberg590.client;

import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.event.common.GunFireEvent;
import com.tacz.guns.client.sound.SoundPlayManager;
import stonesarsenal.mossberg590.Mossberg590;
import stonesarsenal.mossberg590.Shells;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;

/** The shooter's own side of a blank: a click and a pulled trigger in place of bang, flash and kick. */
public final class ClickHandler {
    /** Handled by mb590_state_machine.lua. */
    private static final String INPUT_CLICK = "mb590_click";

    private ClickHandler() {
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void onFire(GunFireEvent event) {
        LocalPlayer player = Minecraft.getInstance().player;
        ItemStack stack = event.getGunItemStack();
        if (event.getLogicalSide().isServer() || event.getShooter() != player || Mossberg590.gun(stack) == null || !Shells.isBlank(stack)) {
            return;
        }
        event.setCanceled(true);
        TimelessAPI.getGunDisplay(stack).ifPresent(display -> {
            SoundPlayManager.resetDryFireSound();
            SoundPlayManager.playDryFireSound(player, display);
            if (display.getAnimationStateMachine() != null) {
                display.getAnimationStateMachine().trigger(INPUT_CLICK);
            }
        });
    }
}
