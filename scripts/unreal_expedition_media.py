"""Build reusable PBR materials and import the expedition's original effects."""
from pathlib import Path

import unreal as u

ROOT = "/Game/Expedition"
SAVED = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
LIB = u.MaterialEditingLibrary
ASSETS = u.EditorAssetLibrary
TOOLS = u.AssetToolsHelpers.get_asset_tools()

# World-space repeat in cm, albedo tint, roughness multiplier.
FINISH = {
    "concrete": ("concrete_floor_02", 430, (.61,.68,.65), .51),
    "cement": ("concrete_wall_007", 360, (.91,.94,.87), .92),
    "bone": ("painted_concrete_02", 320, (1,.87,.59), .91),
    "roof": ("concrete_wall_007", 440, (.45,.49,.47), .98),
    "olive": ("painted_concrete_02", 235, (.29,.38,.25), .83),
    "rust": ("painted_concrete_02", 175, (.65,.19,.06), .61),
    "blue": ("painted_concrete_02", 220, (.10,.26,.31), .74),
    "metal": ("concrete_floor_02", 190, (.28,.32,.33), .58),
    "ochre": ("painted_concrete_02", 155, (1,.56,.06), .77),
}


def imported(folder, path):
    dest = ROOT + "/" + folder
    ref = dest + "/" + path.stem
    if not ASSETS.does_asset_exist(ref):
        if not path.is_file():
            raise FileNotFoundError(path)
        task = u.AssetImportTask()
        task.set_editor_properties(dict(filename=str(path), destination_path=dest,
                                        automated=True, save=True))
        TOOLS.import_asset_tasks([task])
    if not ASSETS.does_asset_exist(ref):
        raise RuntimeError("Unreal import failed: " + ref)
    return ASSETS.load_asset(ref)


def texture(source, kind):
    path = SAVED / "LevelSurfaces" / f"{source}_{kind}_1k.jpg"
    asset = imported("Surfaces", path)
    compression = u.TextureCompressionSettings
    asset.set_editor_property("compression_settings", {
        "nor_dx": compression.TC_NORMALMAP, "diff": compression.TC_DEFAULT,
        "rough": compression.TC_MASKS,
    }[kind])
    asset.set_editor_property("srgb", kind == "diff")
    if not ASSETS.save_loaded_asset(asset, False):
        raise RuntimeError(str(path))
    return asset


def surface(key, source, scale, tint, roughness, *, paper_ground=None):
    name = "M_Halls_" + key
    ref = ROOT + "/Surfaces/" + name
    if ASSETS.does_asset_exist(ref):
        mat = ASSETS.load_asset(ref)
        LIB.delete_all_material_expressions(mat)
    else:
        mat = TOOLS.create_asset(name, ROOT+"/Surfaces", u.Material, u.MaterialFactoryNew())
    LIB.set_material_usage(mat, u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)

    def node(cls, x, y, **properties):
        obj = LIB.create_material_expression(mat, cls, x, y)
        obj.set_editor_properties(properties)
        return obj

    def wire(src, pin, dst, socket):
        if not LIB.connect_material_expressions(src, pin, dst, socket):
            raise ValueError((key,pin,socket))

    def finish(src, pin, prop):
        if not LIB.connect_material_property(src, pin, prop):
            raise ValueError((key,pin,prop))

    size = node(u.MaterialExpressionConstant3Vector,-1250,100,constant=u.LinearColor(scale,scale,scale,1))
    for i,kind in enumerate(("diff","rough","nor_dx")):
        y = i*510 - 250
        tex = ASSETS.load_asset(f"{ROOT}/Surfaces/{source}_{kind}_1k")
        sampler = u.MaterialSamplerType
        sample = node(u.MaterialExpressionTextureObject,-1250,y,texture=tex,sampler_type={
            "diff":sampler.SAMPLERTYPE_COLOR, "rough":sampler.SAMPLERTYPE_MASKS,
            "nor_dx":sampler.SAMPLERTYPE_NORMAL}[kind])
        fn = "WorldAlignedNormal" if kind == "nor_dx" else "WorldAlignedTexture"
        proj = node(u.MaterialExpressionMaterialFunctionCall,-860,y)
        proj.set_material_function(u.load_asset("/Engine/Functions/Engine_MaterialFunctions01/Texturing/"+fn))
        wire(sample,"",proj,"TextureObject")
        wire(size,"",proj,"TextureSize")
        if kind == "nor_dx":
            finish(proj,"XYZ Texture",u.MaterialProperty.MP_NORMAL)
        elif kind == "rough":
            red = node(u.MaterialExpressionComponentMask,-470,y,r=True,g=False,b=False,a=False)
            wire(proj,"XYZ Texture",red,"")
            mul = node(u.MaterialExpressionMultiply,-200,y,const_b=roughness)
            wire(red,"",mul,"A")
            finish(mul,"",u.MaterialProperty.MP_ROUGHNESS)
        else:
            color = node(u.MaterialExpressionConstant3Vector,-490,y+180,constant=u.LinearColor(*tint,1))
            mul = node(u.MaterialExpressionMultiply,-270,y)
            wire(proj,"XYZ Texture",mul,"A")
            wire(color,"",mul,"B")
            if paper_ground:
                # Fade the ink into its paper, not into unlit white.
                rgb, fade = paper_ground
                ground = node(u.MaterialExpressionConstant3Vector,-220,y+180,
                              constant=u.LinearColor(*rgb,1))
                coat = node(u.MaterialExpressionLinearInterpolate,20,y,const_alpha=fade)
                wire(mul,"",coat,"A")
                wire(ground,"",coat,"B")
                mul = coat
            finish(mul,"",u.MaterialProperty.MP_BASE_COLOR)
            # Keep unlit bends legible without flattening the pools under each strip.
            low = node(u.MaterialExpressionMultiply,-230,y+350,const_b=.033)
            wire(mul,"",low,"A")
            finish(low,"",u.MaterialProperty.MP_EMISSIVE_COLOR)
    LIB.recompile_material(mat)
    if not ASSETS.save_loaded_asset(mat,False):
        raise RuntimeError(ref)


def prepare():
    for source in sorted({v[0] for v in FINISH.values()}):
        for kind in ("diff","rough","nor_dx"):
            texture(source,kind)
    for key,values in FINISH.items():
        surface(key,*values)
    u.log("LD: SURFACES READY")
    for key in ("hum","step","shot","dry","reload","hit","flicker","bang","cry"):
        clip = imported("Audio", SAVED / "LevelSounds" / (key+".wav"))
        if not isinstance(clip,u.SoundWave):
            raise RuntimeError(clip.get_name())
        clip.set_editor_property("looping",key=="hum")
        if not ASSETS.save_loaded_asset(clip,False):
            raise RuntimeError(key)
        u.log(f"LD: SOUND {key} {clip.get_editor_property('duration')}")
    u.log("LD: MEDIA READY")


if __name__ == "__main__":
    prepare()
