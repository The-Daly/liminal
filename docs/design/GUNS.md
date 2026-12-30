# Guns | Platform register

[Field kits](ATTACHMENTS.md#field-kits) | [Visual matrix](ATTACHMENTS.md#visual-matrix) | [Art briefs](ARMORY_ART_REGISTER.md) | [Service Pistol presentation](WEAPON_PRESENTATION.md)

Use `plat_*` keys to track art, screenshots and review notes. They are stable
documentation IDs, not inventory IDs, save keys or promises of playable weapons.
The reference names identify the requested studies. Design original silhouettes,
materials and markings rather than copying another game's assets.

## Timber finish review

Fourteen portable weapons share walnut or cherry. The Vz58 and RPK74 use laminate.
The hardwood shaders sample the same timber mask at two scales in mesh-local
space. Keep the separate resin magazines out of the stain mapping in
`scripts/unreal_armory_finishes.py`.

Rebuild with `unreal_armory_finishes.py -LDHardwoodOnly` in the rendered editor.
In a fresh session run `unreal_expedition_smoke.py -LDCatalogReview -LDWoodReview`
without a study filter. Expect `WOOD FLOOR PASSED 16`, no material compile
failures in the play log, and one floor capture per model. Check the AK74
stock and Sawed-Off grip at full size. This pass verifies material assignments,
drop and pickup, not firing or reload.

## Rifle handle animation

Each family shares one moving handle across its first-person bodies.
Inventory, rack and floor models stay intact. To rebuild, run the Blender
Python export, then pass the matching flag to `unreal_armory_finishes.py`.

| Models | Blender export | Unreal import |
| --- | --- | --- |
| Mosin, M700, VPO-215 | `model_armory_long.export_classic_views()` | `-LDClassicViews` |
| SV-98, DVL-10, AXMC, T-5000 | `model_armory_long.export_modern_views()` | `-LDModernViews` |

For a single revised model with an existing handle, export both meshes first.
Use `unreal_armory_import.py -LDStudies=t5000 -LDReplaceStudies -LDBodyOnly -LDBindFinishes -LDIncludeViewBody`
to update both views without replacing the magazine. Add `-LDArmoryIcons` after rerendering the icon.

Check the Cycle frames from the catalog drill with
`-LDStudies=mosin,m700,vpo215,sv98,dvl10,axmc,t5000 -LDAllWeaponViews -LDShotSequence`.
The post-shot hand motion is cosmetic. Reloading still uses the individual
round or detachable magazine track for the selected rifle.

## Current expedition

**V0.1 contract | Level 0 offices and Level 1 Service Halls.** A carried
firearm can be used in the offices before deployment. The station hub and
personal quarters remain safe. No weapon is required to travel or extract.
The [scripted PIE drill](#pie-evidence) passed from the office searches
through Service Halls extraction and reloading the saved inventory.

| Platform / model | Carried item | Pack footprint | Capacity | Loose ammo |
|---|---|---:|---:|---|
| `plat_service_pistol` / Service Pistol | `weapon_service_pistol` | 3 x 2 | 8 | `ammo_9mm_crude` |
| `plat_survey_rifle` / Survey Rifle | `weapon_survey_rifle` | 8 x 2 | 12 | `ammo_rifle_crude` |
| `plat_pipe_shotgun` / Pipe Shotgun | `weapon_pipe_shotgun` | 6 x 1 | 1 | `ammo_shell_crude` |
| `plat_sawed_off` / Sawed-Off | `weapon_sawed_off` | 4 x 1 | 2 | `ammo_shell_crude` |

### Find and resupply

**No surface supply cases.** The [placement brief](LEVEL_ZERO_LOOT.md#playable-baseline)
keeps the upper offices empty. Each lower floor has 19 [candidate sites](../../scripts/threshold_stack.py), not 19
stocked cases. Only the [selected sites](../../scripts/expedition_run.py)
can pay out. Inactive sites must be invisible, passable and offer no action.
The deeper floors offer more supplies at a higher sanity cost.

| Lower depth | Active sites | Ordinary / gun / part cases | Tickets per case | Sanity drain vs base |
|---|---:|---:|---:|---:|
| 1 | 2 of 19 | 1 / 1 / 0 | 2 | 1.5x |
| 2 | 4 of 19 | 1 / 2 / 1 | 4 | 2x |
| 3 | 7 of 19 | 3 / 2 / 2 | 7 | 3x |

The following are guaranteed **additions** to each listed case. Guns
come with loose ammunition, not a loaded magazine. The three
[attachments](ATTACHMENTS.md#field-kits) have their own cases, not extra
rolls in a gun case.

The depth 3 outpost has a separate find beside the cabinet. In each
four-deployment rotation the spot is empty twice, then holds a catalog
weapon, then one loose part. The five part visits cycle through Reflex,
Scope, Light, Hush and Drift. Returning in the same deployment never
refreshes a claimed item.

Weapon visits alternate between fitted and bare. The first four finds stay
unchanged. Every third fitted find also checks for a compatible muzzle:
Hush and Drift alternate, skipping fixed ends. The same model comes back
bare on its next lap and tries the other muzzle on the lap after that.
Fittings belong to the picked-up copy and can be removed at the bench.
Run Unreal with `-LDCatalogReview -LDOutpostWeapon` for the M4A1 pickup
or add `-LDOutpostFullKit` to take the MDR with all three slots occupied.

| Location | Case | Added contents |
|---|---|---|
| Level 0, depths 1 / 2 / 3 | `annex-1-3-0`, `annex-2-2-1`, `annex-3-1-2` respectively | One Survey Rifle and six rifle rounds **each** |
| Level 0, depth 2 | `annex-2-3-1` | One Pipe Shotgun and three shells |
| Level 0, depth 2 | `annex-2-1-2` | One Field Light |
| Level 0, depth 3 | `annex-3-2-2` | One Sawed-Off and four shells |
| Level 0, depth 3 | `annex-3-0-1` | One Reflex Sight |
| Level 0, depth 3 | `annex-3-1-3` | One Survey Scope |
| Level 1, Sump Gallery | Resupply | Six rifle rounds |
| Level 1, Relay Choir | Resupply | Three shells |

An office case can be claimed once, even across restarts, until a successful
deployment resets claims. Field resupply is once per site per expedition.
A full pack should leave the whole case available for retry.
Separate from these guarantees, [Level 1 containers](../../data/seed/loot_tables.seed.json)
roll loot and the [Turnstile](../../data/seed/traders.seed.json) sells all three
long guns, compatible loose ammo and individual attachments while stock lasts.

### Field controls

1. With menus closed, select a carried weapon: **1** Survey Rifle, **2** Pipe Shotgun, **3** Sawed-Off, **4** Service Pistol. Alternatively open **I**, right-click the weapon and choose **Equip**. Right-click the equipped model for [load, unload and kit actions](../../scripts/expedition_panel.py). Sling and Back are storage positions, not the active selection.
2. With the pack closed, **L** reloads compatible loose ammo. Hold **right mouse** to aim, release for point firing and use **left mouse** to fire. **R** remains route guidance.
3. Hold **Q** to lean left or **E** to lean right, including while aiming. Release to centre. **F** interacts with the focused object.
4. **K** cycles available compatible optics. **X** fits an available Field Light or removes the fitted one. **G** controls power. In the offices the weapon must be out with its light fitted. See [owned fittings](ATTACHMENTS.md#field-kits).

An [office shot](../../scripts/expedition_firearm.py) must save the ammo
change before it takes effect. A failed save cancels the shot. The
[combat adapter](../../Content/Python/ld_expedition_combat.py) skips Level 1
hit resolution and range scoring in the offices. This does not introduce a
new office enemy or a deployment requirement.

Press **L** again during a reload to cancel without unloading. The SKS,
Mosin, M700, VPO-215 and Sawed-Off seat one round per hand pass. Canceling
keeps seated rounds ready to fire; the next reload fills only the gaps.
Detachable magazines still change as a unit.

Switching models cancels a pending reload and returns the previous load to
reserve. Loaded plus reserve equals the carried total of that ammo type.
Firing spends one round or shell, not one per pellet. Switching, unloading
and refitting spend none. A closed 9mm box is not loose rifle ammunition.

The [three-rifle view](PLAYER_THREE_RIFLES.png) shows why this distinction
matters: three carried copies are three physical items, not three independently
loaded magazines or three kits. A change of selection within the same model
must not mint ammo. A model's fittings stay reserved through extraction
and restart while the weapon and parts remain together in the pack.
Removing a fitting releases the same copy. Death still costs carried
weapons, loose ammunition and parts, including mounted ones.

## PIE evidence

**Pass | Level 0 to Service Halls.** The lead reported 429 tests passing.
`Saved/Logs/LongGunDrill-36920.log` contains 82 `LD: PASS` checks and
`LD: LONG GUN DRILL PASSED` at line 1410. The [drill](../../scripts/unreal_long_gun_drill.py)
used scripted input and a disposable profile on `LD_ServiceHalls_Expedition`.

| Stage | Verified outcome |
|---|---|
| Cases (1246-1281) | Visibility and footprint collision matched the 2/4/7 distribution. Eight searches yielded one of each long gun and attachment, six rifle rounds, seven shells and 45 tickets. The three gun cases refused repeat collection. |
| [Office aim](PLAYER_FIELD_OFFICE_ADS.png) (1296-1324) | Survey Rifle on the surface and depth 1, Pipe Shotgun at depth 2 and Sawed-Off at depth 3. Each aimed shot removed one round from both the live pack and saved profile. No Service Halls noise timer or range plate was triggered. The station sample blocked combat. |
| [Deployment](PLAYER_FIELD_FITTINGS.png) (1326-1335) | The depth-3 gate carried four rifle rounds and five shells into Service Halls. A second light cost 40 tickets, leaving five. Equipping on the new field controller restored the rifle's Reflex and light, not a free load. |
| [Reload](PLAYER_FIELD_RELOAD.png) and [ready rifle](PLAYER_FIELD_DISPLAYCARBINE.png) (1337-1392) | The empty rifle refused fire. All three weapons loaded on a timer, entered aim, hit lane 2, spent one round or shell and left aim. The rifle loaded its four remaining rounds, not twelve. |
| Switch and loan (1394-1403) | Switching cancelled a reload. A lane divider stopped the next Pipe shot, which still cost a shell. The open pack blocked shooting. Returning the practice pistol via **1** left three rifle rounds loaded. |
| Extraction (1404-1410) | A rifle shot staggered the Flicker Stalker outside the range. After stable extraction the reopened profile contained **one of each long gun, two rifle rounds and two shells**, with the [saved fittings](ATTACHMENTS.md#field-checks-in-pie) intact. |

Repeat with the [smoke runner](../../scripts/run_v01_smoke_check.ps1) from the repo root:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_v01_smoke_check.ps1 -LongGuns -WithAudio
```

The runner checks the mixer hum and completion marker. It repositions the tester;
it does not establish a continuous walk, physical mouse handling or a packaged
build. See the [visual verdict and limits](LIMINALITY_REVIEW.md#field-weapons).

## Separate contexts

**M.E.G. range rack:** Aim at the top cradle. Use comma and period to browse
models, or the square brackets to switch families. These are bare previews,
not loot. F restores your fitted display; walking away also ends the preview.
Outside preview mode, F starts browsing portable weapons.

**Range loan:** The Service Pistol loan and its practice rounds use a separate
inventory. Borrowing is not a way to equip a field rifle or refill the pack.
Return the loan on leaving the range or ending the run. See [firearm state](../../scripts/expedition_firearm.py)
and the [combat adapter](../../Content/Python/ld_expedition_combat.py).

**Display Carbine (`plat_m4a1`):** Outside an active expedition, **U** toggles
[inspection](../../Content/Python/ld_inspect.py). Left/Right rotates, right
mouse zooms and **L** [lowers](PLAYER_MAGAZINE_OUT.png) or [reseats](PLAYER_MAGAZINE.png)
the display magazine. [J/K and X](ATTACHMENTS.md#display-pieces) change the
prop only. Nothing is granted, fitted to a carried weapon, loaded or fired.
This is not a fifth field weapon. In the field drill, `DisplayCarbine` names
the mesh used for the **Survey Rifle**. The `DISPLAYCARBINE_ADS` capture
shows that equipped rifle, not the **U** inspection prop.

## Catalog studies

The [attachment acceptance checks](ATTACHMENTS.md#active-armory-goal) are
part of this same goal for every supported weapon, not a separate UI milestone.

The [catalog](../../scripts/armory_catalog.py) has 67 original Blender mesh studies,
including M4A1. Its 60 portable models use `weapon_ld_<key>` IDs at the Turnstile,
not new surface-office caches. They share prototype ammo and family timings;
these are not individually tuned simulations or production scans. The seven
`Mounted` studies are archived art only. They are excluded from the range,
rack, gallery, traders and loot. The four original guns above
remain distinct. Use **Tab**, right-click a carried weapon and choose **Inspect**
for the [attachment bench](ATTACHMENTS.md#field-kits), not the separate **U** demo.

The [catalog drill](../../scripts/unreal_catalog_drill.py) stages all 64 portable
silhouettes one at a time on a disposable profile. Run
`py -3 scripts/armory_gallery.py Saved/CatalogReview-<run>` on its output.
For a paired review, run `-LDCatalogReview -LDFloorOnly -LDFloorAngles` and
`-LDCatalogReview -LDFiringOnly -LDInspectCatalog` on the same revision.
Pass the first folder to the gallery with `--require-angles --bench <second-folder>`.
Keep the folders together. Use arrows to browse, **A** for the low angle and
**I** for the inspection screen. Repeat the shortcut to return to overhead.
The [reference ledger](ARMORY_REFERENCES.md) records exterior study sources.
Each row below is an **art brief**, not a gameplay specification. Split references
get separate IDs: AK74/U, SCAR-L/H, SVD/SVDS, RPD/N and each AK 101-105 variant.
The right column proposes a distinguishing feature for review, not a claim about
the named reference. Keep the ID if the working title changes.

| Platform ID | Reference | Proposed art direction |
|---|---|---|
| `plat_m16a2` | M16A2 | Long graphite outline with a faded cream inventory stripe |
| `plat_727` | 727 | Short silhouette with a broken ochre band |
| `plat_416a5` | 416A5 | Squared shadow and a pale inspection stamp |
| `plat_mcx` | MCX | Two-tone shell with dark stepped highlights |
| `plat_spear` | SPEAR | Heavy silhouette with muted bronze edges |
| `plat_scar_l` | SCAR-L | Pale finish, open negative space |
| `plat_scar_h` | SCAR-H | Deep shadow and a broad dark lower shape |
| `plat_mdr` | MDR | Compact overlapping planes in slate |
| `plat_aug_a3` | AUG A3 | Sweeping olive profile with a single open loop |
| `plat_g36` | G36 | Raised outline with a long strip of negative space |
| `plat_qbz191` | QBZ191 | Flat charcoal planes with a narrow light break |
| `plat_type20` | Type20 | Stepped contour and a desaturated blue panel |
| `plat_ak74` | AK74 | Long stained-wood silhouette |
| `plat_ak74u` | AK74U | Shorter silhouette with chipped enamel |
| `plat_akm` | AKM | Dark amber grain and a worn edge |
| `plat_ak101` | AK101 | Broad light panel against dark metal |
| `plat_ak102` | AK102 | Short blocky outline with a pale end |
| `plat_ak103` | AK103 | Deep curved shadow against brown lacquer |
| `plat_ak104` | AK104 | Compact wedge and olive enamel |
| `plat_ak105` | AK105 | Rounded contour with a faded station number |
| `plat_ak12` | AK12 | Layered charcoal outline and a torn label |
| `plat_sa58` | SA58 | Long diagonal against a green locker |
| `plat_vz58` | Vz58 | Rounded chestnut shapes and cool highlights |
| `plat_velociraptor` | Velociraptor | Compressed angular silhouette |
| `plat_nl545` | NL545 | Repeating dark facets and a white paint mark |
| `plat_mk47` | Mk47 | Squared upper mass above an arc |
| `plat_rd704` | RD704 | Low stepped profile and exposed silver wear |
| `plat_val` | VAL | Narrow continuous contour in deep olive |
| `plat_ash12` | ASh12 | Blunt profile against pale backing |
| `plat_sks` | SKS | Unbroken warm wood study |
| `plat_op_sks` | OP-SKS | Darker companion study with an elevated outline |
| `plat_adar` | ADAR | Alternating walnut and cool grey planes |
| `plat_tx15` | TX15 | Slender profile with a marked change of texture |
| `plat_vepr_hunter` | Vepr Hunter | Broad wood curve and dry satin sheen |
| `plat_vsk94` | VSK94 | Dark outline with a small triangular void |
| `plat_tkpd` | TKPD | Unlabelled silhouette study pending reference clarification |
| `plat_svd` | SVD | Open lower contour with warm edges |
| `plat_svds` | SVDS | Shorter companion outline with cool highlights |
| `plat_m21_sws` | M21 SWS | Long level contour over a dark felt backing |
| `plat_m1a` | M1A | Smooth rising curve and dark lacquer |
| `plat_sr25` | SR25 | Long stacked planes, narrow highlight |
| `plat_rsass` | RSASS | Deep stepped contour in muted sand |
| `plat_vss` | VSS | Rounded shadow with a single wood accent |
| `plat_mosin` | Mosin | Full-length aged timber study |
| `plat_m700` | M700 | Continuous dark sweep and a pale inventory dot |
| `plat_sv98` | SV98 | Angular pine-green panels |
| `plat_dvl10` | DVL10 | Slim profile with a broad break in the middle |
| `plat_t5000` | T5000 | Open geometric silhouette in gunmetal |
| `plat_vpo215` | VPO215 | Quiet curved profile with mottled finish |
| `plat_axmc` | AXMC | Layered silhouette with sand-coloured accents |
| `plat_ak50` | AK50 | Oversized dark study with clear space at both ends |
| `plat_rpk74` | RPK74 | Long low shelf silhouette in warm tones |
| `plat_rpk16` | RPK16 | Broad upper contour and chipped slate finish |
| `plat_pkm` | PKM | Open side profile with a pale serial patch |
| `plat_m249` | M249 | Square lower silhouette against a narrow highlight |
| `plat_m60` | M60 | Heavy horizontal shape with a dark rear profile |
| `plat_uk59l` | UK59L | Interrupted wood and black silhouette |
| `plat_rpd` | RPD | Rounded lower mass and amber wear |
| `plat_rpdn` | RPDN | Companion study with a raised upper contour |
| `plat_nsv` | NSV | Wide bay, high diagonal silhouette |
| `plat_m2hb` | M2HB | Wide bay, uninterrupted horizontal study |
| `plat_kpvt` | KPVT | Long silhouette with a stepped end |
| `plat_m240` | M240 | Wide bay with a layered shadow |
| `plat_m242` | M242 | Isolated exhibition silhouette with scale cue |
| `plat_pkmt` | PKMT | Dark lower profile for comparison with PKM |
| `plat_m60d` | M60D | Open rear silhouette for comparison with M60 |

For each study, capture the bare profile first, then only the proposed
[display combinations](ATTACHMENTS.md#visual-matrix). Compare sibling silhouettes
at the same camera scale. A recolor alone does not distinguish two variants.
