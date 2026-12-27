# New chat brief: Level 6 / Lights Out

Work in [The-Daly/liminal](https://github.com/The-Daly/liminal) on Windows,
Unreal Engine 5.7. Build and test a playable, isolated Level 6 prototype.
The question to answer is **can I lose sight of the doorway, get turned
around in the dark and still find my way back without a compass?**
Deliver working geometry, sound, tests and evidence, not just a design.

## Claim a separate workspace

Read AGENTS.md, FIXES.md and NEXTSTEPS.md in that order, then the AGENTS
entrypoints and README. Check the worktrees and branches before writing.
The main checkout owns shared gameplay and inventory. Level 37 and Level 188
have separate owners. Do not change any of those checkouts or their processes.

```powershell
Set-Location -LiteralPath 'C:\Users\seand\Documents\New project\liminal'
git worktree list
git branch -a
git fetch origin
```

If someone else is actively building Level 6, coordinate rather than duplicate
their work. If resuming your own existing worktree, inspect its status first.
Only if the branch and directory do not exist locally or remotely, run:

```powershell
git worktree add -b codex/level-6 '..\liminal-6' origin/main
Set-Location -LiteralPath '..\liminal-6'
git rev-parse --show-toplevel
git status -sb
```

Own only `Content/Expedition/Levels/L6/`, `scripts/levels/l6/`,
`tests/test_l6_*.py` and `docs/levels/L6/`. Use this worktree's project,
logs and disposable test profile. Never clean, switch, stage, edit or save in
a sibling checkout. Coordinate heavy editor runs. Do not touch shared maps,
config, queues, launchers, inventory, saves, HUD, global lighting or exposure.
Do not start a C++ module or use Python-generated DataTable row structs.

Read docs/research/THRESHOLD_AND_SECTORS.md, docs/design/CONVERGENCE.md,
docs/technical/SEAMLESS_TRANSITIONS.md, docs/technical/THRESHOLD.md,
docs/design/GAME_VOCABULARY.md and docs/design/LIMINALITY_REVIEW.md.
Treat the sector links as studies, not live connections. Record original
departures and asset provenance. If using six agents, appoint an independent
liminality reviewer first, then assign layout, materials/lighting, spatial
sound, accessibility and traversal QA. Keep claims and review notes in
docs/levels/L6/ and send decisions to the lead for the shared log.

## Build the experience

1. Start with a measured floor plan, a small deterministic builder and route
   tests. Build a standalone map called L6_LightsOut. Begin inside a dim
   boiler passage suggesting Level 5. Insulated pipes carry a faint uneven
   knock. After two blind turns the hum dies away and the last light vanishes.
2. Split the route around a sealed machinery hall. One side follows a notched
   metal handrail; the other crosses a short grated landing and winds through
   narrow service corridors. Rejoin at a stair ending on wet carpet with
   distant surf suggesting Level 7. Leave both approaches open for the return.
   Build only the two threshold stubs, not Levels 5 or 7. No lethal drops.
3. Give the hall one quiet contradiction: from opposite sides, a recognisable
   double knock seems to come from inside the same inaccessible machine.
   Use one physical sound source with distance and occlusion, not a sound
   glued to the camera. Leave long intervals of genuine silence. Make the
   landing, pipework, rails and carpet distinguishable through footfalls or
   contact. Avoid monster stingers, constant music and glowing trail markers.
4. Make the middle genuinely dark, not a black overlay. Test that exposure
   cannot turn it grey after waiting. Include an opt-in local caption mode
   for environmental sounds and rail contact, e.g. "Surf, faint, left".
   Use listener-relative direction, not objective arrows. Provide a local
   low-vision test option without changing other maps. No compass, required
   gear, beacon, faction lock, teleport or forced camera movement.
5. The player must be able to turn around anywhere. Preserve carried state;
   this is traversal, not extraction. Do not implement new rewards, penalties,
   monsters, multiplayer or live cross-map travel. Propose integration separately.

## Prove it and hand it back

- Rebuild twice. Check floor seams, capsule clearance, headroom, stair edges,
  rail collision, both paths and every return. Reopen the saved map in a fresh
  UE 5.7 process. Walk out on each branch and back on the other in PIE using
  normal movement. No teleport, noclip or debug lighting for traversal proof.
- Test sustained darkness, sound direction after turning 180 degrees, wall
  occlusion and a muted run with captions. Record exact commands, logs and
  pass markers. Automated path coverage is not proof someone can navigate by
  ear. Request a blind first-time human playtest if none was performed.
- Capture real player views at entry, last light, junction, stair and return.
  Include a scaled plan and separately labelled lit diagnostic views of the
  dark geometry. Never substitute diagnostic shots for normal gameplay.
- Document entrance/return transforms in Unreal centimetres, player clearance,
  future streaming boundary, audio fade ownership, performance, known issues
  and what remains isolated. If Unreal cannot run, report that plainly.
- Commit only owned files and push **codex/level-6**, not main. Return the
  GitHub branch URL, commit hash, exact launch command, test results, screenshots
  and unresolved issues. Do not merge or change the default startup level.
