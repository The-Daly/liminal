# Ladder motion | F05 / F24

[Solver](../../scripts/ladder_motion.py) | [Rung mesh](../../scripts/model_ladders.py) | [Pure tests](../../tests/test_ladder_motion.py)

## Research and design

- [Dewar, Body Movements in Climbing a Ladder (1977)](https://doi.org/10.1080/00140137708931602) tracked pelvic and trunk movements as well as knee and hip rotations on inclined ladders. The rig shifts the pelvis toward support, counterrotates the chest, and passes only a small fraction of the sway to the camera.
- [Gait patterns during free choice ladder ascents (1983)](https://www.sciencedirect.com/science/article/pii/0167945783900167) observed multiple coordination patterns and longer contact than recovery. This animation chooses a deliberate four-beat sequence, not a universal gait. Each swing occupies 0.46 rungs; successive limbs start 0.50 rungs apart. At least three targets stay planted.
- [Bloswick and Merryweather, ladder biomechanics, section 25.3](https://stacks.cdc.gov/view/cdc/191839/cdc_191839_DS1.pdf#page=11) discuss the body moving farther from a vertical ladder on descent. [Simeonov et al., aerial ladder study](https://stacks.cdc.gov/view/cdc/127280/cdc_127280_DS1.pdf#page=10) found different hand loading and ankle overshoot by direction. The descending pose sits farther back, leans less, folds the recovering knee less and takes longer per rung.

The timings, dimensions, delays and angular bounds below are animation tuning for one fictional rig, not measured joint limits, safety guidance or captured motion.

## Runtime contract

`sample(rungs: float, descending: bool = False) -> Pose` is stateless. Supply positive distance in **rungs since mount**, starting at zero. The two-rung loop repeats indefinitely. Derive distance from the moving root's rise divided by `RUNG_PITCH` (0.300 m), or drive the root and pose together with `cadence(descending)`, not both. Suggested speeds are 1.50 rungs/s up and 1.25 down. One limb advances `STRIDE` (0.600 m) each cycle. Freeze distance on pause; decrease it to backtrack. Keep the original descent flag, including on cancellation.

All vectors are (forward, right, up) in metres in the **yaw-only** climbing frame. The root is the moving nominal floor, not the swaying pelvis. Side keys are -1 left, +1 right.

| Pose field | Meaning |
| --- | --- |
| `hands[side]`, `feet[side]` | Grip and forefoot targets **at the rung axis**, not wrists or ankles. Register mesh offsets separately. |
| `hand_planted[side]`, `foot_planted[side]` | True while pinned. Plant X is 0.48; lateral grip and boot centres are at +/-0.20 and +/-0.122. |
| `pelvis_xyz`, `joints[side][name]` | Hip midpoint and hip, knee, ankle, shoulder, elbow, wrist centres relative to the root. |
| `pelvis_yaw`, `torso_yaw`, `lean` | Degrees; both yaws relative to root, positive lean toward the ladder. Subtract parent yaw when applying a local spine rotation. |
| `head_xyz` | Small additive eye displacement from nominal 1.58 m. Apply once. For eye-relative gloves subtract (0, 0, 1.58) and any applied head offset from body targets before transforming to view space. Never rotate the rung targets with camera pitch. |
| `angles[side][name]` | Degrees reconstructed from joints: hip/shoulder from vertical down, knee/elbow/wrist bend from straight, ankle signed shin pitch from vertical. Not bone-local Unreal Euler rotations. |

For a plant, `z + sign * rungs * 0.300 = 0.234 + n * 0.300`, where sign is +1 up or -1 down. This is a repeating ladder; align the initial root to the physical rung lattice. At a top start with a fractional rung offset, use the corresponding descending phase offset. Register X to the real rail plane if the camera stands farther back. Blend off the loop at mount, deck crossing and dismount: it has no knowledge of end rails, finite rung count, or the hidden office layer transfer. Do not drive a stride across the void or pin a hand to an absent rung.

## Rig checks

Pole-directed two-link IK places the boot. During recovery the thigh rotates first, then knee flexion draws the heel clear via FK; both offsets vanish at plant. The shoulder lift leads grip motion by 16% of a swing and elbow flare by 6.5%; wrist bend trails by 7.5%. The forearm and palm form a variable chord for elbow IK, then wrist IK resolves the bend without sliding the hand. `LENGTHS` specifies rigid segments in metres; `LIMITS` specifies the angular envelope. Invalid geometry fails rather than stretching a bone or falsifying its angle.

Run `py -3.13 -B -m unittest tests.test_ladder_motion`. Also inspect both directions, stops and reversals on the loft, containment shaft and office returns separately in PIE. Pure tests cannot verify glove pivots, viewport framing, clothing clearance or contact at the last physical rung.
