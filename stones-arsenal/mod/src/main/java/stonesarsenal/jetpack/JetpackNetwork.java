package stonesarsenal.jetpack;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.simple.SimpleChannel;
import stonesarsenal.StonesArsenal;

import java.util.Optional;

/** What a player's game tells the server: the boost went on or off, or the reload key was pressed. */
public final class JetpackNetwork {
    private static final String VERSION = "1";
    private static final SimpleChannel CHANNEL = NetworkRegistry.newSimpleChannel(new ResourceLocation(StonesArsenal.ID, "jetpack"), () -> VERSION, VERSION::equals, VERSION::equals);

    private enum Action { BOOST_ON, BOOST_OFF, RELOAD }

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
                }
            });
            context.get().setPacketHandled(true);
        }, Optional.of(NetworkDirection.PLAY_TO_SERVER));
    }

    public static void sendBoost(boolean on) {
        CHANNEL.sendToServer(on ? Action.BOOST_ON : Action.BOOST_OFF);
    }

    public static void sendReload() {
        CHANNEL.sendToServer(Action.RELOAD);
    }
}
