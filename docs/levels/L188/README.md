# Level 188 · The Courtyard

Standalone UE 5.7 exploration map in [Content](../../../Content/Expedition/Levels/L188). Start on the yellow carpet. Look into the repeating strip lights, walk around the left edge of the partition and check its back. Follow the linen doors to the balcony. Take the open stair on the left, cross the centre circle and come back up the covered stair. Either stair works in either direction.

![Courtyard from the upper gallery](balcony.png)

## Run from the codex/level-188 worktree root

Use Windows with the project’s UE 5.7 installation. Let any other rendered editor finish first. The saved map is ready to play.

~~~powershell
powershell -ExecutionPolicy Bypass -File scripts/levels/l188/run.ps1 play
~~~

Click in the PIE view for mouse look and use WASD. Escape ends the session. Use the launcher each time. Plain Play in the shared project would run the legacy menu adapter, which takes over movement on other maps. The launcher uses a disposable editor process, detaches the two legacy runtime callbacks there and supplies movement input to the native Character. No project input bindings change.

~~~powershell
python -m unittest discover -s tests -p "test_l188_*.py" -v
powershell -ExecutionPolicy Bypass -File scripts/levels/l188/run.ps1 check
~~~

To regenerate after changing [the layout](../../../scripts/levels/l188/court.py), use the same launcher with **build** before **check**. Build overwrites the L188 map. The runner checks branch, project and working directory. Build with no editor using this map. Logs go to Saved/Logs/Court-*.log and check captures go to Saved/CourtViews.

## Connection contract

Local Unreal centimetres, yaw in degrees, floor coordinates. +X points towards the four-column end wall. Z=0 is nominal paving level, with green substrate at −1 cm. The 30 × 24 m court has five 3.6 m storeys and a continuous ceiling at 18 m.

| Point | XYZ | Facing | Use |
|---|---|---|---|
| Office | −2280, 0, 360 | 0° | Test start. Spawn centre at Z 455. The west wall is capped. |
| Carpet seam | −1200, −265, 360 | 0° in, 180° out | Shared two-way socket, 224 cm wide and 280 cm tall before trim. |
| Service turn | −875, −265, 360 | 90° | Turn around the partition towards Y 40. Keep the whole bend resident. |
| Gallery | 140, 40, 360 | −90° or 90° | Split towards A or B. |
| Stair A | 140, −1060, 360 to 1150, −1060, 0 | 0° descending | Open to the court. |
| Stair B | 1150, 1060, 0 to 140, 1060, 360 | 180° ascending | Covered return. Each flight has 24 rises of 15 cm and 30 cm treads. |

![Plan with ten metre scale](plan.svg)

For future integration, align the carpet seam with an office stub and preload before the blind turn in either direction. Retain the host pawn, progression, inventory and save ownership. Exclude the test PlayerStart and mode override. The two stair routes rejoin before the one office socket. No live streaming, Level 0 link, relocation, objective, reward, HUD or state mutation is implemented. Window Court remains a separate Level 0 echo.

## Art and handoff

L188 is an isolated branch claim by Codex for the integration lead and independent liminality reviewer. Peer reproduction and visual acceptance are pending. [Office and court anchors](../../design/LEVEL_ZERO_REFERENCE.md) informed the skirting, interrupted approach, ceiling grid, three amber curtains, pale paths, timber centre and condenser. The stair pair and the single false hallway are original. The hallway uses nested diminishing geometry compressed into 24 cm behind a frame, with blank wallpaper on its reverse. The illusion is strongest looking straight ahead from spawn. It has no trigger.

The map uses original arrangements of Engine cube instances with the existing project HallBatch blueprint, Halls surfaces and Station materials. No outside art, music or reference images were imported. This is a visual and walking slice with no bespoke sound pass. The isolated mode and editor input driver are test fixtures. Packaged play and physical input remain separate checks.

## First-person walk

These are unedited 1014 × 550 PIE viewport captures from the possessed Character, with a camera about 154 cm above the walking surface. The camera turns at stops. No free camera or pawn repositioning is used.

| From the yellow carpet | Seen from the side | Behind the partition |
|---|---|---|
| ![Fluorescent hallway](office.png) | ![Frame depth](edge.png) | ![Wallpaper](back.png) |

| Service corridor | Along the gallery |
|---|---|
| ![Service doors](service.png) | ![Balcony rail](gallery.png) |
| **Stair A** | **Stair B** |
| ![Descent](descent.png) | ![Return](return.png) |

### At the timber circle

![Looking up at the three curtains](court.png)

### Looking back towards both stairs

![Paths and stairs from the far end](reverse.png)
## Validation

Windows UE 5.7.4, fresh offscreen PIE process with ray tracing disabled. See the [filtered build and walk logs](PIE.txt) for the actual positions and camera samples. Build log Court-build-64584.log and run log Court-check-19500.log are local under Saved/Logs. The editor map check reported zero errors and warnings. The Python suite checks the sealed roof and curtain locations, connections, stair profile and sampled structural clearance at 10 cm intervals.

The route is about 160 m per circuit including the detour behind the false hallway. The first lap descends A and climbs B. The second follows the reversed list in the same session. At each stop the runner requires walking mode, horizontal error under 38 cm and capsule centre within 10 cm of nominal floor plus 90 cm. It checks horizontal travel against elapsed game time. Input uses AddMovementInput with a 300 cm/s cap, slowing at corners. The runner fails on blocked legs or missing captures. A screenshot can stall a frame, so capture stops include a short settling interval. No performance benchmark was run.

Review the narrow window sills where the fixed facade grid meets the stair pitch. The sills are decorative and the stair edges cut across some low windows. The paths and centre inlay sit on one collision plane. Lighting uses approximate unshadowed fill. No shared-level approval or integration is implied.
