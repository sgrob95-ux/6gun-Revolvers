package stonesarsenal.harness;

import com.google.gson.JsonObject;
import com.tacz.guns.api.item.IGun;
import net.minecraft.core.RegistryAccess;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.inventory.CraftingContainer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.item.crafting.ShapelessRecipe;
import net.minecraft.world.level.Level;

/** Harness plus a gun. Written like a shapeless recipe, but the gun keeps its ammo and attachments. */
public final class AttachRecipe extends ShapelessRecipe {
    private AttachRecipe(ShapelessRecipe from) {
        super(from.getId(), from.getGroup(), from.category(), from.getResultItem(RegistryAccess.EMPTY), from.getIngredients());
    }

    @Override
    public boolean matches(CraftingContainer grid, Level level) {
        return super.matches(grid, level) && HarnessItem.canAdd(find(grid, Part.HARNESS), find(grid, Part.GUN));
    }

    @Override
    public ItemStack assemble(CraftingContainer grid, RegistryAccess registries) {
        ItemStack pack = find(grid, Part.HARNESS).copyWithCount(1);
        ItemStack gun = find(grid, Part.GUN).copy();
        IGun item = IGun.getIGunOrNull(gun);
        if (item.hasHeatData(gun)) {
            item.setHeatAmount(gun, 0);
            item.setOverheatLocked(gun, false);
        }
        HarnessItem.add(pack, gun);
        return pack;
    }

    @Override
    public RecipeSerializer<?> getSerializer() {
        return Harness.ATTACH.get();
    }

    private enum Part { HARNESS, GUN }

    private static ItemStack find(CraftingContainer grid, Part part) {
        for (int i = 0; i < grid.getContainerSize(); i++) {
            ItemStack stack = grid.getItem(i);
            if (switch (part) {
                case HARNESS -> stack.getItem() instanceof HarnessItem;
                case GUN -> HarnessWeapons.of(stack) != null;
            }) {
                return stack;
            }
        }
        return ItemStack.EMPTY;
    }

    static final class Serializer implements RecipeSerializer<AttachRecipe> {
        @Override
        public AttachRecipe fromJson(ResourceLocation id, JsonObject json) {
            return new AttachRecipe(SHAPELESS_RECIPE.fromJson(id, json));
        }

        @Override
        public AttachRecipe fromNetwork(ResourceLocation id, FriendlyByteBuf buffer) {
            return new AttachRecipe(SHAPELESS_RECIPE.fromNetwork(id, buffer));
        }

        @Override
        public void toNetwork(FriendlyByteBuf buffer, AttachRecipe recipe) {
            SHAPELESS_RECIPE.toNetwork(buffer, recipe);
        }
    }
}
