# Liminal Dominion | Game vocabulary

[Decisions](#implementation-conflicts) | [Run](#run-and-survival) | [Atlas](#level-1-atlas) | [Travel](#seamless-travel) | [Factions](#factions-and-squads) | [Storage](#storage-and-projects) | [Items](#item-register) | [Loot](#loot-and-trade) | [People](#people-and-services) | [Quests](#quest-log) | [Realms](#realms-and-operators) | [UI](#player-language) | [Future](#future-world) | [Build](#build-terms)

**Locked** = rule in this checkout. **Slice** = V0.1 target or seed value, not proof of implementation. **Planned** = design, schema option or placeholder only. **Conflict** = sources differ or a dependency is missing. Section links apply to every entry below them. Backticks identify internal keys, not player copy.

Authority: [AGENTS](../../AGENTS.md), [source summary](../source_truth/SOURCE_OF_TRUTH_SUMMARY.md), [locked systems](LOCKED_SYSTEMS.md), [scope](MVP_SCOPE_LOCK.md), then [handoff](../handoff/CURRENT_STATUS.md), [system contracts](../SYSTEM_INDEX.md) and seeds. See the [current atlas](SERVICE_HALLS_ATLAS.svg) for the built floor, rather than relying on the original graph's route times.

**Source boundary:** no complete build transcript was identifiable in the checkout or companion reference folder. This is not a transcript-verified inventory. External comparisons below use **Fresh** = sibling project under `Documents/Unreal Projects/Liminal Dominion/` (its own `AGENTS.md`, `GAME_OVERVIEW.md`, `BUILD_PLAN.md`), **Ref** = its historical `Reference/` folder. Those files are not repo overrides.

## Implementation conflicts

| Conflict | Evidence and consequence |
|---|---|
| Distance vs footprint | [Scale plan](LEVEL1_SCALE_AND_FACTION_LAYOUT.md) and [level_layouts](../../data/seed/level_layouts.seed.json) say about 850 x 650 m; centers span 860 x 1,030 m before room extents. Do not crop distant areas to nominal bounds. Direct gate to stable is 220 s, not 7-10 min. [Route helper](../../scripts/level_layout_model.py) treats all edges as two-way and ignores gates. Clippers only connect via Hidden edges; the graph cannot prove standard-route spacing. Measure all three pairs on foot. |
| Hub vs foothold | [Base guide](FACTION_BASE_STYLE_GUIDE.md) describes small objective pockets, not three adjacent full bases. Preserve widely separated approaches; distance does not authorize raids or a generator. [Deferred list](../../tasks/deferred/DO_NOT_BUILD_YET.md) defers procedural generation; Fresh plan milestone 3 requires it. |
| Boot vs deploy | [Expedition](../../Content/Python/ld_expedition.py) starts in the field station. Walk through the bulkhead to deploy. Extraction fades back to the same map's storage alcove. The old three-map/menu bridge is separate. |
| Death vs protected tools | All four FactionTool rows say `can_be_lost_on_death=false`; [inventory](../../scripts/inventory_model.py) clears everything carried per lock. Expedition reissues a temporary field kit at deployment. There is no insured slot. |
| Starter vs crate | [Faction contract](../systems/FACTION_SYSTEM.md) and appearance say Crowbar; faction seed gives Salvage Kit. Only seeded crowbar drop is inside the crowbar-gated crate. No quest awards it despite QuestReward tag. Pry Rights has no normal bootstrap. Chalk is not a starter either. |
| Location keys | Supply crate zone `broken_trader_kiosk`, trader location `level1_broken_trader_kiosk`, roster `ticket_trader_kiosk`, layout `bntg_broken_trader_kiosk` and hub trader placeholder are not interchangeable lookups. |
| Hidden cost | [Extraction helper](../../scripts/extraction_model.py) and PIE check possession, not consumption. Fresh plan says costs one. [Blockout](FIRST_LEVEL_BLOCKOUT.md) mentions other tools; clues do not replace the seeded ticket requirement. Do not silently charge it. |
| Team damage | Local lock and [social_rules](../../data/seed/social_rules.seed.json) prohibit it. Fresh AGENTS permits it with killer-only standing penalties, self-defense exception and escalating service restrictions. Incompatible rulesets; keep local protection here, confirm authority before multiplayer. |
| Quartermaster and board | Scope says Tom; roster and quests use Marrow Vell. Player and lamp seeds are M.E.G.-only, not three faction-specific loops. Do not imply other factions own that board. |

## Run and survival

[Journey](V0_1_PLAYER_JOURNEY.md) / [loop](../handoff/VERSION_0_1_PLAYABLE_LOOP.md) / [contract](../systems/PLAYABLE_LOOP_CONTRACT.md) / [enemy](FIRST_ENTITY.md) / [run_state](../../data/seed/run_state.seed.json) / [player_state](../../data/seed/player_state.seed.json) / [sanity](../../data/seed/sanity.seed.json) / [entities](../../data/seed/entities.seed.json) / [noise_responses](../../data/seed/noise_responses.seed.json)

- **Locked: Liminal Dominion / The Backrooms**: extraction survival in disorienting indoor spaces. **PvPvE** means rival players plus environmental and entity threats; the local slice tests the latter.
- **Deploy** starts a **run** (one expedition). **Loot** moves finds into carried inventory. **Extract** ends the run alive with that inventory, not automatically banked. **Hard loss / death** ends it without carried gear. Return to the Personal Room, deposit, contribute, repeat. A faction raid is a separate event.
- **Slice: Player State** (`player_state_v0_meg`) binds faction, storage and starting sanity. **Run State** (`run_level1_service_halls_v0`) binds level, loot, exits, entity and survival rules.
- **Sanity**: 0-100 mental stability, starts at 100, drains 4/min; low threshold 30, false sightings possible. **Almond Water** restores 25. **Sanity collapse** at zero triggers death in the proximity bridge, not a locked universal outcome; Fresh overview leaves it open. At base drain alone 100 lasts 25 minutes.
- **Flicker Stalker**: only slice entity. Patrol, perceive noise or player, chase, attack close, return after losing target. **Flicker event** raises detection. Hide, move quietly, read scanner/camera clues. Threaten North and Utility, never camp arrival or stable exit. Proximity drain alone is not that AI.
- **Field gunshot response (PIE)**: None 50 (echo only), DistantCreature 20, Scream 12, Banging 10 (audio cues), EntityApproach 8 (investigate the last noise within Flicker patrol bounds). Practice shots do not roll. Explosion, ToolBreak and EntityLure are [schema sources](../../data/schemas/noise_response.schema.json), not guaranteed encounters.
- **Service Pistol (PIE)**: eight rounds loaded from the pack, one Crude 9mm per shot. Hits interrupt the Flicker Stalker for 1.5 s, not a kill. Repeated hits during stagger do not extend it. No faction damage.

## Level 1 atlas

[Blockout](FIRST_LEVEL_BLOCKOUT.md) / [scale and topology](LEVEL1_SCALE_AND_FACTION_LAYOUT.md) / [level_layouts](../../data/seed/level_layouts.seed.json)

**Locked scope:** Level 1 Service Halls (`level1_service_halls`) is a subsection, not the entire setting. **Hub Deployment Gate** is the base threshold; **Hub Arrival Gate** is its far side. Coordinates are provisional meters (100 Unreal units/m).

**Condensate Court**: two winding approaches to a heat-exchanger bay off the Spine, 744 m from Receiving by the shortest grid route. An optional wing, not a faction foothold or a new extraction.

**Training annex** is a local detour, not a new seed zone. From Receiving: 24 m east, then 36 m north to the loan counter. Press T for the approach, F to borrow. The [range drill](../testing/V0_1_SMOKE_TEST.md#training-and-field-fire) is separate from progression. Visual and audio references: [Level 1 research and sources](../research/LEVEL1_ART_AUDIO.md).

| Slice landmark | Center x, y | Meaning | Zone key |
|---|---:|---|---|
| Hub Arrival Gate | 0, 0 | Run start sealed-room buffer | `hub_arrival_gate` |
| Main Service Spine | 220, 70 | Main navigation artery | `main_service_spine` |
| Service Hall North | 240, 270 | North branch and route split | `service_hall_north` |
| Fogged Storage Bay | -90, 250 | Loot and sightline tension | `fogged_storage_bay` |
| M.E.G. Archive Office | 70, 470 | M.E.G. foothold and scanner/archive objective | `meg_archive_office` |
| Flicker Corridor | 500, 340 | Flicker Stalker patrol lane | `flicker_corridor` |
| Utility Room Cluster | 620, 70 | Mechanical loot rooms and lockers | `utility_room_cluster` |
| B.N.T.G. Broken Trader Kiosk | 540, -190 | B.N.T.G. foothold and salvage/trader objective | `bntg_broken_trader_kiosk` |
| Abandoned Theater Corner | 140, -210 | Movie Ticket and relic flavor pocket | `abandoned_theater_corner` |
| Crawlspace Route | 220, -420 | Hidden route and disorientation pocket | `crawlspace_route` |
| Clippers Route Wall | 470, -520 | Clippers foothold and chalk/camcorder route language | `clippers_route_wall` |
| Stable Extraction | -240, 90 | Reliable return extraction | `stable_extraction` |
| Hidden Ticket Booth Exit | 40, -560 | Conditional hidden extraction | `hidden_ticket_booth_exit` |

**Main** = regular corridor; **Side** = branch; **Danger** = exposed connector, not mandatory; **Hidden** = discovered shortcut; **Extraction** = exit approach. **Service Hall Corridor** is the spine; **Utility Rooms** means the cluster. **Landmark strength** (Low/Medium/High) describes orientation value. Loops, repeating doors and interrupted sightlines should disorient without random relocation.

**Working targets:** gate to stable 7-10 min; cross-foothold 9-14, never below 9 by standard cautious routes, including future major entrances. Hidden routes 4-7; landmark every 90-150 seconds; recovery 4-8 min. Normal run 18-32 min, not the [10-minute readability test](../planning/MISSING_SYSTEMS_ROADMAP.md) or the 30-60 minute onboarding session.

**Level 1 Service Halls Sanity** is the named drain and recovery profile for this zone, not a second meter.

## Seamless travel

[Transition rules](../technical/SEAMLESS_TRANSITIONS.md) / [extractions](../../data/seed/extractions.seed.json) / [schema](../../data/schemas/extraction.schema.json)

**Locked: on foot, diegetic**. A seam is a physical threshold hiding streaming. No conventional loading screen, vehicles or mounts. Hidden describes discovery; Conditional describes a gate.

| Pattern | Definition and use |
|---|---|
| A: Sealed-Room Buffer | Close a corridor, elevator or stairwell around the player. Slice deployment and **Service Door Return** (Stable Extraction, no item, `extract_level1_stable_service_door`). |
| B: Async Predictive Stream | Preload ahead of an approaching player along a sightline or corridor. Planned stub. |
| C: Portal Geometry | Short visible seam between hub and personal room. Planned. |
| D: Distortion Mask | Hide transfer in a no-clip or anomaly effect. **Hidden Ticket Booth Exit** (`extract_level1_hidden_ticket_booth`) is Conditional: require carried Old Movie Ticket; missing means stay in the run. |

## Factions and squads

[Identity](FACTION_BASE_STYLE_GUIDE.md) / [Clippers base](CLIPPERS_BASE_STYLE.md) / [social rules](../systems/SOCIAL_AND_TEAM_SAFETY.md) / [factions](../../data/seed/factions.seed.json) / [social_rules](../../data/seed/social_rules.seed.json) / [navigation_markers](../../data/seed/navigation_markers.seed.json)

| Locked name | Role, slice loadout plus Flashlight | Foothold to planned base and upgrades |
|---|---|---|
| M.E.G. (`meg`) | Research, safety, Entity Scanner | NW Archive Office to field office: Archive Terminal logs, Scanner Lab research, Medical Bay care, Security Checkpoint defense. |
| B.N.T.G. (`bntg`) | Trade, salvage, Salvage Kit | East Broken Trader Kiosk to guarded depot: Trader Market stock, Ticket Exchange trade, Shared Armory gear, Workshop crafting. |
| Clippers (`clippers`) | Scouts, route-running, Camcorder | SE Route Wall to southern vertical scrap settlement. Route mast orients; Tape Board records paths, Chalk Network marks them, Shortcut Den links them. Hall Runners is obsolete (Ref README). |

**Locked:** same faction means allies, friendly fire and team killing off, including guards. **Planned: Faction-Safe Squads** are opt-in groups of up to four allies. Radio requires equipment (no seeded radio), SquadOnly, not FactionWide or LocalProximity. SquadPing shares a point; QuestIntent shares objectives. **Trail String** marks up to 40 segments for one hour, SelfAndSquad, not public.

## Storage and projects

[Storage](../technical/STORAGE_ARCHITECTURE.md) / [save model](../../scripts/persistence_model.py) / [storage](../../data/seed/storage.seed.json) / [hub_upgrades](../../data/seed/hub_upgrades.seed.json)

- **Starter Backpack / Carried**: 8 x 6 cells, eight 1 x 1 pockets and two long-gun mounts for all factions. **Comfort** = 25 kg before movement slows; **limit** = 40 kg. [Six upgrade grades](../technical/EXPEDITION_DEVELOPER_GUIDE.md#field-packs) expand the grid to 96 cells and the limit to 80 kg. **Stack** = same-item quantity up to its stack limit. **Overflow** stays at source; only confirmed quantities move.
- **Personal Safe Room** is the never-raidable space. **Personal Room Storage / Personal Stash** is its capped inventory. Tier 0: 5,000 tickets, 50 water, 200 bulk salvage, 18 weapons, 20 armor plates, 1,500 ammunition. Conflict: unlimited relics in prose vs 999999 in data and 80 fallback slots in code.
- **Shared Faction Storage / Faction Vault Placeholder**: larger pool (200 slots, 1,000 weight), unaffected by individual death. **Online presence gate**: faction hubs and expansion bases only raidable with an owning member online. Not a V0.1 raid system.
- **Deposit** protects loot. **Project Board / Contribute** spends eligible supplies on shared progress. **Signal Lamp Project** (`hub_project_board_signal_lamp_v0`): 25 tickets plus 5 Scrap Metal in stages; completion lights the deployment gate. **SaveGame** records faction, stash, partial/completed upgrades and run history locally.

## Item register

[items](../../data/seed/items.seed.json) / [item schema](../../data/schemas/item.schema.json). **Movie Tickets** is the locked currency; Old Movie Ticket is the spendable unit, Golden Admit-One Ticket is a trophy. Common through VeryRare indicate scarcity; Quest is a special tag, RelicClass a collectible. Display locations are room props, not insurance.

| Seed name | Class / rarity | Use | Item key |
|---|---|---|---|
| Old Movie Ticket | Currency / Common | A faded movie ticket accepted by most traders. | `currency_old_movie_ticket` |
| Almond Water | Consumable / Uncommon | Restores sanity and supports survival in the Backrooms. | `consumable_almond_water` |
| Flashlight | Tool / Common | Basic light source. | `item_flashlight` |
| M.E.G. Entity Scanner | FactionTool / Quest | Starter scanner used to detect nearby entity activity. Display: Desk. | `tool_meg_entity_scanner` |
| B.N.T.G. Crowbar | FactionTool / Quest | Starter salvage tool for crates, doors, and scrap. Display: WallRack. | `tool_bntg_crowbar` |
| B.N.T.G. Salvage Kit | FactionTool / Quest | Starter salvage identity kit. It does not pry open reinforced supply crates. Display: Desk. | `tool_bntg_salvage_kit` |
| Clippers Camcorder | FactionTool / Quest | Starter camcorder used to capture route evidence and reveal hidden clues. Display: TapeShelf. | `tool_clippers_camcorder` |
| Chalk Bundle | Tool / Common | Used by Clippers to mark routes. | `item_chalk_bundle` |
| Trail String Spool | Navigation / Uncommon | Temporary self/squad-visible route string that expires after one hour. | `item_trail_string_spool` |
| Battery Pack | Resource / Common | Basic power source for prototype tools and lights. | `item_battery_pack` |
| Scrap Metal | Resource / Common | Bulk salvage used for hub projects and trade. | `item_scrap_metal` |
| Gunpowder Pouch | Resource / Uncommon | Unstable powder used for crude ammunition crafting. | `item_gunpowder_pouch` |
| Spent Casings | Resource / Common | Recovered casings for improvised ammunition. | `item_spent_casings` |
| Crude 9mm Rounds | Ammo / Uncommon | Unreliable handmade 9mm ammunition. | `ammo_9mm_crude` |
| Crude Rifle Rounds | Ammo / Rare | Loose Survey Rifle ammunition. | `ammo_rifle_crude` |
| Crude Shells | Ammo / Rare | Improvised shells for rare shotgun-class weapons. | `ammo_shell_crude` |
| Service Pistol | Weapon / Rare | A battered pistol recovered from a maintenance locker. Display: WallRack. | `weapon_service_pistol` |
| Survey Rifle | Weapon / VeryRare | Twelve rounds, optional reflex sight or scope. | `weapon_survey_rifle` |
| Sawed-Off | Weapon / Rare | Two shells and fixed sights. | `weapon_sawed_off` |
| Pipe Shotgun | Weapon / VeryRare | A crude, loud emergency weapon best treated as a last resort. Display: WallRack. | `weapon_pipe_shotgun` |
| Field Light | Attachment / Uncommon | Mountable light, distinct from the handheld Flashlight. | `attachment_light` |
| Reflex Sight | Attachment / Rare | Sight for the Survey Rifle or Pipe Shotgun. | `attachment_reflex` |
| Survey Scope | Attachment / VeryRare | Magnified sight for the Survey Rifle. Replaces the reflex sight. | `attachment_scope` |
| Scrap-Padded Vest | Armor / Rare | Improvised early armor with poor comfort and modest protection. Display: ArmorHook. | `armor_scrap_padded_vest` |
| Golden Admit-One Ticket | Relic / RelicClass | A pristine gold ticket stamped with an unreadable theater name. Display: GlassCase. | `relic_golden_admit_one_ticket` |

## Loot and trade

[Economy](../systems/ECONOMY_AND_TRADER_SYSTEM.md) / [equipment](../systems/WEAPONS_AMMO_AND_CONTAINERS.md) / [loot_density](../../data/seed/loot_density.seed.json) / [loot_tables](../../data/seed/loot_tables.seed.json) / [containers](../../data/seed/containers.seed.json) / [traders](../../data/seed/traders.seed.json) / [ammo](../../data/seed/ammo.seed.json) / [weapons](../../data/seed/weapons.seed.json) / [crafting_recipes](../../data/seed/crafting_recipes.seed.json)

**Level 1 Slim Scarcity**: 38% container spawn chance; loot weights are relative odds, not carried mass. Basic pool = tickets, water, chalk, batteries, scrap and rare relic. **The Turnstile** sells at stock price, not resale value. TheaterCache and Toolbox are unseeded types.

- **Storage Cabinet**: Common cabinet for survival supplies and occasional crude ammo. Pool: `loot_level1_cabinet_survival`.
- **Security Locker**: Rare locker that may contain ammo or a damaged service pistol. Pool: `loot_level1_locker_security`.
- **B.N.T.G. Supply Crate**: Break-open supply crate requiring the crowbar. Pool: `loot_level1_crowbar_supply_crate`.
- **Craft Crude 9mm Rounds**: Basic ammo crafting recipe for the V0.1 economy framework.
- **Craft Crude Shells**: Workshop-gated shell recipe for later hub progression.

**PIE:** Service Pistol uses Crude 9mm. Hold right mouse to aim down sights (ADS); release for point firing. See the [weapon breakdown](WEAPON_PRESENTATION.md) for ergonomics, recoil, ballistic and mounting terminology. [Carried guns](GUNS.md#current-expedition) work in the Level 0 offices and on deployment. Each [mounted part](ATTACHMENTS.md#field-kits) reserves a real pack item. Crowbar combat remains planned. Acquisition tags do not guarantee a working gameplay path.

## People and services

[Roster](MASTER_NPC_ROSTER.md) / [npcs](../../data/seed/npcs.seed.json) / [npc_roster](../../data/seed/npc_roster.seed.json). Only Marrow is in the runtime NPC seed. Other roster roles are planned or trader data. Neutral means unaffiliated, not a fourth faction.

| Name | Affiliation / post | Function |
|---|---|---|
| Marrow Vell | hub quartermaster corner | Main V0.1 quartermaster and first five quest giver. |
| The Turnstile | ticket trader kiosk | Ticket-based survival trader. |
| Sera Latch | meg triage desk | Medic-researcher who teaches sanity survival and post-run recovery. |
| Orin Mapwake | meg map wall | Map archivist for route quests and level-return objectives. |
| June Brightwire | meg radio bench | M.E.G. comms vendor and radio upgrade contact. |
| Voss Halden | meg checkpoint | Security recruit for hub defense tutorials. |
| Cass Bracket | bntg parts counter | Parts trader for ammo crafting and repair economies. |
| Iva Lockgrail | bntg crate office | B.N.T.G. crate boss who introduces paid security escorts later. |
| Bram Fusewick | bntg ammo stall | Ammo crafter and rare weapon vendor. |
| Milo Pawnlight | bntg guard window | Security broker for future hireable guards. |
| Tessa Rivet | bntg market gate | Hireable B.N.T.G. guard archetype. |
| Rook Twine | clippers route wall | Route mentor for Trail String and hidden path quests. |
| Veya Skipjack | clippers thread counter | Navigation trader for chalk, string, and route tools. |
| Hollis Camber | clippers camcorder wall | Camcorder specialist and hireable scout. |
| Dax Understep | clippers back door | Hireable route guard for scout squads. |
| Noma Reel | clippers tape bench | Camcorder, battery, and footage vendor. |
| Harlan Nightdesk | neutral guard board | Neutral broker for future faction-safe security hiring. |
| Maud Static | neutral radio nook | Neutral radio technician for squad communication quests. |
| Ozra Candle | neutral water shelf | Neutral survival supply vendor. |
| Calder Bellmark | neutral drill space | Neutral hireable security trainer. |
| Elian Palecheck | neutral lost and found | Lost-and-found quest giver for recovery tasks. |

**Locked:** Wild NPCs appear by level. Trainer teaches, Quest-Giver assigns work, Recruitable joins through quests only. Hub Stock exceeds Wild Stock; recruited contacts give ongoing quests. NPC Quarters limit residents by tier. Security brokers sell temporary contracts, never recruits. Compatibility concerns cohabitation; loyalty measures commitment.

## Quest log

[Quest contract](../systems/NPC_AND_QUEST_SYSTEM.md) / [quests](../../data/seed/quests.seed.json). Marrow Vell's planned objectives, not evidence of connected levels.

- **Still Water**: Extract from Level 1 with Almond Water to prove the player can find water and return alive. ExtractWithItem x1. Reward: 15 Old Movie Ticket.
- **The Floor Gives Way**: Find a weak floor hole and fall into a deeper pocket, introducing vertical danger. UseTransition x1. Reward: 20 Old Movie Ticket.
- **Back to One**: Return from a deeper pocket or adjacent level route back to Level 1. ReturnToLevel x1. Reward: 1 Trail String Spool.
- **Pry Rights**: Locate a crowbar and use it to open a supply crate. ExtractWithItem x1, OpenContainer x1. Reward: 8 Crude 9mm Rounds.
- **Ticket Hunger**: Find enough Movie Tickets to buy survival gear from The Turnstile. ExtractWithItem x25. Reward: 1 Almond Water.

## Realms and operators

[Frontend contract](../systems/PERSISTENT_WORLD_FRONTEND_CONTRACT.md) / [server_realms](../../data/seed/server_realms.seed.json) / [wipe_schedules](../../data/seed/wipe_schedules.seed.json) / [character_appearance](../../data/seed/character_appearance.seed.json) / [profile](../../data/examples/character_profile.example.json)

**Realm** = isolated progression domain. Official Realm NA-01 (US East) and Community Realm Rustwater Lab (US Central) model 90 seats, 30 per faction. **Faction switch** requires full Realm reset; planned character lock prevents switching until mass wipe. Official Biannual Wipe and Community Biannual Wipe mean every TWO years despite wording. **Callsign** = operator name, e.g. Archive-Delta.

- **M.E.G. Field Operator**: Restrained M.E.G. operator preset for players or archive/security NPC reuse.
- **M.E.G. Archive Staff**: NPC-facing archive preset built from the same minimal parts library.
- **B.N.T.G. Salvage Runner**: Utility-first B.N.T.G. preset for operators, traders, and handlers.
- **B.N.T.G. Market Clerk**: Counter and broker NPC preset sharing the B.N.T.G. preset framework.
- **Clippers Route Runner**: Route-runner preset built for player operators and scout NPCs.
- **Clippers Route Scribe**: NPC-facing route-wall and path-scribe preset sharing the same minimalist framework.

## Player language

[Operations](OPERATIONS_HUB_LAYOUT_SPEC.md) / [copy](../../scripts/frontend_operations_hub_model.py) / [inventory UI](../systems/TRADER_STORAGE_UI_CONTRACT.md) / [menu_routes](../../data/seed/menu_routes.seed.json)

- **Title Shell**: Atmospheric landing shell that establishes tone and hands off to server selection.
- **Server Browser**: Server selection comes first for official or community realms.
- **Character Selection**: Shows any existing characters for the selected server before faction choice.
- **Faction Selection**: Permanent faction lock for the selected server is confirmed here.
- **Character Setup**: Minimal preset-driven operator setup for a newly created character.
- **Main Player Hub**: Main serious operations screen showing character, stash, faction, and wipe context.
- **Deploy Panel**: Deployment subpanel for raids and world entry.
- **Stash Panel**: Stash, trader, and project-board adjacent inventory workflow.
- **Settings Panel**: Settings and exit panel inside the serious frontend shell.

**Operation: Service Halls / Zone // SH-17** = briefing. Deploy / Enter Zone prepares entry; Loadout and Market share stash; Operators reviews characters; Intel presents briefing context; Settings adjusts options; Exit leaves. Credits, Research, Contracts, extraction windows and terminal diagnostics are placeholder copy, not currency, timed gates or required objectives. Inspect shows details; split/merge changes stacks; quick-transfer moves inventory.

## Future world

Ref: `Old Starter Kit/docs/GLOSSARY.md`, `LiminalDominion_AddendumII_WorldGraph_TheaterHall.md`. Frontrooms = origin; Level 0 Threshold = tutorial; Level 1 Habitable Warehouse includes Trader's Vault (market concept) and Clippers hideout; Level 2 Utility Pipe Network = expansion. World graph links physical routes. Theater Hall is proposed stabilized travel, not the ticket booth. Discovery progresses Glimpse, Encounter, Return, Stabilization. Archive Vault records can become Corrupted without destroying paths. No map select implied.

## Build terms

[Wiring](../handoff/BLUEPRINT_WIRING_PLAN.md) / [import](../handoff/UNREAL_DATATABLE_IMPORT_PLAN.md) / [fix](../technical/DATATABLE_IMPORT_FIX_PLAN.md) / [test](../testing/V0_1_SMOKE_TEST.md). UE5.7 Blueprint shells here differ from Fresh's 5.8 C++ plan. CSV exports are not imported DataTables; avoid crashing Python row structs. Fix plan adds Factions to eight core tables. PIE means editor play, not packaged Windows proof: verify extraction, death, retained storage and repeat play.
