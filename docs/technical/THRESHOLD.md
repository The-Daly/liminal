# Level 0 | The Threshold

Play **LD_ServiceHalls_Expedition** in Windows UE 5.7, one player, Selected Viewport, Default Player Start. The checked-in map already contains the offices. This is an editor prototype with a Python PIE adapter, not a packaged game.

## Find the rooms

[Manual Level 0 walk](../testing/LEVEL_ZERO_WALK.md) | [Yellow office](../design/THRESHOLD_OFFICE.png) | [Level 1 viewer](../design/HALLS_VIEWER.html)

- Spawn is (0,-123) m facing +Y. Move with **WASD** at 2.5 m/s or hold **either Shift** to sprint at 5.5 m/s. Release Shift before approaching a lip. **R** gives directions to the field station, including through the upper annex. Press **F** at the amber gate to deploy into Service Halls.
- Hold **Q** to lean left or **E** to lean right around a return. Release to centre. Lean changes the sightline without moving your feet or extending your reach.
- Turn left from the initial view (+X) and walk 18 m. At the junction turn left (+Y) for the [single drop](../design/THRESHOLD_SHAFT.png), or continue straight 3 m to the bridge. A second single shaft opens from the north at (48,-135).
- **Bridge:** the doorways at **(21,-123)** and **(45,-123)** are 24 m apart. Allow 1.3 m of solid approach at each end. The exposed strip runs from **X=22.3 to 43.7**, centred on **Y=-123**: **21.4 m long, 0.60 m wide**. The edges are Y=-123.30 and -122.70. Align with the opposite doorway before stepping onto the strip.
- **Grid room:** at the 18 m junction **(18,-123)**, facing the bridge, turn right (-Y) for the [grid room](../design/THRESHOLD_WIDE.png). Nine [openings](../design/THRESHOLD_LIP.png) fill the 12 by 12 m room. There is no perimeter ledge. Approach the entrance along X=19, follow the 47 cm strip, turn east at Y=-136 or -140, then south at X=23 to exit. The entrance and exit do not line up. The same layout repeats on the next two layers, shifted 60 m west on Layer 2.
- Each [east-wall descent](../design/THRESHOLD_RAMP.png) starts at X=57, at Y=-153, -171 and -189 respectively. [Walk east 8 m down a 5 m drop (32 degrees)](../design/THRESHOLD_SLOPE.png), turn north at the landing, then west through the return. No key is required. Look for [furniture intersecting the walls](../design/THRESHOLD_FURNITURE.png) near (0,-113) on the lower floors.
- Walk south through (0,-228) to reach a different [maze](../design/THRESHOLD_GALLERY.png) on each layer. Each has 31 by 31 cells at 18 m spacing. Four 558 m square wings plus four 114 by 144 m approaches total about 1.31 square km of gross floor footprint, not unobstructed walkable area. All geometry is resident. There is no level streaming.

## Hotel detour

The [Window Court](../../scripts/threshold_atrium.py) branches off the **upper**
bridge route, not the maze. From the east doorway continue 12 m along +X to
**(57,-123)**. Follow the centre of the carpeted passage for 19 m. Four steps
rise 0.80 m; the camera automatically lowers under the lintel at X=62..66
and returns to standing height on the far side. The narrow side gaps are not exits.

At X=76 the passage opens onto the overlook. Facing east, move right to
**Y=-120.75**. Descend the 36 steps from **X=79 to 89.8**. The atrium floor
is 6 m below the overlook but is still part of the same detour, not Layer 2.
Return up the same flight, move back to Y=-123 on the overlook, then head
west through the low passage and across the bridge. Hold **Z** to read the zone.

## Risk and exits

**Fall and return:** Look up during a fall. The opening overhead should appear
as a dark void. A fall takes you down one layer within Level 0. Return ladders
are deliberately remote from the landing: look for **amber stripes** on the
lower carpet rather than waiting underneath the opening. Approach within **2 m**,
face the rungs, then **hold F until the climb completes**. Releasing F early
cancels. A completed climb should put you on solid carpet clear of the opening.

| Layer | Base height | Sanity drain vs run | Per case | Direct entries to 01 |
|---|---:|---:|---|---:|
| 1 | 0 m | none | none | station |
| 2 | -5 m | 1.5x | 2 tickets and water | 1 |
| 3 | -10 m | 2x | 4 tickets, water and battery | 2 |
| 4 | -15 m | 3x | 7 tickets, water, 2 batteries and 2 scrap | 3 |

The HUD counts the surface as Layer 1 (depth 0). Each lower floor has three
candidate sites in the approach and 16 in its maze. Only **2 / 4 / 7** are
stocked on Layers 2 / 3 / 4 respectively. Other sites have no prompt, visible
case or collision. Press **F** to search once per deployment cycle.
In the pack (**I**), choose **Drink** on Almond Water or drag it onto the
operator portrait. Keep the empty bottle for the [hub cooler or optional
Level 37 refill](EXPEDITION_DEVELOPER_GUIDE.md#drink-and-refill).
See the [office loot brief](../design/LEVEL_ZERO_LOOT.md) and
[specialist case contents](../design/GUNS.md#find-and-resupply).

Blue doors appear in order at (-50,-120), (47,-182), (-38,-219). Each deploys to the **same Level 1**. Descending is not extraction. Losing sanity downstairs clears carried goods, not personal storage. The fourth layer has no deeper drop.

## Light and depth

The visual references are [Kane Pixels, Pitfalls 4:10](https://www.youtube.com/watch?v=0XwlWXtpaCM&t=250s), [4:20](https://www.youtube.com/watch?v=0XwlWXtpaCM&t=260s) and [4:25](https://www.youtube.com/watch?v=0XwlWXtpaCM&t=265s). They inform lighting, not geometry to copy. The following are Level 0 review targets, not playtest results.

- A [60 cm acoustic ceiling grid](../design/THRESHOLD_CEILING.png) frames [recessed fixtures](../design/THRESHOLD_DIFFUSERS.png). Level 0 office lighting should spread from the individual fluorescent diffuser positions, not a single uniform pool at the centre of each bay. Compare the ceiling, adjacent wallpaper and carpet together.
- At **(-6,-123)** compare the four [fixture states](../../scripts/threshold_fluorescence.py): [bright](../design/THRESHOLD_BRIGHT.png) has two live banks; [failing](../design/THRESHOLD_FLICKER.png) has one steady bank and one faulty bank; [half](../design/THRESHOLD_HALF.png) has one live bank and reduced spill; [dead](../design/THRESHOLD_DEAD.png) has neither bank lit and no direct contribution. Spill from neighbours may still be visible. A single faulty bank should not flash the whole room. See the [lighting notes](../research/THRESHOLD_FLUORESCENCE.md).
- [Carpet inspection at 28 cm](../design/THRESHOLD_CARPET.png): 48 cm loop pile with sRGB yarn color, DirectX normals, packed AO/roughness/height and a 6.4 m wear map (dye loss, compression, nap). The shader combines high roughness, view-dependent brushing, grazing lift and a 2.4 mm single bump offset, not tessellation or a full POM ray march.
- The carpet folds inward at the cut without a decorative rim. Check the dark shaft both from the lip and looking back up from below; the fall should not expose a return ladder directly overhead.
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
