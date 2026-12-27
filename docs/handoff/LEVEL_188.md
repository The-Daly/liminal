# Parallel build prompt: Level 188 / The Courtyard

Work in [The-Daly/liminal](https://github.com/The-Daly/liminal), Windows Unreal
Engine 5.7. Build a playable **Level 188: The Courtyard** vertical slice. This
is a separate destination, not a replacement for Level 0's Window Court.
The main chat owns inventory and shared integration. The Poolrooms chat owns
Level 37 and its worktree. Leave both intact. Deliver a working branch, not
a planning document.

## Isolate the branch

Read AGENTS.md, FIXES.md and NEXTSTEPS.md in the main checkout. Check
`git worktree list` and `git branch -a` before creating anything. If this
task already has a branch/worktree, verify it and resume instead. Do not
stash, clean, switch branches, edit, stage, build or save in another checkout.
For a new branch run these commands individually from PowerShell:

```powershell
Set-Location -LiteralPath 'C:\Users\seand\Documents\New project\liminal'
git fetch origin main
git worktree add -b codex/level-188 '..\liminal-188' origin/main
Set-Location -LiteralPath '..\liminal-188'
git status -sb
git rev-parse --show-toplevel
```

Read the AGENTS entrypoints, README, docs/handoff/CURRENT_STATUS.md,
docs/handoff/OTHER_LEVELS.md (isolation rules only), docs/technical/THRESHOLD.md,
docs/design/LEVEL_ZERO_REFERENCE.md, docs/design/VIDEO_LOGBOOK.md and
docs/design/LIMINALITY_REVIEW.md. Review the existing Level 0 atrium renders
and geometry. The active prototype is Selected Viewport PIE on
LD_ServiceHalls_Expedition; do not edit that map. Do not import Python-generated
DataTable rows or start a new C++ module.

Use only `Content/Expedition/Levels/L188/`, `scripts/levels/l188/`,
`tests/test_l188_*.py` and `docs/levels/L188/`. Keep claim, review and
integration notes there; send shared queue changes to the lead. Do not
edit shared config, maps, inventory, progression, HUD, saves or launchers.
Use the new checkout's own project, editor logs and disposable profiles.
Do not kill other sessions or overlap heavy Unreal renders with another build.

## Build a loop, not a facade

Start at a test connector: old yellow carpet becomes a narrow windowless
hotel service corridor, a blind corner muffles the ballast hum, and a gap
opens onto the upper gallery of an enclosed five-storey courtyard. Return
through the same threshold without a loading screen, teleport or task gate.
Use an original modular kit: pale worn stucco, inset black frames, drawn
pleated curtains, sealed gridded ceiling, mismatched grilles, muted green
carpet islands, pale paths and a timber circle. Let only a handful of
warm windows punctuate the dark rows. No exterior sky, fake house, quest
markers, crowds or jumpscare props. Record sources for new art and sound.

Make two continuous routes: walk the gallery, descend a service stair, cross
the courtyard and return via a second stair. Include a short accessible room
suite with a spatial contradiction: the same lit window appears to belong to
two different rooms on different floors. Use offset reveals and sightlines,
not an invisible relocation. Make the oddity optional. A player without
equipment, compass or daily assignment must be able to leave. Do not lock
travel, grant items, change the starting level or implement network streaming.

If delegating, assign one independent liminality reviewer first. Give separate
owners geometry, materials and lighting, spatial audio, traversal and QA.
Keep review separate from runtime verification. Return rejected work for fixes.

## Acceptance

1. Create a deterministic, repeatable local builder and isolated test map.
   Check door clearances, corridors, stairs, rails, window collision, headroom,
   floor seams and a connected path back to the entry. Test rebuilding twice.
2. Reopen the saved map in a fresh UE 5.7 process. Exercise both routes in
   PIE using ordinary player input, including reverse traversal. No noclip or
   teleport as evidence of reachability. Record pass markers and failures.
3. Capture actual first-person screenshots from the threshold, gallery,
   courtyard floor, both window views and return stair. Include a measured
   plan, performance observations and any lighting or collision limitations.
4. Write an integration contract: entrance/return transforms and units, level
   identifier, streaming boundary, player clearance, ownership of carried
   kit and proposed reader text. Keep the connector isolated for the lead.
5. Commit only owned files and push `codex/level-188`, not main. Return
   the branch URL, commit, exact run instructions, evidence and unresolved
   work. If Unreal is unavailable, deliver the builder, route tests and
   commands, clearly distinguishing them from an in-engine pass.
