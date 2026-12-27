# Level 0 | What crossed over?

**Design direction:** The first useful thing you find should make you wonder
where the rest of the room went. Keep long stretches of yellow offices empty.
Players who want dependable supplies should have a reason to leave.

## Reference and departures

The Wikidot [Threshold](https://backrooms-wiki.wikidot.com/level-0) describes
isolation, damp carpet and the danger of going without food or water. It
doesn't support a reliable trail left by another player. Its
[Habitable Zone](https://backrooms-wiki.wikidot.com/level-1) gives appearing
supply crates a specific home. These are reference accounts, not universal
rules. The Convergence, playable descents, returning ladders, faction
contracts and survey caches are Liminal Dominion decisions. Depth 3 is
still **Level 0**, not a trip through Levels 1, 2 and 3.

## Three ways to tell the story

These are **proposed visual treatments**, not additional loot rolls.

1. **The imprint, surface.** A dry patch of carpet the size of an office
   desk. Four dents, but only three legs' worth of rust. One torn ticket
   trapped under the skirting, or nothing at all. Put the clue in the
   player's line of travel. No searchable empty drawers or reward for
   checking every baseboard. Start with the empty version.
2. **The spill, depths 1 and 2.** Faded blue webbing emerges from the wall.
   Round the corner and the missing half of the bag is wedged under a
   partition. A sealed drink and loose rounds on the first descent; a light
   or a survey case farther in on the second. No body, written directions
   or implication a squad is nearby. The strap and contents form one local
   scene. One interaction, not a breadcrumb trail of pickups. Repeat the
   strap on an intact survey bag in Level 1, never as directional tape.
3. **The overlap, depth 3.** Carpet runs underneath a strip of unfinished
   concrete. A locker is recessed where the two wall finishes meet. Its
   handle faces the wrong room. A sight or long gun can now appear beside
   something that could have held it. Use the same cabinet family again
   in Service Halls, where the player can see the whole object. A seam
   can suggest proximity to another level without promising an exit.

**Recommended flow:** Notice an absence, find a displaced object, then
recognize its source on the other side. For a first art pass replace one
case at each depth, keeping its claim ID and rewards. Test whether players
recognize the find before the contextual prompt appears. Do not add map
pins, loot glows, mandatory searches or a second currency. Empty rooms
must still outnumber scenes. Keep the room legible even after looting.

## Playable baseline

The HUD counts the surface as Layer 1. The third descent is Layer 4.
The [current fixtures](../../scripts/threshold_stack.py) use existing
survey cases, not the proposed scenery. A fixed
[allowlist](../../scripts/expedition_run.py) makes the route reproducible.
This is not procedural redistribution. The [developer atlas](LEVEL_ZERO_STACK.png)
marks occupied sites at the start of a cycle, not live player waypoints.

| Level 0 | Stocked cases | What a detour can add | Existing lower service gates |
|---|---:|---|---:|
| Surface | 0 | No stocked survey case; walk to station or descend | - |
| First descent | 2 of 19 | Water, tickets, a Survey Rifle with loose rounds | 1 |
| Second descent | 4 of 19 | Batteries, Pipe Shotgun, Field Light | 2 |
| Third descent | 7 of 19 | Scrap, Sawed-Off, Reflex Sight, Survey Scope | 3 |

A case pays once until deployment. Failed pickups leave it intact. The
[full manifest](GUNS.md#find-and-resupply) includes repeat rifle sites
and exact quantities. Sanity costs rise with depth. Players can climb out
to store a find or risk taking it through a service gate. The gate never
requires a gun, a search, or a completed daily. In Level 1, check security
lockers for sights, survival cabinets for a light, or spend Movie Tickets
at the Turnstile. [Part compatibility and stock](ATTACHMENTS.md#field-kits).

**Playtest question:** After two runs, do players talk about a room they
noticed or a coordinate they memorized? If they only memorize coordinates,
try varying the occupied candidate per deployment while keeping the same
depth budgets and the same sites during a save/reload. That is a future
experiment, not the current rule.
