package stonesarsenal.harness;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.simple.SimpleChannel;
import stonesarsenal.StonesArsenal;

import java.util.Optional;

/** What a player's game tells the server: the fire key of a weapon went on or off, or the reload key was pressed. */
public final class HarnessNetwork {
    private static final String VERSION = "1";
    private static final SimpleChannel CHANNEL = NetworkRegistry.newSimpleChannel(new ResourceLocation(StonesArsenal.ID, "harness"), () -> VERSION, VERSION::equals, VERSION::equals);

    private enum Action { RELOAD, FIRE_ON, FIRE_OFF, FIRE_SECOND_ON, FIRE_SECOND_OFF }

    private HarnessNetwork() {
    }

    static void register() {
        CHANNEL.registerMessage(0, Action.class, (action, buffer) -> buffer.writeEnum(action), buffer -> buffer.readEnum(Action.class), (action, context) -> {
            ServerPlayer player = context.get().getSender();
            context.get().enqueueWork(() -> {
                switch (action) {
                    case RELOAD -> HarnessHandler.startReload(player);
                    case FIRE_ON -> HarnessHandler.setFiring(player, 0, true);
                    case FIRE_OFF -> HarnessHandler.setFiring(player, 0, false);
                    case FIRE_SECOND_ON -> HarnessHandler.setFiring(player, 1, true);
                    case FIRE_SECOND_OFF -> HarnessHandler.setFiring(player, 1, false);
                }
            });
            context.get().setPacketHandled(true);
        }, Optional.of(NetworkDirection.PLAY_TO_SERVER));
    }

    /** The fire key of weapon number mount on the harness, 0 or 1. */
    public static void sendFire(int mount, boolean on) {
        CHANNEL.sendToServer(mount == 0 ? on ? Action.FIRE_ON : Action.FIRE_OFF : on ? Action.FIRE_SECOND_ON : Action.FIRE_SECOND_OFF);
    }

    public static void sendReload() {
        CHANNEL.sendToServer(Action.RELOAD);
    }
}
