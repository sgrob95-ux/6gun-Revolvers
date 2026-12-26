package stonesarsenal.harness;

import net.minecraft.world.item.ItemStack;
import net.minecraftforge.common.MinecraftForge;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** All guns that fit on the harness. */
public final class HarnessWeapons {
    private static final List<HarnessWeapon> ALL = new ArrayList<>();

    private HarnessWeapons() {
    }

    public static void setup() {
        MinecraftForge.EVENT_BUS.register(HarnessHandler.class);
    }

    public static void add(HarnessWeapon weapon) {
        ALL.add(weapon);
    }

    public static List<HarnessWeapon> all() {
        return Collections.unmodifiableList(ALL);
    }

    /** The weapon this gun is on the harness, or null when it does not fit. */
    @Nullable
    public static HarnessWeapon of(ItemStack gun) {
        if (!gun.isEmpty()) {
            for (HarnessWeapon weapon : ALL) {
                if (weapon.fits(gun)) {
                    return weapon;
                }
            }
        }
        return null;
    }

    /** The weapon on this harness, or null. If there are two it is the first, see {@link HarnessItem#mounts}. */
    @Nullable
    public static HarnessWeapon on(ItemStack pack) {
        return HarnessItem.hasGuns(pack) ? of(HarnessItem.guns(pack)) : null;
    }
}
