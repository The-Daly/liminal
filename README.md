# Liminal Dominion

[Fixes](FIXES.md) | [Next steps and agent handoffs](NEXTSTEPS.md) | [Guns](docs/design/GUNS.md) | [Attachments](docs/design/ATTACHMENTS.md)

[Parallel development brief: Poolrooms and the other levels](docs/handoff/OTHER_LEVELS.md)
| [Level 188 courtyard handoff](docs/handoff/LEVEL_188.md)

**Quick start (Windows, Unreal Editor 5.7):** double-click [Play Liminal.cmd](Play%20Liminal.cmd) in the checkout. For a custom installation set `UE_ROOT` to your UE_5.7 directory. This launches immersive editor play, not a packaged game.

[Game captures and maps](docs/design/EXPEDITION_GALLERY.md) | [Playtest instructions](docs/testing/V0_1_SMOKE_TEST.md) | [Reference logbook](docs/design/VIDEO_LOGBOOK.md)

**Choose a local profile:** [M.E.G.](Play%20Liminal.cmd), [B.N.T.G.](Play%20Liminal%20-%20BNTG.cmd) or [Clippers](Play%20Liminal%20-%20Clippers.cmd). Press **M** for the optional [daily Anchor assignment](docs/design/CONVERGENCE.md). Face the site and press **F** (twice for B.N.T.G.), then walk back to the station for payment before entering Level 1.

**World controls:** Press **F** to interact. In the Level 0 offices and on expeditions, hold **Q** to lean left or **E** to lean right. Release to centre. Sprinting and open panels cancel lean. Panel shortcuts are separate.

**Field kit:** Press **I** away from a terminal. Drag a stack or use **arrows + E**, **R** to rotate, **Q** to cancel. Right-click or press **Enter** for actions. Loose rounds fit a single cell; cartons need four or six cells. **Escape** or **Backspace** opens the field menu. It does not pause the world. [Controls, sizes and developer guide](docs/technical/EXPEDITION_DEVELOPER_GUIDE.md)

**Almond Water:** When sanity is below full, open **I** and right-click Almond Water > **Drink**, or drag it onto the operator portrait. Each drink leaves an empty bottle. Keep it in your pack, face the M.E.G. station cooler within 2 m and press **F** to refill one bottle. The [optional Level 37 test](docs/testing/V0_1_SMOKE_TEST.md#optional-level-37-refill) also accepts **F** while standing in water.

**Carry three rifles:** [Two long guns mount beside the operator and a third fits inside the pack](docs/design/PLAYER_THREE_RIFLES.png). Each faction starts at 48 cells plus eight pockets. At the Turnstile press **I**, then **R** for [six pack upgrades per faction](docs/technical/EXPEDITION_DEVELOPER_GUIDE.md#field-packs). Extract to keep the new bag. Weight slows both walking and sprinting.

**Operator roster:** Outside a raid on the upper floor or at the station, press **O**.
Click one of 25 portraits or use the arrows. **Q** swaps portrait and full body;
hold **J/K** to turn. **E** or **Enter** saves, **O** cancels. Faction and kit stay put.

**Play from Level 0:** use the launcher above rather than accepting a C++ rebuild.
Hold **Shift** to sprint. Look at an object for its mint survey tag. After a fall,
find the striped ladder, face it within two metres and hold **F** until clear.
Hold **Z** for the zone reader (right-click to focus), or **U** for a display-only carbine.
If you already have the project open in UE 5.7 on Windows,
Play `LD_ServiceHalls_Expedition` in **Selected Viewport**, one player, default Player Start.
You start in the yellow offices, not the old menu. **R** shows the way to M.E.G.; **F** at
the amber gate deploys into Level 1. Turn left at spawn to explore the drops instead.
[Level 0 guide](docs/technical/THRESHOLD.md) | [Approach map](docs/design/THRESHOLD.svg)

Press **N** to cycle destinations, **R** for Stable, and **I** to inspect your pack.
Near the personal locker or The Turnstile, **I** opens that station instead.

Look down and press **F** to take loose supplies. **I > right-click > Drop stack**
sets an eligible carried stack on the floor; **Discard one** destroys an item.
Office drops last until deployment, field drops until the run ends.
[Where to test](docs/design/LEVEL_ZERO_LOOT.md) | [Character production guide](docs/technical/CHARACTER_PIPELINE.md)
Explore Sump Gallery, Lost Parcel Bay, Relay Choir and the new Condensate Court.

**Try shooting:** after deployment press **T** to find the training annex. Press **F** at
the blue loan counter, turn toward the three lanes, **L** to load, hold **right click** to aim and **left click** to fire.
Practice gear stays in the annex. In Level 0 offices or Service Halls, use **I > right-click > Equip** or **1** Survey Rifle, **2** Pipe Shotgun, **3** Sawed-Off, **4** Service Pistol. **L** loads matching rounds, hold **right mouse** to aim and click **left mouse** to fire. The station and personal room remain safe.

**Find and fit parts:** Search [lower office cases](docs/design/LEVEL_ZERO_LOOT.md#playable-baseline) or Level 1 cabinets and lockers, or buy parts at the Turnstile. With a gun equipped, right-click a compatible part in **I** and choose **Mount** or **Remove**. With the pack closed, **K** cycles available sights, **X** fits or removes a carried Field Light on a compatible gun, and **G** toggles the beam. **R** still guides home.

[Find guns and ammo](docs/design/GUNS.md#find-and-resupply) | [Field attachments](docs/design/ATTACHMENTS.md#field-kits) |
[Weapon handling](docs/design/WEAPON_PRESENTATION.md) | [Model sources](docs/technical/EXPEDITION_MODELS.md)

[Controls and test](docs/testing/V0_1_SMOKE_TEST.md) | [Floor atlas](docs/design/SERVICE_HALLS_ATLAS.svg) | [Game vocabulary](docs/design/GAME_VOCABULARY.md) | [Current handoff](docs/handoff/CURRENT_STATUS.md)

Codex should use `AGENTS.md` as the persistent project instruction file, then work from the current handoff pack in `docs/handoff/`.

## What This Is

A repo scaffold for starting development of Liminal Dominion Version 0.1.

## What This Is Not

This is not the full game. This is not a finished Unreal build. This repo is the planning, data, prototype, and content scaffold the team is using to build Version 0.1.

## Recommended First Codex Prompt

```text
Read AGENTS.md, then read `docs/handoff/CURRENT_STATUS.md` and `docs/handoff/NEXT_CODEX_TASKS.md`. Continue from the current Unreal graybox, DataTable import, and Blueprint wiring phase rather than restarting the old validation-first scaffold tasks.
```

## Current Prototype Target

- Unreal Engine 5
- Primary playable target: Windows 10/11 PC
- Secondary development target: macOS
- Graybox-only
- Data-driven items/factions
- One faction hub shell
- One personal room shell
- One Level 1 Service Halls raid zone
- One entity
- One extraction loop

## Current Executable Foundation

- Expanded JSON schemas and seed data cover V0.1 items, factions, loot, entities, storage, sanity, extractions, hub upgrades, player state, and run state.
- `scripts/validate_seed_data.py` validates schemas, duplicate IDs, and cross-data references.
- Prototype Python modules model registries, loot rolls, inventory/storage, capped personal-storage overflow, sanity, extraction requirements, project-board contributions, end-to-end run outcomes, and local profile persistence before Unreal integration.
- A content-first UE5 project now exists in `LiminalDominion.uproject`, `Config/`, and `Content/`.
- The current Unreal graybox automation includes shell geometry, route landmarks, and smoke-test step signage inside the repo-owned maps.
- The earlier C++ gameplay scaffold is preserved in `Source_Legacy/` and can be re-enabled later when the Windows toolchain is ready.
- Non-Unreal framework docs and prototypes now cover faction loadouts, no-team-kill social rules, trader purchases, the 21-NPC master roster, NPC/quest contracts, weapons/ammo, Trail String navigation, gun-noise responses, loot density, project-board contribution rules, the playable loop contract, and a local save-profile contract.
- `docs/planning/MISSING_SYSTEMS_ROADMAP.md` tracks the gap between this scaffold, the V0.1 graybox, and the full game.

Start with `docs/SYSTEM_INDEX.md` when handing the project to another AI agent or developer.
The current repo handoff pack now lives under `docs/handoff/` and supersedes the earlier starter-pack framing.

## Local Verification

On macOS Terminal:

```bash
python3 -m pip install -r requirements.txt
python3 scripts/validate_seed_data.py
python3 -m unittest discover -s tests -v
python3 scripts/check_dev_environment.py
python3 scripts/playable_loop_model.py
python3 scripts/persistence_model.py
```

On Windows PowerShell:

```powershell
py -3 -m pip install -r requirements.txt
py -3 scripts/validate_seed_data.py
py -3 -m unittest discover -s tests -v
py -3 scripts/check_dev_environment.py
py -3 scripts/playable_loop_model.py
py -3 scripts/persistence_model.py
```

To run the Windows Unreal startup sequence from the repo:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start_windows_unreal.ps1
```

The current visualization-first startup opens the repo-owned `LD_Hub_Greybox` map by default. If code modules are re-enabled later, the same script will require Visual Studio 2022 build tools and a Windows 10/11 SDK.

See `docs/technical/CROSS_PLATFORM_COMPATIBILITY.md` for macOS Terminal basics, Windows PowerShell equivalents, and the Windows-first build policy.
See `docs/technical/UNREAL_PROJECT_SETUP.md` for the first UE5 editor open, map creation, Blueprint pass, and Windows build gate.
See `docs/technical/INSTALL_UNREAL_MAC.md` for installing Unreal Engine through Epic Games Launcher on this Mac.
See `docs/technical/WINDOWS_UNREAL_HANDOFF.md` for moving setup to a Windows PC with enough storage for Unreal.

## GitHub Sync

This repo is configured for the GitHub remote `https://github.com/The-Daly/liminal.git`.

Use GitHub Desktop for browser/app-based sign-in and pushing without Terminal credential prompts. See `docs/technical/GITHUB_DESKTOP_SETUP.md`.
