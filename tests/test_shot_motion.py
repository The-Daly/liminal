"""The same elapsed time must produce the same pose at any frame rate."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from expedition_viewmodel import HANDLING
from shot_motion import motion, TIMING


class ShotMotionTests(unittest.TestCase):
    def test_all_usable_items_recover(self):
        self.assertEqual(set(TIMING),set(HANDLING))
        for key, (duration, _, _) in TIMING.items():
            with self.subTest(key=key):
                frames = [motion(key,duration*i/100,0.,1) for i in range(101)]
                self.assertLess(max(range(101),key=lambda i:frames[i][0]),
                                max(range(101),key=lambda i:frames[i][1]))
                self.assertLess(min(f[1] for f in frames),0.)
                self.assertEqual(frames[-1],(0.,0.,0.))
                self.assertLess(motion(key,duration*.24,1.,1)[1],frames[24][1])
                self.assertNotEqual(motion(key,duration*.24,0.,2)[2],frames[24][2])

    def test_sample_rate(self):
        for item in TIMING:
            for fps in (30,60,120):
                age = sum([1/fps]*(fps//10))
                for actual, expected in zip(motion(item,age,.5,3),motion(item,.1,.5,3)):
                    self.assertAlmostEqual(actual,expected)
