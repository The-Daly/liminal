"""Import the Blender mesh pass from Saved/Models using UE's static FBX importer."""
from pathlib import Path

import unreal as u

FOLDER = "/Game/Expedition/Models"
SOURCE = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir())) / "Models"
ASSETS = u.EditorAssetLibrary
TOOLS = u.AssetToolsHelpers.get_asset_tools()


def import_mesh(name, dest=FOLDER, source_name=None):
    src = SOURCE / ((source_name or name) + ".fbx")
    if not src.is_file():
        raise FileNotFoundError(src)
    options = u.FbxImportUI()
    options.set_editor_properties(dict(automated_import_should_detect_type=False,
        mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH, import_mesh=True,
        import_as_skeletal=False, import_materials=False, import_textures=False,
        import_animations=False))
    data = options.get_editor_property("static_mesh_import_data")
    data.set_editor_properties(dict(combine_meshes=True,auto_generate_collision=False,
        generate_lightmap_u_vs=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS))
    task = u.AssetImportTask()
    task.set_editor_properties(dict(filename=str(src),destination_path=dest,destination_name=name,
        replace_existing=True,replace_existing_settings=True,automated=True,save=True,
        factory=u.FbxFactory(),options=options))
    TOOLS.import_asset_tasks([task])
    obj = ASSETS.load_asset(dest + "/" + name)
    if not isinstance(obj,u.StaticMesh):
        raise RuntimeError(name + " failed to import")
    # FBX reimport can retain the old display name when the authored slot changes.
    slots = []
    for mat in obj.get_editor_property("static_materials"):
        key = str(mat.get_editor_property("imported_material_slot_name"))
        slots.append(str(mat.get_editor_property("material_slot_name")) if key in ("None", "") else key)
    u.log(f"LD: {name}: {obj.get_bounds()} {slots}")
    return obj, slots

# Linear base color, roughness, metallic. Cloth hues are overridden per resident.
FINISHES = {
    "hazard": ((1.,.76,.017),.56,0),
    "gunmetal": ((.059,.068,.077), .36, .76), "steel": ((.29,.32,.31),.32,.87),
    "black": ((.009,.011,.013), .52,.14), "rubber": ((.032,.033,.035),.67,0),
    "glove": ((.049,.047,.034),.78,0), "leather": ((.095,.059,.033),.54,0),
    "sole": ((.017,.016,.014),.85,0), "fabric": ((.046,.065,.062),.87,0),
    "trim": ((.092,.111,.082),.74,0), "khaki": ((.284,.226,.144),.82,0),
    "canvas": ((.126,.126,.081),.81,0), "patch": ((.38,.29,.095),.67,0),
    "reflect": ((.51,.565,.52),.33,.21), "glass": ((.019,.051,.056),.12,.55),
    "brass": ((.46,.287,.092),.33,.76), "rust": ((.226,.071,.021),.67,.38),
    "red": ((.48,.042,.014),.61,.03), "white": ((.58,.59,.52),.65,0),
    "mint": ((.21,1,.62),.24,0), "amber": ((1,.289,.02),.26,0),
    "skin": ((.34,.17,.09),.68,0),
    "meg": ((.083,.112,.086),.78,0), "meg_trim": ((.48,.276,.048),.73,0),
    "bntg": ((.086,.103,.124),.81,0), "bntg_trim": ((.308,.079,.018),.68,0),
    "clippers": ((.105,.075,.055),.78,0), "clippers_trim": ((.065,.201,.179),.76,0),
    "neutral": ((.166,.157,.132),.79,0), "neutral_trim": ((.068,.103,.115),.81,0),
}


def import_field_mesh(name, marker, extra=()):
    """Reuse existing field finishes; never rebuild materials on prop import."""
    mesh, slots = import_mesh(name)
    if not slots or set(slots)-FINISHES.keys()-set(extra):
        raise RuntimeError(f"{name}: unexpected material slots {slots}")
    for i, key in enumerate(slots):
        path = FOLDER + "/M_Field_" + key
        mat = ASSETS.load_asset(path)
        if not mat:
            raise RuntimeError("Missing finish: " + path)
        mesh.set_material(i, mat)
    if not ASSETS.save_loaded_asset(mesh, False):
        raise RuntimeError("Could not save " + name)
    u.log("LD: " + marker + " READY " + mesh.get_path_name())
    return mesh


def finish(name):
    lib = u.MaterialEditingLibrary
    path = FOLDER + "/M_Field_" + name
    if ASSETS.does_asset_exist(path):
        mat = ASSETS.load_asset(path)
        lib.delete_all_material_expressions(mat)
    else:
        mat = TOOLS.create_asset("M_Field_"+name,FOLDER,u.Material,u.MaterialFactoryNew())
    rgb,rough,metal = FINISHES[name]

    def make(cls,x,y,**props):
        obj = lib.create_material_expression(mat,cls,x,y)
        obj.set_editor_properties(props)
        return obj

    def wire(a,b,socket,output=""):
        if not lib.connect_material_expressions(a,output,b,socket):
            raise ValueError((name,socket))

    def output(a,prop):
        if not lib.connect_material_property(a,"",prop):
            raise ValueError((name,prop))

    p = u.MaterialProperty
    tint = make(u.MaterialExpressionConstant3Vector,-620,-330,constant=u.LinearColor(*rgb,1))
    # Micro variations follow the authored local UVs instead of sliding over moving gear.
    grain = make(u.MaterialExpressionTextureSample,-1040,-30,
                 texture=ASSETS.load_asset("/Game/Expedition/Surfaces/concrete_floor_02_diff_1k"),
                 sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
    weight = make(u.MaterialExpressionMultiply,-750,-70,const_b=1.6 if metal else 2.25)
    wire(grain,weight,"A","R")
    bias = make(u.MaterialExpressionAdd,-520,-50,const_b=.73)
    wire(weight,bias,"A")
    mixed = make(u.MaterialExpressionMultiply,-245,-250)
    wire(bias,mixed,"A")
    wire(tint,mixed,"B")
    output(mixed,p.MP_BASE_COLOR)
    output(make(u.MaterialExpressionConstant,-270,220,r=metal),p.MP_METALLIC)
    output(make(u.MaterialExpressionConstant,-270,320,r=rough),p.MP_ROUGHNESS)
    ambient = make(u.MaterialExpressionMultiply,-210,60,
                   const_b=3.6 if name=="mint" else .44 if name=="amber" else .029)
    wire(tint,ambient,"A")
    output(ambient,p.MP_EMISSIVE_COLOR)
    lib.recompile_material(mat)
    if not ASSETS.save_loaded_asset(mat,False):
        raise RuntimeError(path)
    return mat


def prepare():
    from unreal_entity_surfaces import FOLDER as entities, finish as entity_finish
    mats = {key:finish(key) for key in FINISHES}
    for name in ("ServicePistol","PistolMagazine","FieldGlove","SupportGlove","CycleGlove","Patrol","Worker","Scout","Flicker"):
        mesh,slots = import_mesh("SM_LD_" + name, entities if name == "Flicker" else FOLDER)
        for i,key in enumerate(slots):
            mesh.set_material(i,entity_finish(name,key) if name == "Flicker" else mats[key])
        if not ASSETS.save_loaded_asset(mesh, False):
            raise RuntimeError(name)
    u.log("LD: MODELS READY")


if __name__ == "__main__":
    if "-LDPistolMagOnly" in u.SystemLibrary.get_command_line():
        import_field_mesh("SM_LD_PistolMagazine", "PISTOL MAG")
    elif "-LDSupportOnly" in u.SystemLibrary.get_command_line():
        import_field_mesh("SM_LD_SupportGlove", "SUPPORT")
    elif "-LDCycleOnly" in u.SystemLibrary.get_command_line():
        import_field_mesh("SM_LD_CycleGlove", "CYCLE")
    elif "-LDGloveOnly" in u.SystemLibrary.get_command_line():
        import_field_mesh("SM_LD_FieldGlove", "GLOVE")
    else:
        prepare()
