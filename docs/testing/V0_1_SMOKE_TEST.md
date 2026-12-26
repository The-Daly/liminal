# V0.1 Smoke Test

## Current build: Service Halls Expedition

Open `LiminalDominion.uproject` in UE 5.7 on Windows. Use **Play > Selected Viewport**, one player, **Default Player Start**. Do not use Simulate, Standalone or a packaged executable. If Unreal restored an old map, double-click **Content > Maps > LD_ServiceHalls_Expedition** first. Click the playing viewport for mouse control. F11 toggles immersive view. Esc ends PIE.

1. Check for the M.E.G. field station HUD. Move with WASD and look with the mouse. Talk to a crew member with E. Approach the amber gate directly ahead. Press E and walk through; the bulkhead closes behind you.
2. Follow the passage to Receiving. Approach the yellow-lid cache and press E. Expect five Old Movie Tickets, one scrap and one Almond Water. E again must not duplicate the contents. Watch sanity decline and use Q to drink.
3. Use N to cycle test destinations, R to guide toward Stable. The route display gives a relative turn and walking distance, not a straight-line range. See [the atlas](../design/SERVICE_HALLS_ATLAS.svg). The short return takes about nine minutes from Receiving, without stops.
4. For the dangerous route, select Flicker. Watch for pursuit and the strike warning. There is a bypass. Death loses everything carried, never personal storage. Sanity also drains to zero in 25 minutes without water. Loot supplies before long trips.
5. At Stable or Ticket Booth look for the luminous return arch off the centerline. Enter the arch and press E at the console. Stable needs no ticket. The booth checks possession, not payment. Try the booth on a separate run without looting to check refusal.
6. After the fade, press E at the personal locker. Leave the alcove, find the black project board to the right of the gate when facing it and press E. The board uses banked items. Deliver 25 tickets and five scrap across runs and confirm the green gate lamp appears. Stop and restart PIE; storage and progress must survive.

The editor writes `Saved/ServiceHalls/meg.json` separately from other prototypes. Stopping during an active expedition abandons the pack. Deposited goods and progress persist. Extracted but undeposited items remain in hand and are at risk next deployment. Keep the repo's scripts and seed files with the project.

### Repeatable verification

Close Unreal first. From the repository root in PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_v01_smoke_check.ps1 -Unreal
```

This validates data, exports the CSVs, runs Python tests and launches UE 5.7 unattended with a disposable profile. Pass `-EngineRoot` for a nonstandard installation. Omitting `-Unreal` only runs prerequisites. Success requires the explicit marker `LD: EXPEDITION SMOKE PASSED` in `Saved/Logs/ExpeditionSmoke-*.log`. Unreal can exit zero on a Python error.

The test sends Enhanced Input key events, checks gate blocking and resealing, sweeps cell-center links with the actual pawn, and relocates between checkpoints to exercise the 21 dialogues, both outcomes, both exits, deposits and lamp completion. It does not time an uninterrupted human walk or test packaged rendering. Some cell centers are occupied by set pieces. The reachability assertion targets named zones.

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

Current graybox controls:

- `W` / `Up`: previous menu state
- `S` / `Down`: next menu state
- `Enter` / `Space`: confirm
- `E`: interact during the playable loop
- `Q`: consume Almond Water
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
