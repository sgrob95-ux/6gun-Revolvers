package stonesarsenal.xm29;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.simple.SimpleChannel;
import stonesarsenal.StonesArsenal;

import java.util.Optional;

/** What the player does with the keys and the mouse wheel of the XM29. */
public final class Xm29Network {
    private static final String VERSION = "1";
    private static final SimpleChannel CHANNEL = NetworkRegistry.newSimpleChannel(new ResourceLocation(StonesArsenal.ID, "xm29"), () -> VERSION, VERSION::equals, VERSION::equals);

    public enum Action { SWITCH_MODULE, LOCK_RANGE, FARTHER, NEARER }

    private Xm29Network() {
    }

    static void register() {
        CHANNEL.registerMessage(0, Action.class, (action, buffer) -> buffer.writeEnum(action), buffer -> buffer.readEnum(Action.class), (action, context) -> {
            ServerPlayer player = context.get().getSender();
            context.get().enqueueWork(() -> {
                switch (action) {
                    case SWITCH_MODULE -> Xm29.switchModule(player);
                    case LOCK_RANGE -> Xm29.lockRange(player);
                    case FARTHER -> Xm29.adjustRange(player, 1);
                    case NEARER -> Xm29.adjustRange(player, -1);
                }
            });
            context.get().setPacketHandled(true);
        }, Optional.of(NetworkDirection.PLAY_TO_SERVER));
    }

    public static void send(Action action) {
        CHANNEL.sendToServer(action);
    }
}
