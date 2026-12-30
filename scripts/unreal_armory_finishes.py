"""Editor only. Call build() once, then apply(mesh) after import_field_mesh()."""
import unreal as u
from armory_models import MESHES, PARTS, RACK
from long_gun_view import OPTIC_MESH

from unreal_expedition_models import ASSETS, FINISHES, FOLDER, TOOLS


_PREFIX = "M_LD_Armory_"
_ATTACHMENTS = {"SM_LD_" + name for name in (*PARTS.values(), *OPTIC_MESH.values())}
_FIELD_WEAPONS = {"SM_LD_" + mesh for item, *_ in RACK for mesh in MESHES[item]}
_PISTOL_VIEW = ("SM_LD_PistolFrame", "SM_LD_PistolSlide")
_SHOTGUN_VIEW = tuple("SM_LD_" + model + suffix for model in ("PipeShotgun", "SawedOff")
                      for suffix in ("Body", "Forearm"))
_FIELD_WEAPONS.update(_SHOTGUN_VIEW)
_FIELD_WEAPONS.update((*_PISTOL_VIEW, "SM_LD_PistolMagazine"))
# Linear stain colours from dark growth lines to the pale face of the grain.
_STAINS = {
    "walnut": ((.037,.012,.007), (.284,.139,.061)),
    "cherry": ((.066,.011,.005), (.395,.158,.042)),
    "laminate": ((.043,.009,.004), (.49,.161,.049)),
}
# Old Blender exports reuse swatches. Match only unambiguous timber slots:
# Exact body keys keep the separate AK74_Mag resin out of the wood pass.
_WOOD = {
    "PipeShotgun": {"rust": "walnut"},
    "SawedOff": {"rust": "cherry"},
    "ak74": {"rust":"walnut"}, "ak103": {"rust":"cherry"},
    "mosin": {"leather":"walnut"}, "svd": {"leather":"cherry"},
    "akm": {"leather":"cherry"}, "adar": {"leather":"walnut"},
    "sks": {"rust":"cherry"}, "op_sks": {"leather":"walnut"},
    "vepr_hunter": {"clippers":"walnut"}, "m1a": {"leather":"walnut"},
    "vz58": {"rust":"laminate"}, "vss": {"rust":"walnut"},
    "rpd": {"rust":"cherry"}, "rpdn": {"rust":"walnut"},
    "rpk74": {"rust":"laminate"},
}
# Blender reuses clothing swatches as part IDs. Only the sealed prop library
# receives these moulded, non-metallic variants; never edit M_Field_* here.
_POLYMER = {
    "amber":        (.42, .102, .024),
    "meg":          (.026, .034, .022),
    "bntg":         (.029, .038, .043),
    "canvas":       (.066, .055, .032),
    "khaki":        (.116, .085, .048),
    "neutral":      (.058, .052, .043),
    "neutral_trim": (.045, .045, .039),
}
# UV frequency, roughness range, relief and exposed substrate on worn edges.
_COATINGS = {
    "sand":     ((.30,.207,.121), .46, .28),
    "gunmetal": ((.091,.107,.128), .41, .68),
    "steel":    ((.34,.38,.40), .33, .86),
    "black":    ((.019,.023,.027), .48, .18),
}
_LOOKS = {
    "sand": (1., .28, .42, .19),
    **{key:(1., .32, .52, .09) for key in _STAINS},
    "gunmetal": (1., .31, .51, .25),
    "steel":    (1.2, .26, .40, .18),
    "black":    (1.1, .26, .37, .08),
    "rubber":   (1.3, .31, .68, .044),
    "leather":  (.76, .24, .50, .065),
    "glove":    (.92, .17, .57, .035),
    **{key: (1.05, .40, .78, .073) for key in _POLYMER},
}
_BOUND = {}


def _material(key, maps):
    name = _PREFIX + key
    path = FOLDER + "/" + name
    lib = u.MaterialEditingLibrary
    if ASSETS.does_asset_exist(path):
        mat = ASSETS.load_asset(path)
    else:
        mat = TOOLS.create_asset(name, FOLDER, u.Material, u.MaterialFactoryNew())
    if not isinstance(mat, u.Material):
        raise RuntimeError("Invalid armory material: " + path)
    lib.delete_all_material_expressions(mat)
    mat.set_editor_property("shading_model", u.MaterialShadingModel.MSM_DEFAULT_LIT)

    def node(cls, x, y, **props):
        expr = lib.create_material_expression(mat, cls, x, y)
        if props:
            expr.set_editor_properties(props)
        return expr

    def link(src, dst, pin="", output=""):
        if not lib.connect_material_expressions(src, output, dst, pin):
            raise RuntimeError(f"{name}: cannot connect {dst.get_name()}:{pin}")
        return dst

    def op(cls, a, b, x, y):
        expr = node(cls, x, y)
        link(a, expr, "A")
        if isinstance(b, float):
            expr.set_editor_property("const_b", b)
        else:
            link(b, expr, "B")
        return expr

    def texture(source, uv, sampler, x, y):
        return link(uv, node(u.MaterialExpressionTextureSample, x, y,
                             texture=maps[source], sampler_type=sampler), "UVs")

    if key in _STAINS:
        rgb, roughness, metal = _STAINS[key][0], .40, 0.
    elif key in _POLYMER:
        rgb, roughness, metal = _POLYMER[key], .59, 0.
    else:
        rgb, roughness, metal = _COATINGS[key] if key in _COATINGS else FINISHES[key]
    frequency, span, strength, abrasion = _LOOKS[key]
    mul, add = u.MaterialExpressionMultiply, u.MaterialExpressionAdd
    st = u.MaterialSamplerType
    family = "grip" if key in _POLYMER or key in ("rubber","leather","glove") else "alloy"
    if key in _STAINS:
        family = "timber"
        local = node(u.MaterialExpressionLocalPosition, -2390, -300)
        # Fold depth into height to carry grain over the top of rounded stocks.
        def component(channel, y):
            return link(local, node(u.MaterialExpressionComponentMask,-2180,y,
                                     r=channel=="x",g=channel=="y",b=channel=="z",a=False))
        across = op(add, component("z",-80),op(mul,component("y",-240),.56,-2010,-240),-1820,-170)
        length = component("x",-440)
        if key != "laminate":
            # Follow the comb rather than cutting straight across the wrist.
            across = op(add,across,op(mul,length,-.15,-2010,-560),-1820,-390)
        plane = op(u.MaterialExpressionAppendVector,length,across,-1610,-290)
        width_cm, height_cm = (63., 34.) if key == "laminate" else (42., 23.)
        scale = node(u.MaterialExpressionConstant2Vector,-1610,-120,r=1/width_cm,g=1/height_cm)
        coord = op(mul,plane,scale,-1400,-240)
        if key != "laminate":
            # Stagger the two cuts so their knots and sap lines do not coincide.
            dx, dy = (.23,.86) if key == "walnut" else (.33,.54)
            offset = node(u.MaterialExpressionConstant2Vector,-1390,-80,r=dx,g=dy)
            coord = op(add,coord,offset,-1230,-220)
    else:
        coord = node(u.MaterialExpressionTextureCoordinate, -1500, -240,
                     u_tiling=frequency, v_tiling=frequency)
    mask = texture(family+"_mask", coord, st.SAMPLERTYPE_MASKS, -1130, -560)
    molded = key in _POLYMER or key == "rubber"
    if family == "alloy" or molded:
        # A broader second pass keeps scuffs visible when fine grain mips out.
        # Moulded parts need isotropic stipple rather than brushed metal streaks.
        sx, sy = (.46, .46) if molded else (.39, .58)
        scale = node(u.MaterialExpressionConstant2Vector,-2040,-1040,r=sx,g=sy)
        offset = node(u.MaterialExpressionConstant2Vector,-1820,-890,r=.31,g=.73)
        second = op(add,op(mul,coord,scale,-1820,-1080),offset,-1610,-1080)
        broad = texture(family+"_mask",second,st.SAMPLERTYPE_MASKS,-1380,-1060)
        blend = node(u.MaterialExpressionLinearInterpolate,-1100,-1030,const_alpha=.42)
        link(mask,blend,"A","RGB")
        link(broad,blend,"B","RGB")
        # Preserve strong scratches at either scale instead of averaging them away.
        def channel(source, name, x, y):
            return link(source,node(u.MaterialExpressionComponentMask,x,y,
                        r=name=="R",g=name=="G",b=name=="B",a=False))
        scratches = op(u.MaterialExpressionMax,channel(mask,"B",-900,-1160),
                       channel(broad,"B",-900,-1310),-680,-1200)
        color = channel(blend,"R",-890,-1000)
        sheen = channel(blend,"G",-890,-850)
    dye = node(u.MaterialExpressionConstant3Vector, -560, -680, constant=u.LinearColor(*rgb, 1))
    if family == "timber":
        # A second, broader cut of the same tile breaks up the uniform stain.
        # Both samples use local space so the pattern stays put during inspection.
        # Stretch the second sample across the stock, not along it. This
        # preserves a band of visible fibres after the fine pores mip away.
        cut = .43 if key == "laminate" else node(
            u.MaterialExpressionConstant2Vector,-1610,-900,r=.78,g=.235)
        broad_uv = op(mul,coord,cut,-1390,-850)
        broad = texture("timber_mask",broad_uv,st.SAMPLERTYPE_MASKS,-1130,-960)
        blend = node(u.MaterialExpressionLinearInterpolate,-855,-810,
                     const_alpha=.36 if key == "laminate" else .55)
        link(mask,blend,"A","R")
        link(broad,blend,"B","R")
        gain, bias = (1.46,.27) if key == "laminate" else (2.95,1.01)
        contrast = op(u.MaterialExpressionSubtract,op(mul,blend,gain,-650,-920),bias,-465,-920)
        if key == "laminate":
            # The shared stipple mask supplies resin chips without extra geometry.
            # Use local coordinates so the pattern survives turns and reloads.
            chip_uv = op(mul,plane,node(u.MaterialExpressionConstant2Vector,
                         -1600,-1480,r=.018,g=.026),-1380,-1390)
            chips = texture("grip_mask",chip_uv,st.SAMPLERTYPE_MASKS,-1150,-1430)
            fleck = node(u.MaterialExpressionLinearInterpolate,-920,-1390,
                         const_a=-.4,const_b=.4)
            link(chips,fleck,"Alpha","G")
            contrast = op(add,contrast,fleck,-460,-1310)
        light = node(u.MaterialExpressionConstant3Vector,-560,-800,
                     constant=u.LinearColor(*_STAINS[key][1],1))
        stained = node(u.MaterialExpressionLinearInterpolate,-270,-880)
        link(dye,stained,"A")
        link(light,stained,"B")
        link(link(contrast,node(u.MaterialExpressionSaturate,-310,-1050)),stained,"Alpha")
    else:
        low, high = (.24,1.94) if family=="alloy" else (.64,1.52)
        value = node(u.MaterialExpressionLinearInterpolate, -850, -520, const_a=low, const_b=high)
        if molded:
            value.set_editor_properties(dict(const_a=.18, const_b=1.98))
        if family=="alloy" or molded:
            link(color,value,"Alpha")
        else:
            link(mask, value, "Alpha", "R")
        stained = op(mul, dye, value, -300,-480)
    satin = node(u.MaterialExpressionLinearInterpolate, -850, -170,
                 const_a=roughness-.5*span, const_b=roughness+.5*span)
    if key == "laminate":
        variation = node(u.MaterialExpressionLinearInterpolate,-1060,-50,const_alpha=.48)
        link(mask,variation,"A","G")
        link(chips,variation,"B","G")
        link(variation,satin,"Alpha")
    elif family=="alloy" or molded:
        link(sheen,satin,"Alpha")
    else:
        link(mask, satin, "Alpha", "G")

    # Curvature proxy from the unperturbed tangent frame. No light-facing
    # rim, screen texture or additional weathering sample.
    flat = node(u.MaterialExpressionConstant3Vector, -1860, 330, constant=u.LinearColor(0, 0, 1, 1))
    axis = link(flat, node(u.MaterialExpressionTransform, -1640, 300))
    dx = link(axis, node(u.MaterialExpressionDDX, -1430, 160))
    dy = link(axis, node(u.MaterialExpressionDDY, -1430, 350))
    xx = op(u.MaterialExpressionDotProduct, dx, dx, -1240, 160)
    yy = op(u.MaterialExpressionDotProduct, dy, dy, -1240, 350)
    change = op(add, xx, yy, -1040, 260)
    edge = link(op(mul, change, 7., -870, 260), node(u.MaterialExpressionSaturate, -690, 260))
    score = node(u.MaterialExpressionMultiply, -830, -350,
                 const_b=3.6 if family=="alloy" else 2.7)
    if family=="alloy" or molded:
        link(scratches,score,"A")
    else:
        link(mask, score, "A", "B")
    wear = link(op(mul, op(add, edge, score, -550, 230), abrasion, -360, 230),
                node(u.MaterialExpressionSaturate,-200,230))
    under = (.32,.33,.32) if family=="alloy" else (.18,.13,.09)
    exposed = node(u.MaterialExpressionConstant3Vector, -300,-725,constant=u.LinearColor(*under,1))
    base = node(u.MaterialExpressionLinearInterpolate, -60,-520)
    link(stained, base, "A")
    link(exposed, base, "B")
    link(wear, base, "Alpha")
    rough = op(u.MaterialExpressionSubtract, satin, op(mul, wear, .13, -350,-65), -70,-65)
    relief = texture(family+"_normal", coord, st.SAMPLERTYPE_NORMAL, -1120, 670)
    if molded:
        coarse = texture("grip_normal", second, st.SAMPLERTYPE_NORMAL, -1120, 960)
        stipple = node(u.MaterialExpressionLinearInterpolate, -820, 810, const_alpha=.58)
        link(relief, stipple, "A", "RGB")
        link(coarse, stipple, "B", "RGB")
        relief = stipple
    normal = node(u.MaterialExpressionLinearInterpolate, -540, 630, const_alpha=strength)
    link(flat, normal, "A")
    link(relief, normal, "B", "" if molded else "RGB")
    p = u.MaterialProperty
    if family=="alloy":
        metallic = node(u.MaterialExpressionLinearInterpolate,-290,-225,
                        const_a=metal,const_b=.93)
        link(wear,metallic,"Alpha")
    else:
        metallic = node(u.MaterialExpressionConstant,-280,-225,r=metal)
    for prop, expr in ((p.MP_BASE_COLOR, base), (p.MP_ROUGHNESS, rough),
                       (p.MP_METALLIC, metallic),
                       (p.MP_NORMAL, link(normal, node(u.MaterialExpressionNormalize, -280, 630)))):
        if not lib.connect_material_property(expr, "", prop):
            raise RuntimeError(f"{name}: missing output {prop}")
    lib.recompile_material(mat)
    if not ASSETS.save_loaded_asset(mat, False):
        raise RuntimeError("Could not save " + path)
    return mat


def build():
    """Create or refresh study finishes without modifying M_Field_ assets."""
    from unreal_expedition_media import SAVED, imported
    maps = {}
    codecs = u.TextureCompressionSettings
    for family in ("alloy","grip","timber"):
        for kind, codec in (("mask", codecs.TC_MASKS), ("normal", codecs.TC_NORMALMAP)):
            key = family+"_"+kind
            source = SAVED/"LevelSurfaces"/f"ld_armory_{key}.png"
            if family == "timber" and "-LDRefreshTimber" in u.SystemLibrary.get_command_line():
                from unreal_expedition_media import ROOT
                task = u.AssetImportTask()
                task.set_editor_properties(dict(filename=str(source), destination_path=ROOT+"/Surfaces",
                                                automated=True, replace_existing=True, save=True))
                TOOLS.import_asset_tasks([task])
                if not task.get_editor_property("imported_object_paths"):
                    raise RuntimeError("Timber reimport failed: "+str(source))
            tex = imported("Surfaces", source)
            if tex.get_editor_property("srgb") or tex.get_editor_property("compression_settings") != codec:
                tex.set_editor_properties(dict(srgb=False, compression_settings=codec))
                if not ASSETS.save_loaded_asset(tex, False):
                    raise RuntimeError("Cannot save "+key)
            maps[key] = tex
    for key, texture in maps.items():
        if not isinstance(texture, u.Texture2D):
            raise RuntimeError("Missing armory texture: " + key)
    _BOUND.clear()
    command = u.SystemLibrary.get_command_line()
    refresh = _LOOKS
    for flag, subset in (("-LDNLFinishOnly", {"sand", "amber"}),
                         ("-LDMoldedOnly", {*_POLYMER, "rubber"}),
                         ("-LDHardwoodOnly", {"walnut", "cherry"}),
                         ("-LDLaminateOnly", {"laminate"}),
                         ("-LDWoodOnly", _STAINS), ("-LDPolymerOnly", _POLYMER),
                         ("-LDCoatingsOnly", _COATINGS)):
        if flag in command:
            refresh = subset
            break
    for key in _LOOKS:
        path = FOLDER + "/" + _PREFIX + key
        if key not in refresh and ASSETS.does_asset_exist(path):
            _BOUND[key] = ASSETS.load_asset(path)
        else:
            _BOUND[key] = _material(key, maps)
    return dict(_BOUND)


def apply(mesh):
    """Bind supported imported slots only. No automatic import or material build."""
    if not isinstance(mesh, u.StaticMesh) or not (
            mesh.get_name().startswith("SM_LD_Study_") or mesh.get_name()=="SM_LD_TrainingCase"
            or mesh.get_name() in _ATTACHMENTS or mesh.get_name() in _FIELD_WEAPONS):
        raise ValueError("Expected an armory weapon, training case or attachment")
    slots = mesh.get_editor_property("static_materials")
    expected = [slot.get_editor_property("material_interface") for slot in slots]
    replacements = {}
    for i, slot in enumerate(slots):
        key = str(slot.get_editor_property("imported_material_slot_name"))
        if key in ("", "None"):
            key = str(slot.get_editor_property("material_slot_name"))
        key = key.lower()
        # Preserve the cloth bands on the original field guns, not polymer furniture.
        if mesh.get_name() in _FIELD_WEAPONS and key in _POLYMER:
            continue
        model = mesh.get_name().removeprefix("SM_LD_").removeprefix("Study_")
        if mesh.get_name() in _SHOTGUN_VIEW:
            model = model.removesuffix("Body").removesuffix("Forearm")
        key = _WOOD.get(model.removesuffix("_Body"), {}).get(key,key)
        if model == "nl545" and key == "khaki":
            key = "sand"
        elif model == "nl545_Mag" and key == "rust":
            key = "amber"
        if key not in _LOOKS:
            continue
        if key not in _BOUND:
            target = ASSETS.load_asset(FOLDER + "/" + _PREFIX + key)
            if not isinstance(target, u.Material):
                raise RuntimeError("Run armory build() before applying " + key)
            _BOUND[key] = target
        if expected[i] != _BOUND[key]:
            replacements[i] = expected[i] = _BOUND[key]
    if not replacements and any(mat in _BOUND.values() for mat in expected):
        return mesh
    if not replacements:
        raise ValueError(mesh.get_name() + ": no supported armory slots")
    for i, mat in replacements.items():
        mesh.set_material(i, mat)
    actual = [slot.get_editor_property("material_interface")
              for slot in mesh.get_editor_property("static_materials")]
    if actual != expected:
        raise RuntimeError("Armory slot validation failed: " + mesh.get_name())
    if not ASSETS.save_loaded_asset(mesh, False):
        raise RuntimeError("Could not save " + mesh.get_name())
    return mesh


if __name__ == "__main__":
    optic = next((key for key in OPTIC_MESH if "-LDRefresh"+key in u.SystemLibrary.get_command_line()), None)
    modern = "-LDModernViews" in u.SystemLibrary.get_command_line()
    if modern or "-LDClassicViews" in u.SystemLibrary.get_command_line():
        from armory_catalog import CLASSIC_ACTION, MODERN_ACTION
        from unreal_expedition_models import import_field_mesh
        family, models = ("Modern", MODERN_ACTION) if modern else ("Classic", CLASSIC_ACTION)
        for suffix in [family+"Handle", *(key+"_Body" for key in models)]:
            apply(import_field_mesh("SM_LD_Study_"+suffix, family.upper()+" VIEW"))
        u.log(f"LD: {family.upper()} VIEWS READY")
    elif optic:
        from unreal_attachment_icons import prepare
        from unreal_expedition_models import import_field_mesh
        from unreal_field_models import import_optics
        field = "SM_LD_" + OPTIC_MESH[optic]
        import_optics((field,))
        apply(ASSETS.load_asset(FOLDER + "/" + field))
        apply(import_field_mesh("SM_LD_"+optic, optic.upper()))
        prepare(("attachment_"+optic.lower(),))
        if "-LDRefreshMountedIcon" in u.SystemLibrary.get_command_line():
            from unreal_pack_studies import import_studies
            import_studies("mounted_attachment_"+optic.lower()+".png")
        u.log(f"LD: {optic.upper()} REFRESH COMPLETE")
    elif "-LDImportOpticView" in u.SystemLibrary.get_command_line():
        from unreal_field_models import import_optics
        import_optics()
        for name in OPTIC_MESH.values():
            apply(ASSETS.load_asset(FOLDER + "/SM_LD_" + name))
        u.log("LD: OPTIC VIEW FINISHED")
    elif "-LDImportShotgunView" in u.SystemLibrary.get_command_line():
        from unreal_expedition_models import import_field_mesh
        if "-LDIncludeShotgunProps" in u.SystemLibrary.get_command_line():
            from unreal_field_shotguns import prepare
            for path in prepare():
                apply(ASSETS.load_asset(path))
        for name in _SHOTGUN_VIEW:
            apply(import_field_mesh(name, "SHOTGUN VIEW"))
        u.log("LD: SHOTGUN VIEW FINISHED")
    elif "-LDImportPistolView" in u.SystemLibrary.get_command_line():
        from unreal_expedition_models import import_field_mesh
        if "-LDImportServicePistol" in u.SystemLibrary.get_command_line():
            apply(import_field_mesh("SM_LD_ServicePistol", "SERVICE PISTOL"))
        for name in _PISTOL_VIEW:
            if name == "SM_LD_PistolSlide" and "-LDKeepSlide" in u.SystemLibrary.get_command_line():
                continue
            apply(import_field_mesh(name, "PISTOL VIEW"))
        u.log("LD: PISTOL VIEW FINISHED")
    elif "-LDImportServicePistol" in u.SystemLibrary.get_command_line():
        from unreal_expedition_models import import_field_mesh
        apply(import_field_mesh("SM_LD_ServicePistol", "SERVICE PISTOL"))
        u.log("LD: SERVICE PISTOL FINISHED")
    elif "-LDFieldFinishes" in u.SystemLibrary.get_command_line():
        for name in sorted(_FIELD_WEAPONS):
            apply(ASSETS.load_asset(FOLDER + "/" + name))
        u.log(f"LD: FIELD SURFACES READY {len(_FIELD_WEAPONS)}")
    elif "-LDAttachmentFinishes" in u.SystemLibrary.get_command_line():
        for name in sorted(_ATTACHMENTS):
            apply(ASSETS.load_asset(FOLDER + "/" + name))
        u.log(f"LD: ATTACHMENT SURFACES READY {len(_ATTACHMENTS)}")
    else:
        u.log(f"LD: ARMORY SURFACES READY {len(build())}")
