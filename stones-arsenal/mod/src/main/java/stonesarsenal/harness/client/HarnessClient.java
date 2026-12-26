package stonesarsenal.harness.client;

import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.blaze3d.vertex.PoseStack;
import com.tacz.guns.api.item.IGun;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import net.minecraftforge.client.settings.KeyConflictContext;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import org.lwjgl.glfw.GLFW;
import stonesarsenal.harness.HarnessCycle;
import stonesarsenal.harness.HarnessWeapon;
import stonesarsenal.harness.HarnessWeapons;
import stonesarsenal.jetpack.JetpackItem;
import stonesarsenal.jetpack.JetpackNetwork;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** The fire keys of the weapons on the harness, and their looks. */
public final class HarnessClient {
    public static final KeyMapping FIRE_KEY = new KeyMapping("key.stonesarsenal.harness_fire", KeyConflictContext.IN_GAME, InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_X, "key.categories.stonesarsenal");
    /** For the second weapon, when the harness carries two. */
    public static final KeyMapping SECOND_FIRE_KEY = new KeyMapping("key.stonesarsenal.harness_fire_second", KeyConflictContext.IN_GAME, InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_Y, "key.categories.stonesarsenal");
    private static final KeyMapping[] KEYS = {FIRE_KEY, SECOND_FIRE_KEY};
    private static final Map<HarnessWeapon, HarnessModel> MODELS = new HashMap<>();
    private static final boolean[] FIRING = new boolean[KEYS.length];
    private static boolean rendering;

    private HarnessClient() {
    }

    public static void setup() {
        FMLJavaModLoadingContext.get().getModEventBus().addListener((RegisterKeyMappingsEvent event) -> {
            for (KeyMapping key : KEYS) {
                event.register(key);
            }
        });
        MinecraftForge.EVENT_BUS.register(HarnessClient.class);
    }

    public static void add(HarnessWeapon weapon, HarnessModel model) {
        MODELS.put(weapon, model);
    }

    /** The fire key of weapon number mount on the harness, 0 or 1. */
    public static KeyMapping key(int mount) {
        return KEYS[mount];
    }

    public static HarnessModel model(HarnessWeapon weapon) {
        return MODELS.get(weapon);
    }

    /** Is a gun being drawn on a harness right now? Its model can leave out what only makes sense in the hands. */
    public static boolean isRendering() {
        return rendering;
    }

    /** Has the player's own harness just fired this gun, so that its rounds in the air come from there? */
    public static boolean isFiring(ResourceLocation gunId) {
        LocalPlayer player = Minecraft.getInstance().player;
        for (ItemStack pack : player == null ? List.<ItemStack>of() : JetpackItem.mounts(JetpackItem.worn(player))) {
            ItemStack gun = JetpackItem.guns(pack);
            HarnessWeapon weapon = HarnessWeapons.of(gun);
            if (weapon != null && gunId.equals(IGun.getIGunOrNull(gun).getGunId(gun)) && HarnessCycle.of(pack, weapon, player.level(), 0) != null) {
                return true;
            }
        }
        return false;
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (event.phase != TickEvent.Phase.END) {
            return;
        }
        LocalPlayer player = Minecraft.getInstance().player;
        List<ItemStack> mounts = player == null ? List.of() : JetpackItem.mounts(JetpackItem.worn(player));
        for (int i = 0; i < KEYS.length; i++) {
            boolean pressed = KEYS[i].isDown();
            while (KEYS[i].consumeClick()) {
                pressed = true;
            }
            boolean fire = pressed && i < mounts.size() && HarnessWeapons.on(mounts.get(i)) != null;
            if (fire != FIRING[i]) {
                FIRING[i] = fire;
                if (player != null) {
                    JetpackNetwork.sendFire(i, fire);
                }
            }
        }
    }

    /** Draws one gun on the harness. pack is the one of JetpackItem.mounts it belongs to, shared tells if there are two. The pose is the one of the wearer's body. */
    public static void render(PoseStack pose, MultiBufferSource buffers, int light, LivingEntity wearer, ItemStack pack, ItemStack gun, HarnessWeapon weapon, boolean shared, float partialTick, float headYaw, float headPitch, float bodyPitch) {
        HarnessModel model = model(weapon);
        if (model == null) {
            return;
        }
        HarnessCycle cycle = HarnessCycle.of(pack, weapon, wearer.level(), partialTick);
        HarnessModel.State state = new HarnessModel.State(wearer, cycle == null ? 0 : cycle.raised(), headYaw, headPitch, bodyPitch, shared);
        model.drawHolder(pose, buffers, light, state);
        pose.pushPose();
        model.place(pose, state);
        rendering = true;
        try {
            Minecraft.getInstance().getItemRenderer().renderStatic(wearer, gun, ItemDisplayContext.NONE, false, pose, buffers, wearer.level(), light, OverlayTexture.NO_OVERLAY, wearer.getId());
        } finally {
            rendering = false;
        }
        pose.popPose();
    }
}
