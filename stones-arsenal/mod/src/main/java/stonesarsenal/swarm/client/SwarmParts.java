package stonesarsenal.swarm.client;

import com.tacz.guns.api.item.IGun;
import com.tacz.guns.client.model.BedrockGunModel;
import net.minecraft.world.item.ItemStack;
import stonesarsenal.harness.client.HarnessClient;
import stonesarsenal.swarm.SwarmLauncher;

import java.util.function.Predicate;

/** Shows the parts of the launcher that come and go: the missiles that are left, their warheads, the seeker, and the grips and sights that the harness does not need. */
public final class SwarmParts {
    private SwarmParts() {
    }

    public static void install(BedrockGunModel model) {
        for (int i = 1; i <= SwarmLauncher.MISSILES; i++) {
            int missile = i;
            show(model, "swarm_missile_" + i, stack -> IGun.getIGunOrNull(stack).getCurrentAmmoCount(stack) >= missile);
            show(model, "swarm_plain_" + i, stack -> !SwarmLauncher.hasBreachingWarheads(stack));
            show(model, "swarm_breach_" + i, SwarmLauncher::hasBreachingWarheads);
        }
        show(model, "seeker", SwarmLauncher::hasSeeker);
        for (String part : new String[]{"fire", "foregrip", "bracket", "handle"}) {
            show(model, part, stack -> !HarnessClient.isRendering());
        }
    }

    private static void show(BedrockGunModel model, String bone, Predicate<ItemStack> test) {
        model.setFunctionalRenderer(bone, part -> {
            ItemStack stack = model.getCurrentGunItem();
            part.visible = stack != null && IGun.getIGunOrNull(stack) != null && test.test(stack);
            return null;
        });
    }
}
