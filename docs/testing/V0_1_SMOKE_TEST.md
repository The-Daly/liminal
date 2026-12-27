# V0.1 Smoke Test

## Current build: Service Halls Expedition

Open `LiminalDominion.uproject` in UE 5.7 on Windows. Use **Play > Selected Viewport**, one player, **Default Player Start**. Do not use Simulate, Standalone or a packaged executable. If Unreal restored an old map, double-click **Content > Maps > LD_ServiceHalls_Expedition** first. Click the playing viewport for mouse control. F11 toggles immersive view. Esc or Backspace opens the field menu. Ctrl+Shift+F12 is the project Stop shortcut; the editor Stop button also works.

1. Start on yellow carpet. Use WASD and mouse. Press R and follow the turns to the M.E.G. field station. Talk to a crew member with **F**. At the amber gate press **F** and walk through; the bulkhead closes behind you.
2. Check that the gate brings you directly to Receiving. Approach the yellow-lid cache and press **F**. Expect five Old Movie Tickets, one scrap and one Almond Water. Press **F** again to check that nothing duplicates. Once sanity drops, open **Tab**, right-click Almond Water and choose **Drink**. Check that sanity rises and an empty bottle remains in the pack.
3. Use N to cycle test destinations, R to guide toward Stable. The route display gives a relative turn and walking distance, not a straight-line range. See [the atlas](../design/SERVICE_HALLS_ATLAS.svg). The short return takes about nine minutes from Receiving, without stops.
4. For the dangerous route, select Flicker. Watch for pursuit and the strike warning. There is a bypass. Death loses everything carried, never personal storage. Sanity also drains to zero in 25 minutes without water. Loot supplies before long trips.
5. At Stable or Ticket Booth look for the luminous return arch off the centerline. Enter the arch and press **F** at the console. Stable needs no ticket. The booth checks possession, not payment. Try the booth on a separate run without looting to check refusal.
6. After the fade, [refill the empty bottle](#drinking-and-refilling) before depositing. Press **F** at the personal locker with the panel closed. Leave the alcove, find the black project board to the right of the gate when facing it and press **F**. The board uses banked items. Deliver 25 tickets and five scrap across runs and confirm the green gate lamp appears. Stop and restart PIE; storage and progress must survive.

The editor writes `Saved/ServiceHalls/meg.json` separately from other prototypes. Stopping during an active expedition abandons the pack. Deposited goods and progress persist. Extracted but undeposited items remain in hand and are at risk next deployment. Keep the repo's scripts and seed files with the project.

### Faction work areas

Use `Play Liminal.cmd` (M.E.G.), `Play Liminal - BNTG.cmd` or
`Play Liminal - Clippers.cmd`. These start separate local slots, not a team
switch. Press **R** in the yellow offices, follow the route home and look
left as you enter the station, opposite the cooler. Compare [the three views](../design/FACTION_BASE_STYLE_GUIDE.md).

1. Walk around either end of the counter. Check collision, both crew contacts,
   the cooler, the west door and the clear path to the amber bulkhead.
2. Face the counter from the aisle and press **F** twice to open then close the
   same dispatch as **M**. No counter prompt should appear through the backing.
3. Check **Z**, the locker and the faction header. The gate leads to **01**.
   Only the M.E.G. notice board takes Signal Lamp contributions. The other
   two show the daily dispatch instead. Check the locker after extraction.

Launch `Play Liminal - MEG Station.cmd` to face the M.E.G. archive. Turn left
and walk down the centre aisle through **00 / THRESHOLD**. The station HUD
should fade out as the office hum rises. Walk back without using F or deploying;
the station display should return. The regular launcher still starts in the offices.

Repeat with `powershell -ExecutionPolicy Bypass -File scripts/run_v01_smoke_check.ps1 -Hub meg`
(substitute `bntg` or `clippers`). This uses a disposable profile, sweeps the
player between checkpoints and saves rendered views to `Saved/HubReview-*`.
It does not test packaged builds or time a continuous walk.

### Drinking and refilling

Run `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/run_v01_smoke_check.ps1 -Lean -WithAudio`
for a separate rendered office, corner, rifle and bottle drill. It uses real PIE input commands
with scripted pointer coordinates. Look for `LD: LEAN DRILL PASSED` and `Saved/LeanReview-*`.
This does not install Level 37 or test a transition to it.

1. With sanity below full, press **I** away from a terminal. Drag Almond Water onto the operator portrait and release. Once sanity is below full again, compare with **right-click > Drink** on a separate bottle. Each gesture should consume exactly one Almond Water and leave one empty bottle. Dragging an empty bottle or cancelling with **Q** must not drink.
2. Try **Drink** at full sanity. Check the count stays unchanged. When drinking from a stack needs space for a separate 1x2 empty bottle, try a full pack, then make room and retry. A refused swap must not restore sanity or change either bottle count.
3. Outside an expedition, carry the empty bottle to the M.E.G. hub cooler at **(-3.59, -70.58)** metres. Approach from the east (+X), face the dispenser within 2 m and press **F** at **Refill bottle**. Check one empty becomes one Almond Water, not an immediate drink. Retry without an empty bottle and check no water is granted. Leave room for the added weight.

#### Optional Level 37 refill

Only test this if the separate **L37_Sublimity** map is installed. Use a disposable profile with a saved empty bottle in the carried pack. End expedition-map PIE safely at the station, then play `/Game/Expedition/Levels/L37/L37_Sublimity` with the same profile. This is not a travel step in the main loop.

Press **F** on dry tile and keep holding it as you enter water. Neither should refill a bottle. Once standing in water on a tagged `L37_surface`, release and press **F** again. Check one refill per fresh press, not per frame. Reopen the expedition profile and verify the saved pack, not a separate Level 37 visit inventory. [Contact and save checks](../../Content/Python/ld_pool_refill.py)

To repeat the [automated check](../../scripts/unreal_pool_refill_drill.py) from a checkout with the L37 assets and Water plugin installed, close PIE and run the following from the project root. The test uses a temporary two-bottle profile. The collision override applies only to this test process.

```powershell
& 'C:\Program Files\Epic Games\UE_5.7\Engine\Binaries\Win64\UnrealEditor-Cmd.exe' `
  "$PWD\LiminalDominion.uproject" "-ExecutePythonScript=$PWD\scripts\unreal_pool_refill_drill.py" `
  '-ini:Engine:[/Script/Water.WaterRuntimeSettings]:DefaultWaterCollisionProfileName=OverlapAll' `
  -RenderOffscreen -unattended -nosound -noraytracing -NoVSync -Windowed -ResX=1280 -ResY=720 -log=PoolRefill.log
```

Require `LD: POOL REFILL DRILL PASSED` in `Saved/Logs/PoolRefill.log`. An editor exit code alone is not a pass.

### Operator, quarters and surveys

1. On the upper floor, press O. Check all 25 photos. Click a different card and use the arrows, Q for the full body and J/K to turn. Cancel with O: the prior appearance should remain. Repeat and confirm with E or Enter. Check the operator in I, restart and reopen O. Check the same faction, kit and loot. Try at 888x500 and 1920x1080.
2. At the station walk west into Quarters C through the opening near the locker. Press C inside. This banks eligible finds. E confirms, Left/Right changes category, Up/Down selects, J/K pages, C closes. On a new save buy the first storage tier (+4), first cooker and a meal batch (two portions). Check furniture and persistence after reload. Check that a print found on office depth 2 or 3 must be banked before display.
3. With paint available, face a nearby wall and press P. Confirm the mark uses one paint and expires after 35 minutes of session time. The automated check advances the session clock rather than waiting in real time.
4. A field expedition may contain no patrol. If encountered, check same-faction protection, the rival weapon warning and cover. Search a fallen rival once with **F**. Verify the extraction route remains usable without meeting a patrol.

**Repeatable rendered drill** (optional, from repo root, editor closed). This uses a disposable profile, simulated key actions and fixed seeds. The rendered expedition smoke command is separate. Inspect the log for 12 `LD: DRILL` lines, no Python errors and `LD: LIGHTING REVIEW READY` with the output folder. An editor exit code alone is not a pass.

```powershell
$ue = if ($env:UE_ROOT) { $env:UE_ROOT } else { 'C:\Program Files\Epic Games\UE_5.7' }
$project = (Resolve-Path .\LiminalDominion.uproject).Path
$capture = (Resolve-Path .\scripts\unreal_threshold_capture.py).Path
& "$ue\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" $project "-ExecutePythonScript=$capture" -unattended -RenderOffscreen -immersive -LDRoomViews -AudioMixer -NoLiveCoding -NoRestoreOpenAssetTabs -NoAutoReimport -NoSourceControl -NoPluginChanges -NoFocus -ResX=1600 -ResY=900 -Windowed -NoVSync -noraytracing '-ExecCmds=t.MaxFPS 20' -log=ld_drill.log
Select-String -Path .\Saved\Logs\ld_drill.log -Pattern 'LD: DRILL|LogPython: Error|LD: LIGHTING REVIEW READY'
```

### Threshold lighting and traversal

Restart PIE. Check for warm carpet, visible suspended tiles, pale fluorescent lenses and the steady hum. Turn left, walk 18 m to the junction and face the bridge. Its room should have two uninterrupted drops, one on either side of a 60 cm crossing. The single shaft to the left and the nine small holes to the right are in separate rooms. There should be no ledge along the walls. Enter at X=19, turn east at Y=-136 and south at X=23. Check the shafts have straight walls fading to black with no visible landing, hinged panels or funnel. Step into the center square. The blackout should clear on another yellow floor. Find a distant striped ladder, face it within two metres and hold **F** for 2.75 seconds to climb. Release early to check cancellation. Verify the openings stay clear on return.

In the offices and on deployment, hold **Q** to lean left or **E** to lean right. Compare a near jamb against the far wall, then release to centre. Repeat while aiming. Check that the camera stops at the wall, the muzzle cannot shoot through cover, and sprinting or opening the pack cancels the lean. Neither lean key should search or drink.

Check carpet continuity where floor pieces meet around each hole, slight changes of nap with viewing direction and no sharp wet highlights. The automated test checks that all four weave textures are bound with the intended compression and color space; judge appearance in the rendered viewport.

Run `powershell -ExecutionPolicy Bypass -File scripts/run_v01_smoke_check.ps1 -Traces -WithAudio`
for a disposable rendered walkthrough. Look in `Saved/TraceReview-*` for the captures.
On Layer 4 compare RUG, OVERLAP_WIDE, OVERLAP and OVERLAP_OPEN. The wallpaper and
baseboard wrap the locker, the carpet still reads at eye level, and no loose concrete
remains. Face away and check the mint tag vanishes. Search the front with **F**,
not through the partition. Both poses should block the pawn. The surface desk
imprint is deliberately inert; deeper bags stay in place after removing contents.

On Layer 4, approach the [outpost and wreck](../technical/EXPEDITION_DEVELOPER_GUIDE.md)
on foot. Follow the stain through the doorway. Check the bedside bulb, reach the
gap between furniture and take each loose supply with **F**. In a clear space use
I, right-click a battery, **Drop stack**, close I, look down and press **F**. Reopen the pack
and confirm the original count. Repeat after restarting PIE on the office floor.
An active run is not persistent storage. Try a full pack at the sedan, then
make room and retry from the trunk. Verify one scope, open lid, solid body and
walkable skid marks. At both corner finds, lean each way at 720p and 1080p.
The diamond should stay on the object, not the carpet. Check the closed sides
for through-wall prompts, then turn away or open the pack to hide the tag.

Check all three sloped corridors in both directions using the [Level 0 guide](../technical/THRESHOLD.md). Search a supply twice with **F**, drink from the pack, verify the empty bottle and press **F** at a blue service door. Confirm the HUD and actual position both change to Level 1.

### Training and field fire

1. After deploying, press **T**. At Receiving go east along the Spine approach for 24 m, then turn north. Walk to the cases under **RANGE / LOANS**. Face the counter and press **F**. The loan has two magazines' worth of practice rounds, not items in the pack.
2. Turn right from the desk and step between the blue lane dividers. Click once with an empty pistol, then press **L**, wait one second and expect **8 | 8**. Point fire with the center cross or hold **right mouse** to aim down sights. Left click once per shot. Confirm the front marker replaces the cross during ADS. The matching plate should disappear and reset. Cover blocks shots. Open **I** and check that firing is blocked. Walk back out: the loan and remaining rounds disappear.
3. Field kit: the Utilities security locker has a rare Service Pistol roll. Check the Stores cabinet or Utilities locker for Crude 9mm. The Turnstile also sells a pistol (260 tickets) and ammunition (3 each). Carry both, press **L** after deployment and confirm shots debit real rounds. **R** still guides home. A hit on the Stalker buys a short escape window, not a kill. Extract and bank the remaining equipment. Death clears the carried kit.
4. Check worn walls, floor reflections, twin fluorescent tubes and bloom without losing the target centers or mint signs. Listen for the looping ballast hum, steps, reload, dry click, report and plate impact. Near Flicker the hum dips during the failing lights. Verify that silent play still gives a visible strike warning.

### New wings and field terminals

See the [illustrated field guide](../design/HALLS_FIELD_GUIDE.md). Press B for supply wings and H for optional entity traces. Check the warning and unarmed escape for each; G toggles the light. At a teal stand try **F** twice, then search the original cache separately. The 9mm total includes loaded rounds. Bank the remaining rounds, redeploy and confirm the case returns.

Use N to select each optional wing. Follow the HUD to a center, search the yellow cache once, then follow the second arm back out. Mint wall strips indicate a direction toward Stable. Amber signs mark detours. Arrows are relative to a player **facing the plate**. No sign gives away the booth.

| Wing | Recognition | Walk from Receiving | Via wing to Stable |
| --- | --- | ---: | ---: |
| Sump Gallery | Green pumps and sumps | 856 m | 11:28 |
| Lost Parcel Bay | Hoist, parcels and trolleys | 1,824 m | 29:49 |
| Relay Choir | Horn banks and relay desks | 1,624 m | 23:06 |
| Condensate Court | Teal receivers, sight gauges and plate exchangers | 744 m | 16:22 |

Times are estimates from shortest shared-edge paths at 2.5 m/s, not recorded walk times. They exclude the deployment corridor, looting and combat. Take water for the longer circuits. Fogged Storage Bay has a blue survival cabinet; Utility Room Cluster has a blue security locker. Each rolls its own seeded table once per run. Generic caches remain on the basic table.

1. **Pack:** Press I away from stations. Move with arrows. Drag or use E to pick up a stack, R to turn and E again to place. Check 1x1 swaps, overlap rejection and a loose round stack in the pouch. Right-click or Enter opens actions. Q cancels. Check mouse selection, weight and value. Rearranging stacks does not grant extra capacity. I closes. Time, sanity and pursuit continue.
2. **Personal locker:** Press I at the field-station locker. F toggles Withdraw / Store. Select with J/K, change quantity with Left/Right, confirm with E. Check the quantities on both tabs. With the panel closed, **F** deposits eligible items. Withdrawn items are at risk on the next deployment.
3. **Turnstile:** Follow N to Exchange. Find The Turnstile at the end of the B.N.T.G. crew line. **F** talks. I opens Buy / Sell. With five tickets from Receiving, try buying water and check refusal. Press **F** to switch to Sell, select one scrap and confirm with **E** for three tickets. Switch back, select a battery, and buy for eight. If that was your last ticket, find another or head for Stable. Selling is limited to scrap and batteries. Stock resets at deployment. Try a 2x2 carton or 3x2 case with enough tickets. Unpack via item actions. Equip and remove the padded vest.
4. **Proximity:** Move away with the station panel open. It should close. Check the pack with I and confirm the last transaction is reflected. The kiosk must not grant access to personal storage.

### Found long guns

Run this focused test separately, from the repo root with Unreal closed:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_v01_smoke_check.ps1 -LongGuns -WithAudio
```

This runs the prerequisites and a rendered editor test **instead of** the full route.
Look for `LD: LONG GUN DRILL PASSED` in `Saved/Logs/LongGunDrill-*.log`.
The log names a `Saved/GunReview-*` folder containing the raw PIE captures.
The test moves the pawn to real cases and selects a grid cell; it does not grant guns or ammo.

1. Check the [case budget](../design/GUNS.md#find-and-resupply): zero on the surface, 2/4/7 below. Hidden sites are passable. Search one rifle case, both shotgun cases, all three part cases and the first and third landing cases on depth 3 with **F**. Expect 45 tickets, six rifle rounds and seven shells. Before finding parts, **K** and **X** must not grant any.
2. In Level 0 open **I**, right-click a carried rifle and choose **Equip**. Right-click the Reflex Sight and Field Light to **Mount**, **Remove** and refit. Close **I**. Verify **G** powers the beam. Load with **L**, hold **RMB** and fire once with **LMB** on each floor: rifle twice, then one shot from each shotgun. Check the save after each shot. A light reserved on the rifle cannot fit the shotgun. At the station no gun should show or fire.
3. Deploy through a lower gate with four rifle rounds and five shells remaining. At the Turnstile press **I**, **J/K** to Field Light, **E** to buy. Expect two lights and five tickets. Close trade, re-equip the rifle, check the saved sight and light. **K** switches the sight, **X** removes or refits the Field Light and **G** toggles the beam.
4. At the range, dry-fire, press **L**, then hold **RMB** and left-click the middle plate. Repeat with **2** Pipe Shotgun (one shell) and **3** Sawed-Off (two shells). Verify one round per click, no shots through the divider, and no firing in the pack. The Sawed-Off cannot take an optic.
5. Switch back with **1**. Check that a model switch releases the magazine, cancels any load and restores its fittings. Borrow the practice pistol and press **1** again: the loaded field rifle should return unchanged. **4** only selects an owned Service Pistol.
6. Interrupt a Flicker Stalker in the field, extract and reload the profile. After the three plate hits, one shell into the divider and one rifle hit on the Stalker, expect two rounds of each type, all three guns, both lights and both sights. Verify scope and light on rifle, reflex on Pipe Shotgun, light on Sawed-Off.

For inventory icon changes run `py -3.13 -B scripts/model_attachment_icons.py` with Blender dependencies, then run `scripts/unreal_attachment_icons.py` in the editor. Do not rebuild the map.

The shipped meshes need no regeneration. For art changes, run `py -3.13 -B scripts/model_field_shotguns.py` and `py -3.13 -B scripts/model_field_optics.py` with Blender Python dependencies installed. Then run `scripts/unreal_field_models.py` via Unreal's Execute Python Script in this project. Expect `LD: FIELD MODELS READY`; no map rebuild is needed.

### Repeatable verification

Close Unreal first. From the repository root in PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_v01_smoke_check.ps1 -Unreal -WithAudio -Rendered
powershell -ExecutionPolicy Bypass -File .\scripts\run_convergence_check.ps1
```

The second command exercises the three Level 0 assignments and a rendered tooling drill. The drill stages a full kit only in a disposable save and checks the item footprints, operator portrait, ammo unpacking, three carried rifles, heavy walk/sprint limits, Turnstile pack upgrades, pocket retention, exit confirmation and loss on abandonment. Also test real mouse dragging, Escape routing and a personal shortcut override manually. See the [field guide](../technical/EXPEDITION_DEVELOPER_GUIDE.md).

This validates data, exports the CSVs, runs Python tests and launches UE 5.7 unattended with a disposable profile. Pass `-EngineRoot` for a nonstandard installation. Omitting both `-Unreal` and `-LongGuns` only runs prerequisites. Success requires the explicit marker `LD: EXPEDITION SMOKE PASSED` in `Saved/Logs/ExpeditionSmoke-*.log`. Unreal can exit zero on a Python error.

The `-Unreal` run renders offscreen so the material checks can inspect bound textures. `-Rendered` is still accepted for compatibility. It verifies the saved materials, bloom settings and imported sounds, not visual quality. With `-WithAudio` it also checks the mixer is playing the hum at reduced test output; omit this flag on machines without a sound device. The drill tests trigger edges, occlusion, all three plates, loan disposal and live Stalker stagger. Only the temporary test profile receives extra tickets to exercise both Turnstile purchases.

The test sends Enhanced Input key events, checks gate blocking and resealing, sweeps cell-center links with the actual pawn, and relocates between checkpoints to exercise the 21 dialogues, both outcomes, both exits, station panels, transfers, trades and lamp completion. It stops and starts PIE again, checks the restored lamp and locker contents, then withdraws an item. It does not time an uninterrupted human walk or test packaged rendering. Some cell centers are occupied by set pieces. The reachability assertion targets named zones.

The regression checks a real pawn sweep to every named destination and all 282 cells of the added gallery. It also walks from Receiving to the loan counter using W. Map check reported zero errors and zero warnings. Rendered PIE screenshots were inspected for each resident kit, the Stalker, point firing, ADS and Condensate Court. See [asset rebuild notes](../technical/EXPEDITION_MODELS.md). No packaged build, listening test or human pacing pass is implied.

The field drill checks six unarmed escapes, six visibility traces and pistol interruptions, flashlight response, all four emergency bundles, claim reset and banked ammunition after restart. It provides a pistol only on the disposable profile if needed, not free field ammunition. The stand-alone script switch `-LDFieldOnly` skips the earlier route and emits its own `LD: FIELD DRILL PASSED`, not a full pass.

### Rebuild only after editing geometry

The map is already checked in. **Rebuilding replaces the generated expedition map.** Close the editor and preserve any hand edits first. From the repo root:

```powershell
$ue = 'C:\Program Files\Epic Games\UE_5.7\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
& $ue "$PWD\LiminalDominion.uproject" -run=pythonscript "-script=$PWD\scripts\unreal_expedition_build.py" -unattended -nop4 -nullrhi -nosound -nosplash
py -3 scripts/expedition_atlas.py
```

Verify the `LD: BUILT` log entry and rerun the smoke test. This uses real map and material assets, not a Python row-struct import.

## Older menu acceptance target (not active)

The remaining checklist is for the previous three-map frontend target, **not** the current startup or evidence of a working frontend:

`title/server/faction/character/main menu -> deploy -> loot -> sanity -> encounter -> extract -> deposit -> contribute`

## Scope

This test is intentionally narrow.

It does **not** validate:

- multiplayer
- full raids
- polished UI
- final NPC AI
- full weapon systems
- final DataTable polish

It does validate the first playable-loop backbone.

## Pre-Run Repo Check

From the repo root:

```powershell
cd "C:\Users\seand\Documents\New project\liminal"
powershell -ExecutionPolicy Bypass -File .\scripts\run_v01_smoke_check.ps1
```

Expected result:

- seed validation passes
- CSV export passes
- unit tests pass
- the script prints the editor checklist below

## Unreal Manual Test Setup

1. Open:
   - `C:\Users\seand\Documents\New project\liminal\LiminalDominion.uproject`
2. Confirm the startup flow opens into the menu presentation state instead of a live gameplay character.
3. Use the current menu controls to move through the shell flow:
   - title
   - server browser
   - character selection
   - faction selection
   - character setup
   - main menu

Historical menu-shell controls only. For world interactions and drinking, use the [current expedition controls](#current-build-service-halls-expedition).

- `W` / `Up`: previous menu state
- `S` / `Down`: next menu state
- `Enter` / `Space`: confirm
- `K`: debug death
- `Esc` / `Backspace`: back to deploy state in the menu shell

## Manual Test Checklist

### 1. Menu Boot

- [ ] Project opens without crash.
- [ ] Play enters the menu presentation state.
- [ ] The player is not dropped into a normal gameplay pawn.

### 2. Frontend Routing

- [ ] Title route advances forward.
- [ ] Server browser route advances forward.
- [ ] Character selection route advances forward.
- [ ] Faction selection route advances forward.
- [ ] Character setup route advances forward.
- [ ] Main player menu becomes reachable.
- [ ] Basic back-route behavior works.

### 3. Deploy

- [ ] The deploy control routes into `LD_Level1_ServiceHalls_Greybox`.
- [ ] The Level 1 run starts from the intended graybox state.

### 4. Loot

- [ ] At least one `BP_LootContainer` can be interacted with.
- [ ] The interaction grants placeholder loot.
- [ ] Test pickup includes expected prototype items such as:
  - `currency_old_movie_ticket`
  - `consumable_almond_water`
- [ ] Inventory or debug feedback updates after pickup.

### 5. Sanity

- [ ] Run sanity starts at the expected default value.
- [ ] Sanity drains during the run or through the runtime debug path.
- [ ] Almond Water restores sanity.
- [ ] The player receives visible or log feedback for sanity changes.

### 6. Encounter

- [ ] The Flicker Stalker placeholder creates a real threat.
- [ ] The threat produces at least one of:
  - chase pressure
  - damage
  - sanity loss
  - retreat pressure

### 7. Extraction

- [ ] Stable extraction returns the player from Level 1.
- [ ] Extracted inventory is preserved.
- [ ] Conditional extraction respects its requirement if used.

### 8. Personal Storage

- [ ] The player can deposit extracted loot.
- [ ] Deposited loot is separate from carried run inventory.
- [ ] Personal storage survives the post-run transition.

### 9. Project Board

- [ ] The player can contribute Movie Tickets or placeholder resources.
- [ ] Board progress changes after contribution.
- [ ] Signal Lamp progress is visible as the current placeholder upgrade target.

## Pass Criteria

The smoke test passes when a tester can complete:

1. menu boot
2. frontend route to main menu
3. deploy into Level 1
4. loot pickup
5. sanity feedback
6. encounter pressure
7. extraction
8. deposit
9. contribution

## Current Known Gaps

- The DataTable asset import path is still blocked until the editor-authored struct pass is completed.
- The serious frontend is still a graybox shell/runtime path, not a final clickable UMG implementation.
- Some interactions may still use placeholder runtime values before imported DataTables are fully live inside Unreal.

## Failure Logging

When a step fails, record:

- exact screen or map
- actor or widget name
- expected behavior
- actual behavior
- whether it blocks the rest of the loop
