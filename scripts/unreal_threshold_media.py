"""Build the three Level 0 world-aligned finishes and the original ballast loop."""
from unreal_expedition_media import ASSETS, SAVED, imported, surface, texture, u
from unreal_threshold_weave import build as build_carpet

FINISH = {
    "acoustic": ("ld_tile",122,(.95,.96,.98),1.),
}


def office_paper():
    # Two print runs: the second has almost lost its ink beside the older leaf.
    surface("wallpaper", "ld_wallpaper", 182, (.99, 1.05, 1.35), .98,
            paper_ground=((.61,.50,.165), .27))
    surface("paper_pale", "ld_wallpaper", 154, (1.,1.1,1.37), .99,
            paper_ground=((.72,.62,.285), .79))


if __name__=="__main__":
    for channel in ("diff","rough","nor_dx"):
        texture("ld_wallpaper",channel)
    office_paper()
    for key,args in FINISH.items():
        for channel in ("diff","rough","nor_dx"):
            texture(args[0],channel)
        surface(key,*args)
    build_carpet()
    audio = imported("Audio",SAVED/"LevelSounds/threshold_hum.wav")
    audio.set_editor_property("looping",True)
    if not ASSETS.save_loaded_asset(audio,False):
        raise RuntimeError("Cannot save threshold audio")
    u.log("LD: THRESHOLD READY")
