package stonesarsenal.modular.client;

import com.tacz.guns.client.model.bedrock.BedrockPart;
import net.minecraft.world.item.ItemStack;
import stonesarsenal.modular.Modular;
import stonesarsenal.modular.UnderBarrel;

import java.util.HashMap;
import java.util.Map;
import java.util.function.Function;

/** Shows the parts that are fitted and moves the muzzle forward when the front is extended for an under-barrel weapon. */
public final class RifleParts {
    /** Bone that only the modular rifle has. */
    public static final String MARK = "front_long";
    /** Length of the extension in model units, EXT in guns/modular-rifle/guns.py. */
    public static final float EXTENSION = 9;

    private final Function<String, BedrockPart> bones;
    private final Map<String, float[]> home = new HashMap<>();

    public RifleParts(Function<String, BedrockPart> bones) {
        this.bones = bones;
        for (String name : new String[]{"front", "muzzle_flash", "shell"}) {
            BedrockPart part = bones.apply(name);
            home.put(name, new float[]{part.x, part.y, part.z});
        }
    }

    public void prepare(ItemStack stack, boolean firstPerson) {
        if (!Modular.isModular(stack)) {
            return;
        }
        UnderBarrel mounted = Modular.mounted(stack);
        UnderBarrel inUse = Modular.inUse(stack);
        show(MARK, mounted != null);
        show("ub_shotgun", mounted == UnderBarrel.SHOTGUN);
        show("ub_launcher", mounted == UnderBarrel.LAUNCHER);
        show("flashlight", Modular.hasFlashlight(stack));
        show("flashlight_illuminated", Modular.isLit(stack));
        // the ammo in the left hand is hidden by the animations, and those only run in first person
        show("ub_shell_1", firstPerson && inUse == UnderBarrel.SHOTGUN);
        show("ub_shell_2", firstPerson && inUse == UnderBarrel.SHOTGUN);
        show("ub_grenade", firstPerson && inUse == UnderBarrel.LAUNCHER);
        move("front", 0, 0, mounted == null ? 0 : -EXTENSION);
        if (inUse == UnderBarrel.SHOTGUN) {
            move("muzzle_flash", 0, 3.2F, 3.0F);
            move("shell", 1.0F, 3.5F, -11.3F);
        } else if (inUse == UnderBarrel.LAUNCHER) {
            move("muzzle_flash", 0, 3.8F, 3.6F);
        } else {
            move("muzzle_flash", 0, 0, 0);
            move("shell", 0, 0, 0);
        }
    }

    private void show(String name, boolean visible) {
        bones.apply(name).visible = visible;
    }

    /** Down is positive, forward is negative. */
    private void move(String name, float x, float y, float z) {
        BedrockPart part = bones.apply(name);
        float[] from = home.get(name);
        part.x = from[0] + x;
        part.y = from[1] + y;
        part.z = from[2] + z;
    }
}
