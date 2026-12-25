package stonesarsenal.mossberg590;

import com.tacz.guns.api.item.IGun;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.fml.DistExecutor;

/** Companion code for the Mossberg 590: a gun pack alone cannot hold back the bang, flash and kick of a shot. */
public final class Mossberg590 {
    /** Namespace of its resources. Guns in existing worlds are saved under this name, so it must stay. */
    public static final String ID = "mossberg590";
    private static final ResourceLocation GUN = new ResourceLocation(ID, "mb590");

    private Mossberg590() {
    }

    public static void setup() {
        MinecraftForge.EVENT_BUS.register(Shells.class);
        DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> MinecraftForge.EVENT_BUS.register(stonesarsenal.mossberg590.client.ClickHandler.class));
    }

    /** The gun in this stack if it is a Mossberg 590, or null. */
    public static IGun gun(ItemStack stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        return gun != null && GUN.equals(gun.getGunId(stack)) ? gun : null;
    }
}
