# Level 0 | The Threshold

Play **LD_ServiceHalls_Expedition** in Windows UE 5.7, one player, Selected Viewport, Default Player Start. The checked-in map already contains the offices. This is an editor prototype with a Python PIE adapter, not a packaged game.

## Find the rooms

[Approach plan](../design/THRESHOLD.svg) | [Yellow office](../design/THRESHOLD_OFFICE.png) | [Level 1 viewer](../design/HALLS_VIEWER.html)

- Spawn is (0,-123) m facing +Y. Press **R** for directions to the field station. Its amber gate leads to Service Halls. Press **E** to deploy.
- Turn left from the initial view (+X) and walk 18 m. At this junction turn left (+Y) to the [single drop](../design/THRESHOLD_SHAFT.png), or straight through (27,-123) to the [bridge chamber](../design/THRESHOLD_OPENING.png). Its [60 cm crossing](../design/THRESHOLD_WALKWAY.png) separates two 10.7 by 7.8 m drops. A second single shaft opens from the north at (48,-135).
- Turn right (-Y) instead to the [grid room](../design/THRESHOLD_WIDE.png). Nine [straight openings](../design/THRESHOLD_LIP.png) fill all 12 by 12 m. No perimeter ledge, moving floor or safe center. Enter on the 47 cm strip at X=19, turn east at Y=-136 or -140, then south at X=23 to exit. The upper and lower room entrances do not line up. The same layout repeats on the next two layers, shifted 60 m west on layer 2.
- [Step off](../design/THRESHOLD_DROP.png). After the blackout you are still in Level 0. Stand between the amber marks under a [metal ladder](../design/THRESHOLD_LADDER.png) and press **E** to climb. Ladder pairs are (18,-117) and (48,-135) on layers 2 and 4; (-42,-117) and (-12,-135) on layer 3.
- Each [east-wall descent](../design/THRESHOLD_RAMP.png) starts at X=57, at Y=-153, -171 and -189 respectively. [Walk east 8 m down a 5 m drop (32 degrees)](../design/THRESHOLD_SLOPE.png), turn north at the landing, then west through the return. No key is required. Look for [furniture intersecting the walls](../design/THRESHOLD_FURNITURE.png) near (0,-113) on the lower floors.
- Walk south through (0,-228) to reach a different [maze](../design/THRESHOLD_GALLERY.png) on each layer. Each has 31 by 31 cells at 18 m spacing. Four 558 m square wings plus four 114 by 144 m approaches total about 1.31 square km of gross floor footprint, not unobstructed walkable area. All geometry is resident. There is no level streaming.

## Risk and exits

| Layer | Base height | Sanity drain vs run | Per case | Direct entries to 01 |
|---|---:|---:|---|---:|
| 1 | 0 m | none | none | station |
| 2 | -5 m | 1.5x | 2 tickets and water | 1 |
| 3 | -10 m | 2x | 4 tickets, water and battery | 2 |
| 4 | -15 m | 3x | 7 tickets, water, 2 batteries and 2 scrap | 3 |

Each lower floor has three cases in the approach and 16 in its maze. **E** searches once, **Q** drinks. Blue doors appear in order at (-50,-120), (47,-182), (-38,-219). Each deploys to the **same Level 1**. Descending is not extraction. Losing sanity downstairs clears carried goods, not personal storage. The fourth layer has no deeper drop.

## Light and depth

The visual references are [Kane Pixels, Pitfalls 4:10](https://www.youtube.com/watch?v=0XwlWXtpaCM&t=250s), [4:20](https://www.youtube.com/watch?v=0XwlWXtpaCM&t=260s) and [4:25](https://www.youtube.com/watch?v=0XwlWXtpaCM&t=265s). They inform lighting, not geometry to copy. The following is our UE implementation, not a claim about the source renderer.

- A [60 cm acoustic ceiling grid](../design/THRESHOLD_CEILING.png) on the entrance floor frames [recessed fixtures](../design/THRESHOLD_DIFFUSERS.png). See the [source and lighting notes](../research/THRESHOLD_FLUORESCENCE.md). Warm localized fill and bloom sit under a second post-process volume that blends by position over 8 m and holds exposure at EV100 4.25 around the shafts.
- Four placeable meshes in `/Game/Expedition/Lighting` share a metal flange, end retainers, fasteners and two crowned lenses: [bright](../design/THRESHOLD_BRIGHT.png), [failing](../design/THRESHOLD_FLICKER.png), [half](../design/THRESHOLD_HALF.png), [dead](../design/THRESHOLD_DEAD.png). Look up at (-6,-123) to see all four in one bay. [Watch the in-engine fault sequence](../design/THRESHOLD_FLICKER.mp4). The fault shader drops out one lens twice per 6.4 seconds with per-instance phase. Other lamps and room fill do not flash. Emissive fixtures are batched; they are not individual dynamic light actors.
- [Carpet inspection at 28 cm](../design/THRESHOLD_CARPET.png): 48 cm loop pile with sRGB yarn color, DirectX normals, packed AO/roughness/height and a 6.4 m wear map (dye loss, compression, nap). The shader combines high roughness, view-dependent brushing, grazing lift and a 2.4 mm single bump offset, not tessellation or a full POM ray march.
- Each vertical return uses the same four maps and projection as the floor, folded inward at the cut. No decorative rim. A squared height fade reaches black at 3.75 m; a hidden non-colliding cap obscures the landing. During blackout the PIE adapter exchanges the shaft and ladder visibility.
- Compare the three views above after shader or exposure changes. Check corner contrast and the carpet edge with the opening filling most of the screen. No source footage, textures or sound from the videos are used as game assets.

## Repeat the lighting review

With Unreal closed, run from the repository root. The script uses a temporary profile. Look in the new `Saved/LightingReview-*` directory for 21 named PNGs and check `Saved/Logs/ld_camera.log` for `LD: LIGHTING REVIEW READY`. The captures do not overwrite the approved documentation. Add `-LDLampTest` to record just the failing fixture for at least 7.2 s instead.

```powershell
$ue = 'C:\Program Files\Epic Games\UE_5.7\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
& $ue "$PWD\LiminalDominion.uproject" "-ExecutePythonScript=$PWD\scripts\unreal_threshold_capture.py" -RenderOffscreen -noraytracing -NoVSync -ResX=1280 -ResY=720 -Windowed -unattended -nosound -NoRestoreOpenAssetTabs -NoFocus "-ExecCmds=t.MaxFPS 20" -log=ld_camera.log
```

## Rebuild

Close Unreal. Skip media generation for a layout-only change. Regenerating replaces the map; preserve hand edits separately. The [model pipeline](EXPEDITION_MODELS.md) is separate. Use the full editor for texture/FBX import, not the Python commandlet. Existing texture assets are reused; reimport changed PNGs in the Content Browser.

```powershell
py -3.13 -m pip install --target Saved/ThresholdDeps Pillow
py -3.13 scripts/threshold_surfaces.py
py -3.13 scripts/threshold_weave.py
py -3 scripts/threshold_hum.py
$ue = 'C:\Program Files\Epic Games\UE_5.7\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
& $ue "$PWD\LiminalDominion.uproject" "-ExecutePythonScript=$PWD\scripts\unreal_threshold_media.py" -unattended -nop4 -nosplash -RenderOffscreen -NoFocus -log=ld_threshold_media.log
# Only if regenerating the fixture meshes. Requires bpy per EXPEDITION_MODELS.md.
py -3.13 scripts/model_troffer.py
& $ue "$PWD\LiminalDominion.uproject" "-ExecutePythonScript=$PWD\scripts\unreal_threshold_troffers.py" -unattended -nop4 -nosplash -RenderOffscreen -NoFocus -log=ld_lamps.log
```

```powershell
py -3 scripts/threshold_atlas.py
$ue = 'C:\Program Files\Epic Games\UE_5.7\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
& $ue "$PWD\LiminalDominion.uproject" -run=pythonscript "-script=$PWD\scripts\unreal_expedition_build.py" -unattended -nop4 -nosplash -nullrhi -log=ld_build.log
powershell -ExecutionPolicy Bypass -File scripts/run_v01_smoke_check.ps1 -Unreal -Rendered -WithAudio
```

Require the explicit smoke marker per the [checklist](../testing/V0_1_SMOKE_TEST.md). The automated run uses checkpoints; it does not traverse every square metre or substitute for a pacing or performance review.
