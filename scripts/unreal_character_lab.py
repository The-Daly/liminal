"""Import or verify the isolated Patrol skeletal sample from an unattended UE editor."""
from pathlib import Path
import sys

import unreal as u

ROOT = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0, str(ROOT / "scripts"))
NAME = "SK_LD_PatrolProof"
FOLDER = "/Game/Expedition/CharacterLab"
ASSETS = u.EditorAssetLibrary


def import_sample():
    src = ROOT / "Saved" / "Models" / (NAME + ".fbx")
    if not src.is_file():
        raise FileNotFoundError(src)
    options = u.FbxImportUI()
    options.set_editor_properties(dict(automated_import_should_detect_type=False,
        mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH, import_mesh=True,
        import_as_skeletal=True, import_materials=False, import_textures=False,
        import_animations=False, create_physics_asset=True))
    data = options.get_editor_property("skeletal_mesh_import_data")
    data.set_editor_properties(dict(import_morph_targets=True,
        normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS))
    task = u.AssetImportTask()
    task.set_editor_properties(dict(filename=str(src),destination_path=FOLDER,destination_name=NAME,
        replace_existing=True,replace_existing_settings=True,automated=True,save=True,
        factory=u.FbxFactory(),options=options))
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    mesh = next(obj for obj in task.get_objects() if isinstance(obj,u.SkeletalMesh))
    slots = list(mesh.get_editor_property("materials"))
    for slot in slots:
        key = str(slot.get_editor_property("material_slot_name"))
        mat = ASSETS.load_asset("/Game/Expedition/Models/M_Field_" + key)
        if not mat:
            raise ValueError(key)
        slot.set_editor_property("material_interface",mat)
    mesh.set_editor_property("materials",slots)
    for key in ("skeleton", "physics_asset"):
        obj = mesh.get_editor_property(key)
        if not obj or not ASSETS.save_loaded_asset(obj, False):
            raise RuntimeError("Failed to save " + key)
    if not ASSETS.save_loaded_asset(mesh, False):
        raise RuntimeError("Failed to save Patrol")


def verify(*, prepare_materials=False):
    from character_lab import compare
    if [event.lost for event in compare()] != [20,4,4,0]:
        raise RuntimeError("Patrol fitting comparison failed")
    mesh = ASSETS.load_asset(FOLDER + "/" + NAME)
    if not isinstance(mesh, u.SkeletalMesh):
        raise RuntimeError("Missing sample")
    slots = mesh.get_editor_property("materials")
    lib = u.MaterialEditingLibrary
    for slot in slots:
        mat = slot.get_editor_property("material_interface")
        if not mat or mat.get_name() != "M_Field_" + str(slot.get_editor_property("material_slot_name")):
            raise ValueError(str(slot))
        for usage in (u.MaterialUsage.MATUSAGE_SKELETAL_MESH, u.MaterialUsage.MATUSAGE_MORPH_TARGETS):
            if prepare_materials:
                lib.set_material_usage(mat,usage)
            if not lib.has_material_usage(mat,usage):
                raise RuntimeError("Missing shader usage: " + mat.get_name())
        if prepare_materials and not ASSETS.save_loaded_asset(mat,False):
            raise RuntimeError(mat.get_name())
    for key in ("skeleton", "physics_asset"):
        obj = mesh.get_editor_property(key)
        if not obj:
            raise RuntimeError("No " + key)
        u.log("LD: " + obj.get_path_name())
    morphs = [str(name) for name in mesh.get_all_morph_target_names()]
    u.log(f"LD: morphs={morphs}")
    if not any(name.endswith("elbow_fold_r") for name in morphs):
        raise RuntimeError("Missing elbow morph")
    component = u.SkeletalMeshComponent()
    component.set_skeletal_mesh_asset(mesh)
    required = {"root","pelvis","spine_01","spine_02","spine_03","neck_01","head","jaw",
                "attach_helmet","attach_headset","attach_visor","attach_rig","attach_pack"}
    required.update(base+"_"+suffix for suffix in ("l","r")
                    for base in ("eye","clavicle","upperarm","lowerarm","hand","thigh",
                                 "calf","foot","upperarm_twist_01","lowerarm_twist_01",
                                 "thigh_twist_01","calf_twist_01"))
    names = {str(component.get_bone_name(i)) for i in range(component.get_num_bones())}
    if required - names:
        raise RuntimeError(str(required - names))

    def point(bone):
        # There is no world or animation tick in an unattended verification.
        p = u.Vector(0,0,0)
        while str(bone) != "None":
            local = component.get_ref_pose_transform(component.get_bone_index(bone))
            p = u.MathLibrary.transform_location(local,p)
            bone = component.get_parent_bone(bone)
        return p

    u.log(f"LD: bones={len(names)} materials={len(slots)} head={point('head')} hand_l={point('hand_l')}")
    if abs(point("head").z - 156) > .5 or abs(point("hand_l").y - 21.1) > .5:
        raise RuntimeError("Patrol scale or axes")
    u.log("LD: CHARACTER LAB PASS")


if __name__ == "__main__":
    if "-LDReimportPatrol" in u.SystemLibrary.get_command_line():
        import_sample()
    verify(prepare_materials="-LDReimportPatrol" in u.SystemLibrary.get_command_line())
