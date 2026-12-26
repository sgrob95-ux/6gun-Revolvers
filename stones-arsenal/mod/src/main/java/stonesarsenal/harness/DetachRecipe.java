package stonesarsenal.harness;

import net.minecraft.core.NonNullList;
import net.minecraft.core.RegistryAccess;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.inventory.CraftingContainer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.CraftingBookCategory;
import net.minecraft.world.item.crafting.CustomRecipe;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.level.Level;

import java.util.List;

/** A harness alone in the grid gives back its guns, one at a time. The rest of it stays in the grid. */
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
        List<ItemStack> mounts = HarnessItem.mounts(grid.getItem(slot));
        return mounts.isEmpty() ? ItemStack.EMPTY : HarnessItem.guns(mounts.get(mounts.size() - 1));
    }

    @Override
    public NonNullList<ItemStack> getRemainingItems(CraftingContainer grid) {
        NonNullList<ItemStack> left = NonNullList.withSize(grid.getContainerSize(), ItemStack.EMPTY);
        int slot = onlyHarness(grid);
        if (slot >= 0) {
            ItemStack bare = grid.getItem(slot).copyWithCount(1);
            HarnessItem.removeLast(bare);
            left.set(slot, bare);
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
            if (found >= 0 || !(stack.getItem() instanceof HarnessItem)) {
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
        return Harness.DETACH.get();
    }
}
