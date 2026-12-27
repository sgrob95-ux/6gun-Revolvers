package stonesarsenal.ssiar.client;

import com.mojang.blaze3d.platform.InputConstants;
import com.tacz.guns.api.client.gameplay.IClientPlayerGunOperator;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.client.model.papi.PapiManager;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.event.InputEvent;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import net.minecraftforge.client.event.RenderGuiEvent;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.client.settings.KeyConflictContext;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import org.joml.Vector4f;
import org.lwjgl.glfw.GLFW;
import stonesarsenal.m150.client.ScopeHandler;
import stonesarsenal.ssiar.FireControl;
import stonesarsenal.ssiar.Ssiar;
import stonesarsenal.ssiar.SsiarNetwork;

/** What the storm scope shows of its {@link FireControl}, and the keys for it. Zoom and thermal are in {@link ScopeHandler}, as they are the same as those of the 1-48x scope. */
public final class StormScope {
    /** Shared with the keys of the XM29 and the modular rifle: each only does something with its own gun in the hand. */
    private static final KeyMapping LOCK_KEY = new KeyMapping("key." + Ssiar.ID + ".lock", KeyConflictContext.IN_GAME, InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_J, "key.categories.stonesarsenal");
    /** The marks around a locked target: how much of its sides they cover, and in parts of half the height of the screen their least size and how far they go from the middle of the lens. */
    private static final float CORNER = 0.25F, LEAST_SIZE = 0.035F, LENS = 0.6F;
    private static final int COLOR = 0xFFFFC46A, SHADOW = 0xFF3A2A10;
    /** Entity id, or -1. */
    private static int target = -1;
    /** Locked distance, or 0. */
    private static int range;
    /** Middle and half size of the marks, in parts of half the height of the screen and from its middle, or null. */
    private static float[] mark;

    private StormScope() {
    }

    static void setup() {
        FMLJavaModLoadingContext.get().getModEventBus().addListener((RegisterKeyMappingsEvent event) -> event.register(LOCK_KEY));
        MinecraftForge.EVENT_BUS.register(StormScope.class);
        PapiManager.addPapi("ssiar_ammo", stack -> {
            IGun gun = IGun.getIGunOrNull(stack);
            return gun == null ? "" : ScopeHandler.inLens(I18n.get(Ssiar.ID + ".fire.ammo", gun.getCurrentAmmoCount(stack)));
        });
        PapiManager.addPapi("ssiar_fire_control", stack -> ScopeHandler.inLens(status()));
    }

    public static void setLock(int entity, int distance) {
        target = entity;
        range = distance;
        LocalPlayer player = Minecraft.getInstance().player;
        if (player != null) {
            player.playSound(SoundEvents.LEVER_CLICK, 0.4F, entity >= 0 || distance > 0 ? 2 : 1.4F);
        }
    }

    private static String status() {
        Minecraft minecraft = Minecraft.getInstance();
        Entity entity = target < 0 || minecraft.level == null ? null : minecraft.level.getEntity(target);
        if (entity != null && minecraft.player != null) {
            return I18n.get(Ssiar.ID + ".fire.target", entity.getDisplayName().getString(), Math.round(entity.distanceTo(minecraft.player)));
        }
        return range > 0 ? I18n.get(Ssiar.ID + ".fire.burst", range) : I18n.get(Ssiar.ID + ".fire.ready");
    }

    private static boolean isAiming(LocalPlayer player) {
        return player != null && Ssiar.hasStormScope(player.getMainHandItem()) && IClientPlayerGunOperator.fromLocalPlayer(player).isAim();
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (event.phase != TickEvent.Phase.END) {
            return;
        }
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null) {
            target = -1;
            range = 0;
        }
        while (LOCK_KEY.consumeClick()) {
            if (isAiming(player)) {
                SsiarNetwork.send(SsiarNetwork.Action.LOCK);
            }
        }
    }

    /** While sneaking the mouse wheel moves the locked distance. Comes before the zoom. */
    @SubscribeEvent(priority = EventPriority.HIGH)
    public static void onScroll(InputEvent.MouseScrollingEvent event) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (event.getScrollDelta() != 0 && range > 0 && isAiming(player) && player.isShiftKeyDown()) {
            event.setCanceled(true);
            SsiarNetwork.send(event.getScrollDelta() > 0 ? SsiarNetwork.Action.FARTHER : SsiarNetwork.Action.NEARER);
        }
    }

    /** Works out where on the screen the locked target is. The marks are drawn later, over the scope, as thermal would swallow them. */
    @SubscribeEvent
    public static void onRender(RenderLevelStageEvent event) {
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_PARTICLES) {
            return;
        }
        Minecraft minecraft = Minecraft.getInstance();
        Entity entity = target < 0 || minecraft.level == null || !isAiming(minecraft.player) ? null : minecraft.level.getEntity(target);
        mark = null;
        if (entity == null) {
            return;
        }
        Vec3 at = entity.getPosition(event.getPartialTick()).add(0, entity.getBbHeight() / 2, 0).subtract(event.getCamera().getPosition());
        Vector4f seen = new Vector4f((float) at.x, (float) at.y, (float) at.z, 1).mul(event.getPoseStack().last().pose()).mul(event.getProjectionMatrix());
        if (seen.w <= 0) {
            return;
        }
        // both in parts of half the height of the screen
        float scale = event.getProjectionMatrix().m11() / seen.w, aspect = event.getProjectionMatrix().m11() / event.getProjectionMatrix().m00();
        mark = new float[]{seen.x / seen.w * aspect, -seen.y / seen.w, Math.max(LEAST_SIZE, entity.getBbWidth() * 0.75F * scale), Math.max(LEAST_SIZE, entity.getBbHeight() * 0.62F * scale)};
    }

    /** Four corners around the locked target, kept inside the lens. */
    @SubscribeEvent
    public static void onGui(RenderGuiEvent.Pre event) {
        if (mark == null || ScopeHandler.inLens(" ").isEmpty()) {
            return;
        }
        float half = event.getWindow().getGuiScaledHeight() / 2F, middle = event.getWindow().getGuiScaledWidth() / 2F;
        float left = Math.max(-LENS, mark[0] - mark[2]), right = Math.min(LENS, mark[0] + mark[2]), top = Math.max(-LENS, mark[1] - mark[3]), bottom = Math.min(LENS, mark[1] + mark[3]);
        if (left >= right || top >= bottom) {
            return;
        }
        int x0 = Math.round(middle + left * half), x1 = Math.round(middle + right * half), y0 = Math.round(half + top * half), y1 = Math.round(half + bottom * half);
        int across = Math.max(2, Math.round((x1 - x0) * CORNER)), down = Math.max(2, Math.round((y1 - y0) * CORNER));
        GuiGraphics graphics = event.getGuiGraphics();
        for (int pass = 0; pass < 2; pass++) {
            // a dark copy below and to the right first, like that of the text
            int d = 1 - pass, color = pass == 0 ? SHADOW : COLOR;
            for (int y : new int[]{y0, y1 - 1}) {
                graphics.fill(x0 + d, y + d, x0 + across + d, y + 1 + d, color);
                graphics.fill(x1 - across + d, y + d, x1 + d, y + 1 + d, color);
            }
            for (int x : new int[]{x0, x1 - 1}) {
                graphics.fill(x + d, y0 + d, x + 1 + d, y0 + down + d, color);
                graphics.fill(x + d, y1 - down + d, x + 1 + d, y1 + d, color);
            }
        }
    }
}
