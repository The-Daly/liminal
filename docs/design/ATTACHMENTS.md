# Attachments | Field kits and visual studies

[Platform register](GUNS.md) | [First-slice art brief](ARMORY_ART_REGISTER.md#first-slice)

Compatibility here is a game rule, not physical interchangeability. The
`plat_*` and `att_*` identifiers are documentation keys, not loot or save IDs.

## Inspecting a fit

Press **H** in the fitting screen to hide the mount boxes, lines and pins.
Highlight a part first to keep its preview visible. Drag to turn the model,
right-click to zoom and hold the jump key to compare with the installed part.
Hidden choices cannot be confirmed. **H** or **Escape** restores the controls
without changing the loadout. **Q** returns directly to the pack.

With multiple copies of one weapon, press **J** / **K** or click the left
or right half of the brass counter to inspect the previous or next copy.
The view keeps its angle and zoom. Switching cancels an unconfirmed preview
and moves pack focus without equipping anything. Release the comparison key
before switching. Numbers reflect current pack order, not permanent IDs.

## Active armory goal

Attachments are part of the weapon deliverable, not just an inspection UI.
Apply these acceptance checks to each playable attachment. Track planned art
separately from the inventory IDs below; a concept or icon alone is not playable.

- Research exterior references and build an original detailed Blender model with material variation, believable wear, and a matching inventory render.
- Show only the part in loose loot, trader listings and inventory icons. Give it its own neutral finish and wear, not a miniature host gun or a matching weapon skin.
- Show a found gun with its actual installed parts only. A bare spawn stays bare even if the player owns compatible parts. A pre-fitted spawn keeps its setup through pickup; removing a part returns the standalone item.
- For Hush and Drift, run `scripts/model_muzzle_art.py` followed by `scripts/model_armory_icons.py --mounted` in the Blender environment. Run `scripts/unreal_muzzle_art.py` with `-LDRefreshMountedIcon` in the rendered editor to bind finishes and import both loose and installed portraits.
- For other parts, run `scripts/unreal_armory_finishes.py` in Unreal with `-LDAttachmentFinishes` to bind the shared finishes to standalone and first-person meshes. Verify loose and fitted drops with `-LDCatalogReview -LDPartReview`.
- For the four original range weapons and their detachable magazines, run the same script with `-LDFieldFinishes` after import. Run `-LDArmoryReview` to check the rack materials, floor drops, pickup and bench.
- Verify a loose floor mesh, pickup, loot source, trader purchase and inventory ownership. Do not grant a part just for inspecting a gun.
- Document compatible guns and exclusions. Exercise equip, swap and removal with inventory-sized slots, anchored guides, and dropdowns showing carried compatible alternatives.
- Inspect alignment in the rotating close-up, first-person aim, firing, reload, range display and dropped assembly. Check each supported weapon family in Unreal.
- Verify fitted pickup, persistence, full-pack failure and duplicate ownership. Provide individual in-game images of loose and fitted parts alongside weapon captures.

## Field kits

For a linked Unreal review, run `-LDCatalogReview -LDPartReview -LDStudies=ak12`
or another single portable host compatible with every part. The drill writes
`attachment-host.txt` only after all pickup, aim and removal checks pass.
Append `--attachments Saved/CatalogReview-<parts-run>` to the weapon gallery
command. Open **Attachments**, select a loose item, then use **R** for its
fitted floor view or **B** for the aimed view. **Weapons** returns to the catalog.

**Tab > right-click weapon > Inspect.** Click a square or its label to open
the compatible parts in your pack. An installed icon fills the square. Choose
another row to swap, or **Remove** to free the fitted copy. **In use** is a
reservation on another model, not a spare. Empty menus do not grant items.
Hover a row or move with **Up/Down** to preview fitting, swapping or removing a
part. The marked square and model show the proposed setup. The header shows
its assembled weight in kg, the change from the current setup and occupied
mounts. Pack weight does not change: the parts are already carried.
**Esc** discards the preview without changing the weapon.
Click a row to apply it directly. **F/Enter** opens the list, previews the
highlighted change if it is not visible, or confirms a visible preview.
Moving the pointer off a row restores the installed model without applying it.
**Up/Down** chooses a mount or row, **Esc** closes
the dropdown, **Q** returns to inventory. Drag across the preview to turn
the weapon horizontally or tilt it to inspect its top and underside. Left/Right
and the square brackets step through the same views. Right mouse zooms.
Press **V** to level the weapon, clear zoom and inspect the opposite side.
When the light is on the far side, its slot stays selectable but its line
and diamond disappear. Select that slot and right-click to zoom in from
the light's side. This changes only the camera view, not the fitting.
Add `-LDSideReview` to `-LDInspectCatalog` to capture both fitted profiles.
The station workbench saves fittings to the carried weapon. The Turnstile
shows bare stock and loose parts, not the fittings on a player's copy.
Test with `-LDArmoryReview`, `-LDStationBench` and `-LDTradeSamples`.

**Owned equipment.** Find parts in loot or buy
them with Movie Tickets. Neither owning a gun nor opening **U** supplies
its fittings. Each copy is a non-stackable **1 x 1** item. It remains in
the carried pack and occupies the same space while mounted.

| Inventory ID | Item | Guaranteed Level 0 find | Level 1 random pool | Tickets each / stock |
|---|---|---|---|---:|
| `attachment_light` | Field Light | Depth 2, `annex-2-1-2` | Survival cabinet | 40 / 3 |
| `attachment_reflex` | Reflex Sight | Depth 3, `annex-3-0-1` | Security locker | 65 / 2 |
| `attachment_scope` | Survey Scope | Depth 3, `annex-3-1-3` | Security locker | 110 / 1 |
| `attachment_hush` | Hush Suppressor | None | Security locker | 90 / 1 |
| `attachment_drift` | Drift Dampener | None | Survival cabinet | 55 / 2 |

Hush and Drift are mutually exclusive cosmetic game parts. They do not
change sound, damage or aim. Hush hides the flash and reduces smoke;
Drift lowers the weapon's animated rise by 20%. The bench compares these
effects, sight zoom and light placement before confirming a swap.
The Survey Rifle and supported portable studies
use one muzzle slot separate from their sight and light. See
[compatibility rules](../../scripts/field_attachments.py) for exceptions.

Each [office find](GUNS.md#find-and-resupply) is separate from the gun
cases. The [Level 1 loot pools](../../data/seed/loot_tables.seed.json) are
not guarantees. The [Turnstile](../../data/seed/traders.seed.json) sells
individual copies during a Service Halls expedition. Stock is per expedition,
not the number of parts received per purchase.

At headquarters open **Tab**, select a carried weapon and choose **Inspect**.
Select a mount, then confirm a carried part to save the change. Confirm the
fitted part again to remove it. This does not arm the player at the station
or transfer practice equipment into the backpack.

In the offices or Service Halls, open **I** and equip a carried weapon.
When not reloading, right-click a compatible part and choose **Mount** or
**Remove**. The [inspector](../../scripts/expedition_panel.py) distinguishes
owned, fitted and free copies. The table shows combinations **with parts
available**, not entitlements. None means the weapon's own sights.

| [Field model](GUNS.md#current-expedition) | Optic choices in cycle order | Field light | Distinct fits |
|---|---|---|---:|
| Service Pistol | None (fixed) | Not supported | 1 |
| Survey Rifle | None, Reflex, Scope | Independent mount / remove | 18 including muzzle options |
| Pipe Shotgun | None, Reflex | Independent mount / remove | 4 |
| Sawed-Off | None (fixed) | Mount / remove only | 2 |

With the pack closed, **K** cycles compatible, available optics and None.
Only one optic can be fitted at a time. **X** fits an available Field Light
or removes the current one without changing the optic. **G** controls
[one beam](../../Content/Python/ld_field.py), not the mount. In Level 0
offices it requires a visible weapon with a fitted light. In Service Halls
the handheld beam also works on its own; the fitted light boosts it.
The mounted beam follows the front glass through aim, recoil and reload.
If a visibility blocker separates the camera from the glass, the emitter
falls back to the camera until the model clears the obstruction.
Run the catalog drill with `-LDFiringOnly -LDStudies=m4a1 -LDBeamReview`
to check the lens transform, obstruction recovery and power switch in PIE.
The starter Flashlight is not an `attachment_light` copy.

### Ownership and persistence

- **World drops.** Switch away before dropping a gun. Each selected copy carries only its own fittings, subject to issued-gear protections. Pickup needs room for every part and never merges setups.

- **One kit per weapon.** Inspect or equip each rifle from its own grid cell. A part fitted to one rifle cannot be borrowed by a second rifle. Existing saves assign the old shared kit to the first copy only. Later copies use a zero-based stack suffix, e.g. `weapon_survey_rifle#1` for the second rifle.
- **Reserve, do not duplicate.** A mounted part still counts once toward carried space. Removing it frees that reservation, not a cell. Moving the item or changing the selected weapon is not a source of parts.
- **Keep the pair together.** A valid fit persists through extraction and restart. Storing the last matching gun or part releases the fit. Withdrawing it does not automatically refit it. Only spare parts can be discarded. The practice loan and inspection prop never inherit a field kit.
- **Storage and loss.** Attachments and weapons share the [personal locker cap](../../data/seed/storage.seed.json) of 18 items. A stored part cannot power a carried weapon. On death, carried parts are lost even when mounted.

Check [reservations](../../scripts/field_attachments.py), [carried inventory](../../scripts/expedition_run.py)
and [firearm](../../scripts/expedition_firearm.py) together. The equipped model,
actual fit and free count must agree; a compatible slot or a saved grid
position is not proof of ownership.

### Field checks in PIE

**Pass for the tested combinations.** The [final drill](GUNS.md#pie-evidence)
used real case contents. Before collecting any parts the rifle could not fit
a light or sight. Removing its light kept one copy in the pack. After remounting,
the Pipe could not borrow either of the rifle's reserved parts.

The [office inspector](PLAYER_FIELD_OFFICE_PARTS.png) shows the Field Light
in a single cell, assigned to Survey Rifle: **1 owned / 1 fitted / 0 free**.
The corrected **Base value 20 T** is not the purchase price. The Turnstile
charged **40 tickets** for a second light. The [deployed pack](PLAYER_FIELD_FITTINGS.png)
shows five tickets, both lights and the rifle's Reflex and light still fitted.

| Model | Observed change | Fittings verified after extraction and profile reload |
|---|---|---|
| Survey Rifle | [Reflex](PLAYER_FIELD_REFLEX.png) was replaced by the [Survey Scope](PLAYER_FIELD_DISPLAYCARBINE_ADS.png), narrowing the field of view and freeing the Reflex. | Survey Scope + Field Light |
| Pipe Shotgun | [Bare](PLAYER_FIELD_PIPESHOTGUN.png) to [Reflex and light](PLAYER_FIELD_PIPESHOTGUN_ADS.png). The drill then removed the light for the Sawed-Off. | Reflex Sight only |
| Sawed-Off | [Fixed sights](PLAYER_FIELD_SAWEDOFF.png) rejected the optic; [light fitted](PLAYER_FIELD_SAWEDOFF_ADS.png) without adding an optic. | Field Light only |

The reopened profile had **two Field Lights** across three models, not three
simultaneous light mounts. The saved assignments account for one Reflex Sight
and one Survey Scope. **G** raised beam intensity in both areas. The drill
switched it off before the aiming captures, so Fitted and Light OFF agree.
This checks the recorded combinations, not every permutation or beam spill.
See [Overwatch findings](LIMINALITY_REVIEW.md#field-weapons).

## Display pieces

| Attachment ID | Display mesh | Actor tag | Review cue |
|---|---|---|---|
| `att_reflex` | `SM_LD_Reflex` | `LD_Inspect_Reflex` | Open window and hood against light and dark backgrounds |
| `att_scope` | `SM_LD_Scope` | `LD_Inspect_Scope` | Longer outline and restrained glass reflection |
| `att_field_light` | `SM_LD_FieldLight` | `LD_Inspect_FieldLight` | Side housing visible in three-quarter view |

These actor tags belong to **U** inspection of `plat_m4a1` only. Its base mesh
is `SM_LD_DisplayCarbine` (`LD_Inspect_DisplayCarbine`). The display controls
below do not select a field kit:

- **J/K** cycles one optic choice: none, reflex or scope. Never show both optics.
- **X** independently shows or hides the field-light mesh. This does not switch on a gameplay light.

To review, open **U** outside an active expedition, select no optic and light
off, then inspect all three optic states with the light off and on. Rotate with
**Left/Right**. Across the six views, check that every visible piece turns with
the base and that the previous optic disappears. **U** closes the display.
These are checks to run, not test results. Sources: [inspection logic](../../Content/Python/ld_inspect.py)
and [display meshes](../../scripts/model_display_carbine.py).

## Visual matrix

Look up the exact [platform ID](GUNS.md). **F** = original field kit;
**D** = legacy U inspection prop (the separate portable M4A1 supports all three);
**P** = portable study slot, except M240 which remains a display proposal;
**-** = no such option. Columns cover optics and lights only.

| Platform ID | `att_reflex` | `att_scope` | `att_field_light` |
|---|:---:|:---:|:---:|
| `plat_m4a1` | D | D | D |
| `plat_service_pistol` | - | - | - |
| `plat_survey_rifle` | F | F | F |
| `plat_pipe_shotgun` | F | - | F |
| `plat_sawed_off` | - | - | F |
| `plat_m16a2` | - | P | P |
| `plat_727` | P | - | P |
| `plat_416a5` | P | P | P |
| `plat_mcx` | P | P | P |
| `plat_spear` | - | P | P |
| `plat_scar_l` | P | - | P |
| `plat_scar_h` | - | P | P |
| `plat_mdr` | P | - | P |
| `plat_aug_a3` | P | P | - |
| `plat_g36` | P | - | P |
| `plat_qbz191` | P | P | P |
| `plat_type20` | P | P | - |
| `plat_ak74` | - | P | P |
| `plat_ak74u` | P | - | P |
| `plat_akm` | - | - | P |
| `plat_ak101` | P | - | - |
| `plat_ak102` | P | - | P |
| `plat_ak103` | - | P | - |
| `plat_ak104` | P | - | P |
| `plat_ak105` | - | P | P |
| `plat_ak12` | P | P | P |
| `plat_sa58` | - | P | P |
| `plat_vz58` | - | - | P |
| `plat_velociraptor` | P | - | - |
| `plat_nl545` | P | - | P |
| `plat_mk47` | P | P | - |
| `plat_rd704` | P | - | P |
| `plat_val` | - | P | - |
| `plat_ash12` | P | - | P |
| `plat_sks` | - | - | - |
| `plat_op_sks` | - | P | - |
| `plat_adar` | P | P | - |
| `plat_tx15` | P | P | P |
| `plat_vepr_hunter` | - | P | - |
| `plat_vsk94` | - | P | P |
| `plat_tkpd` | - | - | - |
| `plat_svd` | - | P | - |
| `plat_svds` | - | P | P |
| `plat_m21_sws` | - | P | - |
| `plat_m1a` | P | P | - |
| `plat_sr25` | - | P | P |
| `plat_rsass` | - | P | P |
| `plat_vss` | - | P | - |
| `plat_mosin` | - | - | - |
| `plat_m700` | - | P | - |
| `plat_sv98` | - | P | - |
| `plat_dvl10` | - | P | P |
| `plat_t5000` | - | P | - |
| `plat_vpo215` | - | - | - |
| `plat_axmc` | - | P | P |
| `plat_ak50` | - | P | - |
| `plat_rpk74` | - | P | - |
| `plat_rpk16` | P | - | P |
| `plat_pkm` | P | - | - |
| `plat_m249` | P | - | P |
| `plat_m60` | P | - | - |
| `plat_uk59l` | - | - | - |
| `plat_rpd` | - | - | - |
| `plat_rpdn` | - | P | - |
| `plat_nsv` | - | - | - |
| `plat_m2hb` | - | - | - |
| `plat_kpvt` | - | - | - |
| `plat_m240` | P | P | - |
| `plat_m242` | - | - | - |
| `plat_pkmt` | - | - | - |
| `plat_m60d` | - | - | - |
