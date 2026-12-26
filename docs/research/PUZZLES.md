# Level 1: finding the way home

**Research only | UE5 V0.1 | Three optional proposals, pending review.** None
is a prerequisite for today's playable loop. If there is time to test just
one after the [smoke test](../testing/V0_1_SMOKE_TEST.md), try **The Broken
Halo** first: it tests whether a lost solo player can recover a bearing in fog
without making the reliable exit itself a puzzle.

## Evidence and design choices

| Source | Finding or precedent | Application here (proposal) |
| --- | --- | --- |
| [Yesiltepe, Conroy Dalton & Ozbil Torun, *Landmarks in wayfinding* (2021)](https://link.springer.com/article/10.1007/s10339-021-01012-x) | Their review finds stronger agreement about landmarks at turns than about what makes a landmark visually prominent. Much of the evidence concerns outdoor settings. | Put a distinctive object at the fork and a confirmation just beyond it. Test recognition indoors, in fog, from both directions. |
| [Daniel Wewerinke, GDC 2024, environmental puzzle design, closing slides](https://media.gdcvault.com/gdc2024/Slides/GDC%2Bslide%2Bpresentations/Wewerinke_Daniel_CreatingEnvironmentalPuzzles.pdf#page=109) | Multiple approaches can feed one central inference. Framing helps players identify a local goal. | Let someone entering from the far side solve from local evidence. Walking straight to a known destination is a valid solution. |
| [Embark, extraction playtest advice](https://arcraiders.com/news/server-slam-info) | Searching longer and making noise can put carried loot at risk. | Make the decision whether to stop and look. Use existing exposure and sanity drain; do not close exits on a timer. |
| [ArenaNet, *Countdown to Launch: Guild Halls*](https://www.guildwars2.com/en/news/countdown-to-launch-guild-halls/) | Repairing a shared place gives the community a common resource goal. | Let runners recognize a piece of their work at the deployment gate. The existing project is enough; no group attendance, territory capture or new upgrade tree. |

## Shared constraints

Use the [Service Halls layout](../design/LEVEL1_SCALE_AND_FACTION_LAYOUT.md)
and [seeded routes](../../data/seed/level_layouts.seed.json). Coordinates below
are approximate room centers in meters, not measured build positions. These are
three independent stops on different runs, never a cross-map scavenger hunt.
The [faction footholds](../design/FACTION_BASE_STYLE_GUIDE.md) suggest distant
communities; none is a full base, fast-travel link, safe deposit or third exit.

The [Signal Lamp Project](../../data/seed/hub_upgrades.seed.json) is the
M.E.G. board's **25 Movie Tickets and 5 scrap metal** project. After extraction,
return to the personal room, then contribute eligible supplies at the board.
Its only visible unlock is a working lamp near the **hub deployment gate**.
The proposed field clues are static even with zero contributions. No lamp
beacon across Level 1, remote donations, puzzle payouts or guaranteed drops.

All three use movement and looking only. No partner, faction gear, shared
switch state, consumable, timed input or HUD waypoint. The player can walk
away mid-thought. Signs use silhouettes and contrast, not hue, sound or
flicker timing. The [Flicker Stalker](../design/FIRST_ENTITY.md) remains the
only entity. At [base drain](../../data/seed/sanity.seed.json), another 30
seconds costs about two sanity before other effects; no special penalty.

## Proposal 1: The Broken Halo (M.E.G.)

**Question:** Which aisle leads back to the service door when I can only see
the first row of shelving?

**Placement.** In **Fogged Storage Bay (-90, 250)**, put a taped survey strip
beside the first cabinet on the Service Hall North approach. Paint half a
lamp guard on a near rack upright and the other half on a farther rack end.
Show the intact guard above a service-door sketch on the strip's inspection
plate. A matching survey sheet in **Archive Office (70, 470)** is optional
context, not a required visit.

**Solve.** Walk sideways along the strip until the halves form a cage with
a flat base. The gap beneath that base frames the aisle toward **Stable
Extraction (-240, 90)**. A complete guard on the first return jamb confirms
the bearing before the next fog curtain. The ordinary service-door sign
remains visible independently. The same cage surrounds the finished hub lamp.

**Pressure and escape.** Looking across the racks turns the player's back
on the North approach, where the Stalker can threaten the junction. A bad
alignment leaves a visibly split cage. Follow the open perimeter aisle or
back out to North; never wait for fog to lift or enter Flicker Corridor.

**Proposed tests**

- From North with the lamp unbuilt, walk the strip at both edges of a normal
  walking lane. Only the return aisle should ever sit under a complete cage;
  the alignment must last at least a full sidestep, not a single camera pixel.
- Start among the cabinets facing the wrong way in fog. Ignore the strip.
  Pass if the perimeter and ordinary sign still lead to an item-free return
  without entering the patrol lane. Fail if either rack hides the only way out.

## Proposal 2: The Empty Trolley (B.N.T.G.)

**Question:** Which of two look-alike locker aisles did the salvage crew use
to get a loaded trolley back to the counter?

**Placement.** At the scale in **Broken Trader Kiosk (540, -190)**, park a
wide trolley with a chipped right wheel and a lamp-guard repair order clipped
to its bed. At the **Utility Room Cluster (620, 70)** locker split, run its
paired scuffs across a narrower set from a cleaning cart. Repeat a short
skip in just one wide track where the damaged wheel rolls. Put a matching
chipped wheel in view on the utility loading sill for reverse entrants.

**Solve.** Match the wheel spacing, then trace the broken scuff through the
crossing. The wide pair bends around the lockers to the kiosk-facing loading
sill; straight ahead the narrow tracks fit between posts the trolley cannot
clear, toward Flicker Corridor. A scale stencil beyond the bend confirms the
kiosk bearing. The repair order names scrap metal for the lamp, not a new
quest item. Check ordinary salvage if desired; scrap still has to come home.

**Pressure and escape.** Looking down near the patrol boundary trades sight
of the corridor for certainty about the retreat. The kiosk is a recognizable
regroup point, **not extraction**. Turn back at the posts before the danger
threshold or retrace the locker faces to the sill. No crate needs opening.

**Proposed tests**

- Enter Utility without visiting the kiosk or using a crowbar. Cover the
  repair order. Pass if a solo tester can identify the kiosk branch and
  explain why the trolley cannot have taken the straight aisle.
- Follow the narrow tracks during a flicker, then abort at the posts. Pass
  if both the return bend and a walkable retreat are visible before crossing
  the patrol threshold. Revisiting the tracks must not refresh loot, change
  aggro rules or credit the board.

## Proposal 3: The Projectionist's Reverse (Clippers)

**Question:** Which low opening leads to the booth when the projectionist's
plan faces the audience instead of the direction I am walking?

**Placement.** At **Abandoned Theater Corner (140, -210)**, leave a seating
plan on the back of a folding seat beside the theater cache. Repeat it in
chalk at knee height **inside Crawlspace Route (220, -420)**, past the
concealed entrance. Mark the **Clippers Route Wall (470, -520)** branch with
a scrap mast and the opposite fixed wall with a ribbed fan facing the theater
entry. The plan shows the theater at top, fan at bottom, mast at right and
a torn ticket at left. No reveal from the Main Service Spine.

**Solve.** Face the fan with the theater behind you. Mentally rotate the
plan half a turn: the mast is now on your left, the ticket on your right.
Check for the matching torn edge just inside the right dogleg toward
**Hidden Ticket Booth Exit (40, -560)**. From the mast branch the booth is
straight across. The drawing is never a substitute for a real Movie Ticket.

**Pressure and escape.** Low sightlines make a wrong turn expensive in time.
If the mast appears, reverse to the fan. Without a ticket, follow the seat
marks back to Theater, Main Service Spine and Hub Arrival Gate, then take
the stable route. Tickets brought home can help finish the lamp; reading
the plan neither spends nor grants one.

**Proposed tests**

- Approach from Theater and then from Route Wall without chalk or camcorder.
  Pass if the right turn and straight crossing respectively reach the same
  torn-edge confirmation. Following the paper's unrotated left must leave a
  reversible path, not a drop or a trap.
- With zero tickets, verify denial leaves the run active and the return
  path open. With a carried Movie Ticket, ignore both drawings and use the
  booth directly. Pass if no puzzle flag or faction check blocks extraction.

## Acceptance walk (proposed, not run)

1. **Skip everything.** In separate solo starts for each faction, follow the
   [playable loop](../systems/PLAYABLE_LOOP_CONTRACT.md) without solving.
   Check the [exit contracts](../../data/seed/extractions.seed.json): free
   service door via sealed buffer, ticket booth via distortion mask. Walk
   throughout; no conventional loading screen, teleport shortcut or mandatory
   Stalker crossing. Neither arrival nor stable exit becomes a camp.
2. **Test comprehension.** For each room, give five unfamiliar solo testers
   only the destination. Log first turn, cue cited, time spent and recovery
   after one deliberate wrong turn. Proposed tuning target: at least four
   choose correctly and explain why; all five can disengage. Repeat muted,
   in grayscale and at low sanity. Fix unreadable geometry before adding hints.
3. **Protect distance.** Time cautious walking without looting or puzzle
   pauses. Check 7-10 minutes gate to stable on the critical path, 9-14
   minutes between footholds on standard routes where available, never under
   nine. Keep recovery landmarks about 90-150 seconds apart. The direct
   gate-to-stable seed estimates 220 seconds, below the critical-path target;
   record that leg separately rather than using puzzle delay to pad it.
4. **Prove community progress and loss.** On the seeded M.E.G. board, test
   24 tickets and 5 scrap, then die carrying the last ticket. Carried items
   vanish; capped personal storage and partial progress survive. Extract
   another ticket and contribute it. Confirm the lamp appears by the gate,
   persists on return and changes none of the three solutions or exit rules.
