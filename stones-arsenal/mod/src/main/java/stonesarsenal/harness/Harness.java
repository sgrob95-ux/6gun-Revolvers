package stonesarsenal.harness;

import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.item.crafting.SimpleCraftingRecipeSerializer;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;
import stonesarsenal.StonesArsenal;

/** The harness for the back that carries one or two weapons: its items and recipes. */
public final class Harness {
    private static final DeferredRegister<net.minecraft.world.item.Item> ITEMS = DeferredRegister.create(ForgeRegistries.ITEMS, StonesArsenal.ID);
    private static final DeferredRegister<RecipeSerializer<?>> RECIPES = DeferredRegister.create(ForgeRegistries.RECIPE_SERIALIZERS, StonesArsenal.ID);

    public static final RegistryObject<HarnessItem> HARNESS = ITEMS.register("gun_harness", HarnessItem::new);
    /** Only here so that worlds that still have a winged gun-jetpack do not lose it and what is in it. */
    private static final RegistryObject<OldWingedJetpack> OLD_WINGED = ITEMS.register("gun_harness_elytra", OldWingedJetpack::new);
    public static final RegistryObject<RecipeSerializer<AttachRecipe>> ATTACH = RECIPES.register("attach_to_harness", AttachRecipe.Serializer::new);
    public static final RegistryObject<RecipeSerializer<DetachRecipe>> DETACH = RECIPES.register("detach_from_harness", () -> new SimpleCraftingRecipeSerializer<>(DetachRecipe::new));

    private Harness() {
    }

    /** The harness, empty and with each weapon, and with two of them, for the mod's creative tab. */
    public static void addToTab(CreativeModeTab.Output output) {
        output.accept(HARNESS.get());
        for (HarnessWeapon weapon : HarnessWeapons.all()) {
            ItemStack pack = new ItemStack(HARNESS.get());
            HarnessItem.setGuns(pack, weapon.sample());
            output.accept(pack);
        }
        if (HarnessWeapons.all().size() > 1) {
            ItemStack pack = new ItemStack(HARNESS.get());
            HarnessItem.add(pack, HarnessWeapons.all().get(0).sample());
            HarnessItem.add(pack, HarnessWeapons.all().get(1).sample());
            output.accept(pack);
        }
    }

    public static void setup() {
        IEventBus bus = FMLJavaModLoadingContext.get().getModEventBus();
        ITEMS.register(bus);
        RECIPES.register(bus);
        HarnessNetwork.register();
        DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> stonesarsenal.harness.client.HarnessClient::setup);
    }
}
