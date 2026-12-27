package stonesarsenal.mg3;

import com.tacz.guns.api.item.IGun;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import stonesarsenal.bipod.BipodHandler;

/** The MG3: its bipod. It also fits on the tripod, see {@link stonesarsenal.m500.Mount}. That a hot barrel is changed is in its Lua scripts. */
public final class Mg3 {
    /** Namespace of its resources. Guns in existing worlds are saved under this name, so it must stay. */
    public static final String ID = "mg3";
    public static final ResourceLocation GUN = new ResourceLocation(ID, "mg3");
    private static final float BIPOD_SPREAD = 0.25F;
    private static final float BIPOD_KICK = 0.22F;
    /** Turns the legs down. They are folded back under the barrel, FOLD in guns/mg3/guns.py. */
    public static final float LEGS = -88F;

    private Mg3() {
    }

    public static void setup() {
        BipodHandler.add(new BipodHandler.Bipod(ID, Mg3::isMg3, BIPOD_SPREAD, BIPOD_KICK));
    }

    public static boolean isMg3(ItemStack stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        return gun != null && GUN.equals(gun.getGunId(stack));
    }
}
