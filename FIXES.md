# Liminal Dominion | Fixes

[Development queue](NEXTSTEPS.md) / [Overwatch decisions](docs/design/LIMINALITY_REVIEW.md) / [Reproduction steps](docs/testing/V0_1_SMOKE_TEST.md)

This is the single defect queue for the current Windows UE 5.7 prototype. Reproduce in
`LD_ServiceHalls_Expedition`, not the three historical greyboxes. A source change is
not a pass. Priority: **P0** blocks play or risks data; **P1** breaks a route, an
interaction or the reference; **P2** requires refinement. IDs stay stable. Record
returning bugs against their original ID. See [handoff rules](NEXTSTEPS.md#handoff).

| ID | Priority / owner + peer | State | Reproduction and required evidence |
|---|---|---|---|
| F01 | P0 Lead + Anscombe | Review | Double-click Play Liminal.cmd from a path with spaces. No missing target or C++ rebuild. Log must reach EXPLORATION READY. Verify again with the final cooked build separately. |
| F02 | P0 Lead + Gauss | Blocked | Importing DT_Items with transient Python rows crashed UE. Keep the unsafe path disabled. Author persistent editor structs, import the loop CSVs, close, reopen and read typed rows in a Blueprint. Do not activate dormant C++. See N11. |
| F03 | P1 Lead + Goodall | Open | Default Play bypasses the previous frontend. Preserve direct explore mode, restore a separate menu entry, no pawn or movement behind it, fill ultrawide and 16:9 without a framed inset. Check missing widget references and exit/back. See N12. |
| F04 | P1 Lead + Anscombe | Review | Fall from a bridge edge, 3x3 grid or isolated shaft. Look UP at black ceiling aperture, no underside, beams, lower deck preview or adjacent geometry; restore camera and movement after arrival. Check all three depths. |
| F05 | P1 Anscombe + Lead | Review | No automatic escape at impact. Find distant steel rails. Face either side within 2 m, hold F through climb; early release returns to foot. No hint from behind or across the room. Test six ladders, solid landings and reverse trip. |
| F06 | P1 Lead + Anscombe | Review | Hold left or right Shift while walking, release to walk. Compare actual pawn velocity; no speed gain in inspection, menus or transit. |
| F07 | P1 Newton + Gauss | Review | No moving pools, floating hotspots or lamps switching with distance. Inspect an actual diffuser on a ramp, landing, annex and upper floor. Bright, one-bank, fault, dead; only fault modulates. Match the lens and emitted spill. |
| F08 | P1 Dirac + Lead | Review | Look along exposed wall ends near the court and in the annex. Base trim must wrap both jamb faces with no co-planar wallpaper shimmer. Check multiple approach angles and walkable gaps. |
| F09 | P1 Dirac + Anscombe | Review | Sprint at chair stack, sofa, desk, chest, cot, range props and storage tiers. Stop at their footprints. A shot above low furniture must stay clear. Pick up a case and walk through its former footprint. Include dynamic gear swaps. |
| F10 | P1 Goodall + Lead | Review | [Mint anchored tag](docs/design/L0_SEARCH_TAG.png) replaces amber. Verify look-away, pack, distance and both sides of corners. Check 720p/1080p and remapped keycaps. |
| F11 | P2 Ampere + Newton | Open | Compare gallery distance, repeated pools, floor response and curtain wall with the approved yellow office and courtyard references. Preserve dark stretches, remove clipped highlights, add restrained fluorescent bloom and grounding shadows around props. |
| F12 | P2 Ampere + Dirac | Review | Detached house and brick dead end must not return. Check integrated window, atrium stair return, low tunnel and intentionally too-thin side slit. No stranded player at the crossing. |
| F13 | P2 Gauss + Ampere | Open | [Playable field gun views](docs/design/EXPEDITION_GALLERY.md#field-weapons) added. Blocky heads, hands, kit, monsters, cabinets and guns remain an art gap. Review silhouette and closeups in engine, including neck attachment, animation and shadow contact. Do not label studies production art. |
| F14 | P2 Lead + Goodall | Open | Profile labels on the locker, reader and station now follow the chosen slot. Gate and fitting signs are shared; only M.E.G. gets the lamp project. [Profile checks](docs/testing/V0_1_SMOKE_TEST.md#faction-work-areas). Still audit historical startup instructions, stale images and missing-file references. Do not restore or discard another contributor's menu edits. |
| F15 | P1 Lead + Newton | Open | Measure load time, frame time, GPU memory and light/shadow budget on a long run. Fixed fixture states must survive optimization and retracing the route without visible pop-in. |
| F16 | P1 Lead + Dirac | Review | Pit grid must block perimeter shortcuts, use straight carpet returns with no trim box. Keep 21.4 m bridge only 60 cm wide; verify both sides, isolated drops, safe strips, ramp and deeper layers. |

| F17 | P1 Gauss + Goodall | Review | [Spatial pack](docs/technical/EXPEDITION_DEVELOPER_GUIDE.md): [three rifles](docs/design/PLAYER_THREE_RIFLES.png), [upgraded pack](docs/design/PLAYER_LARGE_PACK.png) and [reload](docs/design/PLAYER_LOADED_CHECK.png) rendered in PIE. [Live equip and inspection](docs/design/PLAYER_FIELD_FITTINGS.png) now fit to the viewport with matched pointer scaling. Verify physical mouse dragging, all eight actions and shortcuts in narrow and ultrawide windows. |
| F18 | P1 Ampere + lead | Review | Compare office and atrium variety to the [Level 0 references](docs/design/LEVEL_ZERO_REFERENCE.md); keep empty intervals, traversable links and dark side routes. Do not treat Window Court as all of 188. |
| F19 | P2 Anscombe + lead | Review | Check the first-person body in motion and the faction fitting capture while the pack is open. Equipment names must match inventory. Check clipping, lighting and missing socket-specific gear separately. |
| F20 | P1 Dirac + lead | Review | Check Escape, alternate Backspace, settings, focus and the unsafe-exit guard. Verify a physical key on Windows with and without a user Stop shortcut; automation alone is insufficient. |
| F21 | P1 Lead + Newton | Review | [Daily Anchor](docs/design/CONVERGENCE.md): exercise all three profiles, premature return, calibration, single payment, re-entry and reload. Ensure no new travel gate or compass. |
| F22 | P1 Lead + Anscombe | Review | Q/E move the camera and sight line, not the pawn. F is the world action, X fits the light. [Corner drill](scripts/unreal_lean_drill.py) checks both jambs, return, ADS, blocked barrel and wall limits. Check a physical mouse while moving across a jamb. |
| F23 | P1 Goodall + Newton | Review | [Drink and refill](docs/testing/V0_1_SMOKE_TEST.md#drinking-and-refilling) passed in PIE with a scripted cursor and disposable saves. Verify physical drag at ultrawide. Level 37 contact tested with its separate map in an isolated copy, not a live travel link. |
| F24 | P1 Lead + Ampere | PIE pass | [HQ](docs/testing/LEVEL_ZERO_WALK.md#meg-headquarters): six room entrances, private C bench, loft reload and both ladder directions, Level 0 routes, range and return locker. Compare LOFT and STARTER in the rendered HQ drill. The sheet now clears the pad without a dark central oval. |
| F25 | P1 Lead + Goodall | PIE pass | Focus the body, not a label over the head. Include eye-height crew collision in the aim volume; all 21 direct talks passed in the station leg. Check distant silhouettes and partial cover manually. |

## Verification ledger

- F05 / F11 / F18 / F22 / F23: [reference views and interaction frames](docs/design/EXPEDITION_GALLERY.md#level-0-office-pass).
  The 344-check expedition run includes ladder release, hold, extraction and storage.
  The separate 31-check [corner drill](scripts/unreal_lean_drill.py) with audio
  passed left/right ADS, cover, sprint, opening the pack, portrait drop, save
  reload, cooler refill and clicking Drink. It also stops both crossfaded loops
  in turn and checks the station and office hum resume after changing areas.
  Cursor coordinates are scripted. Check physical input and ultrawide separately.

- F10 / F18: [staged UE views](docs/design/EXPEDITION_GALLERY.md#level-0-finds).
  PIE verified two independent loose outpost pickups alongside 13 case claims.
  The 111-check trace and ingress run passed; Overwatch approved the corrected
  [east](docs/design/L0_PIN_EAST.png) and [west](docs/design/L0_PIN_WEST.png) anchors.
  [Review follow-up](docs/design/LIMINALITY_REVIEW.md#n02--f18-lower-annexes): soften the
  stain edges into the carpet weave without moving the trail through the doorway.
  The first pass uses a tied generic parcel where a dropped model is unavailable.
- F13: character quality on hold. Use [one external pilot](docs/technical/CHARACTER_PIPELINE.md#external-artist-brief)
  rather than multiplying procedural variations. The 25 presets test selection, not art fidelity.

- F17 / N04 / N09: [82 rendered checks](docs/design/GUNS.md#pie-evidence) and
  [reviewed attachments](docs/design/ATTACHMENTS.md#field-checks-in-pie) cover
  the office and deployment paths. Base value is distinct from shop price.
  Recheck the confirmation at 888 x 500 and test real mouse input before closing F17.
- F18: the [floor survey](docs/design/LEVEL_ZERO_STACK.png) now marks only the 13
  stocked sites. Inspect empty bays on foot before approving new scenery.

- Reproduce in a fresh PIE profile. Keep the player's live save and manual map edits intact.
- Link evidence in the review record, including the affected map or coordinates and command.
  If only a seeded test ran, say so. Still images do not establish motion or input.
- A rejected change returns to its original owner with a failing example. A regression
  reopens its ID even if another row has passed. Only the lead marks verified after
  the relevant peer check, Overwatch verdict and a current reproducible test.
