"""Author the Level 1 skeletal crew, their clips and the service props from Blender FBX."""
import unreal as u

from unreal_expedition_models import ASSETS, FINISHES, FOLDER, SOURCE, TOOLS, import_mesh
from foothold_cast import cast

CREW = "/Game/Expedition/Crew"


def cloth(key):
    name = "M_LD_Weave_"+key
    if ASSETS.does_asset_exist(CREW+"/"+name):
        return ASSETS.load_asset(CREW+"/"+name)
    mat = TOOLS.create_asset(name,CREW,u.Material,u.MaterialFactoryNew())
    lib = u.MaterialEditingLibrary
    lib.set_material_usage(mat,u.MaterialUsage.MATUSAGE_SKELETAL_MESH)
    prop = u.MaterialProperty
    coord = lib.create_material_expression(mat,u.MaterialExpressionTextureCoordinate,-1150,0)
    coord.set_editor_properties(dict(u_tiling=.34,v_tiling=.34))
    for n,(suffix,sampler,channel) in enumerate((
            ("diff",u.MaterialSamplerType.SAMPLERTYPE_COLOR,prop.MP_BASE_COLOR),
            ("rough",u.MaterialSamplerType.SAMPLERTYPE_MASKS,prop.MP_ROUGHNESS),
            ("nor_dx",u.MaterialSamplerType.SAMPLERTYPE_NORMAL,prop.MP_NORMAL))):
        sample = lib.create_material_expression(mat,u.MaterialExpressionTextureSample,-870,n*330)
        tex = ASSETS.load_asset("/Game/Expedition/Surfaces/denim_fabric_"+suffix+"_1k")
        sample.set_editor_properties(dict(texture=tex,sampler_type=sampler))
        lib.connect_material_expressions(coord,"",sample,"UVs")
        if n:
            lib.connect_material_property(sample,"R" if n==1 else "RGB",channel)
        else:
            tint = lib.create_material_expression(mat,u.MaterialExpressionConstant3Vector,-790,-225)
            r,g,b = FINISHES[key][0]
            tint.set_editor_property("constant",u.LinearColor(r*6.2,g*5.5,b*4.1,1))
            fabric = lib.create_material_expression(mat,u.MaterialExpressionMultiply,-380,0)
            lib.connect_material_expressions(tint,"",fabric,"A")
            lib.connect_material_expressions(sample,"RGB",fabric,"B")
            lib.connect_material_property(fabric,"",channel)
    lib.recompile_material(mat)
    if not ASSETS.save_loaded_asset(mat,False):
        raise RuntimeError(name)
    return mat


def _skin_tint(mat, albedo, complexion):
    """Use the same implicit UV0 as the face albedo, not the tiled pore UVs."""
    lib = u.MaterialEditingLibrary
    sample = lib.create_material_expression(mat,u.MaterialExpressionTextureSample,-1440,85)
    sample.set_editor_properties(dict(texture=complexion,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS))
    scale = lib.create_material_expression(mat,u.MaterialExpressionMultiply,-1090,85)
    scale.set_editor_property("const_b",2.)
    dye = lib.create_material_expression(mat,u.MaterialExpressionMultiply,-850,-160)
    tone = lib.create_material_expression(mat,u.MaterialExpressionVectorParameter,-850,110)
    tone.set_editor_properties(dict(parameter_name="Tone",default_value=u.LinearColor(1.,1.,1.,1.)))
    result = lib.create_material_expression(mat,u.MaterialExpressionMultiply,-540,-160)
    for source,output,target,pin in ((sample,"RGB",scale,"A"), (albedo,"",dye,"A"),
                                    (scale,"",dye,"B"), (dye,"",result,"A"), (tone,"",result,"B")):
        if not lib.connect_material_expressions(source,output,target,pin):
            raise ValueError(f"Skin complexion: {pin}")
    return result


def skin_surface(mat):
    from unreal_expedition_media import imported
    lib = u.MaterialEditingLibrary
    ref = CREW+"/SSP_LD_Skin"
    profile = (ASSETS.load_asset(ref) if ASSETS.does_asset_exist(ref) else
               TOOLS.create_asset("SSP_LD_Skin",CREW,u.SubsurfaceProfile,u.SubsurfaceProfileFactory()))
    settings = profile.get_editor_property("settings")
    settings.set_editor_properties(dict(enable_burley=True,enable_mean_free_path=True,
        mean_free_path_color=u.LinearColor(1,.36,.23,1),roughness0=.80,roughness1=1.16,lobe_mix=.73))
    profile.set_editor_property("settings",settings)
    if not ASSETS.save_loaded_asset(profile,False):
        raise RuntimeError(ref)
    mat.set_editor_properties(dict(shading_model=u.MaterialShadingModel.MSM_SUBSURFACE_PROFILE,
                                   subsurface_profile=profile))
    specular = lib.create_material_expression(mat,u.MaterialExpressionConstant,-310,160)
    specular.set_editor_property("r",.29)
    if not lib.connect_material_property(specular,"",u.MaterialProperty.MP_SPECULAR):
        raise ValueError("Skin specular")
    uv = lib.create_material_expression(mat,u.MaterialExpressionTextureCoordinate,-970,750)
    uv.set_editor_properties(dict(u_tiling=8.,v_tiling=8.))
    for i,kind in enumerate(("N","R")):
        tex = imported("Crew",SOURCE/("T_LD_Pores_"+kind+".png"))
        compression = u.TextureCompressionSettings
        tex.set_editor_properties(dict(srgb=False,compression_settings=(
            compression.TC_NORMALMAP if i==0 else compression.TC_MASKS)))
        if not ASSETS.save_loaded_asset(tex,False):
            raise RuntimeError(kind)
        sample = lib.create_material_expression(mat,u.MaterialExpressionTextureSample,-560,720+i*345)
        sample.set_editor_properties(dict(texture=tex,sampler_type=(
            u.MaterialSamplerType.SAMPLERTYPE_NORMAL if i==0 else u.MaterialSamplerType.SAMPLERTYPE_MASKS)))
        if not lib.connect_material_expressions(uv,"",sample,"UVs"):
            raise ValueError(kind)
        if kind == "R":
            # Preserve the authored oil variation while widening the fluorescent highlight.
            rough = lib.create_material_expression(mat,u.MaterialExpressionAdd,-225,1070)
            rough.set_editor_property("const_b",.05)
            if not (lib.connect_material_expressions(sample,"R",rough,"A") and
                    lib.connect_material_property(rough,"",u.MaterialProperty.MP_ROUGHNESS)):
                raise ValueError("Skin roughness")
        elif not lib.connect_material_property(sample,"RGB",u.MaterialProperty.MP_NORMAL):
            raise ValueError("Skin normal")


def portrait(key):
    from unreal_expedition_media import imported
    name = "M_LD_"+key
    skin = key.startswith("Face")
    existing = ASSETS.does_asset_exist(CREW+"/"+name)
    if existing and not skin:
        return ASSETS.load_asset(CREW+"/"+name)
    path = "brown_eye.png" if key == "Iris" else "T_LD_"+key+".png"
    tex = imported("Crew", SOURCE/path)
    if skin:
        complexion = imported("Crew",SOURCE/("T_LD_Complexion"+key[-1]+".png"))
        complexion.set_editor_properties(dict(srgb=False,compression_settings=u.TextureCompressionSettings.TC_MASKS))
        if not ASSETS.save_loaded_asset(complexion,False):
            raise RuntimeError("Saving complexion for "+key)
    lib = u.MaterialEditingLibrary
    if existing:
        mat = ASSETS.load_asset(CREW+"/"+name)
        lib.delete_all_material_expressions(mat)
    else:
        mat = TOOLS.create_asset(name,CREW,u.Material,u.MaterialFactoryNew())
    lib.set_material_usage(mat,u.MaterialUsage.MATUSAGE_SKELETAL_MESH)
    prop = u.MaterialProperty
    cutout = key.startswith(("Hair","Brows"))
    if cutout:
        mat.set_editor_property("blend_mode", u.BlendMode.BLEND_MASKED)
        mat.set_editor_property("two_sided",True)
        mat.set_editor_property("opacity_mask_clip_value",.24)
    texture = lib.create_material_expression(mat,u.MaterialExpressionTextureSample,
                                             -1440 if skin else -780,-300 if skin else 0)
    texture.set_editor_property("texture",tex)
    tint = lib.create_material_expression(mat,u.MaterialExpressionMultiply,
                                          -1090 if skin else -420,-300 if skin else 0)
    tint.set_editor_property("const_b",.67 if skin else .48 if cutout else .85)
    if not lib.connect_material_expressions(texture,"RGB",tint,"A"):
        raise ValueError(key+" albedo")
    if skin:
        tint = _skin_tint(mat,tint,complexion)
        skin_surface(mat)
    else:
        if cutout:
            lib.connect_material_property(texture,"A",prop.MP_OPACITY_MASK)
        roughness = lib.create_material_expression(mat,u.MaterialExpressionConstant,-340,265)
        roughness.set_editor_property("r", .24 if key=="Iris" else .63 if cutout else .54)
        lib.connect_material_property(roughness,"",prop.MP_ROUGHNESS)
    if not lib.connect_material_property(tint,"",prop.MP_BASE_COLOR):
        raise ValueError(key+" base color")
    fill = lib.create_material_expression(mat,u.MaterialExpressionMultiply,-330,430)
    fill.set_editor_property("const_b",.033 if skin else .065)
    lib.connect_material_expressions(tint,"",fill,"A")
    lib.connect_material_property(fill,"",prop.MP_EMISSIVE_COLOR)
    lib.recompile_material(mat)
    if not ASSETS.save_loaded_asset(mat,False):
        raise RuntimeError(name)
    return mat


def ingest(name, options, cls, source=SOURCE):
    src = source / (name + ".fbx")
    if not src.is_file():
        raise FileNotFoundError(src)
    task = u.AssetImportTask()
    task.set_editor_properties(dict(filename=str(src),destination_path=CREW,destination_name=name,
        replace_existing=True,replace_existing_settings=True,automated=True,save=False,
        factory=u.FbxFactory(),options=options))
    TOOLS.import_asset_tasks([task])
    result = next((obj for obj in task.get_objects() if isinstance(obj,cls)),None)
    if not result or result.get_name() != name:
        raise RuntimeError(f"{name} import produced {task.get_objects()}")
    return result


def skeletal(role, *, refit=False, source=SOURCE):
    name = "SK_LD_"+role
    options = u.FbxImportUI()
    options.set_editor_properties(dict(automated_import_should_detect_type=False,
        mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH, import_mesh=True,
        import_as_skeletal=True, import_materials=False, import_textures=False,
        import_animations=False, create_physics_asset=False))
    options.get_editor_property("skeletal_mesh_import_data").set_editor_properties(dict(
        import_morph_targets=True,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS))
    if ASSETS.does_asset_exist(CREW+"/"+name):
        previous = ASSETS.load_asset(CREW+"/"+name)
        if refit:
            existing = [(str(slot.get_editor_property("material_slot_name")),
                         slot.get_editor_property("material_interface"))
                        for slot in previous.get_editor_property("materials")]
            skeleton = previous.get_editor_property("skeleton")
            shapes = set(previous.get_all_morph_target_names())
        data = previous.get_editor_property("asset_import_data")
        data.set_editor_property("import_morph_targets",True)
        options.set_editor_property("skeleton",previous.get_editor_property("skeleton"))
    elif refit:
        raise RuntimeError("Refit needs an existing crew mesh: " + name)
    mesh = ingest(name,options,u.SkeletalMesh,source)
    morphs = mesh.get_all_morph_target_names()
    u.log(f"LD: {role} morphs {morphs}")
    if len(morphs)<20:
        raise RuntimeError("Missing crew morph targets: "+name)
    slots = list(mesh.get_editor_property("materials"))
    if refit:
        # Level actors override materials by index. Refuse a changed rig or slot order.
        shapes.update(("jaw_width", "cheek_width", "chin_length", "nose_shape"))
        if (mesh.get_editor_property("skeleton") != skeleton or set(morphs) != shapes or
                [str(slot.get_editor_property("material_slot_name")) for slot in slots]
                != [key for key, _ in existing]):
            raise RuntimeError(f"Incompatible refit: {name}, skeleton match: "
                               f"{mesh.get_editor_property('skeleton') == skeleton}, "
                               f"changed morphs: {shapes ^ set(morphs)}, "
                               f"old slots: {[key for key, _ in existing]}, "
                               f"new slots: {[str(s.get_editor_property('material_slot_name')) for s in slots]}")
        for slot, (_, mat) in zip(slots, existing):
            slot.set_editor_property("material_interface", mat)
        mesh.set_editor_property("materials", slots)
        if not ASSETS.save_loaded_asset(mesh, False):
            raise RuntimeError("Saving " + name)
        return
    for slot in slots:
        key = str(slot.get_editor_property("material_slot_name"))
        if key.startswith(("Face","Iris","Brows","Hair")):
            mat = portrait(key)
        elif key in ("fabric","canvas","trim","khaki"):
            mat = cloth(key)
        else:
            mat = field_material(key)
        lib = u.MaterialEditingLibrary
        if not lib.has_material_usage(mat,u.MaterialUsage.MATUSAGE_MORPH_TARGETS):
            lib.set_material_usage(mat,u.MaterialUsage.MATUSAGE_MORPH_TARGETS)
            ASSETS.save_loaded_asset(mat,False)
        slot.set_editor_property("material_interface",mat)
    mesh.set_editor_property("materials",slots)
    skeleton = mesh.get_editor_property("skeleton")
    if not skeleton or not ASSETS.save_loaded_asset(skeleton,False) or not ASSETS.save_loaded_asset(mesh,False):
        raise RuntimeError("Saving "+name)

    clip = "A_LD_"+role+"_Idle"
    options = u.FbxImportUI()
    options.set_editor_properties(dict(automated_import_should_detect_type=False,
        mesh_type_to_import=u.FBXImportType.FBXIT_ANIMATION, import_mesh=False,
        import_as_skeletal=True, skeleton=skeleton, import_materials=False, import_textures=False,
        import_animations=True, override_animation_name=clip))
    anim = ingest(clip,options,u.AnimSequence)
    if anim.get_play_length() < 1 or anim.get_skeleton() != skeleton:
        raise RuntimeError("Missing or mismatched animation "+clip)
    if not ASSETS.save_loaded_asset(anim,False) or not ASSETS.save_loaded_asset(skeleton,False):
        raise RuntimeError("Saving "+clip)
    u.log(f"LD: {role}: {anim.get_play_length():.2f}s, {len(slots)} materials")


def field_material(key):
    mat = ASSETS.load_asset(FOLDER+"/M_Field_"+key)
    if not mat:
        raise ValueError(key)
    lib = u.MaterialEditingLibrary
    usage = u.MaterialUsage.MATUSAGE_SKELETAL_MESH
    if not lib.has_material_usage(mat,usage):
        lib.set_material_usage(mat,usage)
        if not ASSETS.save_loaded_asset(mat,False):
            raise RuntimeError(key)
    return mat


def ladders():
    for key in ("ServiceLadder", "LoftLadder"):
        mesh, slots = import_mesh("SM_LD_"+key)
        for i,slot in enumerate(slots):
            mat = ASSETS.load_asset(FOLDER+"/M_Field_"+slot)
            if not mat:
                raise ValueError(slot)
            mesh.set_material(i,mat)
        if not ASSETS.save_loaded_asset(mesh,False):
            raise RuntimeError(key)


def props():
    from unreal_expedition_media import surface, texture
    for source in ("plywood","metal_plate_02"):
        for kind in ("diff","nor_dx","rough"):
            texture(source,kind)
    surface("ply", "plywood", 110, (.71,.59,.47), 1.)
    surface("enamel", "metal_plate_02", 165, (.41,.88,.91), .80)
    surface("case", "metal_plate_02", 100, (.91,.76,.38), .68)
    surfaces = {("Crate","khaki"):"ply", ("Locker","neutral_trim"):"enamel",
                ("SupplyBox","bntg_trim"):"case"}
    for key in ("Locker","Crate","SupplyBox","Calibration","CalibrationHard","CalibrationSoft"):
        mesh, slots = import_mesh("SM_LD_"+key)
        for index,slot in enumerate(slots):
            override = surfaces.get((key,slot))
            mat = ASSETS.load_asset("/Game/Expedition/Surfaces/M_Halls_"+override
                                    if override else FOLDER+"/M_Field_"+slot)
            if not mat:
                raise ValueError(slot)
            mesh.set_material(index,mat)
        if not ASSETS.save_loaded_asset(mesh,False):
            raise RuntimeError(key)


if __name__ == "__main__":
    args = u.SystemLibrary.get_command_line()
    if "-PropsOnly" not in args and "-LaddersOnly" not in args:
        from unreal_expedition_media import texture
        for kind in ("diff","nor_dx","rough"):
            texture("denim_fabric",kind)
        for row in cast():
            for key in (row["team"],row["team"]+"_trim"):
                cloth(key)
            field_material(row["patch"])
        for role in ("Patrol","Worker","Scout"):
            skeletal(role)
    if "-CrewOnly" not in args:
        ladders()
        if "-LaddersOnly" not in args:
            props()
    u.log("LD: FIELD ASSETS READY")
