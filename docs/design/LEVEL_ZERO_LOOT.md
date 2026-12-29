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

1. **Surface imprint.** A dry rectangle and leg marks. It has no prompt or reward.
2. **Spill.** The stranded bag stays put when the flask, rounds or lamp disappear.
3. **Overlap.** At depth 3, wallpaper and baseboard envelop a locker. The open
   leaf replaces the closed one only when the Reflex Sight fits in the pack.

## Other intrusions

The [site registry](../../scripts/ingress_sites.py) scatters eight isolated
fragments across three lower floors: couch, table lamp, chair, two vehicles,
street lamp, stop sign and crossing rails. They are not a furnished street.
Two sealed cabinets per descent rotate through [36 poses](../../scripts/locker_phases.py):
wall, carpet and corner variants. The cross-straps mean scenery, not a search.
Two existing corner claims rotate through [15 arrangements](../../scripts/loot_arrangements.py),
from lifted carpet and conduit to a lunch tin and courier bag. Changes follow a
successful deployment, not opening a menu, walking away or reloading.

At depth 3, follow the short tire marks **toward** a crushed sedan. Search the
rear for the Survey Scope. Its counterpart in the wall and the burnt shell are
inert; only the wreck with skid marks opens. Elsewhere, a bed, storage, chair,
warm lamp and blood trail frame one abandoned outpost. Its two loose items
(Almond Water and a battery) are **additional**, not extra case rolls. Both
can be taken independently once per office cycle. No new gate, quest, or waypoint.

The floor beside the outpost shelving has a separate abandoned weapon spot.
It is empty on three of every four office cycles. Starting at cycle 2, the
[rotation](../../scripts/expedition_drops.py) visits each portable catalog
model once before repeating. Range mounts never spawn here. A find may be
bare or carry a compatible sight and/or light. Press **F** to take the entire
assembly. If it will not fit, the find stays put. Leaving the layer or loading
the same save neither swaps the model nor renews a successful claim.

## Playable baseline

The HUD counts the surface as Layer 1. The third descent is Layer 4.
The [current fixtures](../../scripts/threshold_stack.py) share original claim IDs. A fixed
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
