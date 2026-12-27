# AGENTS.md — Codex Operating Instructions for Liminal Dominion

Codex must read this file before doing any work in this repository.

## Project

**Liminal Dominion** is a Backrooms-inspired hard-loss extraction survival PvPvE game. PvP conflict is between opposing factions/rulesets only; same-faction friendly fire and team killing are disabled.

## Source-of-Truth Rule

Do not invent or silently replace locked design rules. If a change is needed, add a proposal to:

`docs/design/PROPOSALS.md`

Then ask the user before implementing the change.

## Locked Core Decisions

- Engine target: Unreal Engine 5.
- Primary playable platform: Windows 10/11 PC.
- Secondary development platform: macOS.
- Genre: hard-loss extraction survival PvPvE.
- Player death: carried inventory is lost.
- Currency: Movie Tickets.
- Survival systems: Almond Water and sanity.
- Main factions: M.E.G., B.N.T.G., Clippers.
- Faction switching: full Realm reset.
- Personal rooms: safe, non-raidable, capped storage.
- Shared faction storage: larger than personal storage and raidable when the owning faction has online presence.
- Transitions: no conventional loading screens; all transitions must be diegetic.
- NPC recruitment: earned through quests, not purchased.
- Prototype scope: Version 0.1 only.

## Version 0.1 Goal

Build a graybox prototype proving this loop:

1. Start in faction hub / personal room.
2. Deploy into Level 1 — Service Halls sub-section.
3. Loot Movie Tickets, Almond Water, batteries, scrap, and basic items.
4. Manage sanity.
5. Encounter one entity, the Flicker Stalker.
6. Extract through a diegetic transition.
7. Return to personal safe room.
8. Store loot or contribute to shared faction progression.

## Codex Work Rules

Start each active work cycle with [FIXES.md](FIXES.md) and [NEXTSTEPS.md](NEXTSTEPS.md).
Use the claim, peer handoff, reference review, test, and reassignment rules there.
Return rejected work to its owner. Only the lead edits the two queues; only the
designated reviewer records visual decisions. Do not count review as a PIE pass.

Designate **one liminality reviewer** before splitting world work among agents.
In this session that role belongs to Ampere. In a new session assign an
available agent the role; thread IDs do not carry authority between sessions.
Other contributors provide the change, location, frequency, lore source or
original departure, and evidence. The reviewer alone keeps the decision log in
`docs/design/LIMINALITY_REVIEW.md`. Return flagged work to its author; hold
unresolved additions out of the shared world. A design review is not a PIE test.
Keep the locked rules above and the user's explicit decisions authoritative.

1. Start with data and tooling before gameplay logic.
2. Keep constants data-driven.
3. Prefer JSON/DataTable-ready structures.
4. Write small, testable modules.
5. Add validation scripts before expanding seed data.
6. Do not build full multiplayer yet.
7. Do not build all 160 relic models yet.
8. Do not build full faction raids yet.
9. Do not build full NPC compatibility matrices yet.
10. Keep prototype implementation ugly but playable.
11. Keep scripts and data tooling cross-platform between macOS and Windows.
12. Treat Windows packaged builds as the playable release gate once Unreal project files exist.

## Current Start Path

Use these as the current Codex entrypoint:

1. `docs/handoff/CURRENT_STATUS.md`
2. `docs/handoff/NEXT_CODEX_TASKS.md`
3. `docs/handoff/UNREAL_DATATABLE_IMPORT_PLAN.md`
4. `docs/handoff/BLUEPRINT_WIRING_PLAN.md`
5. `docs/handoff/VERSION_0_1_PLAYABLE_LOOP.md`
6. `docs/status/Liminal_Project_Status_2026-05-10.xlsx`

The older `tasks/codex/` files are archive-era startup material from the earlier validation-first scaffold phase, not the current execution path.

## Verification

For non-Unreal data/tooling tasks, run:

```bash
python3 scripts/validate_seed_data.py
python3 scripts/check_dev_environment.py
```

If Unreal project files exist later, add Unreal-specific build/test instructions here.
