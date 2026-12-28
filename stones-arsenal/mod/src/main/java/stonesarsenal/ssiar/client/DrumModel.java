package stonesarsenal.ssiar.client;

import com.tacz.guns.client.model.BedrockGunModel;
import net.minecraft.world.item.ItemStack;
import stonesarsenal.ssiar.Ssiar;

/** Shows the drum. TaCZ has bones for three levels of magazines, and all of them are taken by the cells. With the drum's level, the fourth, it shows none of its own. */
public final class DrumModel {
    public static final String DRUM = "mag_drum";

    private DrumModel() {
    }

    public static void install(BedrockGunModel model) {
        model.setFunctionalRenderer(DRUM, part -> {
            ItemStack stack = model.getCurrentGunItem();
            part.visible = stack != null && Ssiar.hasDrum(stack);
            return null;
        });
    }
}
