"""Read-only checks for generated field art. Does not start Unreal."""

import runpy
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[1]
FBX = ROOT / "Saved" / "FieldGuns"
FOLDER = "/Game/Expedition/Models"
EXPECTED = {
    "SM_LD_PipeShotgun": (-.402, .539, {"FieldLight", "Reflex", "Muzzle"}),
    "SM_LD_SawedOff": (-.260, .327, {"FieldLight", "Muzzle"}),
}


def importer():
    api = SimpleNamespace(ASSETS=Mock(), SOURCE=ROOT / "Saved" / "Models",
                          FOLDER=FOLDER, import_mesh=Mock())
    with patch.dict(sys.modules, unreal=Mock(), unreal_expedition_models=api):
        script = runpy.run_path(str(ROOT / "scripts" / "unreal_field_shotguns.py"))
    return script, api


class FieldShotgunArtTests(unittest.TestCase):
    def test_prepare_only_imports_both_props_and_reuses_materials(self):
        script, api = importer()
        meshes = {name: Mock() for name in EXPECTED}
        slots = list(reversed(script["FINISHES"]))
        api.ASSETS.load_asset.side_effect = lambda path: path

        def load(name, source_name):
            self.assertEqual(Path(source_name), FBX / name)
            return meshes[name], slots

        api.import_mesh.side_effect = load
        with patch.object(Path, "is_file", return_value=True):
            for _ in range(2):
                self.assertEqual(script["prepare"](), [FOLDER + "/" + key for key in EXPECTED])
        self.assertEqual(api.import_mesh.call_count, 4)
        self.assertEqual(api.ASSETS.save_loaded_asset.call_count, 4)
        for name, mesh in meshes.items():
            self.assertEqual({c.args[0] for c in mesh.find_socket.call_args_list}, EXPECTED[name][2])
            for i, key in enumerate(slots):
                mesh.set_material.assert_any_call(i, FOLDER + "/M_Field_" + key)

    def test_missing_source_fails_before_import(self):
        script, api = importer()
        with patch.object(Path, "is_file", side_effect=[True, False]):
            with self.assertRaises(FileNotFoundError):
                script["prepare"]()
        api.import_mesh.assert_not_called()

    def test_blender_roundtrip(self):
        tools = ROOT / "Saved" / "ModelTools"
        if not (tools / "bpy").is_dir() or not all((FBX / (k+".fbx")).is_file() for k in EXPECTED):
            self.skipTest("Build the field FBXs using the local Blender tools first")
        if sys.version_info[:2] != (3, 13):
            self.skipTest("Project bpy uses Python 3.13")
        with patch.object(sys, "path", [str(tools), *sys.path]):
            import bpy
        script, _ = importer()
        for name, (rear, tip, sockets) in EXPECTED.items():
            with self.subTest(name=name):
                self.assertIn("FINISHED", bpy.ops.import_scene.fbx(filepath=str(FBX/(name+".fbx"))))
                objects = list(bpy.context.selected_objects)
                meshes = [o for o in objects if o.type == "MESH"]
                data = [o.data for o in meshes]
                finishes = {mat for mesh in data for mat in mesh.materials}
                try:
                    self.assertEqual(len(meshes), 1)
                    obj = meshes[0]
                    self.assertFalse(obj.data.validate())
                    self.assertTrue(obj.data.uv_layers)
                    self.assertEqual({m.name for m in obj.data.materials}, set(script["FINISHES"]))
                    self.assertAlmostEqual(obj.bound_box[0][0], rear, places=4)
                    self.assertAlmostEqual(obj.bound_box[6][0], tip, places=4)
                    self.assertEqual({o.name for o in obj.children}, {"SOCKET_"+k for k in sockets})
                    for child in obj.children:
                        x = tip if child.name == "SOCKET_Muzzle" else 0
                        self.assertAlmostEqual(child.location.x, x, places=5)
                        self.assertAlmostEqual(child.location.length, x, places=5)
                        self.assertAlmostEqual(child.rotation_euler.to_quaternion().angle, 0, places=5)
                        for value in child.scale:
                            self.assertAlmostEqual(value, 1, places=5)
                finally:
                    for obj in objects:
                        bpy.data.objects.remove(obj, do_unlink=True)
                    for mesh in data:
                        if not mesh.users:
                            bpy.data.meshes.remove(mesh)
                    for mat in finishes:
                        if not mat.users:
                            bpy.data.materials.remove(mat)


if __name__ == "__main__":
    unittest.main()
