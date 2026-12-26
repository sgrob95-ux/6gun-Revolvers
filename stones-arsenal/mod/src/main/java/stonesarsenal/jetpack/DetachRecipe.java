package stonesarsenal.jetpack;

import net.minecraft.core.NonNullList;
import net.minecraft.core.RegistryAccess;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.inventory.CraftingContainer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.CraftingBookCategory;
import net.minecraft.world.item.crafting.CustomRecipe;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.level.Level;

import java.util.List;

/** A harness alone in the grid gives back its guns, one weapon at a time, and without guns its elytra. The rest of it stays in the grid. */
public final class DetachRecipe extends CustomRecipe {
    DetachRecipe(ResourceLocation id, CraftingBookCategory category) {
        super(id, category);
    }

    @Override
    public boolean matches(CraftingContainer grid, Level level) {
        return !this.assemble(grid, level.registryAccess()).isEmpty();
    }

    @Override
    public ItemStack assemble(CraftingContainer grid, RegistryAccess registries) {
        int slot = onlyHarness(grid);
        if (slot < 0) {
            return ItemStack.EMPTY;
        }
        ItemStack pack = grid.getItem(slot);
        if (JetpackItem.hasGuns(pack)) {
            List<ItemStack> mounts = JetpackItem.mounts(pack);
            return JetpackItem.guns(mounts.get(mounts.size() - 1));
        }
        if (!((JetpackItem) pack.getItem()).isWinged()) {
            return ItemStack.EMPTY;
        }
        ItemStack elytra = new ItemStack(Items.ELYTRA);
        CompoundTag tag = pack.getTag();
        elytra.setTag(tag == null ? null : tag.copy());
        return elytra;
    }

    @Override
    public NonNullList<ItemStack> getRemainingItems(CraftingContainer grid) {
        NonNullList<ItemStack> left = NonNullList.withSize(grid.getContainerSize(), ItemStack.EMPTY);
        int slot = onlyHarness(grid);
        if (slot >= 0) {
            ItemStack pack = grid.getItem(slot);
            if (JetpackItem.hasGuns(pack)) {
                ItemStack bare = pack.copyWithCount(1);
                JetpackItem.removeLast(bare);
                left.set(slot, bare);
            } else {
                left.set(slot, new ItemStack(Jetpack.HARNESS.get()));
            }
        }
        return left;
    }

    private static int onlyHarness(CraftingContainer grid) {
        int found = -1;
        for (int i = 0; i < grid.getContainerSize(); i++) {
            ItemStack stack = grid.getItem(i);
            if (stack.isEmpty()) {
                continue;
            }
            if (found >= 0 || !(stack.getItem() instanceof JetpackItem)) {
                return -1;
            }
            found = i;
        }
        return found;
    }

    @Override
    public boolean canCraftInDimensions(int width, int height) {
        return width * height >= 1;
    }

    @Override
    public RecipeSerializer<?> getSerializer() {
        return Jetpack.DETACH.get();
    }
}
