"""Author metric creature finishes. Run in the rendered editor before rebuilding models."""
from unreal_expedition_media import ASSETS, LIB, ROOT, SAVED, TOOLS, imported, u

# Family, linear tint, roughness gain, specular, low-light response.
SKINS = {
    "hide":   ("hide",   (.72, .65, .55), 1., .39, .017),
    "tendon": ("hide",   (.45, .29, .22), .76, .44, .011),
    "ash":    ("hide",   (.32, .36, .36), 1.08, .29, .014),
    "strand": ("strand", (.32, .29, .24), 1., .38, .008),
    "cloth":  ("strand", (.74, .64, .44), 1.17, .25, .015),
    "shroud": ("shroud", (.13, .16, .18), 1.07, .13, .002),
    "shell":  ("shell",  (.41, .35, .24), .92, .52, .009),
    "silk":   ("strand", (2.8, 2.9, 2.65), .83, .52, .053),
    "enamel": ("hide",   (1.32, 1.16, .88), .59, .55, .028),
    "glint":  ("hide",   (1., 1., 1.), .73, .44, 5.4),
}
FOLDER = ROOT + "/Entities"


def textures(family):
    types = u.TextureCompressionSettings
    maps = {}
    for suffix, codec in (("diff", types.TC_DEFAULT), ("nor_dx", types.TC_NORMALMAP),
                          ("mask", types.TC_MASKS)):
        source = SAVED / "LevelSurfaces" / f"ld_{family}_{suffix}_2k.png"
        tex = imported("Entities", source)
        tex.set_editor_properties(dict(srgb=suffix=="diff", compression_settings=codec))
        if not ASSETS.save_loaded_asset(tex, False):
            raise RuntimeError(str(source))
        maps[suffix] = tex
    return maps


def material(key, maps):
    name = "M_Field_Entity_" + key
    ref = FOLDER + "/" + name
    if ASSETS.does_asset_exist(ref):
        mat = ASSETS.load_asset(ref)
        LIB.delete_all_material_expressions(mat)
    else:
        mat = TOOLS.create_asset(name, FOLDER, u.Material, u.MaterialFactoryNew())
    _, tint, rough, specular, glow = SKINS[key]

    def node(cls, x, y, **props):
        n = LIB.create_material_expression(mat, cls, x, y)
        if props:
            n.set_editor_properties(props)
        return n

    def link(a, b, pin):
        if not LIB.connect_material_expressions(a, "", b, pin):
            raise RuntimeError(f"{name}: {b.get_name()} / {pin}")

    def output(a, pin):
        if not LIB.connect_material_property(a, "", getattr(u.MaterialProperty, "MP_" + pin)):
            raise RuntimeError(f"{name}: {pin}")

    def mul(a, b, x, y):
        n = node(u.MaterialExpressionMultiply, x, y)
        link(a, n, "A")
        if isinstance(b, float):
            n.set_editor_property("const_b", b)
        else:
            link(b, n, "B")
        return n

    def channel(tex, channel, x, y):
        n = node(u.MaterialExpressionComponentMask, x, y,
                 r=channel=="r", g=channel=="g", b=channel=="b", a=False)
        link(tex, n, "")
        return n

    def sample(suffix, coord, y):
        st = u.MaterialSamplerType
        n = node(u.MaterialExpressionTextureSample, -1390, y, texture=maps[suffix],
                 sampler_type={"nor_dx":st.SAMPLERTYPE_NORMAL, "mask":st.SAMPLERTYPE_MASKS,
                               "diff":st.SAMPLERTYPE_COLOR}[suffix])
        link(coord, n, "UVs")
        return n

    # Surface relief stays locked to the mesh instead of swimming during turns.
    uv = node(u.MaterialExpressionTextureCoordinate, -1930, 0)
    macro = sample("mask", mul(uv, .213, -1680, -550), -550)
    color = sample("diff", uv, -230)
    packed = sample("mask", uv, 90)
    normal = sample("nor_dx", uv, 430)
    variation = node(u.MaterialExpressionAdd, -790, -520, const_b=.59)
    link(mul(channel(macro, "b", -1150, -540), .78, -970, -540), variation, "A")
    tone = node(u.MaterialExpressionConstant3Vector, -1090, -230, constant=u.LinearColor(*tint, 1))
    albedo = mul(mul(color, tone, -800, -240), variation, -550, -240)
    output(albedo, "BASE_COLOR")
    output(channel(packed, "r", -850, 75), "AMBIENT_OCCLUSION")
    output(mul(channel(packed, "g", -1100, 215), rough, -800, 210), "ROUGHNESS")
    output(normal, "NORMAL")
    output(node(u.MaterialExpressionConstant, -650, 365, r=specular), "SPECULAR")
    output(mul(albedo, glow, -270, -120), "EMISSIVE_COLOR")
    LIB.recompile_material(mat)
    if not ASSETS.save_loaded_asset(mat, False):
        raise RuntimeError(ref)
    return mat


def prepare():
    sources = {family:textures(family) for family in sorted({row[0] for row in SKINS.values()})}
    for key, (family, *_) in SKINS.items():
        material(key, sources[family])
    u.log("LD: ENTITY SURFACES READY")


def finish(name, slot):
    if slot in SKINS:
        if name == "Duller" and slot == "hide":
            slot = "ash"
        return ASSETS.load_asset(FOLDER + "/M_Field_Entity_" + slot)
    return ASSETS.load_asset(ROOT + "/Models/M_Field_" + slot)


if __name__ == "__main__":
    prepare()
