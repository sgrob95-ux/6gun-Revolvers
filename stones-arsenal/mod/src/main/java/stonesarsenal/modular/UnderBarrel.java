package stonesarsenal.modular;

import net.minecraft.resources.ResourceLocation;

/** What can hang under the modular rifle. While it is in use the item is another gun as far as TaCZ is concerned, with its own ammo, damage and animations. */
public enum UnderBarrel {
    SHOTGUN("underbarrel_shotgun", "rifle_shotgun"),
    LAUNCHER("underbarrel_launcher", "rifle_launcher");

    public final ResourceLocation attachment;
    public final ResourceLocation gun;

    UnderBarrel(String attachment, String gun) {
        this.attachment = new ResourceLocation(Modular.ID, attachment);
        this.gun = new ResourceLocation(Modular.ID, gun);
    }
}
