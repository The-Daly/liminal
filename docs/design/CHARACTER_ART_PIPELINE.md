# Character art pipeline | Service Halls character lab

**Design brief, not a delivery report.** These are proposed art targets for an isolated
UE5 lab. No sculpt, garment, rig, animation, armor behavior or performance result is
claimed. The [expedition models](../technical/EXPEDITION_MODELS.md) remain static
crew kits; the [live vest](WEAPON_PRESENTATION.md) is inventory only. Do not replace
the expedition map, meshes, saves, viewmodel, roster or gameplay data with lab work.

**First approval unit:** one adult operator who still looks like the same person
with every layer removed. Build one fitted garment set, one detachable heavy kit,
one uncovered speaking head and one fitted mask before multiplying variants. The
heavy silhouette should come from equipment over a person, not an inflated torso.
Use the supplied references for layer relationships, stance, mass and variation.
Create original faces, patterns, hardware, insignia and surface marks.

## 1. Establish the fit master

Work at real scale. Record centimeters in the lab fit sheet, convert once at the
DCC boundary, and verify a 100 cm gauge on import. In engine: +X forward, +Y
right, +Z up; barefoot sole plane at Z=0, root between feet, unit scale. Save a
relaxed A-pose with arms 35 degrees off the torso, slight elbow and knee flexion,
open fingers, relaxed jaw and eyes forward. Never fit to a dramatic posed sculpt.

| Fit deliverable | Lead check |
|---|---|
| Body blockout | Start the first study near 178 cm barefoot. Record height, shoulder breadth, chest, waist, hip, inseam, arm reach, wrist, neck and head circumference per fit. These are lab measurements, not canonical preset values. |
| Landmark sheet | Mark ear canal, jaw hinge, clavicle ends, sternum, lower ribs, iliac crests, elbows, wrist bones, knee centers and ankles. Overlay front, side and back on the same ground line. |
| Fit families | Make independent graded masters for `baseline_frame_a` and `baseline_frame_b`. Preserve joint names and interface definitions. Do not derive one by scaling the other or infer gender from a frame ID. |
| Registration | Publish the body, collision avatar, skeleton rest pose, measurement sheet and seam vertex sets as one version. A changed shoulder or jaw invalidates dependent fits until rechecked. |

Use the [six existing appearance records](../../data/seed/character_appearance.seed.json)
as read-only casting references. Preserve appearance IDs, faction, frame, head,
hair, headwear, outfit, voice and `usable_by`. Lab combinations are fit tests, not
new player permissions, starter gear or faction changes.

## 2. Sculpt in digital clay

1. **Primary mass, ZBrush-style.** Start with a low-resolution continuous volume.
   Block skull, rib cage, pelvis and limb axes with Move and Clay Buildup. Establish
   rib-to-pelvis tilt, weight over the feet, hand proportions and the negative
   spaces at the neck and armpits. Review as a black silhouette at 160 px height.
   Use remeshing only before the subdivision and projection master is established.
2. **Anatomy.** Build clavicle into shoulder, deltoid over upper arm, scapula
   sliding under the back, and the forearm twist from elbow to thumb. Resolve
   knees, ankle bones, tendons and heel pads. Lay fat pads and relaxed skin back
   over the structures. The resting abdomen must compress when seated; no etched
   muscle lines or permanent load-bearing shrug. Keep an unarmored comparison.
3. **Face and hands.** Seat eyeballs before sculpting lids. Match lid thickness,
   tear rim, cheek volume, lip closure and jaw arc. Separate the eye, teeth and
   tongue from facial skin. Resolve thumb web, nail beds, knuckles and palm pads
   before gloves. Test a blink and fist on a proxy before committing fine detail.
4. **Subdivision and identity.** Retopologize the approved blockout, subdivide and
   project in isolated regions, checking lips, eyelids and finger gaps after each
   pass. Working ceilings: 8-16 million points for the head and 12-24 million for
   the body, split into subtools as needed, never runtime geometry. Keep symmetric
   construction underneath a separate asymmetry layer. Offset brow height, cheek
   fullness, ear angle and one lip corner subtly; preserve socket and seam loops.
5. **Surface.** Separate primary form, folds, scars and pore layers. Place directional
   pores across nose and cheek, finer grain around lids, and different palm and
   neck grain. Interrupt repetition by region. Carry larger folds in the sculpt;
   reserve frequency above the unique bake for a tiled detail normal. Inspect at
   grazing light and at speaking distance. Reject stamped pores, dark pore dots in
   albedo or expression creases permanently sculpted into the neutral face.

Archive the layered clay, clean subdivision base, projection cages and neutral
turntable. Retain an editable pre-asymmetry version for the next identity.

## 3. Cut clothing before fitting equipment

Use a Marvelous Designer-style **2D pattern to draped garment** workflow. Sew a
base shirt, field jacket and trousers on the registered avatar. Keep front/back,
yoke, articulated two-piece sleeve, underarm gusset, collar, cuff, waistband,
seat, knee darts, pocket bags and flaps as named pattern pieces. Record grain,
seam pairs, ease, fabric sample and size grade. Warp should follow the load path;
do not stretch a printed weave to disguise a poor cut.

| Pass | Starting target | Approval evidence |
|---|---|---|
| Drape | 20 mm particle spacing; fit from inner to outer layer | Balanced shoulder seam, straight center front, room for breathing, elbows and seat. |
| Motion fit | 10 mm; simulate reach, squat, step and return to neutral | Review strain overlay. Move darts or add ease at persistent hot spots; do not solve by shrinking anatomy. |
| Final folds | 5 mm on visible panels, 3 mm only on close cuffs/collar | Tension radiates from seams and straps; compression stacks inside elbows and behind knees. No identical noise across stiff canvas and soft knit. |

Validate fabric presets on a hanging strip, folded strip and bias pull before the
full solve. Save the patterns and both **unloaded** and **kit-compressed** drapes.
Transfer the difference to a fitted garment shape, not a permanent armor shadow.
Build thickness at openings, turned hems, piping and strap edges. Bake stitch
relief and small wrinkles; model seams only where they interrupt the silhouette.
Preserve pattern UV direction through retopology. A clean baked fallback must fit
without runtime simulation.

## 4. Build weight and modularity

Fit outward: body, base garment, padded carrier, rigid shells, webbing, pouches,
pack, headgear and mask. A strap must terminate at a buckle, stitched return or
anchor. Trace each load to shoulder or pelvis. Show padding compressed at the
strap, cloth bulging beside it, and loaded pouches hanging below their attachment.
Keep rigid pieces rigid. Let the wearer compensate through posture, not longer
arms or a stretched spine. Compare empty and loaded poses side by side.

| Interface | Contract for the lab |
|---|---|
| Head, neck, hands, feet | Match boundary vertex position, order, normals, tangents and weights at each shared LOD. Include a covered overlap under collar, cuff and boot. Keep one reference seam per frame. |
| Garments | Author coverage sections and a reversible body-hide map per outfit. Only hide fully covered surfaces. Removing a layer restores the correct sections and uncompressed fit in the same preview step. |
| Carrier and armor | Keep front, rear, left, right and helmet shells independently selectable. Give each a stable piece ID, rest transform, attachment, thickness, visible edge, coverage proxy and allowed frame/garment list. Keep straps on the soft carrier. |
| Headgear | Capture hair compression, ear clearance, mask bridge and cheek seals. Keep lenses off eyelashes through a blink. A mask hides covered facial regions, not the entire head. |
| Accessories | Record parent joint or socket, local transform, mass class, rest hang, motion limit and exclusion group. Give each rigid item one parent. Use short secondary chains only for free ends. |

Inspect fit in sectional views. Target 2-5 mm clearance where hard shells pass over
cloth in neutral; deliberate contact belongs on pads. A loaded pouch can lag and
settle on a stop; a rigid plate cannot ripple or drift. In a lab drop-and-stop
clip, require free gear to settle without repeated body penetration or jitter.
Record the mass assumption and center of mass on each proxy for technical review.
These are visual fit studies, not protection ratings.

**Damage visualization contract:** bind each removable piece to a separate
lab condition channel by stable ID, independent of the underlying body-region
channel. Show front/rear/side proxies in false color over the anatomy. A gap
remains a gap; neither straps nor a garment silhouette count as hard coverage.
Preview intact, worn, failed and absent states with manual sliders. Removing
one shell removes only its proxy and local wear; the carrier and body state
remain. Reset and swap LODs without transferring wear to the opposite side.
Do not infer health, penetration, protection values or hit rules from art masks.

## 5. Retopology, skinning and facial motion

**Retopology.** Draw low-resolution quads over approved forms, not the raw
simulation triangles. Run closed rings around mouth and lids, branch around the
nostril and cheek, and move poles off the lip corners and major folds. Provide
compression and extension loops either side of elbows, knees, wrists and finger
joints. Follow the shoulder into the chest and scapula, not a straight sleeve
cut. Spend silhouette triangles on fingertips, nose, ears, collars and plate
edges before recessed surfaces. Freeze head vertex IDs before sculpting shapes.

**Bake.** Split islands on hard edges, align fabric grain and keep unique UVs for
faces, scars and wear. Use at least 16 px dilation at 4K, 8 px at 2K. Bake by
matching named high/low pairs with separate cages for nearby layers. Inspect
nostrils, lashes, webbing and pocket flaps for cross-projection. Lock the final
triangulation and tangent basis before baking tangent-space normals. Compare a
rotating light on high and low versions; reject inverted channels or seam flashes.

**Skinning.** Bind the neutral low mesh to one versioned hierarchy per fit, with
consistent bone names across frames. Normalize weights; start at four influences
per vertex, allow eight only on reviewed LOD0 face/shoulder vertices. Transfer
from the body to cloth, then repaint hems, gussets, straps and padding. Never
transfer skin weights through a rigid plate. Distribute forearm twist; sculpt
pose-space correctives for raised clavicles, crossed arms, hip flexion and deep
knee bends. Test left and right independently, then in combined motion. Review
with and without body hiding so a missing surface cannot conceal a bad fit.

**Face.** Use eye aim and jaw joints plus independent left/right shapes for blink,
squint, brow lift/lower, cheek lift, lip corner pull/depress and lip seal. Add
pucker, funnel, wide vowels and lower-lip contact. Author correctives for blink
with upward gaze, smile with jaw open and seal during speech. Do not double-apply
jaw travel in shapes. Drive wrinkle masks from expressions, fading to neutral.
Review a silent gaze shift, unilateral blink, full blink, breath and the line
"Pack my blue field map. We move at five." Check lip closure, teeth clearance
and gaze first bare, then masked. The rigid mask follows the head, not the lips;
keep the performance legible in eyes and brow. Restore the speaking face on removal.

## 6. Skin and material library

Author separate **4096 x 4096 face/neck and body/hands** texture sets. Match neck
and wrist color, normal strength and scattering across the shared edge. Judge
under neutral diffuse light before the yellow-green Service Halls pass.

| Output | Authoring and review |
|---|---|
| Albedo, BC7 sRGB | Remove cast shadows, highlights and AO. Build pigment, local flush, undertone and subtle mottling in separate layers. Check ears, lips, palms and nail beds independently. |
| Normal, BC5 linear | Bake planes, folds and medium grain. Blend a separate tiling pore normal by region; fade before it sparkles at distance. Do not add pore displacement a second time. |
| Masks, BC7 linear | R: local AO, G: perceptual roughness, B: metallic, A: regional detail weight. Skin metallic is zero. Keep nose and forehead less rough than dry cheeks; break up uniform highlights. |
| Thickness, BC4 linear | Per-set 2K mask for the skin subsurface scattering (SSS) profile. Inspect backlit ear rims, nose and fingers. Reduce excessive transmission over bone; keep pores visible in specular light. Exclude eyes, teeth, hair and equipment. |

Develop at least three independently painted complexions with distinct undertones
on both fit masters. Vary pigment distribution, age detail, freckles, healed marks,
hairline and grooming independently of role. Do not tint a single light face down,
tie a complexion to a faction or change exposure per subject. Compare the same
expression in each complexion; check for chalky highlights, waxy shadows and
neck mismatch. Keep identity layers separate from dirt, sweat and temporary wear.

For gear, separate substrate, coating, repairs and accumulated dirt. Use curvature
as a starting mask only: polish grasped edges, fray loaded seams, dull dusty
horizontal cloth and expose metal only where paint has actually worn through.
Put removable contact dirt on the removable layer. A replaced panel must not
leave its outline in skin AO. Inspect clean, used and heavily repaired versions
under one light rig; they must retain the same material identities.

### Residency targets

Proposed Windows lab budget, not measured VRAM. One BC5 or BC7 map at 4K costs
approximately 16 MiB at the top mip, 21.33 MiB with a full mip chain (4/3).
BC4 is half that. Sum resident mips, not source file sizes. Count shared pages
once in captures; this planning table conservatively charges each operator.

| Allocation per close operator | Maps | Full chain MiB |
|---|---|---:|
| Face and body | 2 x 4K triplets: BC7 color, BC5 normal, BC7 masks | 128.00 |
| Skin thickness | 2 x 2K BC4 | 5.33 |
| Clothing and hard gear | 2 x 2K triplets, one atlas each | 32.00 |
| Eyes, hair, mask and accessories | 1 x 2K triplet | 16.00 |
| Shared microdetail | 1K BC5 + 1K BC7 | 2.67 |
| **Total / upper limit** | Additional unique masks must fit the remainder | **184 / 192** |

Four-person review: one full set plus three starting one mip lower is about
184 + 3 x 46 = **322 MiB**; target **336 MiB maximum** for character textures.
Track mesh buffers, morphs, cloth and render targets separately. Record peak and
settled residency on the same camera path after a cold load and after all swaps.
If over budget, remove duplicate atlases, reduce hidden-body residency and lower
distant accessory mips before sacrificing the visible speaking face.

## 7. Whole-character LOD targets

Use projected standing height in a 1080p frame as the review ruler. Counts cover
the entire visible heavy assembly including eyes, hair, mask, straps and gear.
These are proposed ceilings, not import settings for the live crew.

| LOD | Height | Triangles | Material sections | Preserve |
|---|---:|---:|---:|---|
| 0 | 800 px or more | 120,000 | 10 | Full face, hands, fitted cloth, layered gear |
| 1 | 400-799 px | 65,000 | 8 | Speech and blink, silhouette, collar and shoulder clearance |
| 2 | 180-399 px | 30,000 | 6 | Jaw, eyes, major folds, rigid shell boundaries; bake straps and small fittings |
| 3 | 80-179 px | 12,000 | 4 | Head turn, simplified hair, pack and role outline; no secondary cloth |
| 4 | Below 80 px | 4,000 | 2 | Opaque silhouette, faction value blocks and visible equipment state |

Reduce from approved topology with seam locks. Remap weights and supported
shapes, then replay the motion suite. Switch attached modules together with
10% hysteresis. Far composites must match equipped pieces; never merge separate
condition IDs into one damage state. Check slow approach and retreat in motion.
Fail on a visible seam opening, disappearing mask, one-frame exposed scalp or
more than two pixels of contour jump at a threshold in a matched static pose.

## 8. Reference acceptance scene

Build a separate non-startup review stage, not a room in the expedition. Use a
matte gray floor, meter grid, gray card and fixed exposure. Capture 2160p stills
and a 1080p real-time pass with identical camera marks. Save neutral soft light,
hard raking light and Service Halls fluorescent presets. Disable depth of field
and motion blur for inspection. Match framing across swaps; never resize an
operator to fake a silhouette difference.

| Reference view | Required comparison | Reject if |
|---|---|---|
| Anatomy and separate armor | Orthographic front, side and back clay on one baseline. Show uncovered fit master, garment, exploded carrier/shells and reassembled overlay. Toggle proxy colors and isolate each piece. | Armor follows painted body contours, has no return edge, floats, or covers an empty region in the proxy view. |
| Garment base | Same person without equipment, jacket open/closed, loaded/unloaded fold comparison. Turn 360 degrees in 12 seconds, then reach overhead, kneel, sit and recover. | Cloth retains phantom straps, stretches a checker grid across seams or shows skin through a closed panel. |
| Masked heavy operator | Full-body front three-quarter, rear three-quarter and eye-level 85 mm-equivalent portrait. Compare a 50 mm-equivalent full-body view before/after fitting. Walk, stop, turn head, blink and speak. | Heavy read depends on scaling anatomy, straps do not bear weight, eyes intersect the mask or the pack passes through shoulders. |
| Squad variation | Four adults at equal scale: heavy, field worker, route scout and archive specialist. Show both frames, three complexions and repeated common garments. Review silhouette, grayscale and final color at 5 and 15 m. | Roles differ only by tint, faces are clones, or the kit loses its identity under fluorescent light. |

Keep this a casting board, not a proposed cross-faction team. Use restrained
archive layers for M.E.G., repaired supply webbing for B.N.T.G. and lightweight
route tools for Clippers. Include one repeat of the same face in different
equipment to demonstrate that the person and kit vary independently.

### Sign-off gates

| Gate / owner | Evidence required before advancing |
|---|---|
| A / character lead | Fit sheets, landmark overlays, neutral clay and silhouette approved on both frames before pores or equipment. |
| B / garment and gear leads | Pattern sources, unloaded/loaded drapes, exploded assembly and contact sections. Every strap terminates; all supported swaps restore covered regions. |
| C / rigging and facial leads | Wireframe, weight audit, joint extremes, combined poses, speech and masked/unmasked playback. No visible cracks, rigid-shell bending, lip leaks on closed sounds or eyelid gaps in full blink. |
| D / look development | Named cages, map breakdowns, shared-edge close-ups, three complexions and clean/worn comparisons under all three lights without exposure changes. |
| E / technical art and art director | Four reference views, switch captures, triangle/section report and cold/warm residency captures. Record build ID, hardware, camera settings, defects, owner and retest result. |

Deliver versioned sculpt layers, patterns, fitted low meshes, skeleton and shape
revision, bake sources, texture recipes, per-fit compatibility manifest, LODs
and review evidence together. Record each gate as **pending** until a reviewer
signs the matching revision. Passing the lab authorizes an art review only;
live integration, gameplay rules and production readiness require separate approval.
