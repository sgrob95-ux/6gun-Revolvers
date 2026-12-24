package m250;

import com.tacz.guns.api.GunProperties;
import com.tacz.guns.api.entity.IGunOperator;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.attachment.AttachmentType;
import com.tacz.guns.api.item.gun.FireMode;
import com.tacz.guns.resource.modifier.AttachmentCacheProperty;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.common.ForgeConfigSpec;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.fml.ModLoadingContext;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.config.ModConfig;

/** Companion code for the M250: everything a TaCZ gun pack cannot do on its own. */
@Mod(M250.ID)
public final class M250 {
    public static final String ID = "m250";
    public static final ResourceLocation MAG_5000 = new ResourceLocation(ID, "mag_5000");
    public static final ResourceLocation MAG_9999 = new ResourceLocation(ID, "mag_9999");
    public static final ResourceLocation TRIPLE_BARREL = new ResourceLocation(ID, "triple_barrel");
    /** TaCZ never cycles a gun faster than this, so quicker guns have to fire several rounds per cycle. */
    private static final float TACZ_MAX_RPM = 1200F;
    private static final long CYCLE_MS = 50;

    private static final ForgeConfigSpec.Builder BUILDER = new ForgeConfigSpec.Builder();
    public static final ForgeConfigSpec.DoubleValue BLOWBACK = BUILDER
            .comment("How hard firing the M250 without its bipod pushes you backwards. 1 = normal, 0 = off.")
            .defineInRange("blowback", 1.0, 0.0, 5.0);
    private static final ForgeConfigSpec CLIENT_SPEC = BUILDER.build();

    public M250() {
        ModLoadingContext.get().registerConfig(ModConfig.Type.CLIENT, CLIENT_SPEC);
        MinecraftForge.EVENT_BUS.register(BipodHandler.class);
        DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> MinecraftForge.EVENT_BUS.register(m250.client.ClientHandler.class));
    }

    /** The path of the M250 variant held in this stack ("m250", "m250_akimbo", ...), or null for anything else. */
    public static String variant(ItemStack stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        if (gun == null) {
            return null;
        }
        ResourceLocation id = gun.getGunId(stack);
        return id.getNamespace().equals(ID) ? id.getPath() : null;
    }

    public static boolean isM250(ItemStack stack) {
        return variant(stack) != null;
    }

    public static boolean isAkimbo(String variant) {
        return variant.endsWith("_akimbo");
    }

    public static boolean isCreative(String variant) {
        return variant.contains("_creative");
    }

    /** Rounds in one of the two oversized magazines, or 0 when neither is fitted. */
    public static int bigMagazine(ItemStack stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        if (gun == null) {
            return 0;
        }
        ResourceLocation id = gun.getAttachmentId(stack, AttachmentType.EXTENDED_MAG);
        return MAG_5000.equals(id) ? 5000 : MAG_9999.equals(id) ? 9999 : 0;
    }

    public static boolean hasTripleBarrel(ItemStack stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        return gun != null && isM250(stack) && TRIPLE_BARREL.equals(gun.getAttachmentId(stack, AttachmentType.MUZZLE));
    }

    /** How many rounds one cycle of the gun fires: 1, unless the triple barrel lifts it above TaCZ's limit. */
    public static int roundsPerCycle(LivingEntity shooter, ItemStack stack) {
        if (!hasTripleBarrel(stack) || IGun.getIGunOrNull(stack).getFireMode(stack) != FireMode.AUTO) {
            return 1;
        }
        AttachmentCacheProperty cache = IGunOperator.fromLivingEntity(shooter).getCacheProperty();
        return cache == null ? 1 : Math.max(1, Math.round(cache.getCache(GunProperties.ROUNDS_PER_MINUTE) / TACZ_MAX_RPM));
    }

    /** Milliseconds between the rounds of one cycle. */
    public static long roundSpacing(int rounds) {
        return CYCLE_MS / rounds;
    }
}
