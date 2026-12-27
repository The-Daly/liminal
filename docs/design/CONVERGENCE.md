# The Convergence

**V0.1 local editor prototype | Level 0.** The three daily orders below use independent local profiles, not a shared online simulation. The later destinations are a design plan. See the [Overwatch decision](LIMINALITY_REVIEW.md#the-convergence) and [field guide](../technical/EXPEDITION_DEVELOPER_GUIDE.md).

## The merger

The boundary between the ordinary world and the Backrooms is breaking down. The merger is called **The Convergence**. A crossing worth containing to one person may be someone else's chance to escape. Closing it could cost people a way out; keeping it open could let the merger spread.

That disagreement gives the beacon work its stakes. It does not establish who caused the merger, whether escape is possible, or which faction is right. Returning to the station is extraction from an assignment, not escape from the Backrooms.

## Daily assignment

The **Anchor** is a single survey beacon on the upper floor of Level 0. The operator gets one optional assignment for their existing faction per **UTC calendar day** (reset **00:00 UTC**). The writing cues below draw on the [faction identities](../systems/FACTION_SYSTEM.md); they are not permanent political allegiances or three separate rewards for one character.

| Faction | [Prototype order](../../scripts/convergence.py) and site action | Emphasis in the notes | Movie Tickets on extraction |
|---|---|---|---:|
| M.E.G. (`meg`) | Hold the Line: deploy the Anchor | What needs documenting to keep people safe? | 180 |
| B.N.T.G. (`bntg`) | Establish Control: install, then calibrate | Can supplies still get through? | 220 |
| Clippers (`clippers`) | Broken Signal: destroy the Anchor | Could someone follow this route back out? | 160 |

1. **Read:** `M` toggles assignment notes. Describe the place by recognizable features and state the task, reward and return condition. No compass, live bearing, distance ticker, objective pin or plotted trail.
2. **Visit:** Walk to the assigned Level 0 site. Press `F` at the beacon for each required action. B.N.T.G. still owes calibration after installation. Distinguish **return required** from **paid**. Reading notes, passing nearby or interacting through a wall must not complete the task.
3. **Extract:** Return on foot to the **station threshold** after the site work. Credit the personal locker once. The beacon is not an exit. Repeated interaction, recrossing the threshold or reloading must not duplicate payment. The next UTC date, not a new session or a rolling 24-hour timer, defines the next daily opportunity.

**Review coordinates, not HUD directions:** The [site rotation](../../scripts/convergence_sites.py) selects one wall bay per date for all three factions: Blind Bay (-13.1, -119.1), Square Lights (14.1, -97.9) or Long Turn (-8.1, -154.1). The return point is (0, -87). All positions are world X, Y in metres.

Ignoring the assignment must leave every normal journey available. No acceptance gate, mandatory detour, new toll, fast travel or change to carried-loss and locker rules. The Level 0 return does not require deploying into Level 1. Keep [Service Halls](GAME_VOCABULARY.md#level-1-atlas), Stable Extraction and the conditional Ticket Booth independent of the daily.

## Places and links

**Existing scope:** Level 0, **Threshold / Lobby**, is home. Its four office floors are layers of one level. Level 1, **Service Halls**, remains the expedition slice. The [Window Court](../technical/THRESHOLD.md#hotel-detour) off the upper east passage at (57, -123) m is a Level 0 echo of **188**, not the full Courtyard or a confirmed connection to it.

**Future destinations requested**, not a route order, unlock chain or claim of availability:

| Level | Name | Level | Name |
|---|---|---|---|
| 37 | Sublimity / Poolrooms | 94 | Motion |
| 188 | Courtyard | ! | Run For Your Life |
| Fun | Level Fun | 6 | Lights Out |
| 11 | Endless City | 4 | Abandoned Office |
| 906 | Cygnus Archive | 974 | Kitty's House |

Keep links physical and diegetic. A player should discover a passage in the world, traverse it and be able to find a way back without the notes. Preserve long journeys and quiet intervals. Neither the level list nor the beacon is a destination selector. No conventional loading screen, forced relocation or quest-dependent closure of a travel link.
