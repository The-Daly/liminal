# Level 0 | The Threshold

Play **LD_ServiceHalls_Expedition** in Windows UE 5.7, one player, Selected Viewport, Default Player Start. The checked-in map already contains the offices. This is an editor prototype with a Python PIE adapter, not a packaged game.

## Find the rooms

[Approach plan](../design/THRESHOLD.svg) | [Yellow office](../design/THRESHOLD_OFFICE.png) | [Level 1 viewer](../design/HALLS_VIEWER.html)

- Spawn is (0,-123) m facing +Y. Press **R** for directions to the field station. Its amber gate leads to Service Halls. Press **E** to deploy.
- Turn left from the initial view (+X). The first ladder opening is 24 m away. Walk around it to the [60 cm crossing](../design/THRESHOLD_OPENING.png) between two 10.7 by 7.8 m drops. The [three-by-three grid of pits](../design/THRESHOLD_LIP.png) are south of the first ladder, on your right when facing the bridge. It has 47 cm paths. The room perimeter is safer.
- The [center square](../design/THRESHOLD_INTACT.png) looks solid. Step onto it and the [two halves tear away](../design/THRESHOLD_BREAK.png), dropping you to the next layer. It [stays open](../design/THRESHOLD_OPEN.png) until PIE ends. Each of the first three layers has an independent panel. Compare the [wide room](../design/THRESHOLD_WIDE.png) with the [open grid](../design/THRESHOLD_GRID.png).
- [Look down](../design/THRESHOLD_SHAFT.png) or step off. After the blackout you are still in Level 0. Stand between the amber marks under a [metal ladder](../design/THRESHOLD_LADDER.png) and press **E** to go back up. Ladder pairs are (24,-123) and (42,-135) on layers 2 and 4; (-36,-123) and (-18,-135) on layer 3.
- Each [east-wall descent](../design/THRESHOLD_RAMP.png) starts at X=57, at Y=-153, -171 and -189 respectively. Walk east 8 m down a 5 m drop, turn north at the landing, then west through the return. No key is required. Look for [furniture intersecting the walls](../design/THRESHOLD_FURNITURE.png) near (0,-113) on the lower floors.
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

- Warm fluorescent panels, soft local lights and restrained bloom. A second unbound post-process volume blends in by XY and layer over 8 m, fixing the aperture-room exposure at EV100 4.25 so the bright surfaces do not blow out when looking down.
- Each floor's material multiplies a directional fill by a squared world-height ramp. It reaches black at 3.75 m. A non-colliding cap beyond the fade hides all landing lights. The PIE adapter exchanges the lining and ladder visibility in blackout, never during the approach.
- Compare the three views above after shader or exposure changes. Check corner contrast and the carpet edge with the opening filling most of the screen. No source footage, textures or sound from the videos are used as game assets.

## Repeat the lighting review

With Unreal closed, run from the repository root. The script uses a temporary profile. Look in the new `Saved/LightingReview-*` directory for sixteen named PNGs and check `Saved/Logs/ld_camera.log` for `LD: LIGHTING REVIEW READY`. The captures do not overwrite the approved documentation.

```powershell
$ue = 'C:\Program Files\Epic Games\UE_5.7\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
& $ue "$PWD\LiminalDominion.uproject" "-ExecutePythonScript=$PWD\scripts\unreal_threshold_capture.py" -RenderOffscreen -noraytracing -NoVSync -ResX=1280 -ResY=720 -Windowed -unattended -nosound -NoRestoreOpenAssetTabs -NoFocus "-ExecCmds=t.MaxFPS 20" -log=ld_camera.log
```

## Rebuild

Close Unreal. Skip media generation for a layout-only change. Regenerating replaces the map; preserve hand edits separately. The [model pipeline](EXPEDITION_MODELS.md) is separate.

```powershell
py -3.13 -m pip install --target Saved/ThresholdDeps Pillow
py -3.13 scripts/threshold_surfaces.py
py -3 scripts/threshold_hum.py
$ue = 'C:\Program Files\Epic Games\UE_5.7\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
& $ue "$PWD\LiminalDominion.uproject" "-ExecutePythonScript=$PWD\scripts\unreal_threshold_media.py" -unattended -nop4 -nosplash -nullrhi -log=ld_threshold_media.log
```

```powershell
py -3 scripts/threshold_atlas.py
$ue = 'C:\Program Files\Epic Games\UE_5.7\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
& $ue "$PWD\LiminalDominion.uproject" -run=pythonscript "-script=$PWD\scripts\unreal_expedition_build.py" -unattended -nop4 -nosplash -nullrhi -log=ld_build.log
powershell -ExecutionPolicy Bypass -File scripts/run_v01_smoke_check.ps1 -Unreal -Rendered -WithAudio
```

Require the explicit smoke marker per the [checklist](../testing/V0_1_SMOKE_TEST.md). The automated run uses checkpoints; it does not traverse every square metre or substitute for a pacing or performance review.
