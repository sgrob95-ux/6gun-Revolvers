package stonesarsenal.m500;

import net.minecraft.ChatFormatting;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.phys.Vec3;

import javax.annotation.Nullable;
import java.util.List;

/** The folded tripod. Sneaking and using it on the floor sets it up. */
public final class MountItem extends Item {
    MountItem() {
        super(new Properties().stacksTo(1));
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        Player player = context.getPlayer();
        Level level = context.getLevel();
        if (player == null) {
            return InteractionResult.PASS;
        }
        if (!player.isSecondaryUseActive()) {
            return refuse(player, Component.translatable("m500.tripod.sneak", Component.keybind("key.sneak")));
        }
        if (context.getClickedFace() != Direction.UP) {
            return refuse(player, Component.translatable("m500.tripod.floor"));
        }
        Vec3 at = context.getClickLocation();
        if (!level.noCollision(Mount.ENTITY.get().getAABB(at.x, at.y, at.z).deflate(1.0E-3))
                || !level.getEntitiesOfClass(MountEntity.class, Mount.ENTITY.get().getAABB(at.x, at.y, at.z)).isEmpty()) {
            return refuse(player, Component.translatable("m500.tripod.room"));
        }
        if (!level.isClientSide) {
            MountEntity mount = new MountEntity(Mount.ENTITY.get(), level);
            mount.moveTo(at.x, at.y, at.z, player.getYRot(), 0);
            mount.aim(player.getYRot(), 0);
            if (context.getItemInHand().hasCustomHoverName()) {
                mount.setCustomName(context.getItemInHand().getHoverName());
            }
            level.addFreshEntity(mount);
            level.playSound(null, at.x, at.y, at.z, SoundEvents.ARMOR_EQUIP_NETHERITE, SoundSource.PLAYERS, 1F, 0.7F);
            level.gameEvent(player, GameEvent.ENTITY_PLACE, at);
            if (!player.getAbilities().instabuild) {
                context.getItemInHand().shrink(1);
            }
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    private static InteractionResult refuse(Player player, Component why) {
        if (player.level().isClientSide) {
            player.displayClientMessage(why, true);
        }
        return InteractionResult.FAIL;
    }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> lines, TooltipFlag flag) {
        Component sneak = Component.keybind("key.sneak");
        Component use = Component.keybind("key.use");
        lines.add(Component.translatable("m500.tripod.tip.place", sneak, use).withStyle(ChatFormatting.GRAY));
        lines.add(Component.translatable("m500.tripod.tip.mount", use).withStyle(ChatFormatting.GRAY));
        lines.add(Component.translatable("m500.tripod.tip.leave", sneak).withStyle(ChatFormatting.GRAY));
        lines.add(Component.translatable("m500.tripod.tip.take", sneak, use).withStyle(ChatFormatting.GRAY));
        lines.add(Component.translatable("m500.tripod.joke").withStyle(ChatFormatting.DARK_GRAY, ChatFormatting.ITALIC));
    }
}
