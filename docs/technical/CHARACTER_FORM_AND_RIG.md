# Character form and rig | UE 5.7

**N08 / F13 / F19 | Production plan, not a shipped rig.** Start with one clothed
operator, one sleeve, one boot and a speaking close-up in an isolated test scene.
Prove that the same face survives a smile and that a planted foot stays inside
its boot. Only then repeat for the other fits. No changes to the map, saves,
player options, gear permissions, movement, interaction reach or damage model.

The [art brief](../design/CHARACTER_ART_PIPELINE.md) sets the budgets and the
[animation brief](CHARACTER_ANIMATION.md) defines the proposed module tree.
Numbers below are **project targets**, not Epic defaults or measurements of a
packaged build. Epic links describe the engine facilities, not project status.

## What exists

| Boundary | Current source contract | Not established by that source |
| --- | --- | --- |
| Selection | [ROSTER](../../scripts/operator_roster.py) has 25 fixed people using Patrol, Worker or Scout. [ExpeditionRun](../../scripts/expedition_run.py) commits the stable persona key and Look together outside deployment. Unknown keys fall back to the saved Look. A changed manual fit clears the selection. | Not 25 skeletons, a faction selector, a new set of NPCs or an unrestricted character creator. |
| Fitting | [OperatorView](../../Content/Python/ld_operator_view.py) previews before confirmation. Role selects the mesh; issued equipment determines faction cloth. Height scales the preview. Tone multiplies the existing face material. Eyes, marks and three grooms use [Look](../../scripts/operator_appearance.py). | A groom follows head anchors; this is not deforming hair or proof of brow, cap or headset clearance. |
| Geometry | [HM08 foundation](../../scripts/crew_foundation.py), [face and eyelids](../../scripts/crew_faces.py), [tailored uniform](../../scripts/model_uniform.py) and [webbing](../../scripts/model_webbing.py) become a joined skeletal export per role. The crew branch of [character_rig](../../scripts/character_rig.py) has 39 bones, including twist branches, attachment bones and two lid helpers. | The separate PatrolProof, three role-specific rest poses and a production shared A-pose are not interchangeable. Procedural cloth cuts are not simulation or a finished UV unwrap. |
| Shape inventory | The crew builder requests five [expression keys](../../scripts/crew_expressions.py), one elbow test, fourteen [correctives](../../scripts/crew_correctives.py) and four [identity keys](../../scripts/model_identity.py): **24 non-Basis targets** for a fresh roster build. | The earlier 20-key meshes lack the identity layer. Counting targets alone cannot verify names, import or animation. A stored corrective is not a driver. |
| Motion | [Role idles](../../scripts/character_motion.py) are in-place, 30 fps, 8/10/9 seconds respectively, with gaze, bone blinks and stance compensation. Fitting adds small expression weights. [FirstPersonBody](../../Content/Python/ld_body.py) instead poses an owner-only mesh, hides the continuous FaceN skin and suppresses arms for the separate weapon view. | No demonstration of a production AnimBP, full-body contact solver, facial capture, or packaged animation performance. A fitting screenshot cannot validate play motion. |

Keep the roster as the default. With no selection, retain the issued-role
fallback; do not auto-save card zero. The six appearance seed records and 21
resident entries are separate data. All new controls below belong to **artists**
in the lab. Publish approved results through the existing identity contract,
not extra gameplay sliders or new save fields.

## Form to game mesh

1. **Register the fit.** Archive the role, frame, front/side/back landmarks,
   head and hand dimensions, rest matrices, floor contact and five attachment
   transforms. The procedural source works in metres, faces local -X, +Z up,
   and reflects Y for Blender; the rig binds in centimetres. Verify a 1 m gauge
   imports as 100 cm and a raised left hand stays left. For a new +X lab standard,
   convert the entire assembly once, not each part. Preserve existing role rests
   for compatible refits. A shared relaxed A-pose needs a new skeleton revision.
2. **ZBrush primary and secondary forms.** Block the thorax over the pelvis,
   clavicles flowing into deltoids, sliding scapula, elbow points, paired forearm
   masses, kneecap, calf taper and heel pad. Establish jaw hinge, orbital rims,
   lid contact over the globes, lip seal and thumb web before detail. Test the
   clothed silhouette at 160 px. Resolve bulk with cut and ease, not swollen
   anatomy. Stop remeshing before vertex IDs become a dependency.
3. **Build the projection master.** Retopologize the approved low-frequency
   form. Subdivide and reproject one region at a time with nearby surfaces
   masked. Target 8-16 million points for a head and 12-24 million for a body
   in sculpt files only. Keep neutral, left/right asymmetry, identity, garment
   pressure, folds and pores as independently switchable layers. Tension runs
   from seam to load; short compression folds collect in the elbow, behind the
   knee and above the boot. Check a strap-off variant for phantom indentations.
4. **Separate spatial frequencies.** Keep profile-changing edges, eyelids,
   lip vermilion, nail beds, cuff thickness and major folds in geometry. Bake
   secondary creases into the unique tangent normal. Author directional pore
   fields, lip ridges, palm grain and fabric weave separately. Keep an unclipped
   linear 32-bit EXR displacement master per tile with signed zero and explicit
   cm/unit in its manifest. Verify the sign and scale on a known 1 mm ridge
   before projection. Preserve the subdivision level and smoothing convention
   used for extraction. Do not assume a midpoint of 0.5 for signed data.
5. **Transfer, don't tessellate the player.** Under two texels per feature,
   remove that band from the unique bake and derive a tiled detail normal plus
   a regional strength mask instead. At 96 px/cm a 0.15 mm pore spans 1.44 px;
   assess it with a 1K detail tile over 4 cm, not a sharper albedo dot. Fade
   detail with projected size. Use the EXR for offline reconstruction and
   rebakes, not a required runtime displacement path. Never apply the same
   relief in geometry, the base normal and the micro layer.
6. **Retopology gate.** Place closed compression/extension loops above and
   below hinges, radial loops around lids and mouth, a branching nasolabial
   flow, thumb saddle, underarm and crotch gussets. Move poles off closing
   folds. Put rigid shell edges on their own surface. Make a sacrificial bind,
   blink, fist and deep bend before final UVs. Freeze base vertex order,
   triangles, hard edges and UV splits. Record a topology hash per LOD; reject
   stale deltas after edits. The present HM08 lookup is index-dependent:
   transfer shapes by landmark-constrained surface correspondence and re-sculpt
   contacts on a new topology; do not reuse old numeric IDs.

## UV and bake gates

Measure on the unscaled bind geometry in centimetres, not the preview's height
multiplier. These are starting **unique texture** densities for a close operator.
Use discrete islands at transitions. Hair, eyes and removable accessories keep a
separate 2K atlas. Preserve material boundaries and a neck seam under the collar.

| Authoring tile | Square source | Nominal pixels/cm | Important exception |
| --- | ---: | ---: | --- |
| 1001 head / neck | 4096 | 96 visible face | 56 scalp, ears and neck; 96 across lids and lip borders |
| 1002 body / hands | 4096 | 24 body | 48 hands, nail beds and exposed wrist |
| 1003 garment | 2048 | 12 cloth | 20 first-person cuffs and glove backs; align grain down sleeve |
| 1004 carrier / gear | 2048 | 18 gear | 24 near buckles; 10 hidden rigid undersides |

For each triangle in one tile, compute
`density = sqrt(abs(UV_area) * width_px * height_px / surface_area_cm2)`.
For example, a 10 x 10 cm square at 24 px/cm should occupy 240 x 240 texels.
Sum `area_cm2 * target_density^2` over the chart list before packing; aim below
80% of tile pixels before padding. If over, reduce hidden areas or move repeats
to shared detail. Do not silently add another 4K tile. Budget to the existing
[184 MiB estimate / 192 MiB ceiling](../design/CHARACTER_ART_PIPELINE.md#residency-targets),
not the EXR file sizes.

| Test | Procedure and acceptance |
| --- | --- |
| Layout | Unique, non-mirrored face, hand and wear charts. No zero-area, flipped or unintentionally overlapping triangles. No triangle spans tile boundaries. Allow 16 px dilation per edge at 4K, 8 at 2K; leave twice that distance between unrelated charts. Check mips 0, 2 and 4 for bleed. |
| Density | Report area-weighted median and p95 absolute relative error by region and role. Median within 10% of target, p95 error below 20%. Show a 1 cm labelled checker, 2 mm around eyes and mouth. A global average cannot excuse a stretched lip. |
| Stretch | Flatten each bind triangle to a local orthonormal 2D cm basis. Form the 2x2 gradient from its two edges into pixel-space UV edges. Ratio of largest to smallest singular value measures anisotropy independently of density. Target area-weighted p95 <=1.15 on face/hands, <=1.25 elsewhere. Flag any >1.5 for re-cut or documented exception. |
| Moving surface | Compare each pose with its own rest checker at elbow 60/110 degrees, deep squat, pronation, blink and smile. Flag >25% change in principal stretch on visible stable panels, inverted elements or sliding seams. Inspect intended fold compression separately; fix weights or pose deltas before distorting the rest unwrap. |

**Bake and import.** Pair named high/low/cage meshes by part. Test a projection
ID pass before normals: no eyelid-to-globe, finger-to-finger or buckle-to-chest
hits. Check fixed triangulation and MikkTSpace against an oblique moving light.
The existing importer chooses **Import Normals**, so UE calculates tangents;
verify the project's tangent generation and green-channel orientation rather
than flipping blindly. Compare a known raised seam in DCC and engine.
[Epic: FBX import options](https://dev.epicgames.com/documentation/unreal-engine/fbx-import-options-reference-in-unreal-engine?application_version=5.7).

Keep UDIMs as source masters. Default delivery is one 0-1 atlas per texture set
with explicitly remapped UVs and matching sections, not four overlapping charts
in one material. For a separate Streaming Virtual Texturing trial, group files
such as `T_LD_FitA_N.1001.png` through `.1004.png` by channel, enable virtual
texture support in the lab and match virtual sampler types. Import labelled
tiles with an upright arrow and distinct top-left corner; verify tile order,
orientation, seam filtering, cold approach and rapid 25-card swaps. Compare
pool residency and popping against the regular atlas path before adoption.
[Epic: SVT and UDIM naming](https://dev.epicgames.com/documentation/en-us/unreal-engine/streaming-virtual-texturing-in-unreal-engine?application_version=5.7).

## Identity and deformation

**Keep one owner per channel.** The current [identity generator](../../scripts/model_identity.py)
appends relative Basis deltas after correctives. Zero means the role's original
face, not a midpoint. In order, `jaw_width` broadens the mandible, `cheek_width`
adds malar volume, `chin_length` extends the chin and `nose_shape` projects the
bridge and tip. Clamp each to 0..1. Keep tone as an RGB multiplier, not a fifth
shape. On change, clear previous weights and apply the entire new record; on a
legacy look return to zero and unit tone. Never key these names on an idle.

| Artist layer | Implementation target | Guardrail |
| --- | --- | --- |
| Proportions | Store versioned neutral parent-space offsets per fit. In the lab move shoulder, eye or jaw pivots with a matched skin/garment bind preview; use mesh deltas for soft tissue. Recompute contact offsets and fit anchors. | Do not scale the live skeleton or move authoritative root, hit proxies or camera. A new reference transform is a new fit revision, not an in-place skeleton reimport. |
| Asymmetry | Start mirrored, then unlink sides. For a bilateral control b and signed bias a use `left=clamp(b+a,0,1)`, `right=clamp(b-a,0,1)`. Reflect offsets through the documented bind axes, not negative bone scale. Try a 1 mm higher left brow or a fuller right cheek; review silhouette and opposite profile. | Author independent regional masks, smooth to zero at the midline and pin neck, lid rim and lip seam. Current identity targets are bilateral: bake a reviewed fixed asymmetry into a role base or version new side targets in the lab. Never invent per-person side keys in a save. |
| Acting | Independent left/right expressions, gaze, jaw and lid travel. Calibrate each fit to closed lips and neutral gaze; preserve a separate layer for blink plus squint or smile plus jaw opening. | Do not add bone jaw travel again in a shape. Suppress idle curves on capture-owned channels. Check the portrait brow replacement, not only the hidden brow cards. |
| Equipment | Use rigid gear on retained anchors; paint bridging straps separately. On a future split, use Leader Pose only for matching chains and Copy Pose for a module needing its own solve; tick the source first. | The current export is joined. Test curve propagation, border normals and LOD sync before splitting. [Epic: modular characters](https://dev.epicgames.com/documentation/en-us/unreal-engine/working-with-modular-characters-in-unreal-engine?application_version=5.7). |

**Skin test.** Normalize within 0.0001, target four influences, allow eight
only for approved close face/shoulder vertices. Inspect each cuff and ankle
with the underlying skin visible in the clothed assembly. The existing rig
classifies body skin below 14 cm as foot and below 62 cm as leg before testing
arm width. Probe both sides of the old 18.3 cm lateral boundary; a hand-only
rotation must move no boot skin. Check both calf bends at 30 degrees, return to
bind, then stride. Retest these spatial rules for any new rest pose; do not
transfer the thresholds blindly. Preserve the five `attach_*` anchors and their
parents; an anchor bone is not a new socket.

### Pose-space deformation

1. Evaluate the approved identity and skin at each sample **after** contact IK
   and twist. Sculpt only missing volume, compression or clearance on a duplicate.
   Subtract the uncorrected posed result. Convert that vector back through the
   inverse blended skin linear transform per vertex before storing a pre-skin
   Basis delta. Use a constrained inverse-skin tool or repaint near singular
   elbows. Re-pose and compare to the sculpt; target <1 mm residual at landmarks.
2. Sample each side independently: shoulder elevation 0/45/90/135 degrees plus
   forward reach, elbow and knee 0/60/110, hip 0/60/100, wrist roll +/-75.
   Measure relative to the fit neutral. Include crouch plus reach and a bent
   elbow plus pronation. A combination sculpt removes only error remaining
   **after** the single-axis deltas. Reserve `psd_*` names for new lab shapes.
3. In a test AnimBP, configure [Pose Driver](https://dev.epicgames.com/documentation/unreal-engine/pose-driver-in-unreal-engine?application_version=5.7)
   with **Drive Curves** and morph-enabled [animation curves](https://dev.epicgames.com/documentation/unreal-engine/animation-curves-in-unreal-engine?application_version=5.7).
   For the elbow read lowerarm rotation relative to its upperarm; for shoulder
   read clavicle and upperarm relative to the chest. Use the same evaluation
   space for sampling and runtime. Seed the [RBF solver](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/AnimNode_PoseDriver?application_version=5.7)
   from adjacent angular sample spacing. Give neutral zero corrective output,
   sweep midpoints, log weights and tune falloff to remove peaks. Avoid driving
   both the old `elbow_fold_r` probe and a replacement crease on the same joint.
4. Epic labels Pose Driver **Experimental**. Keep a bypass: bake reviewed curve
   weights into known clips, or use clamped joint-angle curves for procedural
   single hinges. Disable unsupported combination corrections without changing
   identity. Compare normal, bypass and missing-curve cases on each LOD.

## Animation and Control Rig

**One writer per stage.** Build proposed assets under an isolated lab path:
`CR_LD_Fit` (authoring), `IK_LD_<Role>` and `RTG_LD_<Source>_<Role>`
(transfer), `ABP_LD_Fit` (playback), plus a versioned pose sample library.
Keep the existing idles as the fallback. Evaluate in this order:

`role rest -> in-place clip/retarget -> gait and action layers -> contact IK -> twist -> PSD curves -> accessory springs`.

Set identity weights on selection, independently of clip playback. This is
**control evaluation order**, not a request to apply a second skinning pass.
Run local controls only once: if a clip contains baked contact corrections,
turn off equivalent live solves for playback comparison.

| Stage | Artist implementation and failure check |
| --- | --- |
| Setup | In the Construction Event derive control shapes and offsets from that role's reference transforms. Create floor/root, pelvis, spine, clavicle, neck/head, eye aim and jaw controls. For each limb create an FK chain, IK goal and pole. Derive the pole from the bind bend plane; retain the last valid direction near a straight limb. No new deform bones in a compatible refit. |
| IK/FK handoff | FK for swing and arcs; IK for foot plant, rail grip and supported props. Match IK goal to the evaluated hand or foot and pole to current elbow/knee before enabling IK. Before returning to FK, reconstruct the three parent-local rotations from the evaluated chain. Key old and new controls on the switch frame, preserve world transform on space changes and compare positions at the two endpoints. Target <2 mm and <1 degree pop. |
| Bake | Forwards Solve drives bones from controls. Implement Backwards Solve to recover controls from a sequence; bake a role idle to controls and back, then overlay wrists, eye lines and soles. Inspect both directions in Sequencer before exposing a subset to the AnimBP. [Epic: solve directions](https://dev.epicgames.com/documentation/unreal-engine/control-rig-forwards-solve-and-backwards-solve-in-unreal-engine?application_version=5.7) and [Control Rig in AnimBPs](https://dev.epicgames.com/documentation/unreal-engine/control-rig-in-animation-blueprints-in-unreal-engine?application_version=5.7). |
| Locomotion | Author one test reel: neutral, two steps, turn, stop, squat, shelf reach, ladder grip, prop pickup and release. Then expand to eight directions, starts/stops, loaded variants and interrupts. Use left/right plant and toe-off markers. Match stride to measured velocity and maintain phase through blends. Blend aim or carry above the spine. Keep the existing movement system authoritative: never add clip displacement to pawn movement twice. |
| Contacts | Lock stance goals in world space, offset by boot sole depth; convert to rig space once. Trace heel and forefoot, constrain pelvis lowering by the supporting leg, release at toe-off or in air. Solve dominant hand first and derive support grip from the resulting prop transform. If coupled, trial the FullBodyIK plugin with pelvis root, two foot goals, hand goals, preferred knee angles and limited spine rotation. Soften the lowest-priority goal rather than stretch limbs. [Epic: Full-Body IK](https://dev.epicgames.com/documentation/unreal-engine/control-rig-full-body-ik-in-unreal-engine?application_version=5.7). |
| Twists | Measure rotational delta from neutral in parent space. Decompose swing and twist around each segment's recorded long axis; keep quaternion signs continuous. The eight `*_twist_01_*` helpers are branches. Start the forearm helper at half the wrist-relative roll; unwind half the inherited upper-arm roll near the shoulder. Tune thigh and calf separately. Check both signs at 0/45/90 degrees and through a reversal. Never apply full inherited roll twice or move hand/foot goals. |
| Secondary motion | New lab-only strap ends or antenna tips may use a damped [Spring Controller](https://dev.epicgames.com/documentation/unreal-engine/animation-blueprint-spring-controller-in-unreal-engine?application_version=5.7). Pin the root, initially limit free-tip displacement to 2 cm and demand settling within 0.5 s after a stop. Tune stiffness then damping at 30/60/120 fps. Set a finite error reset threshold and reset history on swaps, teleport or reactivation. Never spring contact bones, sockets that own grips, collision or the camera. Disable distant simulation. |

### Retarget or capture

1. **Body transfer.** Use a cleared source clip, not another game's character.
   Create source and destination IK Rigs, set each retarget root to its pelvis
   and define corresponding spine, neck, paired arms and legs. Map digits and
   toe chains only where present. Use one retarget pose per role to align
   shoulders, elbows, palms, knees, feet and ground height; the standing Patrol
   and raised Scout arm are not identical rests. Check the [biped setup](https://dev.epicgames.com/documentation/unreal-engine/retargeting-bipeds-with-ik-rig-in-unreal-engine?application_version=5.7)
   and [IK Retargeter chain mapping](https://dev.epicgames.com/documentation/en-us/unreal-engine/ik-rig-animation-retargeting-in-unreal-engine?application_version=5.7).
   Exclude helper twists, lids and gear anchors from imported motion. Regenerate
   target-specific twist and contacts. Compare start, mid-stance, reach and
   final frame at the short and tall fitting limits before batch retargeting.
2. **Face option, not a dependency.** With an authorized performance, configure
   a named [Live Link subject](https://dev.epicgames.com/documentation/unreal-engine/live-link-in-unreal-engine?application_version=5.7)
   for an isolated preview. For a MetaHuman reference rig follow Epic's
   [Live Link Face source setup](https://dev.epicgames.com/documentation/metahuman/using-a-live-link-face-source).
   A valid stream on that rig does **not** solve the custom HM08 face. Inventory
   available curves; map semantics explicitly, store neutral and maximum per
   performer and side, and clamp normalized weights. Leave unsupported channels
   unmapped. Do not assign an entire MetaHuman skeleton to these meshes.
3. **Calibration take.** Record neutral, single brow raises, slow bilateral
   closure, jaw open, tight lip seal, smile, then "Pack my blue field map."
   Verify left maps to character left, not camera left. Route jaw once; use
   `brow_raise_l/r`, `lip_corner_pull_l/r` and `lip_purse` only for matching
   actions. Current lid helpers are paired-motion bones, not left/right blink
   shapes. Test unilateral capture only after separate support exists. Keep
   identity weights constant; on lost input blend acting back to the authored
   idle. Bake reviewed animation, disconnect the source and replay offline.

## Delivery and review

**Never test a new skeleton by replacing the working crew.** First round-trip
one revision to a disposable destination. Record source, topology and rest
revision, forward axis, centimetre scale, ordered material slots, shape names,
vertex and triangle counts, LOD, weighted seams, groom and calibration versions.
Compare against the previous manifest before authorizing any live reimport.

- **DCC to FBX.** Keep a single floor root, no control or leaf bones. Export the
  mesh at neutral and clips separately. Epic documents FBX 2020.2 for its
  [morph pipeline](https://dev.epicgames.com/documentation/en-us/unreal-engine/fbx-morph-target-pipeline-in-unreal-engine?application_version=5.7);
  validate Blender output by round-trip rather than assuming matching versions.
  Confirm each shape at 0, 0.5 and 1, nonempty deltas, finite normalized
  weights and neutral return. Test identity plus expression plus a bent elbow.
- **UE staging.** Enable Import Morph Targets. For a compatible revision compare
  skeleton reference, parent map, bind matrices, slot order and target names,
  not merely the older smoke minimum of 20. [Refit](../../scripts/unreal_operator_refit.py)
  selects staged Tailored meshes with `-LDTailored`; the [skeletal importer](../../scripts/unreal_expedition_cast.py)
  expects the previous target set union the four identity names and restores
  existing material interfaces. Its checks occur after ingest, not as a safe
  rollback. A topology redesign, changed section layout or added side channels
  belongs in a new lab asset path.
- **LOD and performance.** Rebind each reduction and remap supported shapes.
  Use [skeletal LOD priority controls](https://dev.epicgames.com/documentation/en-us/unreal-engine/skeletal-mesh-lods-in-unreal-engine?application_version=5.7)
  for face, grip and attachment regions. Target whole-assembly triangle limits
  120k/65k/30k/12k/4k, not a separate allowance for each garment. Preserve seam
  positions, weights, deltas and normals across modules. Measure section count,
  CPU animation cost, GPU skinning, morph buffers and resident textures on the
  same one-person and four-person walk. Compare cold and warm swaps.

| Gate | Evidence to attach | Reject or defer if |
| --- | --- | --- |
| Roster | Run `py -3.13 -B -m unittest discover -s tests -p "test_operator*.py"`. In disposable profiles preview all 25, cancel, confirm, reopen, reload and compare the same person across three teams. | Preview writes a save, role swaps issued gear, failed save changes identity, manual edits leave stale selection, or a prior card's tone or morph persists. |
| Fit | Fixed exposure and camera: front, profile, rear and 3/4 turn, neutral and office light. Check every role x groom, 65/75 in, all marks, blink and smile. Record face/neck seams, brow count, headset, cap, collar, cuff and boot contact. | Double brow, floating hair, visible intersection, seam gap >1 mm or mismatched tone. Do not use the role-specific fitting fill as the sole comparison. |
| Motion | Capture a full stride, stop, turn, diagonal reach, 110-degree knee bend, IK/FK handoff and reset. Plot stance drift and curve weights; compare both arms, all roles and LOD crossings with short and tall looks. | Planted slide >=2 cm per stance, visible skin through a closed boot, wrist gap, pose pop, unbounded spring or one-frame lag. |
| In play | Recheck fitting, pack, looking down unarmed and armed, a ladder return, profile reload and a moving resident. Compare the [existing drill](../../scripts/unreal_expedition_smoke.py) with manual motion footage and a separate packaged run. | Duplicate arms, camera obstruction, clipping under kit, altered interactions or any missing evidence. Python checks, DCC checks, PIE, packaged runs and Ampere's art verdict are separate records. |

Submit tag **N08/F13/F19**, role and persona key, artifact revisions, test
conditions, failures and before/after views to the lead and Ampere. Keep the
current roster and fallback assets available until the relevant gates pass.
