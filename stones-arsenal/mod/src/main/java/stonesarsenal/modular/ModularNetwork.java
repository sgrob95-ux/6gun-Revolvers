package stonesarsenal.modular;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.simple.SimpleChannel;
import stonesarsenal.StonesArsenal;

import java.util.Optional;

/** The two keys of the modular rifle. */
public final class ModularNetwork {
    private static final String VERSION = "1";
    private static final SimpleChannel CHANNEL = NetworkRegistry.newSimpleChannel(new ResourceLocation(StonesArsenal.ID, "modular"), () -> VERSION, VERSION::equals, VERSION::equals);

    private enum Action { SWITCH_WEAPON, SWITCH_LIGHT }

    private ModularNetwork() {
    }

    static void register() {
        CHANNEL.registerMessage(0, Action.class, (action, buffer) -> buffer.writeEnum(action), buffer -> buffer.readEnum(Action.class), (action, context) -> {
            ServerPlayer player = context.get().getSender();
            context.get().enqueueWork(() -> {
                switch (action) {
                    case SWITCH_WEAPON -> Modular.switchWeapon(player);
                    case SWITCH_LIGHT -> Modular.switchLight(player);
                }
            });
            context.get().setPacketHandled(true);
        }, Optional.of(NetworkDirection.PLAY_TO_SERVER));
    }

    public static void sendSwitchWeapon() {
        CHANNEL.sendToServer(Action.SWITCH_WEAPON);
    }

    public static void sendSwitchLight() {
        CHANNEL.sendToServer(Action.SWITCH_LIGHT);
    }
}
