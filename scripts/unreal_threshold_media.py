"""Build the three Level 0 world-aligned finishes and the original ballast loop."""
from unreal_expedition_media import ASSETS, SAVED, imported, surface, texture, u
from unreal_threshold_weave import build as build_carpet

FINISH = {
    "wallpaper": ("ld_wallpaper",244,(1.,.98,.94),.97),
    "acoustic": ("ld_tile",122,(.95,.96,.98),1.),
}


if __name__=="__main__":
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
