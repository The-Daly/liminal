# Faction Base Style Guide

This document defines the visual split between the three faction base identities. The goal is for players to recognize faction space before reading a sign.

## Level 0 field station in PIE

One existing station gets **one work area per local profile**. Walk from the
yellow offices toward deployment and look [left between the two columns](L0_HUB_ENTRY.png).
Press **F** facing the counter to read or close that faction's daily dispatch.
The papers, equipment and parcels are scenery, not extra loot or stores.

| Profile and Unreal capture | How to recognize the work |
| --- | --- |
| [M.E.G. survey archive](L0_HUB_MEG.png) | Rolled plans above the incident binders, pinned survey, scanner and indexed flat drawers. |
| [B.N.T.G. freight exchange](L0_HUB_BNTG.png) | Parcel cage, roller tray, weighing dial, raised shutter and red oxide paint. The Turnstile remains in Service Halls. |
| [Clippers route desk](L0_HUB_CLIPPERS.png) | Spliced mast, clipped prints, tapes, cameras, thread spools and a mended curtain under a warm desk lamp. |

The shared steel divider uses the previous station's stripe height and overhead
services. Its tube fixture faces down onto the counter. Both ends stay open to
the crew, and the central path is clear. None of these interiors relocates the
other footholds, adds a travel link, changes the private room or switches a
profile's allegiance. These are not the future full-scale capitals.

### Walking the station

Arrival view, not to scale. Up is toward deployment (+Y). The two gaps
flanking the counter lead to the same crew aisle, not separate factions.

```text
                          01 / SERVICE HALLS
                             [F] Deploy
              cot                  |         [F] Notice board
           crew [F]   <--- gap     |           - project (M.E.G.)
                                   |           - dispatch (others)
          profile desk [F] <-------+-------> [F] Cooler
                                   |                 Quarters C [C]
           crew [F]   <--- gap     |         [F/I] Personal locker
        changing lockers           |
                                   ^
                           00 / THRESHOLD
```

The two residents can talk; the changing lockers and cot are scenery.
Use the personal locker for deposits and transfers. The survey map and
string board are not navigational overlays. Only the dispatch card reflects
the current day's assignment. There is no new charge for using the desk.

**Authoring:** [Layout and profile data](../../scripts/faction_hub.py) are in
metres; [the PIE adapter](../../Content/Python/ld_hub.py) spawns the selected
mesh only. With the project's Blender Python environment installed, run
`py -3.13 -B scripts/model_hub_divider.py` and the corresponding
`model_hub_archive.py`, `model_hub_exchange.py` and `model_hub_route.py` scripts.
From UE 5.7 use **Execute Python Script** on
[unreal_hub_assets.py](../../scripts/unreal_hub_assets.py) to import those four
FBXs. The imported assets are tracked; playing does not require Blender or a
map rebuild. See [the profile drill](../testing/V0_1_SMOKE_TEST.md#faction-work-areas).

## Shared Backrooms Rules

- All bases are built inside existing liminal architecture, not outdoors.
- Fluorescent lighting, service doors, concrete, tile, pipework, and wrong-scale rooms should remain visible.
- Bases should feel adapted to the Backrooms, not imported from a normal world.
- No faction should directly copy another game, film, wiki faction, or real-world military organization.

## M.E.G.

M.E.G. should look moderately official, organized, and safety-focused.

Visual language:

- labeled archive shelves
- map boards with pins, colored string, and clean route labels
- scanner benches and charging stations
- whiteboards, clipboards, incident tags, evidence bags
- taped hazard lines and controlled-access doors
- medical cot corner and clean emergency shelves
- modest checkpoint with posted procedure cards

Mood:

- practical
- cautious
- field-research official
- safer than the surrounding level, but still temporary

Avoid:

- luxury sci-fi labs
- perfect military bases
- giant clean command centers

## B.N.T.G.

B.N.T.G. should look moderately official, commercial, and guarded.

Visual language:

- cargo lanes and pallet racks
- marked supply shelves
- trader counters with metal grates
- ticket price boards
- contract windows
- locked cages and vault doors
- repair benches and crate scales
- visible hired guards near valuable stock

Mood:

- transactional
- organized
- opportunistic
- safer if you can pay

Avoid:

- clean corporate stores
- open-air bazaar clutter
- cartoonish gold-hoard visuals

## Clippers

Clippers should look like an indoor scrap settlement built into a Backrooms service atrium. This is the roughest, most vertical, most personal faction base.

Visual language:

- stacked scrap shacks under a fluorescent ceiling
- catwalks, ladders, suspended bridges, and crawlspace hatches
- camcorder walls and route tape
- chalk symbols and temporary Trail String anchors
- salvaged signs, lockers, sheet metal, chain-link, old carpet, and broken office panels
- central route mast or suspended signal landmark
- improvised bunks and route-runner stalls

Mood:

- lived-in
- clever
- unstable but loved
- warmer and stranger than the official groups

Avoid:

- direct Fallout/Megaton layouts, names, icons, bomb imagery, or assets
- making the base only brown/rust
- making the Clippers look like a generic raider camp

## First Playable Priority

For V0.1, only small footholds are needed:

- M.E.G.: archive office and scanner/map corner.
- B.N.T.G.: trader kiosk and guarded supply-crate pocket.
- Clippers: route wall implying the larger vertical indoor scrap settlement beyond it.

When full bases are added, preserve the current Level 1 spacing rule: major faction base entrances should not be reachable from one another in under 9 minutes by standard cautious routes.
