# Early levels: Service Halls field notes

## Community accounts, not game rules

These are routes described by the Backrooms Wikidot authors, not a mandatory sequence.

| Level | Recognition and safer movement |
| --- | --- |
| [0](https://backrooms-wiki.wikidot.com/level-0) | Yellow walls, damp carpet and fluorescent buzz. Shifting rooms isolate travelers. A flickering wall can lead to 1; do not count on regrouping before then. |
| [1](https://backrooms-wiki.wikidot.com/level-1) | Concrete parking decks open into warehouse bays. Judge distance one pillar at a time. Gather supplies from crates, then trace a return path behind push doors. Shelter quietly there during outages. Increasing pipework and gauges signal the walk into 2. |
| [2](https://backrooms-wiki.wikidot.com/level-2) | Machinery crowds narrow passages. Check markings beside unlocked doors: some return to 1, others lead to 3 or directly to 4. |
| [3](https://backrooms-wiki.wikidot.com/level-3) | Brick passages, crackling switchgear and dangerous scavenging. Heed warnings at Level 2 doors. Elevators here can reach 4 or 5, so prefer a marked bypass from 2. |
| [4](https://backrooms-wiki.wikidot.com/level-4) | Sparse offices offer company and Almond Water. Avoid uncovered windows and keep the way out in sight. |

The [archived Level 1](https://backrooms-wiki.wikidot.com/archived:level-1) features exposed rebar and low fog that condenses into puddles. The [current account](https://backrooms-wiki.wikidot.com/level-1) describes leaking pipes and contrasts deceptive distances in open halls with side corridors you can retrace. [Backrooms Horizons](https://backrooms-horizons.wikidot.com/level-1) is a separate continuity with level-wide blackouts.

In the current account, M.E.G. patrols escort newcomers to [Base Alpha](https://backrooms-wiki.wikidot.com/base-alpha). The [B.N.T.G.](https://backrooms-wiki.wikidot.com/the-b-n-t-g) organizes supply routes from Trader's Keep around its Vault. Neither implies guaranteed passage between bases. Temporary Speednoclipper gatherings are distinct from the game's Clippers.

## Liminal Dominion V0.1

Build only [Level 1 Service Halls](../design/MVP_SCOPE_LOCK.md). Use [footholds](../design/FACTION_BASE_STYLE_GUIDE.md) to suggest distant hubs. Defer full bases and raids.

- **Make distance readable.** Across roughly 850 x 650 m, repeat pillar bays but reveal a landmark every 90-150 seconds. Use map boards northwest at M.E.G.'s Archive Office, pallet lanes east at B.N.T.G.'s Broken Trader Kiosk and chalk under scrap catwalks south at the Clippers' Route Wall.
- **Check the bypass.** The [layout](../design/LEVEL1_SCALE_AND_FACTION_LAYOUT.md) shows Theater Corner connecting to the kiosk; the [seed](../../data/seed/level_layouts.seed.json) lists only Utility Rooms as kiosk access. Verify the lower-risk route via Spine and Theater before signposting it. Footholds do not grant immunity. [Same-faction damage stays off](../systems/SOCIAL_AND_TEAM_SAFETY.md).
- **Test the first return.** Walk Gate -> Spine -> North -> Fogged Storage Bay -> Stable Extraction. Let mist obscure crate bottoms, never the exit. Test Almond Water against sanity drain. Flicker warns of heightened [Stalker detection](../design/FIRST_ENTITY.md) on the optional branch. Keep this sole threat off the gate and exit.
- **Keep both crossings seamless.** Deploy and return on foot through a [sealed corridor](../technical/SEAMLESS_TRANSITIONS.md), without a loading screen. [Stable extraction is free; the hidden booth requires a Movie Ticket](../systems/PLAYABLE_LOOP_CONTRACT.md). Return to the personal room. Death clears carried loot, not capped personal storage.

**Timing check:** Target 9-14 minutes between footholds by standard routes, 4-7 by learned shortcuts and 7-10 from gate to stable exit. The seed estimates 3:40 direct versus 10:45 via North and Storage. Time both walks separately before changing scale.
