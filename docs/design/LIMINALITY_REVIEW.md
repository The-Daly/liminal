# Liminal Dominion | Liminality and lore review

**Review date: 2026-12-27 | Ampere, Overwatch.** Reviewed the [14 private references](INVENTORY_AND_OFFICE_REFERENCES.md), earlier player and traversal stills, and selected refreshed equipment captures. The earlier 12/12 drill covers a prior build. Neither these stills nor model tests are an independent PIE run or packaged test.

**The test:** A stranger should be able to tell where somebody slept, where somebody worked and where nobody has been for a very long time. Only the first place should feel comfortable.

## Fitting bench recheck

**2026-12-27 | N04 / N09 / F13 / F17 | Pass the pictured bench, muzzle swap and field view.** Reviewed four 1280 x 720 PIE stills in `Saved/ArmoryReview-gmaxjs4g/` against [inventory references 5 and 6](INVENTORY_AND_OFFICE_REFERENCES.md#inventory). This resolves the earlier bench and muzzle hold for these views.

- **SIGHTS.** The M4A1's three pack-sized boxes point to the model without covering it. Amber identifies the selected optic. The menu distinguishes Reflex `REMOVE` from Scope `1 FREE`; the empty light box and 2/3 count agree. The footer stays legible.
- **MUZZLE to BENCH.** On the Survey Rifle, the long, banded Hush changes to the short, striped Drift. The icon, model and confirmation agree; the light and scope stay put at 3/3. Minor polish: mask the amber line between open menu rows. Keep the small painted stripe, not a rarity glow.
- **FIELD.** This is the M4A1 after changing Reflex to Scope, not the Survey Rifle from BENCH. Hush and Scope are visible. The bench graphics disappear, leaving the reticle and [empty office sightline](LEVEL_ZERO_REFERENCE.md#1-empty-offices) clear.

**Reservation and refresh evidence.** The lead's `Saved/Logs/SocketRefresh.log` records 65 passes and `ARMORY PASSED`. The [scripted drill](../../scripts/unreal_armory_drill.py) checked pack-cell sizing, exclusive muzzle replacement, preview mesh refresh, rotate/zoom, removal and the fitted field model. The Survey Rifle kept its only light; the M4A1 could not borrow it. The [menu](../../Content/Python/ld_armory.py) defines `IN USE`, but these stills do not show that row or the refusal message. Physical pointer input, other viewport sizes and motion smoothness remain unverified.

## Field catalog recheck

**2026-12-27 | N04 / N09 / F13 / F17 | Pass the rack presentation and field silhouettes. Adjust lettering.** Reviewed the four originals, M4A1, M242, LOADOUT and PACK in `Saved/CatalogReview-nvtgzcr4/`, plus `Saved/ArmoryReview-9fwnbrcq/RACK.png`. This supersedes the rack concerns below for the pictured angle.

- **West M.E.G. rack and floor.** The rifle now sits between visible supports and keeps its dark finish under the strip light. All four originals read clearly against carpet without pickup glow. The shotgun plates still read backwards on the visible side. Correct [the lettering](../../scripts/model_field_shotguns.py) and recheck `STATION / 07` and `QUAY / 02` on rack and floor.
- **Scarcity. Pass the distribution.** These are Liminal Dominion field supplies, not Backrooms canon. The [60 portable additions](../../scripts/armory_catalog.py) are [Turnstile stock](../../data/seed/traders.seed.json) only. Seven mounted studies are range-only training models, not pickups. Staged floor views such as M242 are not spawn locations. Keep [surface offices](LEVEL_ZERO_LOOT.md) unstocked. In PACK, make the recovered-crate flavor text distinguish trader provenance from a searchable office crate.
- **LOADOUT / PACK. Pass the pictured states only.** The M4A1 preview shows the Reflex and Field Light, both installed with zero free. The scope reads not owned; the two fitted items remain visible in the pack. Carry this distinction into the revised bench. Neither view shows a muzzle fitted.
- **Drift and Hush. Pass the fiction and source rules.** [Level 1 rolls](../../data/seed/loot_tables.seed.json) give Drift a low weight in survival cabinets (0.75/43) and Hush a lower one in security lockers (0.5/41). Both are also sold at the Turnstile. Each [cosmetic](../../data/seed/items.seed.json) occupies one pack cell and remains subject to loss. [Reservations](../../scripts/field_attachments.py) allow one muzzle per compatible model, not one copy across models. Keep the survey stripe and Quiet Zone stamp understated; make clear that Drift changes no handling and Hush grants no silence.

**Lead evidence.** `Saved/Logs/FloorCatalog.log` records 505 passes and both `CATALOG FLOOR PASSED` and `CATALOG COMBAT PASSED`: 71 grounded models, 64 drop/focus/pickup sets, 60 equip/reload/aim/fire sets and two inspection/fitting checks. The [drill](../../scripts/unreal_catalog_drill.py) supplies items directly. It does not verify purchases, random drops, muzzle fits or the next bench.

## West armory and drops

**2026-12-27 | N04 / F13, N10 / F24 | Pass the four silhouettes. Adjust lettering and check rack contact.** Reviewed all six PIE stills in `Saved/ArmoryReview-93k2lt15/`. Scope: the west M.E.G. range display and ordinary pack drops, not new loot sites.

- **RACK.** The four [field models](../../scripts/armory_models.py) replace the two dummy guns. The slatted backing and single strip light suit the issue cage, but glare washes the rifle pale and its supports look low. Check [bracket contact](../../scripts/meg_west.py) from an oblique angle and soften the top reflection locally. The previously approved RANGE plaque is outside this crop.
- **LINEUP and individual drops.** The Survey Rifle's open stock and magazine, Pipe Shotgun's long wood stock, Sawed-Off's short curved grip and Service Pistol's brass accents distinguish them on carpet without glow. In PipeShotgun and SawedOff the plates read backwards. Correct [the lettering](../../scripts/model_field_shotguns.py) so `STATION / 07` and `QUAY / 02` read left to right. Recheck both sides on the rack and floor; leave the silhouettes intact.

**Lead evidence, not an independent run.** `Saved/Logs/ArmoryFloor.log` records 26 passes including ground placement, parts together and aim/pickup for all four (`ARMORY PASSED`). `Saved/Logs/FullLadder.log` records 46 HQ passes including loft return, containment descent and range deployment (`MEG HQ PASSED`). Neither verifies the art corrections or all six office ladders.

## Quarters C and range recheck

**2026-12-27 | N10 / F24, F05 | Pass the suite, range plaque and HQ ladder cues. Adjust HUD cleanup.** Reviewed all 18 PIE stills in `Saved/MegReview-cf7fr85s/` against the [HQ plan](MEG_HQ_PLAN.png), the upgraded C brief and the previous `MegReview-5ell809v` views. These decisions supersede the earlier HQ notes where they differ.

- **Quarters C. Pass.** STARTER's bare cot makes the upgrade clear. QUARTERS_C is the strongest overall view: bracketed blue pipes turn above the lamp-lit bench and shelves, with the bunk visible behind the upper rail. WORKSHOP shows the safe, cooker and string lights. LOFT adds a caged bedside lamp, reading glasses and prints; the sheet is clean. Only a sliver of rug is visible. Keep the personal details inside C: QUARTERS remains a plain institutional corridor.
- **West aisle. Pass the plaque.** In SPAWN and RANGE_SIGN the lettering sits entirely on a backed plate inside the olive wall edge. The armory review above supersedes the dummy display in these views. CROSSING shows a clear aisle without the former Receiving pedestal; RANGE still reads as practice through the divided, individually lit targets.
- **HQ ladders. Pass the visible cues.** ASCENT frames both gloves between the banded rails with readable `W up / S down` and `F Release`. LADDER pins `F Mount` to a containment rung. The yellow-black rim now stands out in shadow in CONTAINMENT. THRESHOLD returns to [empty offices](LEVEL_ZERO_REFERENCE.md#1-empty-offices) without station dressing.
- **HUD. Adjust.** DESK correctly pins `Shift log` to the open book, but DESK, ASCENT and LADDER show an empty dark strip below the prompt. Hide the strip when unused. ASCENT also shows an unrelated `Nothing to bank.` notice. Recheck the storage-to-ladder transition and clear stale feedback without suppressing the log text or climb instructions.

**Evidence boundary.** The lead's `Saved/Logs/LivedPlay.log` records no prompt at the former Receiving point and ends the HQ drill with `MEG HQ PASSED`. This is a visual review of stills, not an independent playtest, a judgment on hand movement or a pass for the six office ladders.

## M.E.G. headquarters

**2026-12-27 | N10 / F18: Pass the integrated playable HQ.** Reviewed all 13 UE stills in `Saved/MegReview-e9imz4py/` against the [approved floor plan](MEG_HQ_PLAN.png). This is one staffed area outside the Threshold offices, reached from the M.E.G. station panel. The [layout](../../scripts/meg_plan.py) places it separately in the resident map. No exposed world edge, unrelated display set or distant station dressing is visible in these views. The plan's labels describe functions, not signs to reproduce everywhere.

| Views | Decision |
|---|---|
| SPAWN / BRIEFING / COMMS / RANGE | **Pass.** From the mint ring, storage and the caged armory sit left, radio desks ahead, maps and briefing papers right. The central aisle stays open. Divided target lanes and task lights distinguish practice from deployment. Keep the ring inside HQ. |
| RESEARCH / MESS | **Pass.** Paired pressure vessels, sample racks and a bench light distinguish research from the stove, thermos and used table. Water equipment is visible beyond briefing, not a dedicated inspection of the water room. |
| CONTAINMENT / LADDER | **Pass.** The guardrail break, exposed rungs and low amber spill give the opening depth. The hold-F pin lands on a rung. Minor polish: the stepped hazard band reads brown in shadow. Bring the paint closer to the plan's yellow without brightening the whole room. |
| QUARTERS / STARTER / WORKSHOP / LOFT | **Pass.** Repeated doors lead to a sparse private cot. The upgraded C room puts a work surface below the sleeping deck. This is a player upgrade, not six furnished lofts. |
| THRESHOLD | **Pass the separation.** After descent, patterned returns, empty carpet and offset low partitions replace the equipment. No HQ marker, crew or exterior void appears in this frame. Preserve that abrupt return to the [empty office](LEVEL_ZERO_REFERENCE.md#1-empty-offices). |

**Evidence limits.** The lead's [disposable-profile drill](../../scripts/unreal_meg_drill.py) in `Saved/Logs/HQPlay.log` records 27 passes and `MEG HQ PASSED`: safe spawn, A-F entries, storage and dispatch, loft persistence and climb, containment descent, station-panel entry, west exit, practice deployment, loan availability and extraction back to HQ storage. Water and regular Service Halls were focus checks. The drill repositions between checks; it does not prove an uninterrupted walk, NPC schedules, every sightline or packaged play.

## Ramp ends and office loops

**2026-12-27 | F04 / F08 / F18: Pass the pictured wells, glazing, side aisles, first ramp, rooms and desks.** The recheck resolves both visual adjustments. Under `Saved/OfficeReviewBuild/Saved/`, reviewed seven 1280 x 720 views in `OfficeReview-61s2d9b0` and `HubReview-p2hu96dy/meg_RANGE.png`. RETURN, CONFERENCE, SCREENS and desks retain their earlier `OfficeReview-kijbbvlt` decisions. References: [office photograph](LEVEL_ZERO_REFERENCE.md#1-empty-offices), [images 8, 9, 11 and 14](INVENTORY_AND_OFFICE_REFERENCES.md#office-variations) and [logbook B, 35:11-15](VIDEO_LOGBOOK.md).

| Evidence | Decision |
|---|---|
| EXITS | **Pass.** Two unsigned side openings flank the marked Threshold. The centre remains the only taped approach. No new queue or stall. [Eight links](../../scripts/threshold.py) reduce one-exit cells from 11 to 8 of 39 near (0,-123) and 8 to 5 of 25 near (0,-87). Same full-graph degree check within four Manhattan steps, excluding pit rooms. The original HOME bend remains. |
| RAMP / RETURN | **Pass the first switchback, Y -153.** The protruding tilted wall ends are gone. Upright paper meets the [X 57 and 65 jambs](../../scripts/threshold_stack.py); the dark base follows the carpet back uphill. Check oblique movement for trim shimmer at the crest and repeat at Y -171 and -189. |
| WELL / RIM / SMALL | **Pass the upward views on lower layer 1.** At (33,-118.5) and (24,-119) the former bright three-column array is gone. [Tile courses](../../scripts/threshold_well.ush) narrow into darkness without revealing the upper deck. The smaller opening at (18,-117) holds the effect at an angle. This is not a fall-camera sequence or a round shaft. |
| RECEPTION / GLAZING | **Pass.** The yellow sill and mullions frame a second empty bay. The [new panes](../../scripts/threshold_suites.py) are nearly clear head-on; the [grazing tint](../../scripts/unreal_threshold_well.py) stays subtle. The offset view keeps the aisle beside the partition visible without a mirror or a vendor cue. |
| CONFERENCE / SCREENS | **Pass.** Low beams and interrupted chair rails give the second floor a different scale; pale blades recede behind a patterned near edge on the third. |
| SECRETARY / DRAFTING / TYPING | **Pass.** At the reported desk bay near (2.71,-113.82), filing trays and twin cabinets, an inclined board with rolls, then a spare typewriter table distinguish depths 1, 2 and 3. No inverted tea set visible. |
| meg_RANGE | **Pass the practice deployment control** at (2.62,-60.43). The mint pin lands on the panel beside the amber gate. The HUD covers part of the wall sign at this distance, but `Range / loan counter` and `F Deploy` remain clear. Keep the prompt explicit: this starts a deployment, not a loan in the station. |

**Reload evidence.** The lead's `Logs/BankSafePlay.log` records 14,736 fixed sources sharing 921 [16-component banks](../../scripts/unreal_light_banks.py). Across all owners: 14,265 Bright, 1,994 Half, 435 Flicker, zero Dead emitters and no duplicates. EXITS and RAMP retain the clear openings and dark middle fixture respectively. This verifies source placement, not frame time, memory savings or flicker in motion.

**Limits.** The same [office drill](../../scripts/unreal_office_drill.py) and [hub drill](../../scripts/unreal_hub_drill.py) logged both directions at X +/-6, `OFFICE PASSED`, deployment beside the loan counter with the gate sealed, practice pistol loan and return, stable extraction, deposit reload and `HUB PASSED meg`. Not a new three-profile sweep, test of all ramps in motion or independent PIE run. **Hold** the separate loose chair cluster, carpet terraces and round shaft for actual views. Keep ordinary bays between them; check the visible rim against diagonal fall triggers and preserve a walkable bypass.

## Profile field station

**2026-12-27 | N10 / N02: Pass all three workbays. No additional art needed.** The work identifies each profile from the aisle before the HUD names it. One Level 0 station takes one profile interior, not three adjacent capitals or a shortcut to Level 1. The cool concrete shell and open floor keep detail at the counter ([logbook B, 22:33](VIDEO_LOGBOOK.md)). The [nine-minute minimum between future major entrances](FACTION_BASE_STYLE_GUIDE.md#first-playable-priority) remains a separate travel test.

| Published aisle | Visual decision | `F Read dispatch` target |
|---|---|---|
| [M.E.G.](L0_HUB_MEG.png) | Flat files, scanner dock and a threaded plan read as survey records. The corrected `INCIDENTS` and `FIELD SURVEY / 07` lettering reads left to right. | Survey archive: wall plan. |
| [B.N.T.G.](L0_HUB_BNTG.png) | Shutter 04, sliding tray and dial scale frame a staffed-looking freight wicket. The grille guards stock, not the aisle. | Freight exchange: manifest behind the tray. |
| [Clippers](L0_HUB_CLIPPERS.png) | Aerial, clipped studies, cameras and numbered tapes identify the [route desk](CLIPPERS_BASE_STYLE.md). The warm lamp stays local; chalk arrows stop at the board. | Route desk: thread pin. |

**Evidence.** Reviewed `AISLE`, `DETAIL`, `FRONT`, `PROMPT` and `ENTRY` in `Saved/HubReview-` sets `2lng685j`, `g8x9hwkd` and `ulrs4bhe` respectively by profile. The three published files match the aisle captures byte for byte. In B.N.T.G. and Clippers `DOOR` / `OFFICES` (`_r89v926` / `1gmcu_r2`), the amber `01 / SERVICE HALLS` gate remains the clear destination. Looking back through `00 / THRESHOLD`, the [yellow offices](LEVEL_ZERO_REFERENCE.md#1-empty-offices) have two short floor marks and no faction display. Minor polish only: a column partly hides a resident name in the aisle views.

**Limits.** The lead's three `Saved/Logs/Hub_*Rect.log` runs each record 16 passes and `HUB PASSED`: matching bench, reader and signs, passage and counter collision, front-only dispatch, M.E.G.-only lamp project, locker and deployment. All three extended runs passed 24/24 (`HubDrill-meg-49264.log`, `Hub_bntgFull.log`, `Hub_clippersFull.log`), including the office return, safe crew contact, west door, cooler, cache, extraction and deposited tickets surviving reload. M.E.G. `DOOR` and `OFFICES` in `Saved/HubReview-5h4j6gl9` also show the clear deployment aisle and quiet Threshold return. This is a still and log review, not independent play, audio or packaged signoff.

## Level 0 overhaul: reference gate

**2026-12-27 | N02 / F18: Pass the pictured office and court. F11: Pass the .68 gallery still.** I reviewed the 11 initial environment frames at 1600 x 900 in `Saved/LeanReview-fl45r4vl/` against the [two user photographs](LEVEL_ZERO_REFERENCE.md) and [images 7, 8, 13 and 14](INVENTORY_AND_OFFICE_REFERENCES.md#office-variations). These decisions supersede the older stills for the named views only.

| Frames | Visual decision |
|---|---|
| ENTRY, `L0_OFFICE.png`, PARALLAX | **Pass: Dirac / lead.** The pale capped return and shallow beam interrupt the [old solid front wall](THRESHOLD_OFFICE.png). Moving 0.8 m sideways at fixed heading shifts the near cap farther than the recess and changes the view into the vacant left bay. This matches image 8 and [logbook B](VIDEO_LOGBOOK.md) 35:11-35:15. Keep the repeated caps local to this approach. This is a camera pair, not evidence of weapon lean. |
| `L0_RADIATOR.png` | **Pass: Gauss.** The small pale ribs, valve, pipe clips and separate outlet read against quiet paper. The shadow behind the unit and gap above the carpet give it scale as in image 13. No use tag in this view. |
| `L0_RETURNS.png`, OFFSET | **Pass: architecture and contrast.** The dark near pier, low wall and staggered cream and patterned faces leave a second clear sightline. The bright rear face in OFFSET still has a visible base and a gap beside it. Keep these bays empty. |
| CARPET | **Pass: standing view.** The tan pile now shows broad matte wear in front of the chair knot. The narrow crossing remains distinct against black. The right wall still has stronger chevrons than the photo; retain quieter adjacent faces rather than increasing contrast. This view at pitch -18 is not a repeat of the [28 cm texture check](THRESHOLD_CARPET.png). |
| GALLERY, TEST68, TEST75 | **Pass TEST68 for publication as `L0_GALLERY.png`.** Both grades replace the white patch with a continuation of the same office. At .68 the near carpet separates from the wall and the side opening remains visible. At .75 too much of that foreground disappears. |
| `L0_ATRIUM.png`, FLOOR | **Pass: Window Court composition.** The sealed ceiling, rear-right twin fan, open green insets and pale paths identify the [optional court](LEVEL_ZERO_REFERENCE.md#2-enclosed-atrium). Both angles show exactly three warm curtains on the 4 x 5 rear wall: top left, middle right and third from left on row two from the bottom. Sides stay dark. The wood strips contrast more than in the photo; keep them subordinate to the windows. Still Level 0. |

**F11 comparison.** In `Saved/LeanReview-gfqhcbp5/`, TEST68 and TEST75 both show the distant skirting, pier edges and floor beyond the low ceiling. In the same 60 x 32 pixel patch at (850,445), 892 of 1,920 pixels in the original `fl45r4vl/GALLERY` had all RGB channels at least 250; neither new frame has any. The near carpet (x 800-1039, y 655-799) retains a median grayscale value of 19/255 at .68 versus 8/255 at .75. Keep .68 for the clearer floor edge and right-hand wallpaper, not as a global office grade.

**Separate controls.** In `Saved/LeanReview-uv3oxs4j/`, REVERSE keeps a dark passage between lit bays with a faint far floor line, consistent with [logbook B, 18:03](VIDEO_LOGBOOK.md). LOST_DESK keeps the chair and drawers grounded against the carpet. Distant pools still form regular bands; soften one interval locally if revisiting the desk, without filling the shadow aisle. Neither control is a .68 comparison shot.

**Motion pending:** In `LD_ServiceHalls_Expedition`, walk both ways between [GALLERY and REVERSE](../../scripts/unreal_lean_drill.py) at `(-512.35,-309.45)` and `(-468,-309)` m. Check that the floor stays readable as exposure changes. These stills do not establish adaptation, fixture timing or dead-bank output.

**Evidence boundary.** `Saved/Logs/LeanFull.log` lines 1299 and 1313-1337 identify this directory and all 11 frames. That run later failed the E lean assertion (1348-1358). The separate `Saved/Logs/ExpeditionSmoke-41888.log` has 344 pass entries and the smoke pass marker at 1964. See the later Lean3 check below. ENTRY and OFFICE show Q/E lean and F interact; earlier E prompts below are historical. The [corner pins passed recheck](#n02--f18-lower-annexes); the outpost stain remains separate.

**Preflight only:** 16 Python tests passed across `test_threshold_maze`, `test_threshold_fluorescence`, `test_office_sites` and `test_ingress_sites`. Overwatch reviewed the lead's evidence, not an independent Unreal run.

### Lean and reusable water

**2026-12-27 | N09 / N03: Pass the sampled views and scripted interactions.** I inspected COVER, RIGHT, LEFT, COOLER and DRINK at 1600 x 900 in `Saved/LeanReview-lf_4e_va/`. `Saved/Logs/Lean3.log` identifies the folder at 1257, contains 25 pass entries and ends the [drill](../../scripts/unreal_lean_drill.py) with `LD: LEAN DRILL PASSED` at 1313. This supersedes the earlier lean failure for the tested positions.

- **COVER / RIGHT / LEFT.** The neutral reticle rests on wallpaper. The two peeks reveal the narrow crossing and far opening past opposite jambs, with the rifle low and the HUD level. These are pre-ADS views. At E `(20,-124.23)` and Q `(20,-121.77)` m the capsule stayed fixed within each test. The eye moved 42 cm sideways and 4 cm down, rolled +11 or -11 degrees and returned on release. Each clear ADS shot spent one round. Separate checks recorded a 50% wall clamp, cancellation with both keys and no ammo loss at a blocked muzzle (1274-1297).
- **COOLER / DRINK.** The dispenser's mint leader ends between the taps beside `F Refill bottle`. The pack shows one selected Almond Water bottle and `Drink` highlighted above the discard options. The drill recorded one drink and increased sanity after dragging to the portrait, a retained empty bottle after reload, a station refill, then right-click menu selection and Enter to drink again (1300-1312). The test supplied cursor positions. Neither a portrait-drop prompt nor physical mouse use is verified.

## Office traces and operators

**2026-12-26 | N02/F18: Pass traces and lower annexes. Of two initial polish flags, only the stain remains. N08/F13: Hold character art. Prototype only.** These are original game treatments. The [office photo](LEVEL_ZERO_REFERENCE.md#1-empty-offices), [low partition in image 8](INVENTORY_AND_OFFICE_REFERENCES.md#office-variations) and [logbook](VIDEO_LOGBOOK.md) at 13:00 and 22:30 favor interrupted work glimpsed around a return. Keep long, empty views between traces. No bodies, route signs, reward glows or unapproved searches.

### N02 / F18: Lower annexes

**Initial pass with two polish flags.** I inspected all 24 requested 1600 x 900 frames in `Saved/TraceReview-81u64t6s/`. Each has a capture entry in the lead's `Saved/Logs/IngressFinal.log`. Lines 1378-1499 cover the [ingress checks](../../scripts/unreal_ingress_drill.py); 1500-1501 report both ingress and trace drills passed. No missing views. The drill checked model rotation across 15 cycles, not the appearance of every variant.

**Claim count:** 13 existing searches (0/2/4/7 by depth), including both corner finds, the recessed locker and the wreck. Only the two loose outpost items are new: **15 claims, not 15 cases**. Recovering a dropped stack is not another supply source.

| Evidence | Decision |
|---|---|
| Eight [intrusions](../../scripts/ingress_sites.py), `INGRESS*` | **Pass.** The sinking couch, tilted chair and lamp table sit alone, not as a furnished room. The bent streetlamp is dark; STOP and the short crossing terminate against paper, not an outdoor route. Keep them isolated per [14:30 and 27:00](VIDEO_LOGBOOK.md). The ivory nose and buckled, burnt front show no accessible trunk. All eight tested solid and inert. |
| `PHASE01/08/13/22/25/27` | **Pass these six views.** Raised and sliced doors, two sets of vents vanishing into carpet, an upright pair and a sideways pair. The dark bars help distinguish intact doors from the searchable wallpaper locker. Keep six silent placements per deployment, not 36 simultaneous lockers. |
| `WRECK`, `TRUNK`, `OPEN_TRUNK` | **Pass.** Short tire marks lead to the rear of the separate [crash](../../scripts/crash_site.py). The tag points at the handle; the raised lid exposes an empty lining without a search tag. Flank access failed, a full pack left the trunk closed for retry, and `annex-3-1-3` paid one Survey Scope, not a second roll. |
| `OUTPOST_DOOR`, `OUTPOST`, `TRAIL` | **Pass placement; adjust stain.** Keep the [door offset of -1.25 m](../../scripts/outpost_site.py). From both sides the drag clears the jambs and dies out beyond the threshold. The sweep passed. The quilt, jersey and desk light suggest an abandoned bedspace, not a hub. The sharp red pool looks painted onto the carpet. Break the edges with the carpet weave and mute toward dried brown-red; keep the short path and bend. |
| `LOOSE_WATER`, `LOOSE_BATTERY` | **Pass.** One close `E Take` leader on the bottle, then one on the pack. The bottle is absent in the second frame. Each granted one item, resisted repeat pickup and retained its claim on save readback. |
| `FIND_WESTRETURN` / `FIND_EASTRETURN` | **Pass interaction in the earlier drill.** Lifted seam (`annex-2-3-1`) and archive carton (`annex-3-3-3`) both rejected rear and side searches and cleared collision without duplicate loot. Both original pins missed onto bare carpet; see recheck below. |

**2026-12-27 | F10 / F18: Pass both corrected pins.** In [FIND_EASTRETURN](L0_PIN_EAST.png) the mint diamond lands on the front lip of the open archive carton. In [FIND_WESTRETURN](L0_PIN_WEST.png) it sits on the exposed parcel under the lifted carpet seam. Both object names and `F Search` labels are legible without obscuring the pin. The published images match the 1600 x 900 captures in `Saved/TraceReview-tvbozxkv/` byte for byte. This resolves the placement flag for these two views only, not tracking in motion or other arrangements.

### N02 / F18: Three traces

[Brief](LEVEL_ZERO_LOOT.md) / [wall pivots in metres](../../scripts/office_traces.py) / [actual claims](../../scripts/expedition_run.py). Depth 0 is HUD Layer 1. All four floors remain Level 0.

**Prior sample.** I reviewed six 1600 x 900 PNGs in `Saved/TraceReview-tjf6hpsl/`: SEARCH_TAG, RUG, OVERLAP and the three FACE views below. `Saved/Logs/IngressBase.log` names this folder at line 1304 and reports `LD: TRACE DRILL PASSED` at line 1426. The marker verifies the scripted run, not art quality.

**Earlier comparison.** I inspected seven trace and two roster PNGs at 1600 x 900 in `Saved/TraceReview-3h47gu4o/`. [FoldCheck drill](../../scripts/unreal_trace_drill.py): `Saved/Logs/FoldCheck.log` identifies that directory at line 1236, records 33 trace checks at lines 1246-1306 and reports `LD: TRACE DRILL PASSED` at line 1327. The user's wallpaper revision supersedes the concrete in the [original concept](LEVEL_ZERO_LOOT.md#three-ways-to-tell-the-story) and the earlier TraceTestC views.

| Owner and placement | Visual decision |
|---|---|
| Newton: imprint, surface `(1.12, -108.08)` | **Pass: RUG / IMPRINT.** The matte tan weave continues up to the locker skirting without a separate rug outline. At the HOME turn the dry patch now blends into the surrounding pile. Three rust rings and one clean dent still suggest a missing desk. Keep that contrast. |
| Goodall: spill, depth 1 `annex-1-3-0` at `(-50.92, -289.254)`; depth 2 `annex-2-1-2` at `(-337.50, -570.08)` | **Pass: SEARCH_TAG.** The mint leader now lands inside the bag opening. Moving the label up and right clears the front pocket, bottle and six rounds. Keep one search for the cluster. The earlier SPILLLIGHT view showed the unlit light; its new tag position was not sampled. |
| Anscombe: overlap, depth 3 `annex-3-0-1` at `(-491, -426.08)` | **Pass: RUG / OVERLAP.** Matte carpet meets the dark skirting. Matching chevrons wrap the left side and top without exposed concrete. The diamond now lands on the brass pull, clear of the search text. The earlier OVERLAP_WIDE and OVERLAP_OPEN views showed no distant tag and an empty shelf, not a passage. |

**Independent checks:** 18 tests passed across `test_office_sites`, `test_threshold_loot` and `test_operator_appearance`. A separate [fixture](../../scripts/threshold_stack.py) check found 57 unique candidates, 0/2/4/7 stocked, 44 inactive. All four pivots meet wall faces; the three replacement targets stay inside their old bays and reject the wall side in the Python predicate. Use the original IDs, never mesh names, for claims.

**State mock / pass.** I exercised [field visibility](../../Content/Python/ld_field.py#L92) and [remnant swaps](../../Content/Python/ld_office_traces.py) for all 57 sites fresh, spent and reset. The 171 mocked updates retained the three solid remnants and cleared ordinary spent footprints. This checks actor calls, not UE collision or focus.

**Lead PIE / claims.** The imprint had no prompt, collision or reward. All three replacements blocked searches through the wall, saved their claims and pack contents, refused repeat payment and kept their empty states on field refresh. A full pack left the first spill intact. The drill confirmed three waters, one Survey Rifle, six rifle rounds, one Field Light and one Reflex Sight across the three existing claims. Those three swaps added no sites.

**Collision and limits.** The [locker footprint](../../scripts/office_traces.py) is 1.46 x 0.49 m. Front sweeps stopped 85.2 cm from the wall closed and 85.1 cm open; both bags stopped at 86.8 cm stocked and 87.2 cm spent. Empty bags were checked by actor state, not pictured. A continuous walk is still needed to judge clearance beside the curved return, carpet shimmer and tag tracking at the edge of focus.

### N08 / F13: Dressed operators

**Hold character art.** The user rejected the current models. Treat the earlier groom and lighting in these captures as prototype references for UI scale and equipment fit only. External authoring is under consideration. Compare one dressed operator against the [form and rig brief](../technical/CHARACTER_FORM_AND_RIG.md) and [surface handoff](../technical/CHARACTER_SURFACES.md#external-authoring-handoff) before extending a replacement across the roster.

| Owner and scope | Visual decision |
|---|---|
| PATROL_FACE / Evan Calder, file 01 | The headset silhouette and stubble read. Pale, evenly spaced sweep marks over a solid crown make the hair look carved. Break up the part and strand groups rather than adding brighter lines. |
| WORKER_FACE / Tobi Okoro, file 02 | The cheek mark and brow remain visible. The eye whites and bright line between the lips pull attention away from the face. Check lid contact and lip closure before adding more fill. |
| SCOUT_FACE / Mae Sorel, file 03 | The cap, temple marks and freckles read. The temple ends in a sharp wedge and the collar forms a smooth, rigid ring, also visible on the other two operators. This frame catches a blink; it cannot establish open-eye alignment or lash clearance. |
| Dirac: uniform and body silhouette | **Hold new tailoring.** Retain [Patrol's carrier](PLAYER_Patrol_FRONT.png), [Worker's longer hem](PLAYER_Worker_FRONT.png) and [Scout's light rig](PLAYER_Scout_FRONT.png). Break the repeated rounded knees with fabric tension at bends and compression beneath straps. Compare collar, cuff, boot and pack joins in profile and [looking down](PLAYER_BODY.png) through a [stride](PLAYER_STRIDE.png). Check foot shadows and pouch clearance in motion. Clothing changes confer no armor, reach or faction change. |

**Binding check.** Gauss reports 9/9 [portrait exports](../../scripts/model_operator_portrait.py) reimported in Blender, with neutral headset and cap clearance. The [refit script](../../scripts/unreal_operator_refit.py) maps the portrait exports to existing hair asset names. Dirac reports matching bones, slots and morph names on three [tailored fits](../../scripts/model_uniform.py). These checks do not establish animated clearance in UE.

**Roster / pass sampled legibility only.** The 25-card grid now separates Okoro, Baptiste and Danso from the background better than the FoldCheck frames. The selected border, file number and name agree for the three pictured selections. Many cards still read first as headset, cap or bare head rather than individual faces. These are not 25 verified likenesses.

**Face detail / hold motion.** The [fitting code](../../Content/Python/ld_operator_view.py#L47) masks the original hair and brows; none of the three close-ups shows an obvious double brow. The [complexion multiplier](../../scripts/unreal_expedition_cast.py#L44) is separate from [tiled pores](../../scripts/unreal_expedition_cast.py#L81). Check the bright lip seam, marks, lashes and [lid motion](../../scripts/character_motion.py#L93) in profile through a blink. Repeat under Scout's cap and after switching kits. These stills do not verify NPC animation.

**Pass the lower-leg fix; hold motion.** The [weight classifier](../../scripts/character_rig.py#L88) now handles feet and legs below 62 cm before testing arm width. At X = -0.12, Z = 0.08 m, moving Y from 0.182 to 0.184 m no longer switches skin from foot to hand. I tested 1,296 synthetic points below 62 cm across both sides and all three fits: normalized, same-side leg or foot throughout. Dirac separately reports zero wrong-side or hand weights below that height on the regenerated meshes and zero exposed boot samples under 30-degree calf flex. Verify those imports in a moving stride, not just the fitting pose.

## Field weapons

**N04 / N09 / F17 | Pass the integrated scripted drill and sampled visual presentation.** The lead reported 429 passing tests. I checked all 82 `LD: PASS` entries, the completion marker at line 1410 of `Saved/Logs/LongGunDrill-36920.log` and all 11 frames in `Saved/GunReview-btgkfmmq/`. The [gallery](EXPEDITION_GALLERY.md#field-weapons) files match the reviewed PNGs byte for byte. These are 1280 x 720 editor frames, not full-screen gameplay. See the [runner and results](GUNS.md#pie-evidence) for `LD_ServiceHalls_Expedition`.

**Placement / pass.** The [sparse placement brief](LEVEL_ZERO_LOOT.md#playable-baseline) keeps the surface free of survey cases. Across 57 lower candidates the drill found 2, 4 and 7 visible cases by depth, with hidden footprints disabled. Eight searches yielded three guns, three separate parts, two ordinary finds and 45 tickets. The three gun cases resisted repeat collection (1246-1281). Deeper detours carry more supplies without turning the surface into a loot trail. That drill predates the new traces; it verifies the case budget, not the replacement art.

| Evidence | Visual decision |
|---|---|
| [Office aim](PLAYER_FIELD_OFFICE_ADS.png) | **Pass.** The dark Reflex window frames a plain wallpaper return. The offset left opening, bare carpet and receding lamps stay legible. The rifle row reads 6/12 with no reserve, clear of the opening. No range targets or loot markers in the pictured bay. |
| [Office parts](PLAYER_FIELD_OFFICE_PARTS.png) | **Pass. Label correction verified.** The wired light, open sight and long scope read as different one-cell items. The selected light stays in the 14/48 grid. The inspector names Survey Rifle, shows 1 owned / 1 fitted / 0 free and now says **Base value 20 T**. The confirmation clears the footer. |
| [Deployed pack](PLAYER_FIELD_FITTINGS.png) | **Pass.** After the 40-ticket purchase the 19/48 grid shows two Field Lights, separate from the handheld Flashlight. Five tickets remain. The rifle lists Reflex and light fitted, one Scope free and four rounds in reserve. The live controller retained the fit. |
| [Reload](PLAYER_FIELD_RELOAD.png), [ready](PLAYER_FIELD_DISPLAYCARBINE.png), [Reflex](PLAYER_FIELD_REFLEX.png), [Scope](PLAYER_FIELD_DISPLAYCARBINE_ADS.png) | **Pass.** Loading at 0/12 with four reserve changes to 4/12 with none in reserve. No stale reload notice. The open window changes to a round housing; the central plate stays visible. The lower lens reflection is bright but does not obscure the center. These are field rifle frames, not the **U** preview. |
| [Pipe](PLAYER_FIELD_PIPESHOTGUN.png), [Pipe aimed](PLAYER_FIELD_PIPESHOTGUN_ADS.png), [Sawed-Off](PLAYER_FIELD_SAWEDOFF.png), [Sawed-Off aimed](PLAYER_FIELD_SAWEDOFF_ADS.png) | **Pass.** The longer Pipe gains the released Reflex; the shorter Sawed-Off keeps its iron sights. The rows show 1/1 with four reserve and 2/2 with two reserve respectively. The second light moves from Pipe to Sawed-Off, not both at once. |

**Gameplay / pass for sampled cases.** Bare and already-reserved parts were refused. Each office floor recorded loaded aim and a saved one-round debit without triggering range plates or the Service Halls noise timer. Combat was blocked at the station sample (-8, -72.3) m. Deployment retained four rifle rounds and five shells (1282-1335). Range checks covered one-round hits, reload cancellation, divider occlusion, open-pack blocking and practice loan isolation. A live rifle shot staggered the Stalker. Stable extraction and profile reload retained **one of each long gun, two rifle rounds, two shells and two Field Lights**. The [saved fits](ATTACHMENTS.md#field-checks-in-pie) were rifle Scope + light, Pipe Reflex and Sawed-Off light (1337-1410).

**Limits.** The [drill](../../scripts/unreal_long_gun_drill.py) positions the tester and selects pack cells in code. It does not prove a continuous route, held input across the station boundary, physical mouse dragging, recoil feel, hand contact in motion or packaged play. The mixer check establishes hum playback, not sound quality. The older 888 x 500 check (`LongGuns7.log`) showed full panel edges but a partly hidden mount notice. The new frames do not retest that smaller size.

**Separate model checks:** Disposable Python profiles confirmed 13 once-only claims and 44 inactive refusals, failed-save rollback, release on locker separation and loss on death. Bulk purchases of two sights for 130 tickets and three lights for 120 passed separately from the single-light PIE purchase.

## The Convergence

**User-approved premise and daily brief. Hold for implementation evidence.** [The Convergence](CONVERGENCE.md) is original game direction. Containment and escape are competing motives, not proof that a beacon opens a way home. The existing Window Court remains a Level 0 echo, not a playable Level 188. No new destination or connection is verified here.

**Source review, not PIE:** The [assignment card](../../Content/Python/ld_anchor_card.py) separates return from paid and labels the 00:00 UTC reset. The [survey tripod](../../Content/Python/ld_anchor_mesh.py) and [signal](../../Content/Python/ld_anchor_signal.py) agree on a 1.32 m lens height. Newton reports mock checks, not a rendered result. For the single upper-floor Anchor, compare the 2.8 s amber pulse and carpet spill at stability 100 and 0. Check the far side of nearby partitions for light leaks, both lights off when packed, broken or hidden downstairs, and clearance around the active pawn blocker.

**Gauss handoff:** The three foot pads, strapped battery, folding mast and bent remains fit the limited survey footprint in [logbook A, 22:30](VIDEO_LOGBOOK.md#reading-the-two-accounts). Keep tape at the feet only. Gauss reports state and collision mocks. The active core is set to block pawns, not focus traces. In PIE, verify that it does not intercept neighboring actions or obstruct the through aisle at any of the three sites; recheck the footprint after the mast breaks.

**Local model check:** A read-only `py -3.13 -B` probe of [Dispatch](../../scripts/convergence.py) and [site hints](../../scripts/convergence_sites.py) checked the three reward values, B.N.T.G.'s intermediate calibration, record reload, next-day reset and three-site rotation from 2026-12-26. It did not exercise locker payment. The route fallback estimates metres to a turn; check that the notes do not become a continuously updating range display.

**Blind Bay: source correction, hold for walk.** The [reach check](../../Content/Python/ld_convergence.py#L46) now traces to the Anchor after testing range and facing. From (-13.1, -120.9) m, yaw 90, pitch -15, the kit is only 1.8 m away but behind the wall at Y -120. Expect no prompt or action. Compare (-13.1, -117.5) facing the kit from inside the bay. The RETURN still cannot establish occlusion.

| Handoff | Check in `LD_ServiceHalls_Expedition` |
|---|---|
| Environment and lighting | Approach the Level 0 beacon from both sides. It should read as field equipment at close range, not a glowing objective across bays. Preserve empty carpet, fixture shadows, quiet turns and clear passage. No guide tape trail, continuous callout or new crowd. |
| Notes and interaction | `M` toggles notes, not navigation. Use landmark language, no compass or live arrow. Check the [existing station hint](../technical/THRESHOLD.md#find-the-rooms) separately; do not turn it into a beacon tracker. Verify `E` only at the assigned site, not across a wall or in place of a ladder, case or exit prompt. |
| Return and reward | Compare an ignored daily with a completed one. The station threshold must remain traversable in both cases. Check no payout at the site, then one payment on return: M.E.G. 180, B.N.T.G. 220, Clippers 160 Movie Tickets. Retry, reload and cross midnight UTC. Test each faction with a separate disposable profile. |
| Independent travel | With notes closed, retrace the [office route](../testing/LEVEL_ZERO_WALK.md), use the station and deploy to Service Halls without touching a beacon. Verify ordinary extraction still works. Record the walk and the ticket balances separately; a still cannot establish either. |

## Player captures

**Historical batch:** `Saved/LightingReview-bgffxev6/PLAYER_<VIEW>.png`, 26 frames, **888 x 500** each. Some linked captures have since been replaced. Do not use this log to date or verify the newer pack or weapon views. [Capture driver](../../scripts/unreal_threshold_capture.py#L169), `Saved/Logs/ld_tools2.log:323,1164-1261`, `-LDToolViews -immersive -RenderOffscreen -nosound` on `LD_ServiceHalls_Expedition`. The log records the Reader/Armory/Turnstile drill marker, not a spatial-pack or Escape test. The launch size is not the PNG size.

| Area | Visual decision and follow-up |
|---|---|
| F17 / N03 [Inventory](PLAYER_INVENTORY.png), [actions](PLAYER_ITEM_ACTIONS.png) | **Pass visible separation.** The scanner preview is separate from the operator and bag. Five stacks use 8/48 cells, with a separate pocket row. The scanner action view does not establish weapon actions. |
| N03 [Trader](PLAYER_TRADER.png), TRADER_SELL, TRADER_SOLD, TRADER_CLOSED | **Pass pictured accounting cues.** Five tickets against a 25-ticket bottle shows a 20-ticket shortfall. Selling one scrap for three shows eight tickets and no eligible items. Check persistence and repeated confirmation separately. The field HUD remains visible over the trader; avoid redundant navigation lines behind a modal. |
| N12 [Field preferences](PLAYER_PREFERENCES.png), PREFERENCES_FOV, PREFERENCES_APPLIED | **Pass sampled layout.** Right-side panel, selection and footer fit. The two views show 59 and 60 degrees. Neither a closed frame nor the no-audio run proves persistence or sound. |
| N12 / F15 [PC settings](PLAYER_PC.png), PC_SENSITIVITY, PC_SAFE, PC_EDIT, PC_APPLIED | **Pass sampled layout only.** The centered rows and footer fit, and the Center HUD value differs between frames. Verify actual reticle alignment at 720p, 1080p and ultrawide. The [world-delta sample](../technical/PC_SETTINGS.md) does not measure GPU cost. |
| [Anchor](PLAYER_ANCHOR.png), STOWED | **Adjust copy.** Compact tripod and local lens read as equipment. The card says RETURN and 180 Movie Tickets, not PAID. It also says `[M] Hide` while the lower line says `[M] Route`. Suppress the duplicate hint while open; use one notes toggle, not a compass. |
| N03 [Reader](PLAYER_READER.png), FOCUS | **Pass upper-office readout only.** Both sizes show 00, Threshold and Upper offices on the instrument itself. Verify layers and the atrium on foot. |
| N04 [Scope](PLAYER_SCOPE.png), [magazine out](PLAYER_MAGAZINE_OUT.png), [seated](PLAYER_MAGAZINE.png) | **Pass display silhouette only.** The scope rim and magazine positions are legible. **Adjust label:** identify the floating carbine as a display in the control strip. Its **L** moves a prop, not live ammo. |
| F13 [Body](PLAYER_BODY.png), [Stride](PLAYER_STRIDE.png) | **Hold motion.** Hands, webbing and boots are visible; the left hand has nearly the same splayed outline in both poses. Check hand relaxation, foot contact and pouch clipping through a full stride. |

### F17 Inventory

**Gauss + Goodall / N03 / N16.** The [starter grid](PLAYER_INVENTORY.png) and [Atlas](PLAYER_LARGE_PACK.png) show 48 and 96 backpack cells respectively. The [Pipe Shotgun](PLAYER_SHOTGUN.png) uses six cells, not the earlier eight. Check its vertical fit, the 4 x 1 Sawed-Off and rotation of the 8 x 2 Survey Rifle: 2 x 8 cannot fit the starter grid, but can fit the taller Atlas. Keep the eight single-cell pockets and two carry mounts distinct. Check a held scanner over a different selection and reject crossing a section boundary.

**Newton + Goodall / ammo.** The [mixed kit](PLAYER_EQUIPMENT.png) now shows 12 rd and 24 rd separately on the carton and case. The [pistol check](PLAYER_LOADED_CHECK.png) shows 8 loaded and 32 reserve, 40 total. Do not reuse that total as a generic rifle or shell count. Verify the smaller labels and loose-round distinction on physical displays.

**Hold pointer and key handling.** The [logout warning](PLAYER_LOGOUT_WARNING.png) visibly defaults to Cancel. A still does not establish that Escape works. Test dragging, cancellation, close/reopen, failed trade and explicit exit confirmation in editor and launch mode. Check F9/F10 isolation and restore movement, focus and cursor control without sending the closing input to the field.

**Art follow-up:** The 12 [Gauss studies](../../scripts/model_pack_studies.py) were reviewed at 72 and 164 px on dark backing. The scanner and flashlight separate well; Scout and Worker rely too much on tint. Distinguish the softer Scout top from Worker's square pockets and retain the [faction labels](../../scripts/starter_packs.py). Only the M.E.G. pack appears in this inventory capture.

**Handoff:** Newton reports parser and dry-run checks on the [two-stage runner](../../scripts/run_convergence_check.ps1#L88). Its three required markers cover the Convergence drill and tool captures, not the new grid or Escape flow. Lead owns fresh PIE evidence.

### F18 Level 0 diversity

**Hold new variations.** The [office studies](INVENTORY_AND_OFFICE_REFERENCES.md#office-variations) and [Fandom branch notes](LEVEL_ZERO_REFERENCE.md#lore-boundary) are direction, not a level expansion or a Manila Room approval. In READER and PREFERENCES the brightest shapes are rectangular, but the returns still share a strong mustard pattern. Try one quieter off-white return before adding more props. Compare OFFICE, GALLERY, LOST_DESK, CRAWL and ATRIUM at matched exposure and walk both ways.

## Level 0 decision

**Primary visual authority: [the user's Level 0 photograph](LEVEL_ZERO_REFERENCE.md).** This supersedes the videos for the look of the offices. The following are design checks against the supplied image, not claims about a render.

- **Color and surface:** alternate subdued off-white and mustard wall bands over matte tan carpet. Let one face show a fine, narrow vertical repeat while another is almost plain. An occasional thin chair rail stops at a return; do not stripe every wall or saturate the whole view yellow.
- **Depth:** a broad near partition masks part of the next opening. Stagger the opposite return and receding partitions so walking sideways reveals another ordinary bay, not a centered corridor or a staged exhibit.
- **Scale and vacancy:** use modest flush rectangular fluorescent panels with ceiling visible between them. They diminish with distance; subdued spill leaves darker margins. The subject is an underdressed office. Most views need only carpet, wall, skirting and ceiling.

### Current visual handoff

Under the [handoff rules](../../NEXTSTEPS.md#handoff), **Pass** applies only to the pictured detail. **Hold** identifies missing evidence, not a reproduced defect. Only the lead closes [fixes](../../FIXES.md). Use the [walk route](../testing/LEVEL_ZERO_WALK.md) and [game vocabulary](GAME_VOCABULARY.md): these are layers of Level 0, not deployments. Controls and prompts are game decisions, not video lore.

**Evidence:** Both staged logs record `-ExecutePythonScript=".../scripts/unreal_threshold_capture.py" -RenderOffscreen` (options abbreviated). Paths below are relative to `Saved/TraversalReview/Saved/`. The capture driver matches the repo copy. All 19 PNGs measure **888 x 500**, not the requested launch size.

- [Walk cameras](../../scripts/unreal_threshold_capture.py#L94): `-LDWalkViews`, `Logs/ld_finalwalk.log:323,1166-1197`, 16 frames in `LightingReview-w4_vr5ek/THRESHOLD_<VIEW>.png`.
- [Player checkpoints](../../scripts/unreal_threshold_capture.py#L148): `-LDContactViews`, `Logs/ld_finalcontact.log:323,1162-1167`, three frames in `LightingReview-340qwetr/PLAYER_<VIEW>.png`. The script repositions the pawn between shots. LANDED is after transit, not a mid-fall frame.

| ID / owner + peer | Visual decision | Evidence still needed |
|---|---|---|
| F04 Lead + Anscombe | **Hold descent.** LANDED looks up at a black aperture on HUD layer 2. No beam or lower deck is visible in that frame. | Record the tilt through impact and restored control at all three depths from bridge, grid and isolated shaft. Check for brief underside or adjacent geometry reveals. |
| F05 Anscombe + Lead | **Pass facing cue.** LADDER at (-24, -171) m shows steel rungs, a dark opening and "Hold to climb" above "Service ladder" without an opaque action panel. | Verify no automatic exit. At all six returns check both approaches, facing and 2 m cutoff, early release to foot, full hold and safe reverse travel. Use hold, not the older tap instruction. |
| F07 Newton + Gauss | **Pass visible alignment.** OFFICE, OPENING and WALKWAY show bright rectangles with dark tile between; CHAIRS has a dark panel. No floating round hotspot in those views. | Track lens and spill together out and back on ramp, landing, annex and upper floor. Compare bright and one-bank, only fault modulating. Isolate neighboring spill to verify zero emission and direct light from dead fixtures. |
| F08 Dirac + Lead | **Pass pictured return.** JAMB and JAMB_SIDE show dark skirting turning around the exposed right end at the court opening (1.25, -237) m. The opposite foot is in shadow. | Inspect the opposite face and annex ends at grazing angles while moving. Check for shimmer, protruding trim and lost clearance. |
| F09 Dirac + Anscombe | **Hold collision.** CHAIRS, SOFA, LOST_DESK and PICKUP show ground shadows and visible edges, not blocking volumes. | Sprint into each footprint, including cot, chest, range and changed storage/gear. Shoot above low furniture; loot the case and cross its former footprint. |
| F10 Goodall + Lead | **Earlier layout only.** PICKUP at (8, -126) m showed the amber reticle and two-line survey prompt. See [revised survey tag](#n02--f18-three-traces) for the new sampled layout. | Check the new tag at 720p and 1080p, on look-away, range loss and pack open. |
| F12 Ampere + Dirac | **Hold for independent peer.** COURT_ENTRY and COURT show a wall fragment, no house or brick entrance. ATRIUM and ATRIUM_FLOOR show three amber curtains on a 4 x 5 far wall: (1,5), (4,3), (3,2) from bottom left. | Dirac: trace OPENING and WALKWAY through CRAWL to the right-hand stair and back. SLIT shows the broad reveal, not proof the side gap rejects the pawn safely. Check both directions for stranding. |

### Earlier fixture comparison

Paired `THRESHOLD_<VIEW>.png` stills in `Saved/LightingReview-lec3pvgo` and `Saved/TraversalReview/Saved/LightingReview-43pv0hq9`. The round hotspots disappeared in the second set. The white endpoint in that earlier GALLERY comparison is superseded by the [F11 recheck](#level-0-overhaul-reference-gate).

| Views | Verdict | What the frames show and what to keep or change |
|---|---|---|
| COURT_ENTRY, COURT | **Approve** | The near jamb is darker and the empty carpet to the left is brighter. The broken blind and curtain recede into shadow but remain legible. Keep the woodwork disappearing into wallpaper without a door, brick or detached structure. |
| ATRIUM, ATRIUM_FLOOR | **Approve** | From above and below, the same three warm curtained windows interrupt dark rows. The high ceiling closes the court; green insets, pale paths and a wood-toned center leave the floor open. Avoid increasing the bright wash on the near right wall. |
| OFFICE, CARPET | **Adjust finish** | The ceiling grid is clear between panels. Keep the staggered bays and matte carpet. The chevrons and all-over mustard remain stronger than the photograph; give some returns a quieter off-white finish. |
| CHAIRS, SOFA | **Approve** | The panel above the chair pile looks dark, with the aisle still legible. Beyond the wall-melted couch the end wall is now visible. Keep both objects isolated. |
| CRAWL, SLIT | **Approve framing** | The stair edges remain distinct but the passage under the lintel is darker. Check footing in motion. The pale atrium is visible between offset yellow partitions. |
| GALLERY | **Adjust locally** | More pattern survives on the near right pier, but the distant opening is now nearly solid white. Soften that opening enough to see the last return without making it an exit beacon. |
| LOST_DESK | **Approve** | Pools of light now reveal columns behind the lone CRT instead of a black background. Keep the intervening floor empty and the darker bands between pools. |
| OPENING, WALKWAY | **Approve** | The two fixture rows flank a darker ceiling center. Both edges of the unmarked carpet strip remain distinct against the black drops without a line of bright spots overhead. |

### Other pending verification

- **Shift sprint:** Hold Shift to sprint and release to return to walking. Test steering, collision and both drop edges at both speeds.

**Near-start exceptions: one each on the entry floor.** The frames show the requested motifs, not their frequency or spacing. Separate them with empty turns. No composed lineup, marked order, reward, sign, audio sting or mandatory gate.

| Addition | Design check |
|---|---|
| Chair pile | One small, uneven stack off the walking line. No repeated clusters or matching desk display. |
| Wall-melted couch | Let one upholstered end disappear into the wallpaper. Check the cut obliquely and keep collision on the exposed portion only. |
| Low passage on stairs | One low soffit over a stair run. Show the headroom change before entry; verify clearance both ways and leave a normal route open. |
| Too-thin gaps | One grouping of narrow slits between offset partitions. Let light through without suggesting a required exit. No capsule trap or misleading prompt. |

### East path and Zone Reader

**Acceptance criteria.** The user's second image governs the optional Level 0 hotel atrium. The first photograph still governs the adjoining offices. This is a local variation, not a new level, hotel destination, deployment or extraction.

| Addition | Acceptance check |
|---|---|
| East approach | One optional path through the east boundary at **(57, -123) m** on the entry floor. Carry the yellow carpet through the opening before the ceiling lifts. Keep the return visible from inside. No loading cut, gate, quest marker or change to the home route. Keep this court distinct from the wallpaper fragment at Y -237. |
| Sealed window court | The reference shows a high continuous ceiling, pale walls with fine horizontal joints, repeated dark rectangular frames and drawn curtains. Keep **exactly three** separated curtained rooms softly lit in warm yellow across the entire court. The others stay dim. No sky, accessible guest rooms, silhouettes, blinking sequence or implied puzzle. |
| Floor and sound | Broad muted green insets, pale dividing paths and a restrained wood-toned center should leave most of the floor empty. No reception desk, occupants, chatter, guide tape or reward display. Let the office hum recede into quiet room tone. |
| Zone Reader | A physical handheld instrument with high-contrast text, readable without color or sound. Show **Level 0** on the approach, across the walkway, inside the atrium, on return and throughout the lower offices. Keep depth separate from level. No floating compass, loot scan or mandatory activation. |
| Doubled walkway | The [pit bounds](../../scripts/threshold.py#L24) now specify **21.40 m** (X 22.30 to 43.70 at Y -123), twice the former 10.70 m, retaining the 0.60 m width. Check mesh and collision against the drop edges, excluding safe approach carpet. Preserve a clear landing before the east opening. |

**Pending walk:** The upper-office instrument is pictured in [Reader](PLAYER_READER.png). Walk out and back with it visible. Check the carpet transition, lower-floor readouts, atrium identity, exposed length and both edges in play. No single frame establishes continuity.

### East wall fragment

**Retired: detached house and brick-blocked entrance.** The user's correction supersedes the old approval and the roof comparisons in the [video logbook](VIDEO_LOGBOOK.md). The previous [entry](PLAYER_COURT_ENTRY.png) and [court](PLAYER_COURT.png) are historical, not targets. No complete house, freestanding set, door, masonry or implied entrance here.

**Replacement direction:** once, on the top floor only, at the existing east wallpaper face (X 8.91 m, Y -237 m). A domestic detail loses thickness and breaks apart into the paper. From the side there must be no second building, rear passage, or flat poster edge. The near partition can frame the wall; the wall itself must not invite entry. No interaction, waymark, new voice, occupant or reward. Leave the court mostly empty. This is our design, not a canonical location.

| Owner | Logbook evidence | Acceptance check |
|---|---|---|
| Dirac: fragment | A 26:00 and 36:30; B 13:32 | One unfinished junction. Preserve wallpaper between surviving pieces; no complete outline or old porch collision. Inspect at grazing angles for floating trim and coplanar shimmer. |
| Newton: light | A 01:17; B 18:03, 22:33, 35:27 | Keep the near floor legible. Let a small edge catch cool spill, not a spotlight centered on the old porch. No emissive invitation or global change to pit exposure. |
| Goodall: open pools | A 13:00, 33:30; B 35:44, 36:03 | Vary isolated work traces by pool. Leave entire pools unfurnished, not just gaps between identical sets. Keep crossings, cases and returns clear. |
| Gauss: galleries | [A 01:17 and 01:22-01:23](VIDEO_LOGBOOK.md#picture-ledger); B 31:33 | Offset successive returns so alternating lit faces and gaps frame a distant opening. Do not fake motion with a slope or block the center or side crossings. No colored guide strip. |
| Anscombe: walk | B 27:02 and 35:11-35:15 | Document a continuous approach from spawn, oblique wall inspection and reverse walk. Check the narrowest clearance with collision, not a graph alone. Distinguish source tests from an actual player walk. |

**Source recheck, not PIE:** [Dirac's joinery](../../scripts/model_office_house.py) breaks panels, blind slats and a curtain into the paper. [Newton's lights](../../scripts/threshold_fluorescence.py#L68) use the overhead banks for carpet, wall and near partition rather than a porch spotlight. [Goodall's pools](../../scripts/threshold_furniture.py#L26) have 4/4/2/1 furniture placements by layer, leaving eight of sixteen pools bare. [Gauss's galleries](../../scripts/threshold_maze.py#L198) each use two recessed bays and a third with offset piers, once per layer. Five maze tests passed. These are source approvals, not evidence of final lighting or motion.

**Placement corrected in source:** [Placement and blocker](../../scripts/threshold_furniture.py#L63) now use the X 8.91 wallpaper face, yaw 180 and one shallow blocker instead of the old porch footprint. Follow the [documented walk](../testing/LEVEL_ZERO_WALK.md) in both directions to verify parallax, clearance, trim stability and exposure. The stills do not establish these.

## Overwatch anchors

**Secondary narrative reference:** Drew115, [Backrooms Complete Timeline & Story](https://www.youtube.com/watch?v=dO3zWPFiaNk). Read all 1,074 supplied English auto-caption entries sequentially, 00:00 through 43:08, including the film section. This is a retrospective, not a production bible. At [01:14](https://www.youtube.com/watch?v=dO3zWPFiaNk&t=74s) the narrator distinguishes inference using on-screen marks the captions cannot convey. At 01:55 the word *threshold* denotes equipment; our **Threshold** is Level 0, not that machine. Do not assign the Stalker that series' origin, import its organization or make the memory theory (36:44-37:18) a game fact.

**Timeline visuals:** The lead stepped through [Drew115, 00:04](https://www.youtube.com/watch?v=dO3zWPFiaNk&t=4s): warning pictogram, then a cut to a plan. Use this information hierarchy on the station board: one simple hazard symbol before the local plan. Do not stamp maps throughout the maze.

**Secondary spatial reference:** Kane Pixels, [Backrooms - Found Footage #3](https://www.youtube.com/watch?v=acdYs9tPLko). **All visual observations in the table are the lead's direct inspection of this video.** See the [sequential video logbook](VIDEO_LOGBOOK.md). I reviewed the supplied timeline captions and public listings, not frame playback. My recommendations below are original design judgments, not measured exposure values or instructions to reproduce either scene.

**Source distinction:** [A, 18:28-18:37](https://www.youtube.com/watch?v=dO3zWPFiaNk&t=1108s) describes a wall image; [A, 40:16-40:43](https://www.youtube.com/watch?v=dO3zWPFiaNk&t=2416s) describes entering a house. Neither is a construction instruction. Use [A, 36:30](https://www.youtube.com/watch?v=dO3zWPFiaNk&t=2190s) for the idea of one repeated detail, not a claim about its origin.

**B: picture evidence only.** The foreground opening and the distant wall are separate planes. The domestic fragment belongs to the latter.

| Kane Pixels, Found Footage #3: lead's visual reference | Direction for future passes, not a claim about the build |
|---|---|
| [09:03](https://www.youtube.com/watch?v=acdYs9tPLko&t=543s) obstructed glazing; [13:32](https://www.youtube.com/watch?v=acdYs9tPLko&t=812s) cabinet interrupted by a dark plane | Keep only the contradiction of familiar material meeting an impossible boundary. Do not reuse the door or brick motif. |
| [18:03](https://www.youtube.com/watch?v=acdYs9tPLko&t=1083s) warm light stops at a dark doorway; [22:33](https://www.youtube.com/watch?v=acdYs9tPLko&t=1353s) counter under black space | Put the last working fixture on the near side of the opening. Keep the counter lip and return floor readable; let the space beyond lose detail. No glowing destination or cashier silhouette. |
| [31:33](https://www.youtube.com/watch?v=acdYs9tPLko&t=1893s) near-black hall, isolated ceiling spots and red spill | Restrict a faint reflected color to one off-axis recess. Never grade the whole map red, extinguish the entry or use a pulsing alarm. |
| [35:11](https://www.youtube.com/watch?v=acdYs9tPLko&t=2111s) partial view; [35:14](https://www.youtube.com/watch?v=acdYs9tPLko&t=2114s) opening widens; [35:15](https://www.youtube.com/watch?v=acdYs9tPLko&t=2115s) near edge shifts against the background | Walk past the foreground return. The far detail stays attached to the wallpaper as the near edge slides across it. No forced camera or exposure jump. |
| [35:27](https://www.youtube.com/watch?v=acdYs9tPLko&t=2127s) pale trim against dark space; [36:03](https://www.youtube.com/watch?v=acdYs9tPLko&t=2163s) sparse belongings | Borrow the contrast and vacancy, not the silhouette. Resist adding a prop trail. |

**Atmosphere:** Drew115's [06:46-07:10](https://www.youtube.com/watch?v=dO3zWPFiaNk&t=406s) describes repeated fixtures; [10:40-11:02](https://www.youtube.com/watch?v=dO3zWPFiaNk&t=640s) separates sound, silence and a brief sighting. Keep a common fixture family and long stretches of building noise alone.

## Reference boundary

- [Original premise and photograph](../research/THRESHOLD_AND_SECTORS.md): damp carpet, yellow partitions, oppressive fluorescent sound, an implied listener. No numbered itinerary, faction economy or identified species. Silence here means long stretches with no event above the building noise.
- [Wikidot comparison and screen continuity](../research/BACKROOMS_ENTITIES.md): isolation in [Level 0](https://backrooms-wiki.wikidot.com/level-0); concrete, supplies and uncommon occupied pockets in [Level 1](https://backrooms-wiki.wikidot.com/level-1). Kane Pixels is a separate reference for scale and interrupted sightlines, not a source for our factions, monsters, symbols, footage or voices. Reference is not an asset license.
- **Our departures:** a fixed safe Personal Room beside the Threshold, four office layers within Level 0, reliable stairs/returns, crafting, recoverable finds, patrols and the Service Halls expedition. These are game decisions, not claims about one canon. Follow [locks](../../AGENTS.md), [vocabulary](GAME_VOCABULARY.md) and the [current handoff](../handoff/CURRENT_STATUS.md); older boot and cast descriptions are not evidence of today's integration.

## People and danger

| Verdict and location | Finding and instruction |
|---|---|
| **Adjust** [resident placement](../../scripts/expedition_scene.py#L80), [cast](../../scripts/foothold_cast.py#L14), [signs](../../scripts/unreal_expedition_build.py#L519) | The fixed roster is separate from the roaming patrol: Archive 6, Exchange 7, Route Wall 6, station 2. Marrow and Ozra are at (6,-76) and (6,-68), between the office edge (-84) and deploy door (-60), not inside the yellow maze. To keep NPCs strictly in Level 1, move those two past deployment; leave a written handoff. Keep the roster, protected services and trader, but show one or two people working per sightline. Use turns or shifts. Replace overhead name rows with near-use identification and a counter plate. No idle barks. |
| **Approved** [survey model](../../scripts/party_model.py#L65), [deployment](../../Content/Python/ld_expedition.py#L113) | One optional roll per expedition, 25% chance, usually one or two people on Level 1 side routes. [Survey](PLAYER_SURVEY.png) shows a deliberately forced three-person M.E.G. group, not routine density. [The builder](../../scripts/unreal_room_build.py#L70) now cycles roles and varies repeat sizes. The drill confirmed friendly protection. |
| **Approved** [patrol tell](../../Content/Python/ld_party.py#L178), [HUD](../../Content/Python/ld_expedition.py#L237) | Visible rivals trigger faction, weapon and "Break sight" independently of speech and its cooldown, including silent parties. The [model](../../scripts/party_model.py#L176) resets attack windup when sight breaks. [Contact](PLAYER_CONTACT.png) and the drill confirm a warning and a clear trace. The still already shows damage, so it does not time the first warning. |
| **Approved** [contact copy](../../Content/Python/ld_party.py#L185) | "Pistol contact" and "Pry bar contact" identify the weapon without implying a raised pose. Both retain "Break sight". The seeded drill verified the pistol wording; the pry bar wording is confirmed in source. |
| **Adjust** [voices](../../Content/Python/ld_party.py#L143) | Heard-only calls use "Nearby voice" and visible contacts use faction names. Replace the carpet reference at line 15 with a concrete-floor detail when revising audio. The protocol in [Drew115, 07:32-07:46](https://www.youtube.com/watch?v=dO3zWPFiaNk&t=452s) is not a minimum squad size. |
| **Approved** [fallen surveyor](PLAYER_FALL.png), [search](../../Content/Python/ld_party.py#L93) | A small proximity prompt sits over a grounded body, without a loot beam. The drill confirmed an opposing hit, completed fall, reach and successful search, after which the body was no longer searchable. |

## Personal Room

Keep a dry patch of carpet, one pool of lamplight and evidence of repair. Leave a wall and the way out clear. No companion, music loop, floating rewards, rarity beams or shop window facing the maze.

| Verdict and location | Finding and instruction |
|---|---|
| **Approved** [layout](../../scripts/room_layout.py#L4), [station opening](../../scripts/expedition_scene.py#L105) | The 8 m square room has a 2.40 x 2.55 m opening, runner and side alcoves. The drill swept the pawn through the doorway. [Quarters C](PLAYER_QUARTERS.png) shows the off-axis cot, clear center and warm light, distinct from the cold, sealed court. This is a staged furnished state, not starting equipment. |
| **Approved** [room builder](../../scripts/unreal_room_build.py#L18) | Per-tier blockers and separate ceiling, bedside and string lights are in place. The captured lamp warms the bed without turning the entire wall red. Keep this local contrast; inspect spill from outside the room separately. |
| **Approved** [asset manifest](../../scripts/unreal_room_assets.py#L8) | All 21 named source FBXs and nine expected voice files exist. The requested decor tint slots exist in the FBXs. Keep vocal assets non-looping. Presence on disk does not prove import, attachment or audibility. |
| **Adjust** [home presentation](../../Content/Python/ld_home.py#L71), lines 71-138 | Seven non-print categories vary by tint only. Prints vary by four patterns and eight tints. This gives at most **88 distinct single-item looks** across 512 keys. The panel now identifies the print series. A finish swatch would help distinguish tints. The fitting bay recolors cloth and attaches one hat; check hair/helmet clipping and keep allegiance patches legible. |
| **Approved** [catalog](../../scripts/room_catalog.py#L183) | 512 named finds, eight categories of 64, not 512 unique meshes or Relic-Class items. The 64 prints start at depths 2 and 3. Keep mundane titles beside the odd ones, e.g. *Reception Stapler* and *Your Chair Was Here*. Labels generate save keys; preserve IDs if revising copy. |
| **Approved** [Home](../../scripts/room_model.py#L76), [room controls](../../Content/Python/ld_expedition.py#L145) | The drill opened the panel, built the first storage and cooker tiers, cooked two meals and verified all eight equipped categories against a reloaded save. Stock is capped at 25 per material, storage bonuses are +0/4/10/18/30 and prints remain find-only. No raid access or combat bonuses. |
| **Adjust** [terminal](../../scripts/room_panel.py#L86) | Keep the seven-line ledger and unbanked warning. Change ambiguous "Depth" to "Found at depth" since crafting checks stock, not depth. Keep completion counts inside Collection. Label a hanger "Display" unless the operator actually wears the selected piece. |
| **Approved** [storage](../../scripts/model_room_storage.py#L62) | Patched boards, caster trunk, mismatched locker braces, then wheel safe on forklift skids tell a salvage story. Replace one tier in place. Keep the wheel dull and the stamped tag small; this is not a treasure chest. |
| **Approved** [kitchen](../../scripts/model_room_kitchen.py#L90) | Bent wind shield, chipped cup, twin coils and extractor hood distinguish the upgrades. Keep the range cold between uses. No perpetual steam, firelight or looping fan. |
| **Adjust** [wardrobe and curio](../../scripts/model_room_style.py#L182), [worn hat](../../scripts/model_headgear.py#L89) | Cable-knit yoke, hanging coat and rolled pom hat work. One winter hat is not a visor or a fedora; one dial radio is not a mug or stapler. Match the displayed object or explicitly show a representative stand with a labeled inventory card. Keep the radio silent and seasonal dress player-selected, not faction uniform. |
| **Approved** [prints and lights](../../scripts/model_room_effects.py#L141), [panel](../../scripts/room_panel.py#L90) | Four compositions serve 64 titles. The panel now labels the shared artwork "Print 1/4" through "Print 4/4" alongside color and discovery depth. Keep the string dim and private, never an exit cue. |
| **Approved** [paint and pry bar](../../scripts/model_room_tags.py#L151) | Broken red ring, drag marks and runs read as hand-applied; the worn steel fork and taped grip read as a recovered tool. Neither is faction heraldry. The pry prop does not prove a crate-opening mechanic. |
| **Approved** [temporary marks](../../Content/Python/ld_home.py#L166), [paint HUD](../../Content/Python/ld_expedition.py#L259) | [Mark](PLAYER_MARK.png) shows a rough, dark red stencil on wallpaper, distinct from authored tape. The drill placed one and advanced the session clock 2,100 seconds to verify expiry. The HUD now states carried-first use and warns when deployment will take one paint from storage. Keep marks player-made. |

## Expedition

| Verdict and location | Finding and instruction |
|---|---|
| **Level 0 revision** [office sets](../../scripts/threshold_furniture.py) | The [empty gallery](THRESHOLD_GALLERY.png) and [furniture display](THRESHOLD_FURNITURE.png) are earlier studies. See the [current decision](#level-0-decision) for open pools and gallery returns. |
| **Approved** [waymarks](../../scripts/threshold_furniture.py#L67) | Current count: ten floor marks and one wall mark, down from 28 total. Three on the station's office approach, two at Receiving, two per faction post. Keep tape local, never a continuous line through the maze or to a den or hidden booth. |
| **Approved** [station and industrial sets](../../scripts/expedition_sets.py#L32) | The stocked enamel cupboard and wheeled cot suggest a shift just ended, not a healing vendor. Two meter banks belong in Utilities; torn upholstery and the missing chair rail belong in Theater. The [602 repeated service entrances](../../scripts/expedition_scene.py#L108) are background. Keep their guarded amber fittings subdued; reserve actionable signs for real doors. |
| **Approved** [three footholds](../../scripts/expedition_posts.py#L72) | M.E.G.: filed boxes, returns trolley and scanner lines. B.N.T.G.: jammed grille, change tray, freight and Movie Tickets at the Turnstile. Clippers: improvised loft, spools, taped routes and salvaged CRTs. Read [faction identity](FACTION_BASE_STYLE_GUIDE.md) from work and silhouette before color. Clippers' [visual clutter](CLIPPERS_BASE_STYLE.md) need not make noise. No heraldry, vendor halos or fourth neutral faction. |
| **Adjust** [wing lighting](../../scripts/unreal_expedition_build.py#L472), [supplies](../../scripts/unreal_expedition_build.py#L283) | Let the sump grate, stopped hoist, silent horn bank and heat exchanger identify the four [wings](../../scripts/expedition_wings.py), not saturated room washes. The [open supply case](HALLS_Ration.png) already reads by silhouette and label. Keep it local; do not light the route to it. Keep long unstaffed walks between posts. |
| **Adjust** [threats](../../scripts/field_sites.py#L29), [sound](../../Content/Python/ld_expedition_combat.py#L39) | The Flicker Stalker anchors the original slice. Six optional local encounters are game additions, not six new gates. Keep Hound gaze, Clump noise, Duller partition, Smiler light, Weaver web and [Mimic lure](HALLS_Mimic.png) distinct when muted. No crew impersonation. The gunshot Scream roll and strike both use `cry` (lines 50, 168); reserve the close cry for the strike. Let the hum fall away before adding sound. |

## Earlier integration and PIE

**Recorded PIE evidence:** `Saved/Logs/ld_drill.log`, lines 1241-1289: **12/12 seeded checks passed** after the wording change. [Fit and paint](../../scripts/unreal_room_smoke.py#L35): upper height, lower height with saved fit, mark placement, expiry. [Room](../../scripts/unreal_room_smoke.py#L56): walkable threshold, panel/upgrades/meals, furnished save reload. [Patrol](../../scripts/unreal_room_smoke.py#L87): M.E.G. seed 6 confirmed friendly protection; Clippers seed 4 passed the [explicit "Pistol contact" and sightline assertion](../../scripts/unreal_room_smoke.py#L99) at log line 1283, opposing hit, fallen body in reach and loot. This was a disposable profile, not a full expedition or packaged-build test.

**Not established by the drill or stills:**

1. Listen at the cot, threshold, bare maze junction and wing. Verify long quiet intervals, no Level 0 patrol voices and no music or repeated barks. Walk the court both ways to check exposure transitions and light spill.
2. With a silent rival and audio muted, time first sight, cover and reacquisition against the first damage event. Confirm the pry bar variant in play.
3. Check movement around the largest furniture, then walk Receiving to Stable without a purchase, craft or forced encounter. The Ticket Booth remains conditional.
