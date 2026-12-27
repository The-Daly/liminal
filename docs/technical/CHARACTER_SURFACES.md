# Character surfaces and cloth | UE 5.7

**N08 / F13 / F19 artist guide.** Start with one clothed operator in the fitting bay, then
check the same look under a Level 0 diffuser and in a darker Service Halls bay.
Keep the comparison camera, pose and exposure fixed. A face that needs a glowing
material to survive a dark roster card needs a card-lighting review first.

Use the [form and rig handoff](CHARACTER_FORM_AND_RIG.md#uv-and-bake-gates)
for mesh, UV density and deformation acceptance. The current single-UV face bake
is not a UDIM implementation. Reproject masks before changing its layout.

## What exists

The [project](../../LiminalDominion.uproject) targets 5.7. [DefaultEngine.ini](../../Config/DefaultEngine.ini)
enables Substrate and skin-cache shader compilation. The authoring scripts still wire
ordinary material inputs. For this workflow, keep them: [Epic's 5.7 Substrate overview](https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-substrate-materials-in-unreal-engine?application_version=5.7)
explains compile-time translation. Keep this path for comparisons. Do not convert
shared materials, change project rendering settings or enable experimental layer
conversion to follow this guide.

| Area | Evidence in the current workspace |
|---|---|
| Skin | [Cast builder](../../scripts/unreal_expedition_cast.py) authors `M_LD_Face0..2`, `SSP_LD_Skin`, three complexion maps and shared pore normal/roughness in `/Game/Expedition/Crew`. These asset names exist on disk. Values below describe the builder, not a readback of every saved graph. |
| Eyes and hair | [Operator assets](../../scripts/unreal_operator_assets.py) build `M_LD_EyeTint` from an iris texture and `M_LD_Fibre` for fitted mesh hair. [Fitting code](../../Content/Python/ld_operator_view.py) tints the iris and groom, hides underlying hair/brows and tracks head landmarks. A mesh named Hair is not a strand Groom. |
| Uniform | [Tailored geometry](../../scripts/model_uniform.py) supplies the folds. The cast builder samples denim diffuse, roughness and DX normal at UV scale 0.34. Fitting assigns team weaves to `fabric` and `trim`. The [equipment brief](../design/CHARACTER_ART_PIPELINE.md) distinguishes garment, carrier and rigid kit. |

**Everything below is a proposed artist workflow unless marked baseline.** New
names and numeric trials are local conventions, not engine defaults. Work on
duplicates outside the generator's targets: rebuilds can replace material graphs.
Keep existing slot names, appearance IDs, faction tints and skeletal interfaces.
Surface masks never define armor coverage, injuries or collision for gameplay.

## Skin

1. **Establish scale and profile.** Duplicate `SSP_LD_Skin` for the study. Use a
   Surface, Opaque material, shading model **Subsurface Profile**. Assign that
   profile in Details. Enable Burley and Mean Free Path. Verify the mesh measures
   correctly in cm; use World Unit Scale 1 for a study with 1 Unreal unit = 1 cm. Set Surface Albedo
   from a representative flat cheek sample of the *final linear* base color,
   not the lit portrait. Start with the baseline MFP color `(1, .36, .23)`.
   The builder does not explicitly set MFP Distance. Record it before testing
   0.05, 0.10 and 0.15 cm on a duplicate. Choose the shortest travel that softens
   the cheek terminator without bleeding across nostrils. Keep the lead's temporal
   AA path consistent. [Profile controls](https://dev.epicgames.com/documentation/en-us/unreal-engine/subsurface-profile-shading-model-in-unreal-engine?application_version=5.7)
   and [5.7 field definitions](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/SubsurfaceProfileStruct?application_version=5.7).
2. **Rebuild the baseline before adding masks.** Color sample UV0 once.
   `Multiply(Face.rgb, .67) * (Complexion.rgb * 2) * Tone -> Base Color`.
   The [complexion bake](../../scripts/model_complexion.py) is linear data:
   Masks, sRGB off, about 128/255 neutral, never tiled. `Tone` defaults to white.
   Specular is 0.29. The builder feeds tinted color times 0.033 to Emissive;
   compare against zero on the duplicate before judging shadows. Never bake
   key light, visor shadows or catchlights into skin.
3. **Separate frequencies.** Keep lids, folds and lip breaks in a unique UV0
   normal. Sample [pore textures](../../scripts/crew_skin.py) at
   `TextureCoordinate[0] * 8` (baseline). Use Normalmap compression, Normal
   sampler, sRGB off for DX normals; do not flip green twice. Use linear R
   for roughness (sRGB off, sampler matching compression). Baseline is `Pores_R.r + .05`. For a unique normal, feed
   `FlattenNormal(Pores_N, 1 - DetailWeight)` into the additional-normal input
   of `BlendAngleCorrectedNormals` with the unique normal as base. Normalize
   before Normal. Do not sum encoded RGB. Reduce detail at lids, lip margins,
   ears and distant mips; check scale at the jaw/neck UV seam.
4. **Author a linear UV0 control map.** `R` = scatter allowance, `G` = cavity
   visibility (white open), `B` = oil, `A` = pore allowance. Import as Masks with
   alpha retained. Keep broad baked AO separate. Preview each channel in isolation
   before wiring the following trial. The 5.7 profile uses Opacity for scattering,
   not transparency, and does not expose Metallic. [Epic's cavity workflow](https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine?application_version=5.7)
   distinguishes short-range crevices from general shading.

| Output | Proposed nodes in linear space |
|---|---|
| Base Color, Specular | `C = Lerp(1, G, 0.25)`; multiply the baseline color and specular by C once. Disable this if the source already contains micro-shadowing. |
| Roughness | `Clamp(Pores_R.r + .05 + ZoneBias - .07 * B, .24, .85)`. Start ZoneBias at zero. Break a continuous forehead strip with roughness, not dark paint. |
| Normal | `DetailWeight = Saturate(A * PoreStrength * DistanceFade)`; use the blend in step 3. At zero weight the unique normal must remain unchanged. |
| Opacity, AO | `Saturate(R * ScatterWeight) -> Opacity`; 0 suppresses scattering, 1 allows full contribution. `Lerp(1, AO, AOWeight) -> Ambient Occlusion`. Never multiply broad AO into complexion. Check indirect response, not a direct-light darkening effect. [Lumen material AO](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-global-illumination-and-reflections-in-unreal-engine?application_version=5.7). |

5. **Tune dual specular last.** In the profile's Dual Specular section, start
   with the actual builder's Roughness 0 = 0.80, Roughness 1 = 1.16 and Lobe Mix
   = 0.73. These are profile controls relative to material roughness, not two
   texture values to clamp to 1. Temporarily isolate the lobes with Mix 0 and 1.
   Turn the face past a long diffuser. Identify the narrow glint and broad
   shoulder, adjust one width at a time, then restore the mix and balance them.
   Reject two hard white stripes or a wet, uniformly polished cheek. Do not
   stack another specular pass on top. A native [Substrate Slab](https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-substrate-materials-in-unreal-engine?application_version=5.7)
   uses separate Second Roughness and Weight controls; do not copy 1.16 there.

## Eyes

**Prototype one eye pair, not a global material swap.** [UE 5.7 Eye shading](https://dev.epicgames.com/documentation/unreal-engine/shading-models-in-unreal-engine?application_version=5.7)
depends on geometry and UVs. Epic's older [Photorealistic Character](https://dev.epicgames.com/documentation/en-us/unreal-engine/photorealistic-character?application_version=4.27)
and [Digital Humans](https://dev.epicgames.com/documentation/en-us/unreal-engine/digital-humans?application_version=4.27)
are references for the optical construction, not 5.7 defaults or assets to copy.

1. Coordinate with the rig artist on a single convex corneal dome per globe,
   an eye-local forward axis, rotation center and frontal planar UV0 centered
   at (0.5, 0.5). Check both eyes with a circular test ring. Keep the existing
   tint material as fallback if the projected UVs or pivot differ.
2. Use Surface / Opaque / **Eye**. Build an iris function with center, radius,
   depth and IOR parameters. For a first test, transform the camera-to-surface
   ray and outward corneal normal into the same moving eye basis. Refract the
   ray into the eye using `eta = 1 / IOR` (start IOR 1.336, air outside).
   Intersect the transmitted ray with the iris plane:
   `t = dot(PlanePoint - SurfacePoint, Forward) / dot(Ray, Forward)`.
   Reject near-zero denominators, negative t and invalid refraction. Project
   the hit onto the eye's right/up axes, divide by the calibrated iris diameter,
   offset by 0.5 and match texture V orientation. Fade to the unshifted sample
   outside the dome. This is a proposed UV function, not a stock Refraction pin.
   Compare depth zero against the recessed plane in profile; don't add a second
   parallax offset or a refractive glass sphere.
3. **Separate the wet surface from the image below.** Use the projected UV for
   pupil, radial iris color and a soft limbus band just inside the iris edge.
   Tint only the iris. Feather the band with pixel width and soften it at grazing
   angles. For normalized iris radius r, trial band =
   `SmoothStep(.88,.98,r) * (1 - SmoothStep(.98,1.02,r))`.
   Keep sclera UVs and the glossy corneal normal on the globe. Use a
   subtle scleral normal outside the dome; no painted highlight. Start roughness
   near 0.08 on the cornea and 0.25 on sclera. Use a feathered iris-region mask
   for **Iris Mask**, and a separately scaled radial concavity ramp for **Iris
   Distance**. These [Eye inputs](https://dev.epicgames.com/documentation/unreal-engine/material-inputs-in-unreal-engine?application_version=5.7)
   are not raw IOR or a depth in cm. Tune concavity under moving light after UV
   registration; the glint must move independently of the iris.
4. Fit a thin, tapered **meniscus** ribbon to the lower wet lid and inner corner.
   Bind it to lid motion, not globe rotation. Use a faint translucent wet highlight
   with low roughness, soft ends and no extra scene distortion. Keep lid-contact
   occlusion independent; fade the ribbon before it becomes a one-pixel white
   outline. Test both gaze extremes and open, half and closed blinks with lashes.

## Strand hair

1. **Author a neutral groom.** Work against the approved scalp, ears, cap,
   headset and mask at final scale. Split crown, temples, nape, tied lengths
   and flyaways by behavior. Break the solid forehead edge with changing root
   density and short tapered clumps. Give headwear its own compressed shape.
   Keep the existing lid-weighted lashes separate from a simulated head groom.
2. **Export curves, not tubes.** In Maya, convert legacy XGen descriptions to
   Interactive Groom, select spline descriptions, then Generate > Cache >
   Export Cache. For the rest frame use Current Frame, Multiple Transforms off
   and Write Final Width on. Follow [Epic's XGen guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/xgen-guidelines-for-hair-creation-in-unreal-engine?application_version=5.7)
   for the curve/group attribute round trip. In Ornatrix, export evaluated hair
   as Alembic curves with widths, not polygon strips or a mesh cache. Do a
   small test group first; exporter options vary. Both paths must pass the same
   [UE Alembic contract](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-alembic-for-grooms-in-unreal-engine?application_version=5.7).

| Inspect in the ABC / import preview | Failure to reject |
|---|---|
| `ICurves`, root first, applied transform once, diameter taper via widths or `groom_width` | Detached roots, reversed tips, 100x scale, missing widths. Epic documents a 1 cm fallback; that is a failed human-hair export. |
| `groom_group_id` integer per group or curve; `groom_root_uv` float2 per curve from the actual scalp | A single group when physics must differ, or spherical fallback UVs sampling the wrong parting mask. |
| Optional `groom_guide` flag and authored guides | Select Imported Guides only when present and validated. Otherwise use Generated Guides; inspect interpolation at partings and ears. |

3. **Bind before simulating.** Confirm Groom and Alembic Groom Importer plugins
   and Support Compute Skin Cache with the lead. Import as Groom, inspect curve
   counts and widths, create a Groom Binding for the target skeletal mesh,
   assign both to its Groom Component. Rebuild the binding after topology or
   scalp UV changes. With simulation off, scrub head turns, broad expressions
   and LOD transitions. Fix root drift before adding physics.
   [Import options](https://dev.epicgames.com/documentation/en-us/unreal-engine/importing-grooms-into-unreal-engine?application_version=5.7)
   and [component setup](https://dev.epicgames.com/documentation/en-us/unreal-engine/hair-simulation-and-rendering-quick-start-guide-in-unreal-engine?application_version=5.7).
4. **Shade by strand.** Use Surface / Opaque / Hair and **Use with Hair Strands**.
   In [Hair Attributes](https://dev.epicgames.com/documentation/unreal-engine/groom-materials-in-unreal-engine?application_version=5.7),
   feed U through SmoothStep into `Lerp(RootTint, TipTint)`; multiply by
   `Lerp(.94, 1.06, Seed)` and a subtle scalp variation sampled at Root UV.
   Seed stays constant along a strand. Start roughness around 0.42 with a small
   seed variation. Preserve the strand tangent; do not plug the scalp normal
   into Tangent. Inspect highlights against a moving strip and a backlight.
5. **Read the Marschner paths.** [Hair scattering reference, figure 6](https://www.cs.cornell.edu/~srm/publications/SG06-hair-lr.pdf)
   and [Epic's Hair inputs](https://dev.epicgames.com/documentation/unreal-engine/shading-models-in-unreal-engine?application_version=5.7).
   **R** reflects off the fiber surface: check the main glint and roughness.
   **TT** passes through the fiber: check tinted light on backlit edges.
   **TRT** enters, reflects internally and exits: look for a shifted, colored
   secondary glint. These describe transport, not three independent UE sliders.
   Tune pigment, roughness, specular and scatter under fixed light. Do not paint
   stripes into color or add emissive rims.
6. **Niagara only where needed.** In Groom Asset > Physics, enable simulation
   on free lengths only. Compare Angular Spring for short locks with Cosserat Rod
   for a longer tie. Keep roots pinned, constrain stretch, taper bend resistance
   toward tips, then damp rebound. Fit physics bodies at skull, neck and shoulders.
   Check the tie against the pack on a sharp stop. Increase substeps for fast
   motion, iterations for constraint error; change one per comparison. Do not
   simulate brows to solve a bind problem. Keep a matching non-simulated mesh
   or card LOD, never both grooms visible. [Hair physics](https://dev.epicgames.com/documentation/unreal-engine/hair-physics-in-unreal-engine-overview?application_version=5.7)
   and [Niagara solver fields](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/HairSolverSettings?application_version=5.7).

## Armor and workwear

Use one **Surface / Opaque / Default Lit** parent per compatible material family.
Enable Use Material Attributes. Wire `Material Attribute Layers -> Material
Attributes`. In each Material Layer use `Set Material Attributes`; in each
Material Layer Blend feed Bottom and Top into `BlendMaterialAttributes` with
the mask as Alpha. Expose parameters in the instance's Layer Parameters stack.
This mixes surface properties; it does not create thickness. Keep skin, eyes, strands
and transparent lenses out of this stack. [Epic: Material Layers](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-layers-in-unreal-engine?application_version=5.7).

**Texture contract.** Color is sRGB. Normals are tangent-space DX, sampled as
Normal. All control maps are linear, with mipmaps. UV0 holds unique bakes;
use a verified second UV set or scaled local UVs for tiling. Set weave pitch
from a known seam length, not a shared tiling number across differently unwrapped
garments. Never world-project fine yarn onto a moving actor.

| Build bottom to top | Nodes and checks |
|---|---|
| 1. Ground layer | `ML_Base`: sample Base, Normal and packed R AO / G Roughness / B Metallic. Bare steel = 1 metallic; cloth, ceramic, rubber, dry rust and paint = 0. Only expose metal under a coating if the part is actually metal. |
| 2. Dye or coating | `ML_Finish`: linear RGBA mask = main fabric / trim / webbing / protected insignia. Normalize RGB by `Max(1, R+G+B)`. Mix the three dye parameters by those weights; fill unused weight with white. Lerp from that tint to white by A, multiply the undyed color. Keep thread value and patch contrast. For a hard shell use opaque paint with its own roughness, not colored bare steel. |
| 3. Contact wear | `MLB_Coat`: `wear = Saturate(Convexity * Contact * Breakup * WearAmount)`. Blend finish over base with `PaintCoverage * (1 - wear)`. Use contact paint at buckles, edges and knees. On nylon, reveal faded fibers and polish, not metal. Never make every bevel silver. |
| 4. Deposits | `ML_Dust` over the result: `Saturate(Concavity * DustMask * Noise)`. Bias seams and boot welts, push roughness up, keep the layer dielectric. Separate damp hems with a broad stain mask and a small roughness reduction. Do not use inverted AO as a universal dirt pass. |
| 5. Micro finish | After blending, `Get Material Attributes -> BlendAngleCorrectedNormals -> Set Material Attributes` for the final normal. Apply weave once, scratches along the actual rub and a small signed roughness delta. Fade micro detail before it sparkles on the cards. |

**Anisotropy.** On brushed fittings only, use an RG direction map in linear
space. Remap to -1..1, normalize nonzero vectors, append Z=0 in the tangent
basis and supply a valid U-axis fallback. If the material expects world space,
transform the vector once. Feed Tangent and a masked Anisotropy trial of 0.3.
Rotate the fitting 90 degrees under a strip; the highlight must rotate with it.
Check mirrored UVs and the isotropic fallback at zero. Keep painted surfaces
and grime out of the brushed mask. [5.7 input ranges and platform limitations](https://dev.epicgames.com/documentation/unreal-engine/material-inputs-in-unreal-engine?application_version=5.7).

## Chaos Cloth

**First test: one coat tail.** Keep the carrier, rigid plates, fasteners,
gloves and pack on the rig. A cloth material does not enable simulation.
Use the [Panel Cloth Editor workflow](https://dev.epicgames.com/documentation/en-us/unreal-engine/panel-cloth-editor-overview?application_version=5.7)
in a separate study. Do not apply a second clothing simulation to the same section.

1. **Build the Dataflow asset.** Import a low-resolution, evenly spaced,
   single-surface simulation panel and the dressed render geometry. Check
   dimensions, outward normals, seam pairs and rest clearance. Remove doubled
   thickness and hardware from the solver. Transfer weights from the matching
   skeletal mesh. Use the graph's default render mapping for one simple panel.
   For overlaps, pair each render selection with its own sim faces in
   [ProxyDeformer](https://dev.epicgames.com/documentation/en-us/unreal-engine/node-reference/Dataflow/ProxyDeformer?application_version=5.7).
   A missing selection can leave a region skinned; inspect a pulled hem before
   tuning physics. Finish the graph at the cloth asset terminal, assign the
   asset to a Chaos Cloth Component following the skinned body and hide only
   the duplicated garment section.
2. **Paint movement in cm.** For each named weight map check the actual Low
   and High endpoints. Trial Max Distance: 0 at waistband and stitched anchors,
   grade across several edge loops through 0.5-1.5 at the hip, 3-5 at a free
   tail. Visualize these constraints on the sim mesh. A pinned row must not
   saw through a pouch during a crouch.
3. **Shape the backstop.** Max Distance bounds travel around the animated
   point. Backstop Radius defines a local exclusion sphere; Backstop Distance
   offsets its boundary relative to the skinned point along the normal.
   Start a patch with distance 0 and radius 1 cm. Visualize the spheres behind
   the cloth; move the boundary slightly inward to allow compression. Verify
   sign on the actual asset before propagating. Ramp influence out at the
   loose hem. A backstop is not a substitute for thigh collision or a reason
   to push a whole coat outward. [Epic's constraint definitions](https://dev.epicgames.com/documentation/en-us/unreal-engine/clothing-tool-in-unreal-engine?application_version=5.7).
4. **Fit collisions.** Use [SetPhysicsAsset](https://dev.epicgames.com/documentation/en-us/unreal-engine/node-reference/Dataflow/SetPhysicsAsset?application_version=5.7)
   with simple pelvis, torso, thigh and arm bodies. Add a fitted proxy only
   where worn hard gear meets fabric. Inspect the combined body radius and
   collision thickness at rest and flexion. Reduce excess padding before
   increasing stiffness. Test sliding with low friction first. Use CCD only
   for observed fast-motion tunneling. [Collision settings](https://dev.epicgames.com/documentation/en-us/unreal-engine/node-reference/Dataflow/SimulationCollisionConfig?application_version=5.7).
5. **Separate garment layers.** Prefer a skinned shirt beneath one simulated
   coat. If both must move, put interacting panels in the same cloth simulation.
   Do not assume independent components collide. Enable self-collision and
   build `SelfCollisionLayers` using `SelectionsToIntMap` on **SimFace**
   selections: lining 0, shell 1, flap 2; -1 for ordinary unordered collision.
   Higher numbers sit outward along the face normal. Start clear of intersections.
   Self-collision thickness is per side: 0.2 cm each requires about 0.4 cm
   between comparable panels. Check winding before using expensive untangling.
   UE 5.7 deprecates the old kinematic collider here in favor of skinned triangle
   mesh Physics Asset bodies. [Self-collision and layer order](https://dev.epicgames.com/documentation/en-us/unreal-engine/node-reference/Dataflow/SimulationSelfCollisionConfig?application_version=5.7).
6. **Tune in order.** Set mass and stretch resistance first, then shear, bend
   and damping. Let woven cloth resist pull along the yarn more than bias shear.
   Use stiffer bending at reinforced seams than at free hems. Add [long-range
   attachments](https://dev.epicgames.com/documentation/en-us/unreal-engine/node-reference/Dataflow/SimulationLongRangeAttachmentConfig?application_version=5.7)
   only for stretch that persists. Increase [solver substeps](https://dev.epicgames.com/documentation/en-us/unreal-engine/node-reference/Dataflow/SimulationSolverConfig?application_version=5.7)
   for fast collision samples and iterations for constraint convergence. Compare
   at 30 and 60 fps; stop increasing cost once the same motion passes.

## External authoring handoff

The current models are prototype references for slot compatibility and scale,
not an approved likeness or finish. Before commissioning a roster, compare one
original, fully dressed operator against the same fitting camera and field light.

1. Supply the rest pose, scale reference, UV and slot manifest, cap or headset,
   one blink and one shoulder turn. Ask for an early neutral-light turntable
   without grading so the artist can fix the silhouette before texturing.
2. Request editable source, separated texture channels with color-space and
   packing notes, groom guides and widths, cloth masks, a skinned fallback and
   a provenance record for any third-party component. No baked key lights.
3. Reimport into an isolated test folder. Compare the same identity at card
   size, in profile and in motion. Resolve the hairline, lip closure, eye
   contact and fabric-to-neck transition before expanding to another identity.
   A polished external render is not evidence of the in-engine result.

## Sign-off

- **Portrait:** compare all 25 cards at display size with their selected face.
  Preserve brow, cheek and jaw separation on every complexion. Check iris drift,
  eyelid closure and groom clearance in profile. Do not infer motion from stills.
- **Dress:** capture Patrol, Worker and Scout front, side, back and looking down.
  Scrub idle, turn, reach, crouch, stride and stop where clips exist. Use a pose
  fixture for missing clips. Check collar/cuff gaps, plate contact, hem inversion
  and shadow separation with and without the pack.
- **Performance:** record material sampler counts, shader cost, groom and cloth
  timings with the lead's fixed camera and crowd size. Compare simulation off/on,
  near/far LOD changes and reset after relocation. Keep a skinned fallback.
  Record source checks, editor captures and packaged tests separately. This
  document does not certify a new asset, simulation or rendering configuration.
