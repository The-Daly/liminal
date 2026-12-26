# Getting out with supplies | V0.1

Research for the [Service Halls Expedition](../testing/V0_1_SMOKE_TEST.md), based on build `e10e4ac`. This is a route and economy audit, not a balance change. Read alongside [entity research](BACKROOMS_ENTITIES.md), [supply discovery](BACKROOMS_SUPPLIES.md) and the [floor atlas](../design/SERVICE_HALLS_ATLAS.svg).

**Don't teach a new player to clear the halls with a pistol.** The first guaranteed find is water, not ammunition. A spare round is worth banking for a later run. The Stalker can be evaded without a weapon; a hit only interrupts it.

## Three supply runs

| Goal | Route from 01 Receiving | Distance | Walk | Margin before sanity runs out, dry / one full drink |
| --- | --- | ---: | ---: | ---: |
| Bank a first haul | 12 Stable | 1,352 m | 9:01 | 15:59 / 22:14 |
| Try a cabinet | 04 Stores > 12 Stable | 1,720 m | 11:28 | 13:32 / 19:47 |
| Buy one field round | 08 Exchange > 13 Ticket Booth | 3,352 m | 22:21 | 2:39 / 8:54 |

**First haul.** Search the yellow-lid Receiving cache with E. Expect five Old Movie Tickets, one scrap and one Almond Water. R points toward Stable, which costs nothing. E at the return console, then E at the personal locker after the fade. Check for overflow. The board draws from storage, not your pack.

**Cabinet.** N cycles the tester guide; look for Stores and use E on the storage cabinet. The detour adds 2:27 over a direct return. If you get casings, they're not live rounds. Don't assume the other side lockers roll the same table.

**Trading.** At the Turnstile NPC use I, J/K to select, arrows for quantity, E to confirm. One Crude 9mm round costs three of the five starting tickets, leaving two. Selling the scrap for three tickets instead of saving it for the board funds a second round. Close I. Keep at least one ticket for the booth; it checks possession without taking payment. Use Q before sanity hits zero, ideally at or below 75 to get the full benefit. The trade screen does not pause the drain. A pistol alone costs 260; pistol plus eight rounds and one ticket for the booth requires 285 in total. The T training loan cannot come with you.

## Why two containers aren't a loadout

The [station list](../../scripts/expedition_scene.py) has 20 field loot interactions. One is guaranteed, 17 roll the basic table (including all six side lockers), one uses survival and one uses security. The [run](../../scripts/expedition_run.py) rolls one item of quantity one for each non-guaranteed search. A failed pickup cannot reroll the cache. The [seed tables](../../data/seed/loot_tables.seed.json) contain other possibilities that are not wired into these stations.

| Search | Live 9mm | Pistol | What to expect instead |
| --- | ---: | ---: | --- |
| Stores cabinet | 5/43 = 11.63% | 0% | Batteries, water, spent casings |
| Utilities security locker | 8/40.75 = 19.63% | 0.35/40.75 = 0.86% | Scrap, batteries, rare vest |
| Basic cache or side locker | 0% | 0% | Tickets, water, chalk, batteries, scrap or rare ticket |

Even assuming both independent searches succeed, the chance of finding any live round is **28.98%**. The chance of obtaining a pistol *and* a usable round from those two searches alone is **0.10%**: the locker must roll a pistol and the cabinet must roll ammo. This excludes trade, carried gear, death and missed searches. The two-site search is a poor starting objective even before considering time.

## Threat versus time

Receiving > Utilities > Stable is **23:31** by shortest graph distance. Excluding every grid centre in the [Stalker's active corridor](../../scripts/expedition_threat.py) raises this to **35:47**, beyond the 31:15 available from a fresh run and the Receiving bottle. The shorter alternative avoiding those cells, Receiving > Exchange > Utilities > Ticket Booth, takes **28:26**, leaving only **2:49** with that bottle. Carry an extra water from storage or a lower office before trying the longer bypass. Do not treat an ordinary faulty ceiling panel as proof of a nearby entity.

**Method.** Sum orthogonal 8 m edges between zone centres in [build_plan](../../scripts/service_halls_plan.py) with the [atlas breadth-first search](../../scripts/expedition_atlas.py), then repeat excluding centres within 24 m along X and 8 m along Y of Flicker (inclusive, 21 cells). The three introductory routes have unchanged shortest distances under this exclusion. This is a design estimate at 2.5 m/s, not a measured walk or a safety guarantee. It excludes the gate approach, precise console offsets, obstacles, stops, combat and navigation errors. The guide does not automatically take a bypass. [Sanity](../../data/seed/sanity.seed.json) starts at 100 and drains four per minute in a deployment; one uncapped 25-point drink buys 6:15. The [lower offices](../technical/THRESHOLD.md) have different rates.

**Model check, not a PIE walk.** With a disposable profile, charging 24 s extra for the deployment approach and no search delays, the Stores route returned with 52.5 sanity. The Exchange route bought one round, drank at the kiosk and returned through the booth with 34.0 sanity. Both deposited successfully. A separate seeded-wallet check bought the pistol and eight rounds, loaded all eight, and extracted with the last ticket. This does not measure how long it takes to earn that wallet.

## Next playtest, no new systems

1. Ask a fresh player to bank water and scrap without a gun. Note the first container they mistake for a searchable one.
2. Repeat via Stores. Ask which locker might contain a round and whether casings are usable. Record search time separately from travel.
3. Run Exchange to the booth. Record tickets, water and sanity at the kiosk and exit. Check whether the player understands why buying with the final ticket could strand them on that route.
4. With sound off, ask the tester to distinguish a single failed ceiling bank from the corridor-wide Stalker warning. Log false alarms before adding another entity.
