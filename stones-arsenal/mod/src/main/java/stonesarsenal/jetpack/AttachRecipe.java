package stonesarsenal.jetpack;

import com.google.gson.JsonObject;
import com.tacz.guns.api.item.IGun;
import net.minecraft.core.RegistryAccess;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.inventory.CraftingContainer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.item.crafting.ShapelessRecipe;
import net.minecraft.world.level.Level;
import stonesarsenal.harness.HarnessWeapons;

/** Harness plus guns, or harness plus elytra. Written like a shapeless recipe, but the parts keep their ammo, attachments, wear and enchantments. */
public final class AttachRecipe extends ShapelessRecipe {
    private AttachRecipe(ShapelessRecipe from) {
        super(from.getId(), from.getGroup(), from.category(), from.getResultItem(RegistryAccess.EMPTY), from.getIngredients());
    }

    @Override
    public boolean matches(CraftingContainer grid, Level level) {
        if (!super.matches(grid, level)) {
            return false;
        }
        ItemStack pack = find(grid, Part.HARNESS);
        ItemStack guns = find(grid, Part.GUNS);
        if (!guns.isEmpty() && !JetpackItem.canAdd(pack, guns)) {
            return false;
        }
        // nobody flies with a weapon that is not the jetpack
        boolean wings = ((JetpackItem) pack.getItem()).isWinged() || !find(grid, Part.ELYTRA).isEmpty();
        return !wings || HarnessWeapons.on(pack) == null && HarnessWeapons.of(guns) == null;
    }

    @Override
    public ItemStack assemble(CraftingContainer grid, RegistryAccess registries) {
        ItemStack pack = find(grid, Part.HARNESS).copyWithCount(1);
        ItemStack elytra = find(grid, Part.ELYTRA);
        ItemStack guns = find(grid, Part.GUNS).copy();
        if (!elytra.isEmpty()) {
            CompoundTag tag = elytra.hasTag() ? elytra.getTag().copy() : new CompoundTag();
            if (pack.hasTag()) {
                tag.merge(pack.getTag());
            }
            pack = new ItemStack(Jetpack.WINGED_HARNESS.get());
            pack.setTag(tag.isEmpty() ? null : tag);
        }
        if (!guns.isEmpty()) {
            IGun gun = IGun.getIGunOrNull(guns);
            if (gun.hasHeatData(guns)) {
                gun.setHeatAmount(guns, 0);
                gun.setOverheatLocked(guns, false);
            }
            JetpackItem.add(pack, guns);
        }
        return pack;
    }

    @Override
    public RecipeSerializer<?> getSerializer() {
        return Jetpack.ATTACH.get();
    }

    private enum Part { HARNESS, GUNS, ELYTRA }

    private static ItemStack find(CraftingContainer grid, Part part) {
        for (int i = 0; i < grid.getContainerSize(); i++) {
            ItemStack stack = grid.getItem(i);
            if (switch (part) {
                case HARNESS -> stack.getItem() instanceof JetpackItem;
                case GUNS -> Jetpack.fits(stack) || HarnessWeapons.of(stack) != null;
                case ELYTRA -> stack.is(Items.ELYTRA);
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
