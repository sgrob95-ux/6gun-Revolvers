package stonesarsenal.jetpack.client;

import com.mojang.blaze3d.systems.RenderSystem;
import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.client.input.ReloadKey;
import com.tacz.guns.client.gameplay.ClientAmmoCount;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.client.gui.overlay.ForgeGui;
import stonesarsenal.harness.HarnessCycle;
import stonesarsenal.harness.HarnessWeapon;
import stonesarsenal.harness.HarnessWeapons;
import stonesarsenal.harness.client.HarnessClient;
import stonesarsenal.jetpack.JetpackHandler;
import stonesarsenal.jetpack.JetpackItem;

/** Ammo of the guns on the back, in the corner where TaCZ shows the gun in the hand. */
final class JetpackHud {
    private static final int WHITE = 0xFFFFFF;
    private static final int GREY = 0xAAAAAA;
    private static final int RED = 0xFF5555;
    private static final int ORANGE = 0xFFAA33;
    private static final int ABOVE_HELD_GUN = 32;
    private static int spareTick = -1;
    private static int spare;

    private JetpackHud() {
    }

    static void render(ForgeGui gui, GuiGraphics graphics, float partialTick, int width, int height) {
        Minecraft minecraft = Minecraft.getInstance();
        LocalPlayer player = minecraft.player;
        if (player == null || minecraft.options.hideGui || player.isSpectator()) {
            return;
        }
        ItemStack pack = JetpackItem.worn(player);
        ItemStack guns = JetpackItem.guns(pack);
        HarnessWeapon weapon = HarnessWeapons.of(guns);
        if (IGun.mainHandHoldGun(player)) {
            if (weapon == null) {
                return;
            }
            // TaCZ shows the gun in the hand in this corner, and the weapon on the back can fire along with it
            height -= ABOVE_HELD_GUN;
        }
        if (guns.isEmpty()) {
            return;
        }
        IGun gun = IGun.getIGunOrNull(guns);
        int rounds = gun.getCurrentAmmoCount(guns);
        int capacity = JetpackItem.capacity(guns);
        if (player.tickCount / 10 != spareTick) {
            spareTick = player.tickCount / 10;
            spare = ClientAmmoCount.get(player, guns, gun);
        }
        Font font = minecraft.font;
        boolean low = rounds < capacity * 0.25;
        graphics.fill(width - 75, height - 43, width - 74, height - 25, 0xFFFFFFFF);
        String count = String.format("%03d", rounds);
        graphics.pose().pushPose();
        graphics.pose().scale(1.5F, 1.5F, 1);
        graphics.drawString(font, count, (width - 70) / 1.5F, (height - 43) / 1.5F, low ? RED : WHITE, false);
        graphics.pose().popPose();
        graphics.pose().pushPose();
        graphics.pose().scale(0.8F, 0.8F, 1);
        graphics.drawString(font, String.format("%04d", spare), (width - 68 + font.width(count) * 1.5F) / 0.8F, (height - 43) / 0.8F, GREY, false);
        graphics.pose().popPose();
        int y = height;
        TimelessAPI.getGunDisplay(guns).ifPresent(display -> {
            RenderSystem.enableBlend();
            if (rounds == 0) {
                RenderSystem.setShaderColor(1, 0.3F, 0.3F, 1);
            }
            graphics.blit(display.getHUDTexture(), width - 117, y - 44, 0, 0, 39, 13, 39, 13);
            RenderSystem.setShaderColor(1, 1, 1, 1);
        });
        int left = JetpackItem.reloadTicksLeft(pack, player.level());
        if (left > 0) {
            float done = 1 - (left - partialTick) / JetpackItem.reloadTicks(guns);
            bar(graphics, done, WHITE, width, height);
        } else if (weapon != null) {
            HarnessCycle cycle = HarnessCycle.of(pack, weapon, player.level(), partialTick);
            if (cycle != null) {
                bar(graphics, cycle.recovered(), ORANGE, width, height);
            } else if (rounds > 0) {
                hint(graphics, font, Component.translatable("stonesarsenal.harness.hud.fire", HarnessClient.FIRE_KEY.getTranslatedKeyMessage()), GREY, width, height);
            } else {
                hint(graphics, font, Component.translatable("stonesarsenal.jetpack.hud.reload", ReloadKey.RELOAD_KEY.getTranslatedKeyMessage()), RED, width, height);
            }
        } else if (rounds == 0 || spare > 0 && !player.onGround() && rounds < JetpackHandler.RELOAD_TICKS + 20 * JetpackHandler.power(player, guns)) {
            // in the air it already shows while there are just enough rounds left to stay up for the whole reload
            hint(graphics, font, Component.translatable("stonesarsenal.jetpack.hud.reload", ReloadKey.RELOAD_KEY.getTranslatedKeyMessage()), RED, width, height);
        } else if (!player.getMainHandItem().isEmpty()) {
            hint(graphics, font, Component.translatable("stonesarsenal.jetpack.hud.hand"), GREY, width, height);
        }
    }

    private static void bar(GuiGraphics graphics, float done, int color, int width, int height) {
        graphics.fill(width - 70, height - 29, width - 10, height - 26, 0x80000000);
        graphics.fill(width - 70, height - 29, width - 70 + (int) (60 * Math.min(1, done)), height - 26, 0xFF000000 | color);
    }

    private static void hint(GuiGraphics graphics, Font font, Component text, int color, int width, int height) {
        graphics.pose().pushPose();
        graphics.pose().scale(0.75F, 0.75F, 1);
        // starts under the ammo count, or further left when it is too long for the corner
        float x = Math.min((width - 70) / 0.75F, (width - 4) / 0.75F - font.width(text));
        graphics.drawString(font, text.getVisualOrderText(), x, (height - 24) / 0.75F, color, false);
        graphics.pose().popPose();
    }
}
