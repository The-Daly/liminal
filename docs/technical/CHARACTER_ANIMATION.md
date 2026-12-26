# Character animation | UE 5.7 production specification

**Design and isolated lab only, baseline 3a8512d.** All rigs, clips, budgets and acceptance criteria below are targets, not delivered assets or measured results. The Patrol Blender proof is a skeleton/fit experiment with jaw, eyes, twists and anchor bones, not a production face or evidence of runtime animation. [Current status](../handoff/CURRENT_STATUS.md) and [expedition models](EXPEDITION_MODELS.md) remain authoritative: 21 crew on three skeletal idles with blinks, a station operator preview, carried-vest protection against the Stalker and no crew damage. Do not reference lab content from the live map, replace the [camera weapon](../design/WEAPON_PRESENTATION.md), or change [locked rules](../../AGENTS.md).

[Bind and skin](#bind-and-skin) | [Modules](#modules) | [Motion](#motion) | [Face and speech](#face-and-speech) | [Equipment and simulation](#equipment-and-simulation) | [Release gates](#release-gates)

## Bind and skin

Freeze a versioned reference skeleton before fitting clothes. Compare the proof export against this **proposed** tree; record differences in an import manifest, not silent renames. Expand SIDE to lowercase l and r. Indentation denotes branches from the named parent.

~~~text
root -> pelvis -> spine_01 -> spine_02 -> spine_03 -> neck_01 -> head
  pelvis: thigh_SIDE -> calf_SIDE -> foot_SIDE -> ball_SIDE
  spine_03: clavicle_SIDE -> upperarm_SIDE -> lowerarm_SIDE -> hand_SIDE
  hand_SIDE: {thumb,index,middle,ring,pinky}_01_SIDE -> _02_SIDE -> _03_SIDE
  head: jaw, eye_l, eye_r
  jaw: tongue_01 -> tongue_02 -> tongue_03
  each upperarm, lowerarm, thigh, calf: <segment>_twist_01_SIDE
~~~

- One identity root at floor between feet; pelvis carries weight shifts. Neutral relaxed A pose, slight elbow/knee bend, open digits, jaw closed without tooth penetration, gaze straight ahead. Freeze positive unit scales and mirrored joint axes explicitly. Export deform and anchor bones only; exclude controls, generated leaf bones and extra armature roots. Verify a 1 m gauge imports as 100 cm, Z up, character forward +X in the lab component; resolve any source -X facing once at the boundary, never per module.
- Store parent, bind matrix, local long axis, side, anchor role and skeleton revision. Require identical shared transforms across frames and LODs. Fit frame differences in mesh space, not per-slot bone scaling. Use IK Rig chains for spine, neck, paired arms/legs and digits; match retarget A poses and pelvis height, then rebake contacts and regenerate twists rather than retargeting helpers.
- Sculpt original anatomy first: rib cage sliding over pelvis, clavicle/scapula sweep, deltoid insertion, elbow points, knee and ankle landmarks. Fit underlayer, tailored shell, then rigid plates as separate surfaces with bend clearance. Retopologize concentric joint loops, gussets at groin/armpit, continuous eyelid/lip loops and inner mouth. Bake pores, weave and seam relief; retain real silhouette thickness, folds and overlaps. Lock vertex order before shape work.
- Transfer weights from the fitted body, then paint garment bridges manually; isolate opposite thighs, fingers and upper/lower lips. Normalize, target four influences per vertex, allow eight on reviewed hero face/shoulder regions. Match border positions, weights, normals, tangents and corrective deltas at every exposed cut. Test with engine-style linear skinning, not sculpt smoothing.
- Twist helpers branch off their segment, never inline before the next joint. Decompose rotation about the bind long axis with continuous quaternion signs. For forearm pronation distribute wrist-relative roll halfway down the forearm; for upper arm unwind half the inherited axial roll near the shoulder. Use analogous thigh/ankle tests. Blend weights along length and leave joint endpoints authoritative. Never reapply full inherited rotation.
- After IK, drive local residual shapes via Pose Driver radial basis interpolation. Sample neutral, shoulder elevation 45/90/135 degrees plus forward reach, elbow and knee 60/110 degrees, hip flexion 60/100 degrees and crouch combinations. Sculpt deltas against the already skinned pose: restore axilla, compress sleeve, clear pocket, preserve kneecap. Neutral output zero; clamp outliers and test halfway poses for bulges. Keep corrective names separate from acting curves.

## Modules

Resolve [appearance presets](../../data/seed/character_appearance.seed.json) by faction, usable_by, frame, head, hair, headwear, outfit and voice. Never infer permissions from a silhouette. Validate an entire combination before swapping on one frame; retain the previous complete set on failure.

| Slot | Pose ownership and cut |
| --- | --- |
| Base Body | Full skeleton and sole locomotion AnimBP; render uncovered anatomy only. Keep evaluating when hidden but followers visible. |
| Head | Copy Pose From Mesh, then local jaw, eyes, tongue and expressions. Match lower neck ring under collar. |
| Torso | Leader Pose for simple sleeves and jacket; Copy Pose for local corrective curves or simulated tails. Overlap waistband and cuffs. |
| Legs | Leader Pose trousers from pelvis through boot tuck; use Copy Pose if knee shapes need local evaluation. |
| Hands | Leader Pose through every digit; glove gauntlet covers wrist; grip poses live on Base Body. |
| Footwear | Leader Pose foot and ball, boot covers ankle. Store sole/contact offset for IK per pair. |

Follow [UE modular component constraints](https://dev.epicgames.com/documentation/en-us/unreal-engine/working-with-modular-characters-in-unreal-engine?application_version=5.7): Leader Pose followers use matching chains without skipped parents or private simulation. For Copy Pose, attach to source and enforce source-first tick prerequisites; explicitly route needed curves or recompute them locally. Never run locomotion or emit duplicate notifies on children. Hide covered body sections by slot mask, not bone scaling. Synchronize LOD transitions, refresh bounds and reset cloth and pose history on swap.

## Motion

1. Snapshot local planar velocity, acceleration, actor yaw delta, grounded state, stance, aim and action phase once per update. Use in-place locomotion with external movement authority. Never integrate root translation twice.
2. Blend idle breathing and weight shift into directional starts, eight-way walk/run, pivots, stops and turn-in-place. Enter moving above 12 cm/s, leave below 6 cm/s as initial tuning. Sync left/right plant markers across speeds; match stride to measured travel, not playback rate alone. Preserve phase through patrol, load-bearing worker and watchful scout posture additives.
3. Layer spine aim, reach or reload over gait; blend out on interruption. Resolve pelvis height from both sole traces, lock planted feet in world space, align ankles to slope and release at toe-off. Disable locks in air or on teleport. Solve primary hand first, then support hand against the resulting prop grip, then twists and correctives. Notifies are presentation cues only.
4. Blend additive directional flinch below protected interaction poses; clear on reset. Compare relaxed and armored ranges of reach; adjust stance and elbow paths for bulk, never stretch plates.

## Face and speech

Use one stable semantic curve set across heads with per-head neutral calibration and response limits. Parent upper teeth to head, lower teeth to jaw. Rotate jaw about the hinge, add limited slide and lateral excursion; shapes supply lip and chin tissue only. Aim eyes independently with bounded convergence, lid follow, saccades and staggered blinks. Keep lids on the globe and lips sealed at rest.

Author independent left/right inner and outer brow raise, brow lower, upper lid raise, blink, squint, cheek raise, nose wrinkle, upper lip raise, corner pull/depress, dimple, stretch and lower lip depress. Add bilateral puff, press, seal, roll, funnel, pucker, chin raise and tongue tip controls. Combine into asymmetric concern, fatigue, suspicion, relief, anger and surprise poses. Sculpt blink plus squint, smile plus open jaw and rounded lip plus jaw correctives. Round-trip named deltas through the [FBX morph import](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-morph-target-pipeline-in-unreal-engine?application_version=5.7); reject changed vertex correspondence.

| Sound group | Articulation target |
| --- | --- |
| Silence / breath | Neutral or slight part, no oscillation |
| P B M / F V | Full lip seal / lower lip to upper incisors |
| TH / T D N L | Tongue between teeth / tip to ridge |
| S Z / SH CH J | Narrow spread / projected narrow opening |
| K G / R | Tongue back raised / tip retracted |
| AA / EH EE | Open jaw / progressively wider corners |
| OH / OO W | Rounded open / tight forward funnel |

Align each localized recording offline to its transcript, map phoneme time spans to targets and hand-check closures. Sample curves from audio playback time, not accumulated frame ticks. Anticipate rounding by 50 ms, overlap vowels and preserve consonant seals. Give speech priority over lower-face emotion while retaining brow and gaze. Use cleaned capture **or** generated articulation per channel, never both. Seek with audio, freeze on pause, ease to neutral on interruption or missing data. Masked variants retain visible eye acting; suppress concealed lip work only when fully occluded. Keep rigid respirators off the jaw.

## Equipment and simulation

Map proof anchors by parent and local transform; an anchor bone is not a UE socket. Proposed non-skinned anchor -> socket pairs use separate names, e.g. anchor_chest -> sock_chest. Keep required parents through every LOD. Preview offsets with axes and loaded equipment.

| Parent | Mounts |
| --- | --- |
| head on Head module | Mask, goggles, helmet |
| spine_03 / spine_02 | Chest plate / back frame |
| pelvis / thigh_SIDE | Belt / thigh guard |
| upperarm_SIDE / calf_SIDE | Shoulder shell / shin guard |
| hand_r / hand_l | Primary grip / held tool |

Use rigid mounts for hard shells and skinned straps bridging joints. Fit a Physics Asset with tapered limb capsules, pelvis, trunk and head bodies; limit joint swing and twist to reviewed ranges and suppress adjacent self-collisions. Pin Chaos Cloth at seams and buckles, ramp travel toward hems, collide against simplified body and plate proxies. Reset on teleport; replace simulation with baked folds at distance.

Separate armor coverage proxies from anatomical pool volumes and cloth collision. In the lab, replay synthetic events carrying unique ID, struck mount, contact point, direction, armor state and independently resolved body pool changes. A stopped hit may show shell vibration only; a passed hit may add localized recoil. Deduplicate by ID, support multiple affected pools, and never derive damage from bone motion. No durability arithmetic, targeting, injury rules or gameplay writes here.

## Release gates

Provisional per-character ceilings include equipment. Profile a repeatable 21-person lab pass on recorded hardware and resolution, not the live level.

| Tier | Triangles / sections | Evaluation |
| --- | --- | --- |
| Dialogue | 100k / 16 | 60 Hz, full face and cloth |
| Nearby | 50k / 10 | 30 Hz interpolated, simplified face, no cloth |
| Distant | 15k / 5 | 15 Hz interpolated, baked pose details and consolidated outfit |

- **Proof:** verify scale, handedness, parent map and anchor alignment in bind and bent poses. Record missing production features as untested, not passes.
- **Fit:** sweep both frames, all permitted presets and each LOD through crouch, sprint, overhead reach and grip. Require seams within 1 mm, planted drift under 2 cm per stance, no visible penetration, floating guards or one-frame pose lag.
- **Acting:** review front/profile at normal and half speed, masked and bare. Check unilateral isolation, complete blink and P/B/M closure within 50 ms of annotated target after seek and interruption.
- **Simulation:** replay blocked and passed contacts twice, swap kits and teleport. Require one reaction per event, no unstable cloth or stale attachments.
- **Cost:** capture Unreal Insights and GPU timings over 60 seconds with one dialogue, six nearby and fourteen distant actors. Target p95 animation game thread under 2 ms and character GPU under 4 ms at 1080p. Archive traces, asset revisions and failure clips. Passing the lab does not authorize live integration.
