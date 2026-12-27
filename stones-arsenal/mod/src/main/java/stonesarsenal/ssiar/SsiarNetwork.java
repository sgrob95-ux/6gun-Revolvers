package stonesarsenal.ssiar;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.simple.SimpleChannel;
import stonesarsenal.StonesArsenal;

import java.util.Optional;

/** Tells the server what the shooter does with the key for the charged shot. */
public final class SsiarNetwork {
    private static final String VERSION = "2";
    private static final SimpleChannel CHANNEL = NetworkRegistry.newSimpleChannel(new ResourceLocation(StonesArsenal.ID, "ssiar"), () -> VERSION, VERSION::equals, VERSION::equals);

    public enum Action {
        START, RELEASE, CANCEL
    }

    private record Charge(Action action) {
    }

    private SsiarNetwork() {
    }

    static void register() {
        CHANNEL.registerMessage(0, Charge.class, (message, buffer) -> buffer.writeEnum(message.action), buffer -> new Charge(buffer.readEnum(Action.class)), (message, context) -> {
            ServerPlayer player = context.get().getSender();
            context.get().enqueueWork(() -> {
                switch (message.action) {
                    case START -> Ssiar.start(player);
                    case RELEASE -> Ssiar.release(player);
                    case CANCEL -> Ssiar.cancel(player);
                }
            });
            context.get().setPacketHandled(true);
        }, Optional.of(NetworkDirection.PLAY_TO_SERVER));
    }

    public static void send(Action action) {
        CHANNEL.sendToServer(new Charge(action));
    }
}
