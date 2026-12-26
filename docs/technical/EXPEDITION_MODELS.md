# Expedition models | Windows UE 5.7

Play uses the six static meshes and their materials in `Content/Expedition/Models`. No Blender, plugin download or import is required to play. These original procedural assets replace the visible box actors, not the collision rules. They are not rigged characters, scanned actors, or a complete animation set.

## Asset ownership

| Mesh | Geometry | Presentation |
|---|---|---|
| SM_LD_ServicePistol | model_pistol.py | Camera-local Service Pistol exterior and fixed iron sights |
| SM_LD_FieldGlove | model_glove.py | Separate gloved hand, sleeve and field watch on the same pivot |
| SM_LD_Patrol, SM_LD_Worker, SM_LD_Scout | model_uniform.py + model_respirator.py + model_webbing.py | Three protective kits, reused across 21 crew. Per-person stature, stance, team fabric and trim from foothold_cast.py and the roster. Static poses with a simple blocking proxy. |
| SM_LD_Flicker | model_stalker.py | One moving silhouette over the 14 hidden attack-trace shapes. The threat model still controls its movement. |

[Weapon presentation and terms](../design/WEAPON_PRESENTATION.md). The local UVs on moving gear sample the existing CC0 [surface library](../research/LEVEL1_ART_AUDIO.md). Slot names are an import contract. The builder fails if an assigned slot or model is missing.

## Rebuild only for source changes

Use Windows PowerShell at the repo root with Unreal closed. These commands replace generated files. Keep any custom edits separate. A 64-bit Python 3.13 installation is needed for this version of Blender's Python wheel. Do not install it into Unreal's Python.

```powershell
py -3.13 -m pip install --target Saved/ModelTools bpy==5.1.2
py -3.13 scripts/expedition_mesh.py
$ue = 'C:\Program Files\Epic Games\UE_5.7\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
& $ue "$PWD\LiminalDominion.uproject" "-ExecutePythonScript=$PWD\scripts\unreal_expedition_models.py" -unattended -nop4 -nosplash -nullrhi "-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False" "-ExecCmds=Interchange.FeatureFlags.Import.FBX 0" -log=ld_models.log
```

The FBX flag is process-local: the script uses the static FBX factory rather than Interchange. Verify `LD: MODELS READY` and no Python error in `Saved/Logs/ld_models.log`. Then [rebuild the generated expedition map](../testing/V0_1_SMOKE_TEST.md#rebuild-only-after-editing-geometry) if placement, pivots, role mappings or material slots changed. Never track Saved, Blender dependencies or the intermediate FBX files.

## Verification

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_v01_smoke_check.ps1 -Unreal -WithAudio -Rendered
```

Inspect the field station at talking distance, the trader and scout, the pistol at the three lanes, and the Stalker during pursuit. Confirm the sights center on the middle plate and both meshes disappear when opening the pack. Check both approaches and the cache at Condensate Court. The smoke test uses a disposable profile; it does not validate final performance, a packaged build or character animation.
