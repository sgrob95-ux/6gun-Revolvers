package stonesarsenal.harness;

import net.minecraft.ChatFormatting;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.Nullable;

import java.util.List;

/**
 * The gun-jetpack was removed in 1.12.0. The winged one was an item of its own, made of a harness, an elytra and maybe a pair of M250s.
 * In a player's inventory it turns back into these, wherever it was stored before.
 */
final class OldWingedJetpack extends Item {
    OldWingedJetpack() {
        super(new Properties().durability(Items.ELYTRA.getMaxDamage()));
    }

    @Override
    public void inventoryTick(ItemStack stack, Level level, Entity entity, int slot, boolean selected) {
        if (!(entity instanceof ServerPlayer player)) {
            return;
        }
        // slot counts from 0 again for the armor and the other hand
        Inventory inventory = player.getInventory();
        for (int i = 0; i < inventory.getContainerSize(); i++) {
            if (inventory.getItem(i) == stack) {
                CompoundTag tag = stack.hasTag() ? stack.getTag().copy() : new CompoundTag();
                ItemStack guns = ItemStack.of(tag.getCompound(HarnessItem.GUNS));
                tag.remove(HarnessItem.GUNS);
                tag.remove(HarnessItem.RELOAD_UNTIL);
                // the rest of the tag is the elytra's own: wear, enchantments and name
                ItemStack elytra = new ItemStack(Items.ELYTRA);
                elytra.setTag(tag.isEmpty() ? null : tag);
                inventory.setItem(i, elytra);
                giveBack(player, new ItemStack(Harness.HARNESS.get()), guns);
                return;
            }
        }
    }

    /** Into the inventory, or on the ground when it is full. */
    static void giveBack(ServerPlayer player, ItemStack... parts) {
        for (ItemStack part : parts) {
            if (part.isEmpty()) {
                continue;
            }
            // Inventory.add would swallow what does not fit in creative mode
            if (player.getInventory().getFreeSlot() < 0 || !player.getInventory().add(part)) {
                player.drop(part, false);
            }
        }
        player.sendSystemMessage(Component.translatable("stonesarsenal.harness.old_jetpack"));
    }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> lines, TooltipFlag flag) {
        lines.add(Component.translatable("stonesarsenal.harness.old_jetpack.tip").withStyle(ChatFormatting.GRAY));
    }
}
