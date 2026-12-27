package stonesarsenal;

import net.minecraftforge.fml.common.Mod;
import stonesarsenal.blast.Blast;
import stonesarsenal.burstgl.BurstLauncher;
import stonesarsenal.harness.Harness;
import stonesarsenal.harness.HarnessWeapons;
import stonesarsenal.m150.M150;
import stonesarsenal.m202.M202;
import stonesarsenal.m250.M250;
import stonesarsenal.m500.M500;
import stonesarsenal.mg3.Mg3;
import stonesarsenal.modular.Modular;
import stonesarsenal.mossberg590.Mossberg590;
import stonesarsenal.quartermaster.QuartermasterFight;
import stonesarsenal.ssiar.Ssiar;
import stonesarsenal.swarm.SwarmLauncher;
import stonesarsenal.xm29.Xm29;

/** One mod with every gun in it. Most guns are pure TaCZ resources; the ones that need code of their own are switched on here. */
@Mod(StonesArsenal.ID)
public final class StonesArsenal {
    public static final String ID = "stonesarsenal";

    public StonesArsenal() {
        ArsenalConfig.register();
        ArsenalTab.setup();
        Blast.setup();
        BurstLauncher.setup();
        Harness.setup();
        HarnessWeapons.setup();
        M150.setup();
        M202.setup();
        M250.setup();
        M500.setup();
        Mg3.setup();
        Modular.setup();
        Mossberg590.setup();
        QuartermasterFight.setup();
        Ssiar.setup();
        SwarmLauncher.setup();
        Xm29.setup();
    }
}
