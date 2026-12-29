# Liminal Dominion | Next steps

[Fixes first](FIXES.md) / [Current build](docs/handoff/CURRENT_STATUS.md) /
[Walkthrough](docs/testing/LEVEL_ZERO_WALK.md) / [Overwatch](docs/design/LIMINALITY_REVIEW.md)

## Handoff

**Armory goal / inventory skin (active):** Give the field kit its own identity
as a recovered equipment ledger. Use worn paper labels, dark lining, stamped
section marks and a calibrated load strip. Keep the gear silhouette, backpack,
pockets and inspection readable at a glance. Loose parts show only the part;
each fitted weapon shows its own configuration. Compare Unreal captures of
empty, packed and overweight kits, action menus and bench transitions at
multiple scales. Check drag, rotate, equip and quick use before sign-off.

**Visual review:** The kit should read as a field issue record from Liminal
Dominion even with the game title hidden. Use the paper spine for faction
and pack identification, stitched fabric for worn gear, and a detachable
inspection slip for the selected item. Keep the storage grid quiet so gear
silhouettes stand out. Reserve amber for the active choice and warnings.
Replace the duplicate "Equipped" headings with "Worn gear" and "Inspection";
show equipped status on the item. Show only relevant controls in the footer
while browsing, dragging or fitting parts. Check that a player can identify
the worn rifle, a spare copy and its loose optic without opening a menu.

**N09 / F13:** [Weapon bench](docs/design/ATTACHMENTS.md#field-kits) uses pack-sized
slots with projected leaders. Check alternate pack scales and ultrawide pointer
alignment. Keep mounted studies display-only and recheck mirrored shotgun labels.
Perf and Windows packaging remain separate gates.

**N10 / F24:** [M.E.G. field station](docs/design/MEG_HQ_PLAN.png) is the approved
HQ footprint. Use the [playtest route](docs/testing/LEVEL_ZERO_WALK.md#meg-headquarters).
The shared station and original profile rooms still serve the other factions.
Next: hand-walk the full loop, inspect the containment stripe in shadow, and
review the highest storage/cooker tiers and lighting in furnished C. A, B,
D, E and F are furnished spaces, not separate multiplayer save slots.

**N06 / performance:** `py -3 scripts/level_zero_budget.py` reports editor
packages, not RAM. The expedition map changed from 48,673,832 to 31,991,580
bytes including HQ. Keep render and memory evidence separate: repeat a paired
MemReport and GPU capture in the same scene with the same settings and no
competing editors before claiming runtime savings. No World Partition switch.

1. **Claim.** Read AGENTS.md, this queue and FIXES.md. Lead is the single queue
   writer. Take the first unblocked P0/P1 in your lane before a feature. Reserve
   an ID, files and peer in chat. Never duplicate a live claim or edit a shared
   map while another process has it open. If blocked, report why and select a
   different ready task. Do not silently widen scope.
2. **Reference.** For each task, revisit the [vocabulary](docs/design/GAME_VOCABULARY.md),
   [Level 0 anchors](docs/design/LEVEL_ZERO_REFERENCE.md), [video notes](docs/design/VIDEO_LOGBOOK.md),
   relevant contract and latest reviewer decision. Name a positive cue and a
   failure to avoid. Newer player corrections supersede older inspiration.
3. **Pair.** Send the peer the exact ID, proposed interface, units, locations,
   constraints and a failing example before changing dependent work. Peer
   confirms or proposes a correction. Use direct agent messages when available;
   otherwise the lead relays both messages. The owner implements; the peer
   independently reproduces. Never write another agent's result as your own.
4. **Test and submit.** Run scoped tests. Send Ampere and the lead:
   `ID | owner + peer | files | place/frequency | reference vs original decision | test and evidence | remaining risk`.
   Only Ampere writes the [decision log](docs/design/LIMINALITY_REVIEW.md).
   Verdict: Pass, Adjust (specific fix and repeat), or Hold (missing evidence).
   No self-approval. Code checks, visual review, PIE and packaged runs are distinct.
5. **Cycle.** After submission, take the next unclaimed, in-scope item without
   waiting idle. Prioritize returned work. Lead updates both lists, checks diffs,
   runs the integrated smoke on a disposable profile, captures screenshots, and
   commits approved changes only. Report a blocked queue rather than inventing work.
   On a new session reassign names to available agents and retain the IDs.
   This is an active-session workflow, not an unattended background service.

## Team lanes

| Owner | First job | After submission | Partner |
|---|---|---|---|
| Ampere / Overwatch | Review current visual evidence | Compare reference failures, return notes, review fixes | All owners |
| Gauss / assets | F07 standalone fixture components | N04 armory compatibility review, F13 model review | Newton, Dirac |
| Newton / lighting | F07 emission and fault clock | F11 gallery calibration, F15 performance | Gauss, Ampere |
| Goodall / interactions | F10 anchored actions, ground stacks | N03 trader, gear and storage review | Anscombe |
| Anscombe / traversal QA | F04-F06 travel and controls | N01 traversal coverage, N02 routes | Dirac |
| Dirac / environment | F08-F09 geo and collision | F12 landmarks, N02 variation | Anscombe, Newton |
| Lead / integration | Merge isolated patches, run PIE and gather evidence | Resolve returned work, update queues, commit and verify remote | Ampere |

## Production queue

**Now** means a prototype correction or test. **Next** means an incremental
extension after the affected fixes pass. **Later** is recorded design intent,
not authorization to change a locked rule or start networking.

| ID | Gate / lane | Scope and acceptance |
|---|---|---|
| N01 | Now / QA | Fresh Windows launch; measure both Shift keys. Exercise drops, remote ladders, ramp, obstacle sweeps and hotel stairs. Run deploy, loot, water, sanity, encounter, stable and conditional ticket extraction, death, locker, project and reload. Store logs and current PIE views. |
| N02 | Now / environment | Level **0**, not 1, is home. Keep four stacked office floors, lost-scale routes, long and pinched halls, wall-fused desks/sofas, mismatched windows, stair crawl, dark halls, local-only striped tape. Map viewpoints and compare the 4x5 far window wall, three warm windows and patterned court. No freestanding house or generic brick reveal. |
| N03 | Now / interactions | Audit Z reader, focus description and floor number; trader counter, faction starter backpacks, pack drag/rearrange and gear previews. Preserve payment, capacity, transaction feedback, ownership and server isolation. Use original art and voice. |
| N04 | Review / assets | Check [survey sites, wreck, loose outpost loot and sealed cabinet rotation](docs/design/LEVEL_ZERO_LOOT.md). Keep core case rewards and gate access intact. Review hand contact and recoil in motion. Replace generic dropped parcels with item-specific meshes. |
| N05 | Next / lighting | Check the original floor against standing and close reference views. Layer pile, roughness, normal, AO, wear and directional response without baked shadows or seams. Evaluate ceiling grid, metal ladder fidelity, restrained bloom, fixture hum and bank dropouts in motion. |
| N06 | Next / world | Test increasing risk, rewards and additional access points with depth. Prototype hidden streaming on a separate branch only after profiling. Preserve uninterrupted travel and fallback routes. Keep faction hubs far apart; treat distinct levels for capitals as a proposal, not current topology. |
| N07 | Next / encounters | Review [entities](docs/research/BACKROOMS_ENTITIES.md) and [supplies](docs/research/BACKROOMS_SUPPLIES.md). Check natural movement, microdetail, flicker threat, readable warnings, ammo and water scarcity, optional patrols of 1-5, hearing, silence, faction protection, melee, ranged threats, fallen-body loot once only. |
| N08 | Hold / character art | Keep 25 selectable keys, no free sculpting in game. Test one [externally authored operator](docs/technical/CHARACTER_PIPELINE.md) against the fitting camera, office troffers, pack portrait, reload, blink, shoulders and equipped gear before scaling. |
| N09 | Review / combat QA | [Found-gun drill](docs/testing/V0_1_SMOKE_TEST.md#found-long-guns) covers 2/4/7 cases, four office floors, real parts, trade, ADS, hit tests and extraction. Walk the route without test repositioning. Verify held input crossing the station boundary, aim feel, hit regions and directional armor. |
| N10 | Next / home | [Three profile work areas](docs/design/FACTION_BASE_STYLE_GUIDE.md) in the existing field station, not three capitals. Keep both side aisles and the office return open. Next: audit personal room, craftable storage and cooking tiers, meals, bedding, prints from depth, lights, coats, seasonal cosmetics and 35-minute tags. Separate the requested 400+ catalog from actually obtainable and rendered assets. |
| N11 | Next / data | Use exported CSVs, stable editor-authored structures, correct names and typed reads. Start with Items, LootTables, Extractions, Storage and Sanity, then HubUpgrades, PlayerState and RunState. Audit Factions, Loadouts and Runs separately. Prove reopen and Blueprint read before migration. |
| N12 | Next / UI | Original full-screen operations frontend, server first, returning/new character, faction commitment, minimal setup, stash, trader, board, deploy, settings and exit. Check prompt and result states, loss/kept summary, faction/stash save and history. Maintain a direct Level 0 playtest shortcut. |
| N13 | Later / realm contracts | Separate official/community saves, community creation, 90 target (3 x 30), queues, per-character faction lock and two-year shard wipe. Test invalid IDs and wipe rollover locally. No live multiplayer or session service in this phase. |
| N14 | Later / release | Replace editor-only adapters with persistent Blueprint runtime, package Windows, test clean install, load, performance, input, save migration and restart. Update handoff, backlog, workbook and asset provenance using evidence, not planned capabilities. |

| N15 | Parallel / other levels | [Second-chat handoff](docs/handoff/OTHER_LEVELS.md): worktree and branch for a reversible Level 37 slice. No edits to the main map. Document the connection separately. Preserve all existing hub, raid and Anchor paths. |
| N16 | Review / pack | [Starter and 96-cell PIE views](docs/design/EXPEDITION_GALLERY.md#current-field-kit). Six upgrades per team, worn mounts and weight slowdown implemented. Check pointer targets at 720p and 1080p, add distinct bag art and review socket alignment before nested containers. |
| N17 | Next / input | Real mouse drag across cell seams, cancelled discard, Escape versus editor Stop, Alt-Tab and keyboard-only confirmation tests. Confirm local exit policy and save isolation. |
| N18 | Next / operator | Fit visible equipment to the active operator rig. Match front/back, gear and occlusion in pack and world. The Survey Rifle is playable in first person; the display carbine alone is not proof of worn gear. |
| N19 | Later / Windows | Profile settings cost and HUD scaling. Keep native latency, display changes, upscalers, VOIP and backend telemetry separate from editor-supported preferences. |
| N20 | Review / F22-F23 | Walk the bridge approach with Q/E, F and a physical mouse. Check the drag target and pack cancellation at 21:9. Keep F as a fresh press in the water. Re-test the station-to-Poolrooms round trip when the separate Level 37 map is integrated. |

## Integration commands

From the repo root use `& '.\Play Liminal.cmd' --check` for a path check and
`powershell -NoProfile -ExecutionPolicy Bypass -File scripts/run_v01_smoke_check.ps1 -Unreal -WithAudio -Rendered`
for actual PIE. Never run save-map commandlets concurrently with the editor reading
the same map. A path check alone is not a gameplay result.
Run the same command with `-Lean` instead of `-Unreal` for the corner and bottle drill.
