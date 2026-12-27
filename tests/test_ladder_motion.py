"""Distance-driven ladder gait checks in metres and degrees, without Unreal."""
from itertools import pairwise
from math import dist
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import ladder_motion as motion


SIDES = (-1, 1)
JOINTS = ("hip", "knee", "ankle", "shoulder", "elbow", "wrist")
LIMBS = (("hip", "knee"), ("knee", "ankle"), ("shoulder", "elbow"), ("elbow", "wrist"))
RESOLUTION = 256  # Samples per rung, independent of playback frame rate.


def positions(pose):
    yield "head", pose.head_xyz
    yield "pelvis", pose.pelvis_xyz
    for side in SIDES:
        yield ("grip", side), pose.hands[side]
        yield ("forefoot", side), pose.feet[side]
        for joint in JOINTS:
            yield (joint, side), pose.joints[side][joint]


def rotations(pose):
    yield "torso", pose.torso_yaw
    yield "pelvis", pose.pelvis_yaw
    yield "lean", pose.lean
    for side in SIDES:
        for joint in JOINTS:
            yield (joint, side), pose.angles[side][joint]


class LadderMotionTests(unittest.TestCase):
    def test_grips_and_forefeet_stay_on_the_same_rung_until_release(self):
        # Reconstruct ladder space: the pose is relative to the travelling body.
        # Compare with first contact, not the last frame (slow slip accumulates).
        self.assertAlmostEqual(motion.RUNG_PITCH, .30)
        self.assertAlmostEqual(motion.FIRST_RUNG, .234)
        for descending in (False, True):
            direction = -1 if descending else 1
            anchors = {}
            landings = {(part, side): [] for part in ("hand", "foot") for side in SIDES}
            for i in range(4 * RESOLUTION + 1):
                rungs = i / RESOLUTION
                pose = motion.sample(rungs, descending)
                for part, targets, planted in (("hand", pose.hands, pose.hand_planted),
                                               ("foot", pose.feet, pose.foot_planted)):
                    for side in SIDES:
                        key = part, side
                        if not planted[side]:
                            anchors.pop(key, None)
                            continue
                        x, y, z = targets[side]
                        point = x, y, z + direction * rungs * motion.RUNG_PITCH
                        context = descending, rungs, key
                        if key not in anchors:
                            rung = round((point[2] - motion.FIRST_RUNG) / motion.RUNG_PITCH)
                            height = motion.FIRST_RUNG + rung * motion.RUNG_PITCH
                            anchors[key] = motion.RUNG_X, y, height
                            landings[key].append(rung)
                        self.assertLessEqual(dist(anchors[key], point), .001, context)
                self.assertGreaterEqual(len(anchors), 3, (descending, rungs))
            for key, steps in landings.items():
                self.assertGreaterEqual(len(steps), 2, (descending, key))
                for a, b in pairwise(steps):
                    self.assertEqual(b - a, 2 * direction, (descending, key, steps))

    def test_anatomical_limits_and_rigid_limb_lengths(self):
        for descending in (False, True):
            for i in range(2 * RESOLUTION):
                rungs = i / RESOLUTION
                pose = motion.sample(rungs, descending)
                for side in SIDES:
                    for name in JOINTS:
                        low, high = motion.LIMITS[name]
                        angle = pose.angles[side][name]
                        self.assertTrue(low <= angle <= high, (descending, rungs, side, name, angle))
                    joints = pose.joints[side]
                    for a, b in LIMBS:
                        self.assertAlmostEqual(dist(joints[a], joints[b]), motion.LENGTHS[a, b],
                                               delta=.001, msg=(descending, rungs, side, a, b))

    def assert_motion_close(self, a, b, metres, degrees, context):
        for (key, start), (_, end) in zip(positions(a), positions(b)):
            self.assertLessEqual(dist(start, end), metres, (context, key, start, end))
        for (key, start), (_, end) in zip(rotations(a), rotations(b)):
            self.assertLessEqual(abs(start - end), degrees, (context, key, start, end))

    def test_no_joint_snaps_through_swing_handoff_or_wrap(self):
        for descending in (False, True):
            previous = motion.sample(0., descending)
            before = None
            for i in range(1, 2 * RESOLUTION + 2):
                rungs = i / RESOLUTION
                pose = motion.sample(rungs, descending)
                # Bound both IK positions and rotations: a pole flip can leave
                # the end effector and even its flexion angle unchanged.
                self.assert_motion_close(previous, pose, .016, 5., (descending, rungs))
                if before is not None:
                    # A sudden stop/reversal may still pass the displacement cap.
                    # Check the change in velocity across three equal distance steps.
                    for (key, a), (_, b), (_, c) in zip(positions(before), positions(previous), positions(pose)):
                        predicted = tuple(2*y - x for x, y in zip(a, b))
                        self.assertLessEqual(dist(predicted, c), .002, (descending, rungs, key))
                    for (key, a), (_, b), (_, c) in zip(rotations(before), rotations(previous), rotations(pose)):
                        self.assertLessEqual(abs(c - 2*b + a), .5, (descending, rungs, key))
                before, previous = previous, pose
            epsilon = 1e-6
            self.assert_motion_close(motion.sample(2 - epsilon, descending),
                                     motion.sample(epsilon, descending),
                                     1e-5, .005, (descending, "loop seam"))

    def test_two_rung_period_without_accumulated_drift(self):
        for descending in (False, True):
            for i in range(2 * RESOLUTION):
                rungs = i / RESOLUTION
                pose = motion.sample(rungs, descending)
                for offset in (2, 2000):
                    again = motion.sample(rungs + offset, descending)
                    self.assert_motion_close(pose, again, 1e-8, 1e-6, (descending, rungs, offset))
                    self.assertEqual(pose.foot_planted, again.foot_planted)
                    self.assertEqual(pose.hand_planted, again.hand_planted)

    def test_pause_and_backtrack_retrace_the_same_gait(self):
        # Backtracking reduces trip distance; it does not select the other gait.
        for descending in (False, True):
            path = [i / 37 for i in range(196)]
            forward = [motion.sample(r, descending) for r in path]
            for _ in range(120):
                self.assertEqual(motion.sample(path[-1], descending), forward[-1])
            for i in reversed(range(len(path))):
                self.assertEqual(motion.sample(path[i], descending), forward[i], (descending, i))


if __name__ == "__main__":
    unittest.main()
