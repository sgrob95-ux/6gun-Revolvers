package stonesarsenal.jetpack;

import com.tacz.guns.api.item.IGun;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.item.crafting.SimpleCraftingRecipeSerializer;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;
import stonesarsenal.StonesArsenal;
import stonesarsenal.harness.HarnessWeapon;
import stonesarsenal.harness.HarnessWeapons;
import stonesarsenal.m250.M250;

/** The gun-jetpack: a harness for the back that carries a pair of akimbo M250s, with or without an elytra. Without one it also takes one or two weapons of stonesarsenal.harness. */
public final class Jetpack {
    private static final DeferredRegister<net.minecraft.world.item.Item> ITEMS = DeferredRegister.create(ForgeRegistries.ITEMS, StonesArsenal.ID);
    private static final DeferredRegister<RecipeSerializer<?>> RECIPES = DeferredRegister.create(ForgeRegistries.RECIPE_SERIALIZERS, StonesArsenal.ID);
    private static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, StonesArsenal.ID);

    public static final RegistryObject<JetpackItem> HARNESS = ITEMS.register("gun_harness", () -> new JetpackItem(false));
    public static final RegistryObject<JetpackItem> WINGED_HARNESS = ITEMS.register("gun_harness_elytra", () -> new JetpackItem(true));
    public static final RegistryObject<RecipeSerializer<AttachRecipe>> ATTACH = RECIPES.register("attach_to_harness", AttachRecipe.Serializer::new);
    public static final RegistryObject<RecipeSerializer<DetachRecipe>> DETACH = RECIPES.register("detach_from_harness", () -> new SimpleCraftingRecipeSerializer<>(DetachRecipe::new));

    /** Items of the mod that are not guns, the harness first. */
    public static final RegistryObject<CreativeModeTab> TAB = TABS.register("jetpack", () -> CreativeModeTab.builder().title(Component.translatable("itemGroup.stonesarsenal.jetpack"))
            .icon(() -> loaded(HARNESS.get(), "m250_akimbo", 200)).displayItems((parameters, output) -> {
                for (JetpackItem item : new JetpackItem[]{HARNESS.get(), WINGED_HARNESS.get()}) {
                    output.accept(item);
                    output.accept(loaded(item, "m250_akimbo", 200));
                    output.accept(loaded(item, "m250_creative_akimbo", 200));
                }
                for (HarnessWeapon weapon : HarnessWeapons.all()) {
                    ItemStack pack = new ItemStack(HARNESS.get());
                    JetpackItem.setGuns(pack, weapon.sample());
                    output.accept(pack);
                }
                if (HarnessWeapons.all().size() > 1) {
                    ItemStack pack = new ItemStack(HARNESS.get());
                    JetpackItem.add(pack, HarnessWeapons.all().get(0).sample());
                    JetpackItem.add(pack, HarnessWeapons.all().get(1).sample());
                    output.accept(pack);
                }
            }).build());

    private Jetpack() {
    }

    public static void setup() {
        IEventBus bus = FMLJavaModLoadingContext.get().getModEventBus();
        ITEMS.register(bus);
        RECIPES.register(bus);
        TABS.register(bus);
        JetpackNetwork.register();
        MinecraftForge.EVENT_BUS.register(JetpackHandler.class);
        DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> stonesarsenal.jetpack.client.JetpackClient::setup);
    }

    /** The guns that fly: only the akimbo pairs, the normal and the creative one. Everything else that fits is in HarnessWeapons. */
    public static boolean fits(ItemStack stack) {
        String variant = M250.variant(stack);
        return variant != null && M250.isAkimbo(variant);
    }

    private static ItemStack loaded(JetpackItem item, String gunId, int rounds) {
        ItemStack guns = new ItemStack(com.tacz.guns.init.ModItems.MODERN_KINETIC_GUN.get());
        IGun gun = IGun.getIGunOrNull(guns);
        gun.setGunId(guns, new ResourceLocation(M250.ID, gunId));
        gun.setFireMode(guns, com.tacz.guns.api.item.gun.FireMode.AUTO);
        gun.setCurrentAmmoCount(guns, rounds);
        ItemStack pack = new ItemStack(item);
        JetpackItem.setGuns(pack, guns);
        return pack;
    }
}
