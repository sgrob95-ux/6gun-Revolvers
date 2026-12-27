package stonesarsenal.quartermaster;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.Difficulty;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.List;

/** Used on the ground it calls the {@link Quartermaster} and is gone. */
public final class TotemItem extends Item {
    private static final double ONE_WITHIN = 160;

    TotemItem() {
        super(new Properties().stacksTo(1).rarity(Rarity.EPIC).fireResistant());
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        if (!(context.getLevel() instanceof ServerLevel level)) {
            return InteractionResult.SUCCESS;
        }
        Player player = context.getPlayer();
        BlockPos clicked = context.getClickedPos();
        BlockPos pos = level.getBlockState(clicked).getCollisionShape(level, clicked).isEmpty() ? clicked : clicked.relative(context.getClickedFace());
        Vec3 at = Vec3.atBottomCenterOf(pos);
        String refusal = level.getDifficulty() == Difficulty.PEACEFUL ? "peaceful"
                : !level.getEntitiesOfClass(Quartermaster.class, new AABB(pos).inflate(ONE_WITHIN), Quartermaster::isAlive).isEmpty() ? "here"
                : !level.noCollision(QuartermasterFight.ENTITY.get().getAABB(at.x, at.y, at.z)) ? "room" : null;
        if (refusal != null) {
            if (player != null) {
                player.displayClientMessage(Component.translatable(QuartermasterFight.ID + ".totem." + refusal), true);
            }
            return InteractionResult.FAIL;
        }
        Quartermaster.summon(level, at, player);
        if (player == null || !player.getAbilities().instabuild) {
            context.getItemInHand().shrink(1);
        }
        return InteractionResult.CONSUME;
    }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> lines, TooltipFlag flag) {
        lines.add(Component.translatable(this.getDescriptionId() + ".tip").withStyle(ChatFormatting.GRAY));
        lines.add(Component.translatable(this.getDescriptionId() + ".warning").withStyle(ChatFormatting.DARK_RED));
    }
}
