package stonesarsenal.ssiar;

import net.minecraft.core.Direction;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.PacketDistributor;
import net.minecraftforge.network.simple.SimpleChannel;
import stonesarsenal.StonesArsenal;
import stonesarsenal.ssiar.client.ChargeHum;
import stonesarsenal.ssiar.client.LightningRenderer;
import stonesarsenal.ssiar.client.ShockwaveRenderer;
import stonesarsenal.ssiar.client.StormScope;

import java.util.List;
import java.util.Optional;

/** Tells the server what the shooter does with the key for the charged shot, and everybody near whether to hear the hum, where a red or white orb went off, and what the lightning thrower does. */
public final class SsiarNetwork {
    private static final String VERSION = "9";
    private static final SimpleChannel CHANNEL = NetworkRegistry.newSimpleChannel(new ResourceLocation(StonesArsenal.ID, "ssiar"), () -> VERSION, VERSION::equals, VERSION::equals);

    public enum Action {
        START, RELEASE, CANCEL, LOCK, FARTHER, NEARER
    }

    private record Charge(Action action) {
    }

    private record Hum(int shooter, boolean on) {
    }

    private record Wave(int power, boolean white, double x, double y, double z) {
    }

    /** The shockwave throws the player who gets this. */
    private record Throw(double x, double y, double z) {
    }

    /** What the storm scope is locked on to: an entity or -1, and a distance or 0. */
    private record Lock(int target, int range) {
    }

    /** This player's lightning thrower fires right now. */
    private record Stream(int player) {
    }

    private record Arcs(List<List<LightningThrower.Landing>> lanes) {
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
                    case LOCK -> FireControl.toggle(player);
                    case FARTHER -> FireControl.adjust(player, 1);
                    case NEARER -> FireControl.adjust(player, -1);
                }
            });
            context.get().setPacketHandled(true);
        }, Optional.of(NetworkDirection.PLAY_TO_SERVER));
        CHANNEL.registerMessage(1, Hum.class, (message, buffer) -> buffer.writeVarInt(message.shooter).writeBoolean(message.on), buffer -> new Hum(buffer.readVarInt(), buffer.readBoolean()), (message, context) -> {
            context.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> ChargeHum.set(message.shooter, message.on)));
            context.get().setPacketHandled(true);
        }, Optional.of(NetworkDirection.PLAY_TO_CLIENT));
        CHANNEL.registerMessage(2, Wave.class, (message, buffer) -> buffer.writeVarInt(message.power).writeBoolean(message.white).writeDouble(message.x).writeDouble(message.y).writeDouble(message.z), buffer -> new Wave(buffer.readVarInt(), buffer.readBoolean(), buffer.readDouble(), buffer.readDouble(), buffer.readDouble()), (message, context) -> {
            context.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> ShockwaveRenderer.start(Blast.of(new Vec3(message.x, message.y, message.z), message.power, message.white))));
            context.get().setPacketHandled(true);
        }, Optional.of(NetworkDirection.PLAY_TO_CLIENT));
        CHANNEL.registerMessage(3, Stream.class, (message, buffer) -> buffer.writeVarInt(message.player), buffer -> new Stream(buffer.readVarInt()), (message, context) -> {
            context.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> LightningRenderer.stream(message.player)));
            context.get().setPacketHandled(true);
        }, Optional.of(NetworkDirection.PLAY_TO_CLIENT));
        CHANNEL.registerMessage(4, Arcs.class, SsiarNetwork::write, SsiarNetwork::read, (message, context) -> {
            context.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> LightningRenderer.arcs(message.lanes)));
            context.get().setPacketHandled(true);
        }, Optional.of(NetworkDirection.PLAY_TO_CLIENT));
        CHANNEL.registerMessage(5, Throw.class, (message, buffer) -> buffer.writeDouble(message.x).writeDouble(message.y).writeDouble(message.z), buffer -> new Throw(buffer.readDouble(), buffer.readDouble(), buffer.readDouble()), (message, context) -> {
            context.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> ShockwaveRenderer.throwPlayer(new Vec3(message.x, message.y, message.z))));
            context.get().setPacketHandled(true);
        }, Optional.of(NetworkDirection.PLAY_TO_CLIENT));
        CHANNEL.registerMessage(6, Lock.class, (message, buffer) -> buffer.writeVarInt(message.target).writeVarInt(message.range), buffer -> new Lock(buffer.readVarInt(), buffer.readVarInt()), (message, context) -> {
            context.get().enqueueWork(() -> DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> StormScope.setLock(message.target, message.range)));
            context.get().setPacketHandled(true);
        }, Optional.of(NetworkDirection.PLAY_TO_CLIENT));
    }

    static void sendLock(ServerPlayer player, int target, int range) {
        CHANNEL.send(PacketDistributor.PLAYER.with(() -> player), new Lock(target, range));
    }

    private static void write(Arcs arcs, FriendlyByteBuf buffer) {
        buffer.writeCollection(arcs.lanes, (out, lane) -> out.writeCollection(lane, (to, landing) -> {
            to.writeVector3f(landing.at().toVector3f());
            to.writeEnum(landing.face());
        }));
    }

    private static Arcs read(FriendlyByteBuf buffer) {
        return new Arcs(buffer.readList(in -> in.readList(from -> new LightningThrower.Landing(new Vec3(from.readVector3f()), from.readEnum(Direction.class)))));
    }

    /** The shooter's own game knows it already. */
    static void sendStream(LivingEntity shooter) {
        CHANNEL.send(PacketDistributor.TRACKING_ENTITY.with(() -> shooter), new Stream(shooter.getId()));
    }

    static void sendArcs(LivingEntity shooter, List<List<LightningThrower.Landing>> lanes) {
        CHANNEL.send(PacketDistributor.TRACKING_ENTITY_AND_SELF.with(() -> shooter), new Arcs(lanes));
    }

    public static void send(Action action) {
        CHANNEL.sendToServer(new Charge(action));
    }

    public static void sendHum(LivingEntity player, boolean on) {
        CHANNEL.send(PacketDistributor.TRACKING_ENTITY_AND_SELF.with(() -> player), new Hum(player.getId(), on));
    }

    static void sendWave(ServerLevel level, Blast blast) {
        CHANNEL.send(PacketDistributor.DIMENSION.with(level::dimension), new Wave(blast.power(), blast.white(), blast.at().x, blast.at().y, blast.at().z));
    }

    /** Hands the player's speed on to their own game. */
    static void sendThrow(ServerPlayer player) {
        Vec3 motion = player.getDeltaMovement();
        CHANNEL.send(PacketDistributor.PLAYER.with(() -> player), new Throw(motion.x, motion.y, motion.z));
    }
}
