# Parallel chat handoff: other Backrooms levels

Repository: [The-Daly/liminal](https://github.com/The-Daly/liminal) |
[Brief on main](https://github.com/The-Daly/liminal/blob/main/docs/handoff/OTHER_LEVELS.md)

Use this as the implementation brief for a **second Codex chat**. The first chat
owns inventory, the playable map and integration. Build a separate, reviewable
Level 37 exploration slice first. This is a production task, not a request to
write another roadmap.

## Isolate work before editing

The active checkout is `C:\Users\seand\Documents\New project\liminal`. Read
AGENTS.md, FIXES.md, NEXTSTEPS.md and this file there first. Do not clean, stash,
switch branches, pull over, or stage anything in that checkout. Check for an
existing level worktree before running the creation command. If necessary wait
for the main chat's integration commit containing the queues and Convergence
docs to appear on main; do not copy the
other chat's uncommitted work.

```powershell
Set-Location -LiteralPath 'C:\Users\seand\Documents\New project\liminal'
git worktree list
git log -1 --oneline -- docs/handoff/OTHER_LEVELS.md
git ls-tree --name-only main -- FIXES.md NEXTSTEPS.md docs/design/CONVERGENCE.md
# If those three files are not on main yet, prepare references only until they are.
git worktree add -b codex/levels-poolrooms '..\liminal-levels' main
Set-Location -LiteralPath '..\liminal-levels'
git status -sb
```

If the worktree already exists and belongs to this task, resume it. Verify
the absolute working directory, project path and branch before each build.
Use Windows UE 5.7 and the worktree's own LiminalDominion.uproject, Content,
Saved, Intermediate and logs. Do not stop another editor or launch two heavy
render jobs at once. Never run a broad map rebuild, change startup settings
or write to the personal save.

Read the AGENTS entrypoints, README, docs/technical/THRESHOLD.md,
docs/design/CONVERGENCE.md, docs/design/GAME_VOCABULARY.md, the reference
logbook and the liminality review. Check the live scene and tests instead of
assuming older menu/Blueprint handoffs describe today's build.

## Ownership and scope

- Keep new files under `Content/Expedition/Levels/L37/`,
  `scripts/levels/l37/`, `tests/test_l37_*.py` and `docs/levels/L37/`.
  Include a separate test map in that Content folder. No shared map, config,
  HUD, pack, combat, global seed/export, quest, launcher or shared queue edits.
  Report any necessary integration points as a short contract for the first chat.
- If delegating, assign a single independent liminality reviewer first.
  Give layout, surfaces/water, light/sound, traversal and testing separate
  owners. Keep the branch claim, reviewer decisions and peer handoff in the
  level folder. Send queue and shared review updates back to the main lead.
- Home is Level 0, four stacked office layers, **not** four destinations.
  Service Halls is Level 1. Window Court is an echo, not Level 188 itself.
  The daily Anchor is optional. No compass, waypoint trail, new faction base,
  new progression gate, multiplayer, legacy C++ or Python row-struct import.
  Leave both extractions, character state and safe storage intact.
- Build original assets and use references for atmosphere and spatial logic,
  not as game textures or audio. Record references, provenance and any
  deliberate departures. Do not assume third-party art is reusable.

## First deliverable: Level 37 / Sublimity

Build a small, complete, traversable Poolrooms loop, not ten disconnected
facades. Begin with a test-only threshold: damp carpet giving way to grout,
a blind turn hiding the transition and fluorescent hum fading to room tone.
Give it a real return route. Use tiled vaulted chambers, pale daylight from
unreachable openings, still shallow water, soft reflected light, uncertain
scale, a dry route, a quiet flooded passage and a recognizable landmark.
Prioritize empty space and acoustics over enemies or signage. Make edges,
steps, water surfaces, corners and ceilings credible from player eye height.

Provide a deterministic layout/build script, collision and route assertions,
an isolated PIE runner and a short integration contract with entrance/return
transforms, units, clearance, state expectations and future streaming boundary.
Do not claim seamless streaming where there is only a test connector. Ordinary
walking must work in both directions with no menu, load screen or quest check.
Never require a teleport to pass a traversal test.

## Acceptance and handoff

1. Test geometry and route data, open the saved map in a fresh UE 5.7 process,
   walk both routes and return in PIE. Check collision, headroom, water edges,
   light leaks and empty sightlines. Verify checks from logs, not exit code alone.
2. Capture actual first-person views of the threshold, wide chamber, waterline,
   side passage and return. Include a top-down diagram with scale. Label anything
   unverified. Record paths, commands, pass/fail markers and performance issues.
3. Commit only owned files and push **codex/levels-poolrooms**, not main.
   Return the hash, gallery, launch command, issues and proposed connection.
   Do not merge or change the current playable map. If blocked, finish isolated
   tests and document the exact dependency instead of inventing evidence.

After review apply the same isolated workflow to Level 188 (Courtyard), 4
(Abandoned Office), 94 (Motion), 6 (Lights Out), 11 (Endless City), !
(Run For Your Life), Fun, 906 (Cygnus Archive) and 974 (Kitty's House).
These are future destinations, not a mandatory route order or proof that
they exist. Preserve long journeys, quiet intervals and discoverable return
paths. Seek approval before changing locked rules.
