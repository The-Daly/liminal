# Liminal Dominion | UE 5.7 character production blueprint

**Decision:** ship a curated roster, not a face editor. Give artists asymmetric sculpt
controls and save the approved result as a preset. A player picks a portrait. Start
with **Evan Calder** (`calder`, Patrol), then prove the process on Tobi Okoro
(Worker) and Mae Sorel (Scout) before producing the remaining 22. These are original
characters; use stylized realism as the art direction, not another game's meshes.

| Read in order | Deliverable |
| --- | --- |
| [01. Form and rig](CHARACTER_FORM_AND_RIG.md) | Sculpt, retopology, UV/UDIM targets, morphs, joints, deformation, animation and retargeting |
| [02. Surfaces](CHARACTER_SURFACES.md) | Skin and armor graphs, eye stack, groom bindings, cloth maps and simulation |
| 03. Assembly and review (below) | Preset contract, rendering profiles, tests and production handoff |

## What the project actually has

- [Roster](../../scripts/operator_roster.py): 25 keys, **three** source bodies,
  four face shapes per rig, nine static hair meshes in total. These are presets,
  not 25 high-poly scans. [Fitting](../../Content/Python/ld_operator_view.py) and
  [inventory](../../Content/Python/ld_kit_portrait.py) are editor play code.
- [Face builder](../../scripts/unreal_expedition_cast.py): `SSP_LD_Skin` Burley
  profile with two roughness lobes; face UV0 albedo multiplied by linear complexion
  x 2 and Tone. UV0 x 8 drives a pore normal and roughness + 0.05. The current iris
  material and hair meshes are **not** the production Eye model or simulated strands.
- [Project](../../LiminalDominion.uproject) enables editor Python, not a packaged
  runtime character system. No production Control Rig, strand groom, cloth,
  MetaHuman binding or replacement sculpt is implied by this design.

## External artist brief

Build **one** clothed, original Patrol operator in a separate UE 5.7 project.
Use [MetaHuman Creator in Unreal](https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-creator-in-unreal-engine?application_version=5.7)
for a human baseline. Prefer [UE Optimized assembly](https://dev.epicgames.com/documentation/en-us/metahuman/assembly?application_version=5.7)
on High for the first real-time test. Fit clothing and equipment in Blender to
the approved body. Preserve the native face rig, groom binding and source assets;
a flattened static FBX cannot replace that assembly. Include a card fallback.

Deliver the editable project and clothed Blueprint with dependencies, source
clothing, texture channels, plugin list, skeleton/rest-pose notes and usage rights.
Provide a neutral turntable, blink, shoulder raise and one rifle-ready animation.
First migrate to an isolated pilot project, retarget the **body**, keep the facial
driver intact, then test under the actual office lighting. Do not overwrite
`SK_LD_Patrol`. Bind the successful pilot to `calder` through an adapter; the
current single-mesh fitting code is not a drop-in MetaHuman Blueprint loader.

## Build one vertical slice

1. **Lock identity and scale.** Capture the current front, profile, back, and
   weapon-ready pose. Keep the same neutral expression, focal length, exposure,
   scene scale (1 Unreal unit = 1 cm), foot plane and reference skeleton for each
   revision. Work in a separate `/Game/Characters/Pilot/` folder. Do not reimport
   experimental topology over shared crew meshes.
2. **Publish the neutral cage first.** Complete the form guide. Freeze vertex order,
   UV seams, tangent basis, bind pose, joint names and slot order. Archive the source
   sculpt, cage, high/low bakes, export settings and a topology version together.
   On a topology change invalidate morph deltas, skin weights, masks, groom bindings
   and cloth transfer; revalidate before replacing an approved asset.
3. **Separate identity from motion.** Author identity once in neutral space.
   Apply per-side sculpt offsets in reference space, then animation and expression
   curves, IK and pose correctives. Evaluate secondary simulation after the pose.
   Drive each displacement with one owner; do not scale the jaw joint and bake
   the same width into a morph. For changed limb lengths recompute IK goals, grips,
   cloth colliders and attachments. Never derive combat reach or damage from the portrait.
4. **Bind and dress.** Use a body leader for rigidly matching skeletal parts; use
   Copy Pose plus local evaluation on parts with extra simulated joints. Attach
   equipment by named sockets, mask only fully covered body regions, and restore them
   on unequip. Bind hair to the final head. Calibrate dry skin, eye wetline and fabric
   under neutral light before applying the office grade. Follow the surface guide for
   pin-level graphs. Keep identity tint separate from shared dirt and wetness.
5. **Publish a versioned preset.** A future `PDA_LD_Operator` holds stable key,
   schema version, body/head soft references, compatible skeleton and topology revision,
   approved morph and joint channels, eye and hair variants, groom binding plus
   card fallback, tints, material instances, outfit compatibility and portrait.
   Save the **key**, not an array index or current slider buffer. Keep an alias map
   for retired keys. Faction, loadout, inventory and health stay outside the preset.
6. **Assemble off camera.** Stream only the selected body, gear and hair; show
   static cards for the other 24. Cancel stale loads when the selection changes.
   Validate compatibility, clear old morphs and dynamic material overrides, apply
   the preset, wait for LOD and temporal history to settle, then swap the visible
   actor. Cancel restores the original. Confirm persists once. Reuse these same
   inputs in the bag preview and world representation.
7. **Publish evidence.** Render cards from the fitted actor, not unrelated concept
   portraits. Check them at tile size as well as 1:1. The current capture path is
   [PIE render targets](../../scripts/unreal_roster_cards.py) followed by
   [texture import](../../scripts/unreal_import_cards.py). Keep grayscale swatches
   in a test capture to detect double gamma; never brighten skin textures to fix a UI bug.

## Renderer setup

In **Edit > Project Settings > Engine > Rendering**, compare against
[DefaultEngine.ini](../../Config/DefaultEngine.ini). These are starting profiles,
not measured performance or a change to every player's settings.

| Control | Fitting / asset inspection | Level 0 gameplay |
| --- | --- | --- |
| RHI / deformation | Windows DX12, SM6, Compute Skin Cache on. Verify Groom, Alembic Groom Importer, Niagara, Control Rig and Chaos Cloth tools in the pilot project. | Keep the project's DX12/SM6 and Skin Cache. Test the strand-free fallback separately on Metal. |
| Global illumination / reflections | Lumen / Lumen, Epic; fixed manual exposure, neutral key, broad fill, narrow rim. Repeat under one actual overhead troffer. | Start High / High; profile the office. Leave mesh distance fields enabled. Do not assume hardware RT from project support alone. |
| Shadows | Virtual Shadow Maps, Epic, shadows on key; inspect hairline, nose and collar. | VSM High. Inspect cached pages and shadow casters on moving cloth. Fit animated bounds; shrinking them too far clips shadows. |
| Anti-aliasing | TSR at 100% screen percentage for truth frames, no motion blur or DOF. Capture a moving turn as well. | Start TSR High at 75% internal linear resolution, compare 100% and native TAA. Inspect reprojection, velocity, eyelashes and silhouette crawl before adding sharpening. |
| Materials | Keep project Substrate on. Test profile, Eye and Hair paths in the target build before replacing existing materials. | Keep a simple opaque cloth and card path; test actual scalability overrides. No global bloom or exposure changes to rescue a single face. |

Epic references: [Lumen quality tiers](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-performance-guide-for-unreal-engine?application_version=5.7),
[VSM cache diagnostics](https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-shadow-maps-in-unreal-engine?application_version=5.7),
[TSR diagnostics](https://dev.epicgames.com/documentation/en-us/unreal-engine/temporal-super-resolution-in-unreal-engine?application_version=5.7)
and [modular character tradeoffs](https://dev.epicgames.com/documentation/en-us/unreal-engine/working-with-modular-characters-in-unreal-engine?application_version=5.7).

## Review gates

| Test | Accept only when |
| --- | --- |
| Neutral, fluorescent, strong backlight | Same identity and skin tone; pores do not swim, eyes track together, eyelids close, ear scatter doesn't glow in shadow. |
| Three builds, tallest/shortest, combined facial extremes | No open neck, skin through armor, lash intersections or visible UV shear. Check cheeks while blinking and smiling, not only neutral morphs. |
| Sprint, crouch, reload, look down, 180-degree turn and teleport | Feet plant, wrists do not collapse, gear clears straps, motion settles without cloth or hair explosions. |
| Distance ramp and swaps | Test 0.6, 2, 6, 15 and 30 m; synchronize head/body LODs, transition strands to cards, disable small simulations first. No exposed scalp or disappearing silhouettes. |
| Runtime | Compare empty scene, one hero and five dressed actors on the same path. Record GPU, game/render threads, VRAM and 1% lows with Unreal Insights, stat unit and ProfileGPU. At 60 fps budget 16.67 ms for the **entire** frame, not just the character. |
| Persistence | Preview all 25, cancel, confirm, reopen, inspect inventory, load an older save and check gear. Run the editor drill below; repeat after porting to runtime Blueprints/C++ in a packaged Windows build. |

From the repo root with UE 5.7 installed:

```powershell
py -3 -m unittest discover -s tests -p test_operator_roster.py
.\scripts\run_v01_smoke_check.ps1 -Traces -WithAudio
```

The drill checks the **current** roster and interactions. It cannot approve a sculpt,
verify strand physics or certify the future packaging path. Store future approvals
with the preset key, topology revision, engine version, RHI, settings and comparison frames.
