# Expedition models | Windows UE 5.7

Play uses the checked-in assets under `Content/Expedition`. No Blender or download is needed to play. Outside a run, close other panels and press **O** for fitting. E cycles kits, Q swaps portrait and full length, Left/Right rotate, Up/Down select a feature, J/K adjust it, O restores first person. Height, hair style and color, eye color and face marking are saved locally. The preview kit is not a playable pawn, loadout or faction selection.

See [captures](../design/EXPEDITION_GALLERY.md#operator-fitting), [appearance data](../../scripts/operator_appearance.py) and [runtime assembly](../../Content/Python/ld_operator_view.py). The presentation references were [Black Desert](https://cert-www.console.playblackdesert.com/GameInfo/Feature) and [MetaHuman Creator](https://dev.epicgames.com/documentation/metahuman/navigating-metahuman-creator-in-unreal-engine). Neither supplies this project's meshes or rig. The fitted parts are original, with simple head-following geometry rather than simulated groom strands.

## Asset ownership

| Mesh | Geometry | Presentation |
|---|---|---|
| SM_LD_ServicePistol | model_pistol.py | Camera-local Service Pistol exterior and fixed iron sights |
| SM_LD_FieldGlove | model_glove.py | Separate gloved hand, sleeve and field watch on the same pivot |
| SK_LD_Patrol, SK_LD_Worker, SK_LD_Scout | character_rig.py, crew_faces.py, crew_foundation.py, model_uniform.py, model_respirator.py, model_webbing.py | Three fitted, clothed rigs shared by 21 animated residents and the operator preview. Role-specific faces, posture, patches and faction colors. Separate collision proxies. |
| A_LD_*_Idle | character_motion.py | 30 Hz, 8/10/9 s respectively. Staggered starting phases and rates. Planted feet, weight shift, breathing, arm adjustments, gaze leads and blinks. |
| SM_LD_Locker, SM_LD_Crate, SM_LD_SupplyBox | model_service_props.py | 41 placements. A crate and adjacent case share a single cache. |
| SM_LD_Calibration, SM_LD_CalibrationHard, SM_LD_CalibrationSoft | model_range_form.py | Range mannequin with switchable layers. V resets its health and cycles protection. The shared resolver tests authored coverage shapes, not mesh triangles. |
| SM_LD_ServiceLadder, SM_LD_LoftLadder | model_ladders.py | 5.00 m service ladders at the gallery shafts and a 3.26 m loft ladder at the Clippers Route Wall. Each has a separate collision proxy. |
| SM_LD_Flicker | model_stalker.py | One moving silhouette over the 14 hidden attack-trace shapes. The threat model still controls its movement. |
| SM_LD_Hound, Clump, Duller, Smiler, Weaver, Mimic | model_hall_prowlers.py, model_hall_shadows.py, model_hall_lures.py | Movable meshes and separate trace-only cores in optional Service Halls aisles. |
| SM_LD_RationStand, RationCase, TagWater, TagSecurity, TagTrade, TagGeneral | model_supply_signs.py | Four stocked trolleys, 20 removable tags and the Turnstile plate. |

[Weapon presentation and terms](../design/WEAPON_PRESENTATION.md). The local UVs on moving gear sample the existing CC0 [surface library](../research/LEVEL1_ART_AUDIO.md). Slot names are an import contract. The builder fails if an assigned slot or model is missing.

## Crew and surface credits

The live crew use adapted [MakeHuman HM08 data](https://github.com/makehumancommunity/makehuman/tree/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data) and [system assets](https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html) (CC0). The builder fits the full HM08 body to each uniform's rest pose, preserving the fitted face and neck. It fits eyes, brows and hair, subdivides the skin and maps eyelid closure to two weighted bones. The uniforms, fitting stage, controls and motion are project-authored. Each role has one face, not an individual scan per NPC.

Each live rig has **39 bones and 20 FBX morph targets** for expressions and correctives. The idle clips animate the skeleton, including blinks. Importing targets does not establish automatic corrective playback, dialogue lip sync, locomotion or cloth simulation. The [Patrol fitting proof](../design/CHARACTER_PIPELINE.md) is a separate asset.

The crew skin materials use the `SSP_LD_Skin` subsurface profile. [crew_skin.py](../../scripts/crew_skin.py) generates shared 4096 x 4096 normal and roughness maps (`T_LD_Pores_N`, `T_LD_Pores_R`), tiled eight times per UV axis. This is procedural microdetail, not a unique 4K skin bake per resident.

[Poly Haven CC0](https://polyhaven.com/license): [Denim Fabric](https://polyhaven.com/a/denim_fabric), [Plywood](https://polyhaven.com/a/plywood), [Metal Plate 02](https://polyhaven.com/a/metal_plate_02). Imported at 1K with color, DirectX normal and roughness maps. The project applies tinted finishes. [Level 1 prop research](../research/LEVEL1_PROP_SURFACES.md).

## Rebuild only for source changes

Use Windows PowerShell at the repo root with Unreal closed. These commands replace generated files. Keep any custom edits separate. A 64-bit Python 3.13 installation is needed for this version of Blender's Python wheel. Do not install it into Unreal's Python.

```powershell
py -3.13 -m pip install --target Saved/ModelTools bpy==5.1.2
powershell -ExecutionPolicy Bypass -File scripts/fetch_field_sources.ps1
py -3.13 scripts/expedition_mesh.py
py -3.13 scripts/crew_skin.py
py -3.13 scripts/character_rig.py --crew
py -3.13 scripts/model_service_props.py
py -3.13 scripts/model_range_form.py
py -3.13 scripts/model_ladders.py
$ue = 'C:\Program Files\Epic Games\UE_5.7\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
& $ue "$PWD\LiminalDominion.uproject" "-ExecutePythonScript=$PWD\scripts\unreal_expedition_models.py" -unattended -nop4 -nosplash -nullrhi "-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False" "-ExecCmds=Interchange.FeatureFlags.Import.FBX 0" -log=ld_models.log
& $ue "$PWD\LiminalDominion.uproject" "-ExecutePythonScript=$PWD\scripts\unreal_expedition_cast.py" -unattended -nop4 -nosplash -nullrhi "-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False" "-ExecCmds=Interchange.FeatureFlags.Import.FBX 0" -log=ld_cast.log
```

The FBX flag is process-local: both imports use the FBX factory rather than Interchange. On an existing checkout with field materials in place, skip the original static model generation/import for a cast-only update. Append one switch to the `unreal_expedition_cast.py` command as needed:

- `-CrewOnly` imports the three rigs and clips and rebuilds the skin materials. Run `crew_skin.py` when the detail PNGs are needed. Existing textures are reused; reimport the two textures explicitly if their pixels changed.
- `-LaddersOnly` imports both ladder FBXs generated by `model_ladders.py`.
- `-PropsOnly` imports the ladders **and** the service props and calibration meshes. Have all those FBXs available in `Saved/Models`.

Check for `LD: FIELD ASSETS READY` in `Saved/Logs/ld_cast.log` and, if the static import ran, `LD: MODELS READY` in `Saved/Logs/ld_models.log`. Check for Python errors. Then [rebuild the generated expedition map](../testing/V0_1_SMOKE_TEST.md#rebuild-only-after-editing-geometry) if placement, pivots, role mappings or material slots changed. Never track Saved, Blender dependencies or the intermediate FBX files.

## Optional field assets

With existing field materials, run each of the four new modeling scripts above using the same Blender Python environment. Import before rebuilding the map. In PowerShell with UE closed:

```powershell
& "C:\Program Files\Epic Games\UE_5.7\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "$PWD\LiminalDominion.uproject" "-ExecutePythonScript=$PWD\scripts\unreal_field_assets.py" -unattended -nop4 -nosplash -RenderOffscreen -noraytracing -nosound -NoFocus -log=ld_field.log
```

Require `LD: FIELD ASSETS READY` in the import log and no Python errors. For the seven review angles after rebuilding, substitute `unreal_threshold_capture.py` and add `-LDFieldViews`. Screenshots go to a fresh `Saved/LightingReview-*` directory. Do not commit the intermediate FBXs.

## Verification

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_v01_smoke_check.ps1 -Unreal -WithAudio -Rendered
```

Inspect the field station at talking distance, the trader and scout, the pistol at the three lanes, and the Stalker during pursuit. Confirm the sights center on the middle plate and both meshes disappear when opening the pack. Check both approaches and the cache at Condensate Court. The disposable-profile smoke test checks the 21 crew actors, 39 bones, at least 20 imported morphs per role, clip playback, wrist and eyelid movement, and both ladder models. It does not validate final performance, a packaged build or deformation quality.
