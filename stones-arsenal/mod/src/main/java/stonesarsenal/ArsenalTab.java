package stonesarsenal;

import com.tacz.guns.api.item.GunTabType;
import com.tacz.guns.api.item.IAmmo;
import com.tacz.guns.api.item.IAttachment;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.attachment.AttachmentType;
import com.tacz.guns.api.item.builder.GunItemBuilder;
import com.tacz.guns.api.item.gun.AbstractGunItem;
import com.tacz.guns.init.ModCreativeTabs;
import com.tacz.guns.item.AmmoItem;
import com.tacz.guns.item.AttachmentItem;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.RegistryObject;
import stonesarsenal.harness.Harness;
import stonesarsenal.m250.M250;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Collection;
import java.util.Set;
import java.util.function.Function;
import java.util.stream.Collectors;
import java.util.stream.Stream;

/**
 * The creative tab with everything in the mod: guns, attachments, ammo, then the items that are not TaCZ's.
 * The first three need no list here. They are taken from TaCZ's own tabs, in the same order, so a new gun shows up by itself.
 */
public final class ArsenalTab {
    private static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, StonesArsenal.ID);

    public static final RegistryObject<CreativeModeTab> TAB = TABS.register("arsenal", () -> CreativeModeTab.builder().title(Component.translatable("itemGroup.stonesarsenal.arsenal"))
            // right after Minecraft's own tabs and in front of all of TaCZ's
            .withTabsBefore(CreativeModeTabs.SPAWN_EGGS.location()).withTabsAfter(ModCreativeTabs.OTHER_TAB.getId())
            .icon(() -> GunItemBuilder.create().setId(new ResourceLocation(M250.ID, "m250")).build())
            .displayItems((parameters, output) -> {
                Set<String> ours = namespaces();
                for (GunTabType type : GunTabType.values()) {
                    addOurs(output, ours, AbstractGunItem.fillItemCategory(type), stack -> stack.getItem() instanceof IGun gun ? gun.getGunId(stack) : null);
                }
                for (AttachmentType type : AttachmentType.values()) {
                    addOurs(output, ours, AttachmentItem.fillItemCategory(type), stack -> stack.getItem() instanceof IAttachment attachment ? attachment.getAttachmentId(stack) : null);
                }
                addOurs(output, ours, AmmoItem.fillItemCategory(), stack -> stack.getItem() instanceof IAmmo ammo ? ammo.getAmmoId(stack) : null);
                Harness.addToTab(output);
            }).build());

    private ArsenalTab() {
    }

    static void setup() {
        TABS.register(FMLJavaModLoadingContext.get().getModEventBus());
    }

    private static void addOurs(CreativeModeTab.Output output, Set<String> ours, Collection<ItemStack> stacks, Function<ItemStack, ResourceLocation> id) {
        for (ItemStack stack : stacks) {
            ResourceLocation name = id.apply(stack);
            if (name != null && ours.contains(name.getNamespace())) {
                output.accept(stack);
            }
        }
    }

    /** The namespaces of the guns in this mod's jar: every folder in assets that TaCZ sees as a gun pack. */
    private static Set<String> namespaces() {
        Path assets = ModList.get().getModFileById(StonesArsenal.ID).getFile().findResource("assets");
        try (Stream<Path> folders = Files.list(assets)) {
            return folders.filter(folder -> Files.exists(folder.resolve("gunpack_info.json")))
                    .map(folder -> folder.getFileName().toString().replace("/", "")).collect(Collectors.toSet());
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }
}
