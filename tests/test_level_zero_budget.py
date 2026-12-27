import io
import json
import stat
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import level_zero_budget as budget


class BudgetTests(unittest.TestCase):
    def setUp(self):
        # No fixture packages or snapshots written into the shared project.
        self.files = {}
        self.enterContext(patch.object(Path, "rglob", lambda root, pattern:
                                       (p for p in self.files if p.is_relative_to(root))))
        self.enterContext(patch.object(Path, "stat", lambda p, **kwargs: SimpleNamespace(
            st_mode=stat.S_IFREG, st_size=len(self.files[p]))))
        self.enterContext(patch.object(Path, "open", lambda p, mode: io.BytesIO(self.files[p])))

    def add(self, path, data):
        self.files[ROOT / path] = data
        return path

    def test_scope_groups_and_largest_with_active_map_not_largest(self):
        self.add(budget.ACTIVE_MAP, b"map")
        largest = self.add("Content/Maps/Legacy.umap", b"bigger")
        self.add("Content/Expedition/Surfaces/ld_wallpaper_diff_1k.uasset", b"paper")
        first = self.add("Content/Expedition/Entities/ld_shell_mask_2k.uasset", b"shell")
        self.add("Content/Expedition/PackIcons/consumable_water.uasset", b"ui")
        self.add("Content/Expedition/Crew/brown_eye.uasset", b"eye")
        self.add("Content/Expedition/Voices/VO1_2.uasset", b"voice")
        self.add("Content/Expedition/Audio/hum.uasset", b"hum")
        self.add("Content/Expedition/Models/M_LD_Steel.uasset", b"metal")
        self.add("Content/Expedition/Crew/SK_LD_Patrol.uasset", b"mesh")
        self.add("Content/Expedition/Crew/SK_LD_Patrol_Skeleton.uasset", b"rig")
        self.add("Content/Python/script.py", b"ignore")
        self.add("Saved/Cooked/Content/Maps/Legacy.umap", b"not counted")
        report = budget.audit(top=1)
        groups = report["groups"]
        self.assertEqual({k: g["bytes"] for k, g in groups.items()},
                         dict(maps=9, textures=15, audio=8, models=4, materials=5, other=3))
        self.assertEqual(report["total_bytes"], 44)
        self.assertEqual(report["active_map"]["bytes"], 3)
        self.assertEqual(groups["maps"]["largest"], [{"path": largest, "bytes": 6}])
        self.assertEqual(groups["textures"]["count"], 4)
        self.assertEqual(groups["textures"]["largest"], [{"path": first, "bytes": 5}])

    def test_verify_copies_separately_from_shared_sources(self):
        paths = [self.add(f"Content/T_{i}.uasset", b"same") for i in range(3)]
        self.add("Content/T_3.uasset", b"diff")
        tag = b'"FileMD5" : "1234567890abcdef1234567890abcdef"'
        a = self.add("Content/SM_A.uasset", tag + tag)
        b = self.add("Content/SM_B.uasset", tag + b"variant")
        report = budget.audit()
        self.assertEqual(report["duplicates"], [{"paths": paths, "extra_bytes": 8}])
        self.assertEqual(report["extra_copy_bytes"], 8)
        self.assertEqual(report["shared_imports"], [[a, b]])
        self.assertIsNone(report["active_map"])

    def test_json_baseline_reports_growth_and_reduction_without_a_gate(self):
        self.add(budget.ACTIVE_MAP, b"map")
        self.add("Content/T_A.uasset", b"texture")
        snapshot = io.StringIO()
        with redirect_stdout(snapshot):
            budget.main(["--json"])
        baseline = ROOT / "previous.json"
        self.files[baseline] = snapshot.getvalue().encode()
        self.add(budget.ACTIVE_MAP, b"map++")
        self.add("Content/T_A.uasset", b"t")
        output = io.StringIO()
        with redirect_stdout(output):
            budget.main(["--json", "--baseline", str(baseline)])
        deltas = json.loads(output.getvalue())["delta_bytes"]
        self.assertEqual((deltas["total"], deltas["active_map"], deltas["textures"]), (-4, 2, -6))

    def test_missing_content_and_invalid_top_are_not_zero_budgets(self):
        with self.assertRaises(ValueError):
            budget.audit()
        with self.assertRaises(ValueError):
            budget.audit(top=0)


if __name__ == "__main__":
    unittest.main()
