import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from range_mount import CAPACITY, EXHIBITS, FIRING_LINE, RELOAD, RangeMount, at_mount
from range_mount import PALMS, reload_track
from shot_motion import MOUNT_TIMING, motion, smoke_profile


class MountedTrainingTests(unittest.TestCase):
    def test_each_mount_has_a_continuous_hand_track_and_distinct_recovery(self):
        self.assertEqual(set(EXHIBITS), set(PALMS))
        self.assertEqual(set(EXHIBITS), set(MOUNT_TIMING))
        self.assertEqual(len(set(MOUNT_TIMING.values())),len(EXHIBITS))
        for key in EXHIBITS:
            frames = [reload_track(key,i/120) for i in range(121)]
            self.assertEqual(frames[0],frames[-1])
            self.assertEqual(frames[66], (1.,1.,1.,PALMS[key]))
            for a,b in zip(frames,frames[1:]):
                self.assertLess(max(abs(x-y) for x,y in zip(a[3],b[3])),3.)
            self.assertEqual(motion(key,1.,0.,2,.25),(0.,0.,0.))
            self.assertGreater(motion(key,.06,1.,2,.25)[1],0.)
            self.assertGreater(smoke_profile(key,False,0.)[1],0.)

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
