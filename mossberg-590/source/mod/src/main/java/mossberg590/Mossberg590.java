package mossberg590;

import com.tacz.guns.api.item.IGun;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.common.ForgeConfigSpec;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.fml.ModLoadingContext;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.config.ModConfig;

/** Companion code for the Mossberg 590: a gun pack alone cannot hold back the bang, flash and kick of a shot. */
@Mod(Mossberg590.ID)
public final class Mossberg590 {
    public static final String ID = "mossberg590";
    private static final ResourceLocation GUN = new ResourceLocation(ID, "mb590");

    private static final ForgeConfigSpec.Builder BUILDER = new ForgeConfigSpec.Builder();
    public static final ForgeConfigSpec.DoubleValue BLANK_CHANCE = BUILDER
            .comment("Chance that a shell is a blank. 0 = every shell is live, 1 = every shell is a blank. On a server, the server's value counts.")
            .defineInRange("blankChance", 0.5, 0.0, 1.0);
    private static final ForgeConfigSpec SPEC = BUILDER.build();

    public Mossberg590() {
        ModLoadingContext.get().registerConfig(ModConfig.Type.COMMON, SPEC);
        MinecraftForge.EVENT_BUS.register(Shells.class);
        DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> MinecraftForge.EVENT_BUS.register(mossberg590.client.ClickHandler.class));
    }

    /** The gun in this stack if it is a Mossberg 590, or null. */
    public static IGun gun(ItemStack stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        return gun != null && GUN.equals(gun.getGunId(stack)) ? gun : null;
    }
}
