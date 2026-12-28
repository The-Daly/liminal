import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from range_mount import CAPACITY, EXHIBITS, FIRING_LINE, RELOAD, RangeMount, at_mount


class MountedTrainingTests(unittest.TestCase):
    def test_center_lane_only(self):
        x,y = FIRING_LINE
        self.assertTrue(at_mount(x,y,359,355))
        for args in ((x-2,y,0,0),(x,y+2,0,0),(x,y,180,0),(x,y,0,45)):
            self.assertFalse(at_mount(*args))

    def test_cycle(self):
        self.assertEqual(len(EXHIBITS),7)
        for key in EXHIBITS:
            mount = RangeMount(key)
            self.assertFalse(mount.shoot())
            self.assertTrue(mount.reload())
            mount.tick(RELOAD/2)
            self.assertFalse(mount.shoot())
            self.assertFalse(mount.reload())
            mount.tick(RELOAD/2)
            self.assertTrue(mount.shoot())
            self.assertFalse(mount.shoot())
            self.assertEqual(mount.loaded,CAPACITY-1)
