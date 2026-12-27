package stonesarsenal.m500;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.BuildCreativeModeTabContentsEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;
import stonesarsenal.ArsenalTab;
import stonesarsenal.m500.client.MountClient;
import stonesarsenal.mg3.Mg3;
import stonesarsenal.ssiar.Ssiar;

/** The tripod of the M500, which holds the SSIAR and the MG3 too. The code calls it a mount, because "tripod" is already what the rifle is made to shoot at. */
public final class Mount {
    private static final DeferredRegister<Item> ITEMS = DeferredRegister.create(ForgeRegistries.ITEMS, M500.ID);
    private static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(ForgeRegistries.ENTITY_TYPES, M500.ID);

    public static final RegistryObject<Item> ITEM = ITEMS.register("tripod", MountItem::new);
    public static final RegistryObject<EntityType<MountEntity>> ENTITY = ENTITIES.register("tripod", () -> EntityType.Builder.<MountEntity>of(MountEntity::new, MobCategory.MISC)
            .sized(0.9F, 1.5F).clientTrackingRange(10).updateInterval(3).build(M500.ID + ":tripod"));

    private Mount() {
    }

    /** The guns that can be set up on it. */
    public static boolean fits(ItemStack stack) {
        return M500.isM500(stack) || Ssiar.isSsiar(stack) || Mg3.isMg3(stack);
    }

    static void setup() {
        IEventBus bus = FMLJavaModLoadingContext.get().getModEventBus();
        ITEMS.register(bus);
        ENTITIES.register(bus);
        bus.addListener((BuildCreativeModeTabContentsEvent event) -> {
            if (event.getTabKey() == CreativeModeTabs.COMBAT || event.getTabKey().equals(ArsenalTab.TAB.getKey())) {
                event.accept(ITEM);
            }
        });
        DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> MountClient::setup);
    }
}
