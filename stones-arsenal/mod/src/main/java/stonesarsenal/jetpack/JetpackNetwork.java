package stonesarsenal.jetpack;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.simple.SimpleChannel;
import stonesarsenal.StonesArsenal;
import stonesarsenal.harness.HarnessHandler;

import java.util.Optional;

/** What a player's game tells the server: the boost or the fire key of a weapon went on or off, or the reload key was pressed. */
public final class JetpackNetwork {
    private static final String VERSION = "3";
    private static final SimpleChannel CHANNEL = NetworkRegistry.newSimpleChannel(new ResourceLocation(StonesArsenal.ID, "jetpack"), () -> VERSION, VERSION::equals, VERSION::equals);

    private enum Action { BOOST_ON, BOOST_OFF, RELOAD, FIRE_ON, FIRE_OFF, FIRE_SECOND_ON, FIRE_SECOND_OFF }

    private JetpackNetwork() {
    }

    static void register() {
        CHANNEL.registerMessage(0, Action.class, (action, buffer) -> buffer.writeEnum(action), buffer -> buffer.readEnum(Action.class), (action, context) -> {
            ServerPlayer player = context.get().getSender();
            context.get().enqueueWork(() -> {
                switch (action) {
                    case BOOST_ON -> JetpackHandler.setBoosting(player, true);
                    case BOOST_OFF -> JetpackHandler.setBoosting(player, false);
                    case RELOAD -> JetpackHandler.startReload(player);
                    case FIRE_ON -> HarnessHandler.setFiring(player, 0, true);
                    case FIRE_OFF -> HarnessHandler.setFiring(player, 0, false);
                    case FIRE_SECOND_ON -> HarnessHandler.setFiring(player, 1, true);
                    case FIRE_SECOND_OFF -> HarnessHandler.setFiring(player, 1, false);
                }
            });
            context.get().setPacketHandled(true);
        }, Optional.of(NetworkDirection.PLAY_TO_SERVER));
    }

    public static void sendBoost(boolean on) {
        CHANNEL.sendToServer(on ? Action.BOOST_ON : Action.BOOST_OFF);
    }

    /** The fire key of weapon number mount on the harness, 0 or 1. */
    public static void sendFire(int mount, boolean on) {
        CHANNEL.sendToServer(mount == 0 ? on ? Action.FIRE_ON : Action.FIRE_OFF : on ? Action.FIRE_SECOND_ON : Action.FIRE_SECOND_OFF);
    }

    public static void sendReload() {
        CHANNEL.sendToServer(Action.RELOAD);
    }
}
