# Current Status

## Start here: Service Halls Expedition

The active Windows PIE route includes [three daily Anchor assignments](../design/CONVERGENCE.md), a spatial pack with an operator preview, and a field menu with a guarded exit. See the [field kit guide](../technical/EXPEDITION_DEVELOPER_GUIDE.md) and [repeatable tests](../testing/V0_1_SMOKE_TEST.md#repeatable-verification). The older Blueprint menu and DataTable milestones below are separate from this editor runtime.

Double-click [Play Liminal.cmd](../../Play%20Liminal.cmd) for immersive editor play. [Latest captures](../design/EXPEDITION_GALLERY.md) | [Level 0 stack](../design/LEVEL_ZERO_STACK.svg) | [Reference logbook](../design/VIDEO_LOGBOOK.md) | [Liminality review](../design/LIMINALITY_REVIEW.md).

Outside an expedition, O opens the operator fitting view. C inside Quarters C opens the workbench. Room upgrades, collected decor and appearance persist locally. Paint tags are session-only. A single optional survey group can cross a remote field wing; the main extraction path does not require combat with it.

The active Windows UE 5.7 startup map is `LD_ServiceHalls_Expedition`. Use **Play > Selected Viewport**, one player, default Player Start. This slice starts in Level 0, not in the older menu. Press R to reach the M.E.G. field station or turn left for the pits. The three legacy maps remain separate.

- [Test and controls](../testing/V0_1_SMOKE_TEST.md), [floor atlas](../design/SERVICE_HALLS_ATLAS.svg), [vocabulary audit](../design/GAME_VOCABULARY.md).
- [Service Halls field guide and seven PIE views](../design/HALLS_FIELD_GUIDE.md): H cycles six optional encounter sites, G toggles the light, B cycles four supply detours. The Stalker and first Receiving haul are unchanged. These extensions use the editor adapter, not new seed entities or a packaged runtime.
- [Level 0 guide and Unreal captures](../technical/THRESHOLD.md) | [Approach map](../design/THRESHOLD.svg) | [Level 1 viewer](../design/HALLS_VIEWER.html). The map contains 107,518 batched instances. Each of the first three layers has separate chambers for two single shafts, a narrow crossing and nine wall-to-wall openings with only 47 cm crossings. The entrance floor has suspended acoustic tiles and four modeled fluorescent fixture states. The carpet uses a world-aligned loop pile and a separate wear mask. The four office layers have distinct 558 m square maze wings. The three deeper floors have faster sanity drain, better cases and more access points to the same Service Halls. These are not four new levels.
- Level 1 has 1,893 expedition cells plus nine hub cells, each 8 m square. The two-entry gallery adds 282 cells without shortening the seed routes. Condensate Court adds 97 cells along two approaches off the Spine. The 17-cell annex joins the eastward approach once and does not shorten the route between footholds. Centerline estimates at 2.5 m/s: 9:01 from Receiving to Stable, 11:57 archive to exchange, 13:46 archive to route wall, 11:25 exchange to route wall. Models exclude looting, detours and diagonal cornering.
- Carried [field guns](../design/GUNS.md#current-expedition) work in Level 0 offices and Service Halls, not at the station or in personal quarters. Search [sparse cases](../design/LEVEL_ZERO_LOOT.md#playable-baseline) below the surface or buy [parts](../design/ATTACHMENTS.md#field-kits) at the Turnstile. Open I, right-click a weapon to equip and right-click a part to mount. L loads, hold right mouse for ADS, left click fires.
- T guides to training. E borrows a range-only pistol with 16 rounds. A real Service Pistol uses carried Crude 9mm and can briefly interrupt the Stalker, not kill it. Station residents and friendly patrols are protected. Rival surveyors can fall and be searched. V cycles the armor mannequin. A carried padded vest now covers parts of the chest and back against warned Stalker hits. See [light, sound and texture sources](../research/LEVEL1_ART_AUDIO.md).
- [Model pipeline](../technical/EXPEDITION_MODELS.md): original Service Pistol, glove, three crew kits and moving Flicker silhouette. O at the station previews the three animated operator kits. The playable pawn stays first-person. The same rigs serve the 21 residents. The service props and calibration target are separate assets. [Weapon presentation](../design/WEAPON_PRESENTATION.md) separates implemented controls from proposed systems.
- [Character lab](../design/CHARACTER_PIPELINE.md): separate Patrol skeletal proof, multi-angle PIE capture and removable equipment fit tests. Inspect `Content/Expedition/CharacterLab/SK_LD_PatrolProof`. This is not the field roster, a production animation set or live armor.
- I opens the pack, personal locker or Turnstile according to proximity. The trader sells eleven seeded goods for carried tickets and buys scrap and battery packs. Transfers and trading do not pause the world. The survival cabinet and security locker use their own loot tables.
- This is **one resident level**. No stream, server, recruitment, faction switching, cross-level capital, full trader or packaged build is claimed. A fading return masks relocation within that same map. Research: [early levels](../research/EARLY_LEVELS.md), [deep routes](../research/DEEP_ROUTES.md), [optional puzzles](../research/PUZZLES.md). The source summary is available, not the complete build transcript.
- Gameplay is an editor Python adapter (`Content/Python/ld_expedition.py`) using the existing seed registry through `scripts/expedition_run.py`. No transient Python row definitions are loaded on startup. This does not resolve production DataTable imports. Local saves are separate files under `Saved/ServiceHalls/` for meg, bntg and clippers. [Parallel level development](OTHER_LEVELS.md) has its own worktree.
- Source: `scripts/service_halls_plan.py`, `expedition_scene.py`, posts, dressing, cast, threat and guide. The map and materials are tracked. Rebuilding overwrites the generated map. Preserve manual changes separately first.

## Project State

- Platform focus: Windows + Unreal Engine 5.7.
- Project mode: content-first, Blueprint-first graybox prototype.
- Active Unreal project: `LiminalDominion.uproject`.
- Active git branch target: `main`.
- Current Unreal direction: build the first readable playable loop, not final art and not multiplayer.

## What Exists Now

### Repo + Validation

- Seed validation, cross-reference checking, duplicate-ID checking, and Unreal CSV export are working.
- `py -3 scripts/preflight_release.py` passes on Windows.
- The repo-side Python layer covers inventory, capped storage overflow, sanity, extractions, project-board contribution, playable-loop simulation, persistence payloads, loadouts, loot density, navigation markers, weapons/ammo, and social rules.

### Unreal Project

- The original hub is available manually as `LD_Hub_Greybox`.
- Repo-owned maps exist:
  - `Content/Maps/LD_Hub_Greybox.umap`
  - `Content/Maps/LD_PersonalRoom_Greybox.umap`
  - `Content/Maps/LD_Level1_ServiceHalls_Greybox.umap`
- Placeholder Blueprint assets exist under `Content/Blueprints`.
- Placeholder UI widgets exist under `Content/UI`.
- Frontend shell widget targets are now defined for title, server browser, character selection, faction selection, character setup, main player menu, deploy, stash, and settings.
- Blueprint data-contract variables now exist on the first-wave interaction actors, the player shell, the game mode shell, the menu flow controller, and the serious frontend widgets.
- The placed graybox actors are now stamped with repo-owned prompts, run IDs, extraction IDs, storage IDs, hub-upgrade IDs, and map-return paths.
- The automated graybox pass now stamps:
  - shell geometry
  - route landmarks
  - objective pads
  - smoke-test signage
  - first-pass interaction metadata on placed Blueprint instances
  - a serious frontend staging wing inside the hub with menu controller placement and operator/faction preview anchors

### Current Unreal Automation

- `scripts/start_windows_unreal.ps1`
  - validates data, exports CSVs, ensures repo-owned folders exist, launches Unreal
- `scripts/run_unreal_first_pass.ps1`
  - creates placeholder Blueprint and widget assets if missing
- `scripts/run_unreal_blueprint_data_wiring.ps1`
  - adds the first Blueprint-side data variables needed for the deploy -> loot -> extract -> store -> contribute loop
- `scripts/run_unreal_frontend_shell_pass.ps1`
  - refreshes the serious frontend shell widgets, main-menu visual layout, menu controller variables, and default frontend state
- `scripts/run_unreal_main_menu_visual_pass.ps1`
  - rebuilds `WBP_MainPlayerMenu` into the current operations-console layout with live Level 1 backdrop framing
- `scripts/run_unreal_ingame_menu_spawn.ps1`
  - rebuilds and places the working Level 1 menu-boot path, including `BP_MainMenuPawn` and the current operations overlay render path
- `scripts/run_v01_smoke_check.ps1`
  - validates seed data, exports Unreal CSVs, runs unit tests, and prints the exact manual smoke-test route
- `scripts/run_unreal_frontend_state_defaults.ps1`
  - stamps default title/server/faction/character/main-menu values into the frontend controller and widgets
- `WBP_CharacterSelection`
  - now exists as a dedicated shell between server browser and faction selection/main player hub
- `scripts/run_unreal_data_bootstrap.ps1`
  - now attempts the eight-table Unreal import pass through either native row structs or editor-authored struct assets, and fails with a precise status message when neither path is ready
- `scripts/run_unreal_graybox_layout.ps1`
  - stamps the current map shell, route layout, smoke-test path markers, and first-wave interaction metadata

## What Is Working

- Windows-first repo workflow
- clean local commits and pushes to GitHub
- Unreal opens from the repo-owned project
- graybox maps exist and are versioned
- placeholder hub/personal-room/service-halls spaces exist
- route readability and playtest signage now exist in the maps
- first-wave Blueprint assets now carry instance-editable data variables for prompts, IDs, and target map paths
- the current graybox maps now place deployment, loot, extraction, storage, project-board, and Flicker Stalker actors with loop-specific metadata
- `Config/DefaultGame.ini` now points at the intended DataTable asset paths and the default map/run IDs for the V0.1 loop
- persistent-world contract seeds now exist for server realms, wipe schedules, minimal character appearance presets, and menu routes
- repo-side menu helpers now generate title copy, server browser summaries, faction-lock warnings, character setup defaults, main-menu snapshots, and saved frontend session state
- repo-side menu helpers now also expose validated target-route and back-route decisions for the serious frontend flow
- repo-side operations-hub helpers now expose left-rail nav, center deployment brief, right-rail operator status, and footer telemetry defaults
- the hub now contains a repo-owned serious frontend staging area for title/server/faction/character/main-menu visualization
- the frontend controller and serious widgets now carry repo-owned default realm/faction/wipe/callsign state, route-target defaults, and operations-hub dashboard text in their class defaults
- `BP_MainMenuPawn` and `BP_LDGameMode` belong to the old menu experiment. Do not assume the main widget is available in every checkout or that menu boot works.
- `Content/Python/ld_playable_loop_runtime.py` now bridges the repo-side loop models into PIE for a graybox runtime path covering deploy, loot, sanity, extract, deposit, and board contribution flow
- repo-side smoke-test preparation now has a single repeatable command plus a written manual checklist
- repo-side simulation of the intended loop exists

## What Is Not Done Yet

- DataTables are still not safely imported into Unreal as assets under `Content/Data`.
- The serious frontend exists as a repo-side shell target, not yet as a fully interactive menu implementation.
- The serious frontend now has repo-backed state and summary helpers plus runtime menu-state switching, but its UMG graphs are still shell-level rather than a final viewport-driven implementation.
- The serious frontend now has an in-world staging space and preview-anchor placements, but it is still not a clickable UMG flow yet.
- Most Blueprint actors now have their data contracts in place, but they still need final graph-level behavior rather than the current Python-assisted graybox runtime.
- Production Blueprint equivalents of the tested expedition interactions are still outstanding.
- SaveGame and persistence are not yet bridged through Blueprint runtime behavior.
- HUD widgets exist but are not yet driving a real player loop.

## Current Blockers

### DataTable Import

- Automated Python DataTable import is now reproducibly crashing in UE 5.7 during `DT_Items` import when Python-generated row structs are used.
- `Content/Python/ld_datatable_rows.py` now covers the first eight loop-critical table shapes, but it remains a field reference, not the safe final import path.
- `scripts/run_unreal_data_bootstrap.ps1` now supports the correct replacement targets and reports the exact missing row-struct path instead of silently succeeding.
- `docs/technical/DATATABLE_IMPORT_FIX_PLAN.md` now defines the safe editor-authored struct replacement path for the loop-critical tables.
- A minimal native row-struct module scaffold now exists under `Source_DormantDataRows/`, but it is archived out of the active Unreal load path and local compilation is still blocked by the installed Visual Studio C++ toolchain version.

### Blueprint Wiring

- The world is readable enough to test flow, and the placed actors now know which run/item/extraction/storage records they represent.
- The next high-value step is interaction graph wiring, not more static layout.

## Most Important Current Files

- `docs/status/Liminal_Project_Status_2026-05-10.xlsx`
- `docs/systems/PLAYABLE_LOOP_CONTRACT.md`
- `docs/technical/UNREAL_PROJECT_SETUP.md`
- `Config/DefaultGame.ini`
- `Content/Python/ld_datatable_rows.py`
- `scripts/unreal_first_pass_setup.py`
- `scripts/unreal_blueprint_data_wiring.py`
- `scripts/unreal_data_bootstrap.py`
- `scripts/unreal_graybox_layout.py`
- `scripts/frontend_menu_model.py`
- `scripts/persistent_world_model.py`
- `scripts/persistence_model.py`
- `generated/unreal_datatables/`

## Immediate Direction

The repo is ready for a Codex pass focused on:

1. replacing the crashing Python-row-struct DataTable import path with editor-authored or native structs
2. turning the menu controller and serious frontend widgets into an actual title -> server -> faction -> character -> main-menu flow
3. turning the stamped Blueprint metadata into real deployment, loot, extraction, storage, and board behavior
4. matching the expedition regression in a packaged Windows build
