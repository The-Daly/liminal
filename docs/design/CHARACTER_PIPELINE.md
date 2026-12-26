# Patrol | operator and NPC fitting lab

The operator and the NPC use the same fitted body, not separate skinning pipelines. First establish the clothed silhouette. Then verify the mask, carrier, pack and movement against it. A sleeve, pocket or strap is **not** protection. This lab is separate from the [live Level 1 crew](../technical/EXPEDITION_MODELS.md) and never grants an inventory item combat effects.

![One Patrol sample from three directions, captured in Unreal PIE](PATROL_FITTING.png)

## Inspect the build

In Windows UE 5.7 open **Content > Expedition > CharacterLab > SK_LD_PatrolProof**. Inspect Skeleton Tree, then Morph Target Preview > `elbow_fold_r`. This is one joined preview, not a playable pawn. It is intentionally not spawned on normal Play.

With the editor closed, at the repository root:

~~~powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\run_character_lab.ps1
~~~

This runs the character tests and starts a dedicated rendered editor. The runner verifies the saved assets and material flags, enters PIE with a disposable profile, applies the elbow morph, checks three head transforms and captures three views in `Saved/Screenshots/WindowsEditor`. It does not save any level changes. Compare to these review frames; an automatic pass checks execution and capture, not artistic quality.

![Anatomy proxies, blue, separate from the gear in the two dressed views](PATROL_REGIONS.png)

![Extended front at left, standard front in center, partial side and back at right](PATROL_GEAR.png)

In the gear view amber outlines mark backing panels, red outlines show the other fitted pieces. These are **separate authored guides**, not a surface-distance measurement or automatic derivation from triangles. Use the [annotated design plate](CHARACTER_COVERAGE.svg) for the intended relationships.

## Production handoff

| Stage | Deliverable now | Acceptance before replacing the field crew |
|---|---|---|
| Body and garments | Clothed foundation, coat, sleeves, trousers, gloves and boots in a Patrol stance. | [Sculpt and garment brief](CHARACTER_ART_PIPELINE.md): original adult anatomy in relaxed A pose, asymmetry, fitted patterns, gravity and compression folds. Retopologize and check joints before locking seams. |
| Materials | 17 field materials with skeletal and morph support. | Bake the 4K skin and fabric sets, separate subsurface mask, inspect under neutral and station lighting, test mip and LOD transitions. Current finishes are not scanned skin or finished textiles. |
| Rig | 37 bones, including eight twist helpers, five gear anchors, jaw and two eye pivots. One manually previewed elbow corrective. | [Animation specification](../technical/CHARACTER_ANIMATION.md): add digit, foot and facial controls, drive corrective blends and twist distribution, test gaze, expressions, dialogue, masked speech and contact poses. The current helpers are not a working facial rig. |
| Equipment | Separate Blender head assembly, webbing, collar, apron and radio pack. One combined UE skeletal asset. | Split interchangeable slots, test matching bind transforms, seam normals and body hiding. Review straps and fitted accessories through crouch, walk, reach and turn. Author constrained secondary motion. Generated Physics Asset is a starting point, not cloth simulation or damage geometry. |
| Coverage | 22 rest-pose region labels, 13 independent equipment IDs including two mutually exclusive front cuts. | Fit to animated bones, compare each rig in all poses and LODs, confirm collision against visible coverage, and review gameplay rules before enabling damage. |
| Variants | One heavy Patrol sample. The live roster still uses three static kits. | Fit a lighter field worker and scout over the same base. Keep player choices small and NPC presets locked. Do not scale bones to force gear compatibility. |

## How the fitting tests work

- [Region shapes](../../scripts/character_regions.py) are unions of ellipsoids. A detailed label takes priority within an overlap. Crown, nape, ears, eyes and jaws share the head pool. Shoulder reports to its arm; throat, neck, armpit and upper back to thorax; lower back, groin and buttocks to stomach. Left and right arms and legs are independent.
- [Gear shapes](../../scripts/character_coverage.py) are closed prisms with shaped outlines. Side pieces do not fill the entire flank. The backing, front, back, two sides, collar, apron, helmet and visor can each be absent. A debug segment uses local metres, facing -X, wearer left +Y, feet at Z=0. Unreal receives centimetres.
- [Resolver](../../scripts/character_lab.py) merges entries by fraction along the segment. A panel behind the first region cannot protect it retroactively. Crossing a layer reduces the remaining fixture points. A stopped rigid contact transfers zero, a stopped flexible contact transfers a fraction. One segment cannot debit the same pool twice. These are synthetic test tokens, not ammunition data, a physical simulation or production balance.
- [Health](../../scripts/character_health.py) tracks seven independent pools. Bleeding, fracture, blacked limbs, handling and movement are snapshots; there is no timer, treatment, death or persistence here. Friendly or squad events do nothing. This does not change hard loss, NPC immunity or the existing Stalker encounter.

Run `py -3 scripts/character_lab.py` for four otherwise identical fixtures. Expected local points lost: bare 20, backing 4, backing plus short insert 4, backing plus extended insert 0. The lower test contour distinguishes the two front cuts. For a quick check without an editor: `py -3 -m unittest discover -s tests -p 'test_character*.py'`.

## Rebuild for authors

Use [the project's Blender wheel setup](../technical/EXPEDITION_MODELS.md#rebuild-only-for-source-changes) in Python 3.13 outside Unreal. Use `py -3.13 scripts/character_rig.py` for the editable `Saved/Models/LD_Patrol.blend` and FBX only. Toggle the coverage collection in Blender; hide the standard front before showing the extended option. The layered source precedes the export-only join and corrective. The export checks normalized weights, moves the glove with the forearm and checks return to rest.

To regenerate the checked-in assets, add `-Rebuild` to the PowerShell command above. This **overwrites** the Patrol sample and saves usage flags on its shared materials. Keep hand edits separate. The legacy FBX factory is selected only for that process. UE can report that it reconstructed the Blender bind pose; the runner checks the result after a separate editor launch, not just the importer's return code. Verify rest pose, junctions and motion manually before production. Never check in Saved, local tools or intermediate exports.
