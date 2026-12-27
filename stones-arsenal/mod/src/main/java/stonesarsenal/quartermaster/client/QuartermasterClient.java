package stonesarsenal.quartermaster.client;

import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import stonesarsenal.quartermaster.QuartermasterFight;

public final class QuartermasterClient {
    private QuartermasterClient() {
    }

    public static void setup() {
        IEventBus bus = FMLJavaModLoadingContext.get().getModEventBus();
        bus.addListener((EntityRenderersEvent.RegisterLayerDefinitions event) -> event.registerLayerDefinition(QuartermasterModel.LAYER, QuartermasterModel::create));
        bus.addListener((EntityRenderersEvent.RegisterRenderers event) -> event.registerEntityRenderer(QuartermasterFight.ENTITY.get(), QuartermasterRenderer::new));
    }
}
