package stonesarsenal.m150.client;

import com.mojang.blaze3d.platform.InputConstants;
import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.client.gameplay.IClientPlayerGunOperator;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.attachment.AttachmentType;
import com.tacz.guns.api.item.nbt.AttachmentItemDataAccessor;
import com.tacz.guns.client.model.papi.PapiManager;
import com.tacz.guns.client.resource.pojo.display.attachment.ScopeLensConfig;
import com.tacz.guns.client.resource.pojo.display.gun.RangefinderManager;
import com.tacz.guns.network.NetworkHandler;
import com.tacz.guns.network.message.ClientMessagePlayerZoom;
import net.minecraft.Util;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.client.event.InputEvent;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import net.minecraftforge.client.settings.KeyConflictContext;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import org.lwjgl.glfw.GLFW;
import stonesarsenal.m150.M150;
import stonesarsenal.ssiar.Ssiar;
import stonesarsenal.xm29.Xm29;

import java.util.List;

/** The 1-48x scope: thermal on a key, zoom on the mouse wheel, both shown in the lens, and mobs that stay visible far away. The XM29's built-in sight shares all but the zoom. */
public final class ScopeHandler {
    private static final KeyMapping THERMAL_KEY = new KeyMapping("key.m150.thermal", KeyConflictContext.IN_GAME,
            InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_N, "key.categories.stonesarsenal");
    /** All that work like the 1-48x scope: that one and the storm scope of the SSIAR, which adds a fire control of its own. */
    private static final List<ResourceLocation> SCOPES = List.of(M150.SCOPE, Ssiar.SCOPE);
    /** The server needs a moment to answer a zoom step. Until then further steps count from the last one asked for. */
    private static final long PENDING_MS = 600;
    private static boolean thermal = true;
    private static boolean xm29Thermal = false;
    private static int askedStep;
    private static long askedAt;
    private static double reach = 1;

    private ScopeHandler() {
    }

    public static void setup() {
        FMLJavaModLoadingContext.get().getModEventBus().addListener((RegisterKeyMappingsEvent event) -> event.register(THERMAL_KEY));
        MinecraftForge.EVENT_BUS.register(ScopeHandler.class);
        PapiManager.addPapi("m150_zoom", stack -> inLens(Math.round(zoomLevels(scopeOf(stack))[step(stack)]) + "x"));
        PapiManager.addPapi("m150_vision", stack -> inLens(I18n.get(isThermal(stack) ? "m150.vision.thermal" : "m150.vision.day")));
        PapiManager.addPapi("m150_range", stack -> inLens(RangefinderManager.getText(stack) + " m"));
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (event.phase != TickEvent.Phase.END) {
            return;
        }
        LocalPlayer player = Minecraft.getInstance().player;
        ItemStack held = player == null ? ItemStack.EMPTY : player.getMainHandItem();
        boolean xm29 = Xm29.is(held);
        boolean scoped = player != null && (xm29 || scopeOf(held) != null) && IClientPlayerGunOperator.fromLocalPlayer(player).isAim();
        reach = !scoped ? 1 : xm29 ? Xm29.ZOOM : Math.max(1, zoomLevels(scopeOf(held))[step(held)]);
        while (THERMAL_KEY.consumeClick()) {
            if (scoped) {
                if (xm29) {
                    xm29Thermal = !xm29Thermal;
                } else {
                    thermal = !thermal;
                }
                player.playSound(SoundEvents.LEVER_CLICK, 0.4F, isThermal(held) ? 1.8F : 1.5F);
            }
        }
    }

    /** One notch, one step. Stops at both ends, unlike TaCZ's own zoom key, which starts over after the last step. */
    @SubscribeEvent
    public static void onScroll(InputEvent.MouseScrollingEvent event) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null || event.getScrollDelta() == 0 || !IClientPlayerGunOperator.fromLocalPlayer(player).isAim() || scopeOf(player.getMainHandItem()) == null) {
            return;
        }
        event.setCanceled(true);
        int steps = zoomLevels(scopeOf(player.getMainHandItem())).length;
        int from = Util.getMillis() - askedAt < PENDING_MS ? askedStep : step(player.getMainHandItem());
        int to = from + (event.getScrollDelta() > 0 ? 1 : -1);
        if (to < 0 || to >= steps) {
            return;
        }
        // TaCZ only knows "next step", so one step back is all the others forward
        for (int i = Math.floorMod(to - from, steps); i > 0; i--) {
            NetworkHandler.CHANNEL.sendToServer(new ClientMessagePlayerZoom());
        }
        askedStep = to;
        askedAt = Util.getMillis();
        player.playSound(SoundEvents.LEVER_CLICK, 0.25F, 2F);
    }

    /** Should this lens show the plain picture although it can do thermal? */
    public static boolean isThermalOff(ScopeLensConfig lens) {
        return !thermal && SCOPES.stream().anyMatch(scope -> isLensOf(scope, lens)) || !xm29Thermal && (isLensOf(Xm29.RIFLE_SIGHT, lens) || isLensOf(Xm29.LAUNCHER_SIGHT, lens));
    }

    private static boolean isLensOf(ResourceLocation scope, ScopeLensConfig lens) {
        return TimelessAPI.getClientAttachmentIndex(scope).map(index -> index.getScopeLens() == lens).orElse(false);
    }

    private static boolean isThermal(ItemStack stack) {
        return Xm29.is(stack) ? xm29Thermal : thermal;
    }

    /** How many times further than usual mobs have to be drawn, 1 unless the player looks through the scope. */
    public static double reach() {
        return reach;
    }

    /** The writing hangs far out over the target, so it would float in the air next to a scope nobody looks through. */
    public static String inLens(String text) {
        Minecraft minecraft = Minecraft.getInstance();
        return minecraft.player != null && IClientPlayerGunOperator.fromLocalPlayer(minecraft.player).getClientAimingProgress(minecraft.getFrameTime()) > 0.8F ? text : "";
    }

    /** Which of the {@link #SCOPES} is on this gun, or null. */
    private static ResourceLocation scopeOf(ItemStack stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        ResourceLocation scope = gun == null ? null : gun.getAttachmentId(stack, AttachmentType.SCOPE);
        return scope != null && SCOPES.contains(scope) ? scope : null;
    }

    private static float[] zoomLevels(ResourceLocation scope) {
        return scope == null ? new float[]{1} : TimelessAPI.getClientAttachmentIndex(scope).map(index -> index.getZoom()).filter(zoom -> zoom.length > 0).orElse(new float[]{1});
    }

    private static int step(ItemStack stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        return gun == null ? 0 : Math.floorMod(AttachmentItemDataAccessor.getZoomNumberFromTag(gun.getAttachmentTag(stack, AttachmentType.SCOPE)), zoomLevels(scopeOf(stack)).length);
    }
}
