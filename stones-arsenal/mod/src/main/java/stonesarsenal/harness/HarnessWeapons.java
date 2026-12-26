package stonesarsenal.harness;

import net.minecraft.world.item.ItemStack;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.fml.DistExecutor;
import org.jetbrains.annotations.Nullable;
import stonesarsenal.jetpack.JetpackItem;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** All guns that fit on the harness without making it fly. */
public final class HarnessWeapons {
    private static final List<HarnessWeapon> ALL = new ArrayList<>();

    private HarnessWeapons() {
    }

    public static void setup() {
        MinecraftForge.EVENT_BUS.register(HarnessHandler.class);
        DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> stonesarsenal.harness.client.HarnessClient::setup);
    }

    public static void add(HarnessWeapon weapon) {
        ALL.add(weapon);
    }

    public static List<HarnessWeapon> all() {
        return Collections.unmodifiableList(ALL);
    }

    /** The weapon this gun is on the harness, or null when it does not fit or is the jetpack's. */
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

    /** The weapon on this harness, or null. If there are two it is the first, see {@link JetpackItem#mounts}. */
    @Nullable
    public static HarnessWeapon on(ItemStack pack) {
        return JetpackItem.hasGuns(pack) ? of(JetpackItem.guns(pack)) : null;
    }
}
