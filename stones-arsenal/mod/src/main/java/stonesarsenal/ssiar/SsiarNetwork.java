package stonesarsenal.ssiar;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.simple.SimpleChannel;
import stonesarsenal.StonesArsenal;

import java.util.Optional;

/** Tells the server that the key for the charged shot was pressed. */
public final class SsiarNetwork {
    private static final String VERSION = "1";
    private static final SimpleChannel CHANNEL = NetworkRegistry.newSimpleChannel(new ResourceLocation(StonesArsenal.ID, "ssiar"), () -> VERSION, VERSION::equals, VERSION::equals);

    private record Charge() {
    }

    private SsiarNetwork() {
    }

    static void register() {
        CHANNEL.registerMessage(0, Charge.class, (message, buffer) -> { }, buffer -> new Charge(), (message, context) -> {
            ServerPlayer player = context.get().getSender();
            context.get().enqueueWork(() -> Ssiar.start(player));
            context.get().setPacketHandled(true);
        }, Optional.of(NetworkDirection.PLAY_TO_SERVER));
    }

    public static void sendCharge() {
        CHANNEL.sendToServer(new Charge());
    }
}
