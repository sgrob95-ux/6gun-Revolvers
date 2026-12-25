package stonesarsenal.m150;

import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.attachment.AttachmentType;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.DistExecutor;
import stonesarsenal.bipod.BipodHandler;

/** Companion code for the M150 sniper rifle: its bipod and what its scope does beyond a normal TaCZ scope. */
public final class M150 {
    /** Namespace of its resources. Guns in existing worlds are saved under this name, so it must stay. */
    public static final String ID = "m150";
    public static final ResourceLocation RIFLE = new ResourceLocation(ID, "m150");
    public static final ResourceLocation SCOPE = new ResourceLocation(ID, "scope_1_48x");
    /** 200% more accurate: three times as accurate, so a third of the spread. */
    private static final float BIPOD_SPREAD = 1F / 3F;
    private static final float BIPOD_KICK = 0.35F;

    private M150() {
    }

    public static void setup() {
        BipodHandler.add(new BipodHandler.Bipod(ID, M150::isM150, BIPOD_SPREAD, BIPOD_KICK));
        DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> stonesarsenal.m150.client.ScopeHandler::setup);
    }

    public static boolean isM150(ItemStack stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        return gun != null && RIFLE.equals(gun.getGunId(stack));
    }

    /** Is the 1-48x scope on this gun, whichever gun it is? */
    public static boolean hasScope(ItemStack stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        return gun != null && SCOPE.equals(gun.getAttachmentId(stack, AttachmentType.SCOPE));
    }
}
