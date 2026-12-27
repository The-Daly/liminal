# Guns | Platform register

[Field kits](ATTACHMENTS.md#field-kits) | [Visual matrix](ATTACHMENTS.md#visual-matrix) | [Art briefs](ARMORY_ART_REGISTER.md) | [Service Pistol presentation](WEAPON_PRESENTATION.md)

Use `plat_*` keys to track art, screenshots and review notes. They are stable
documentation IDs, not inventory IDs, save keys or promises of playable weapons.
The reference names identify the requested studies. Design original silhouettes,
materials and markings rather than copying another game's assets.

## Current expedition

**V0.1, active expedition only.** The [scripted PIE drill](#pie-evidence)
exercised all three found long guns. The Service Pistol remains the sidearm.
The older [mixed kit](PLAYER_EQUIPMENT.png) predates field use; its
"Salvage only" description no longer applies.

| Platform / model | Carried item | Pack footprint | Capacity | Loose ammo |
|---|---|---:|---:|---|
| `plat_service_pistol` / Service Pistol | `weapon_service_pistol` | 3 x 2 | 8 | `ammo_9mm_crude` |
| `plat_survey_rifle` / Survey Rifle | `weapon_survey_rifle` | 8 x 2 | 12 | `ammo_rifle_crude` |
| `plat_pipe_shotgun` / Pipe Shotgun | `weapon_pipe_shotgun` | 6 x 1 | 1 | `ammo_shell_crude` |
| `plat_sawed_off` / Sawed-Off | `weapon_sawed_off` | 4 x 1 | 2 | `ammo_shell_crude` |

### Find and resupply

These are guaranteed **additions** to [ordinary case contents](../../scripts/expedition_run.py),
not loaded weapons. Carry the finds into a deployment to use them. The offices
remain a place to search, not a combat range.

| Location | Case | Added contents |
|---|---|---|
| Level 0, depths 1 / 2 / 3 | `annex-1-3-0`, `annex-2-2-1`, `annex-3-1-2` respectively | One Survey Rifle and six rifle rounds **each** |
| Level 0, depth 2 | `annex-2-3-1` | One Pipe Shotgun and three shells |
| Level 0, depth 3 | `annex-3-2-2` | One Sawed-Off and four shells |
| Level 1, Sump Gallery | Resupply | Six rifle rounds |
| Level 1, Relay Choir | Resupply | Three shells |

Office cases reset on successful deployment. Field resupply is once per site
per expedition. A full pack should leave the whole case available for retry.
Separate from these guarantees, [Level 1 containers](../../data/seed/loot_tables.seed.json)
roll loot and the [Turnstile](../../data/seed/traders.seed.json) sells all three
long guns and compatible loose ammo while stock lasts.

### Use during deployment

1. With menus closed, select a carried weapon: **1** Survey Rifle, **2** Pipe Shotgun, **3** Sawed-Off, **4** Service Pistol. Alternatively open **I**, right-click the weapon and choose **Equip**. Right-click the equipped model for [load, unload and kit actions](../../scripts/expedition_panel.py). Sling and Back are storage positions, not the active selection.
2. With the pack closed, **L** reloads compatible loose ammo. Hold **right mouse** to aim, release for point firing and use **left mouse** to fire. **R** remains route guidance.
3. **K** cycles compatible optics, **F** fits or removes the light and **G** powers the existing handheld beam. A fitted light boosts that beam. See [kit limits](ATTACHMENTS.md#field-kits).

Switching models cancels a pending reload and returns the previous load to
reserve. Loaded plus reserve equals the carried total of that ammo type.
Firing spends one round or shell, not one per pellet. Switching, unloading
and refitting spend none. A closed 9mm box is not loose rifle ammunition.

The [three-rifle view](PLAYER_THREE_RIFLES.png) shows why this distinction
matters: three carried copies are three physical items, not three independently
loaded magazines or three kits. A change of selection within the same model
must not mint ammo. Fits are remembered by model for this deployment only.
Normal extraction, storage and hard loss still govern the carried items.

## PIE evidence

The lead's `Saved/Logs/LongGunDrill-45212.log` records 46 passing checks on
`LD_ServiceHalls_Expedition`. This [rendered drill](EXPEDITION_GALLERY.md#field-weapons)
used scripted input and repositioned the tester, not a continuous walk or a physical mouse.

- **Acquisition (1246-1259):** Picked up `annex-1-3-0`, `annex-2-3-1` and `annex-3-2-2` once each. Repeat searches failed. The gate carried six rifle rounds and seven shells into Service Halls. The other two rifle cases and wing resupplies were not part of this run.
- **Range (1260-1330):** The empty rifle could not fire. Each long gun equipped without the sidearm showing, loaded from the pack on a timer, entered aim, hit lane 2, spent exactly one round or shell and left aim. The rifle loaded six, not twelve.
- **Switch and loan (1331-1341):** Switching cancelled a reload, the divider blocked shotgun spread and an open pack blocked firing. Returning the practice loan via **1** preserved the field magazine.
- **Field and extraction (1342-1347):** One Survey Rifle shot interrupted the Flicker Stalker's pursuit and spent one round. The [drill](../../scripts/unreal_long_gun_drill.py) reopened the save after extraction and checked for all three guns, four rifle rounds and four shells.

Current [repeat command](../../scripts/run_v01_smoke_check.ps1) from the repo root:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_v01_smoke_check.ps1 -LongGuns -WithAudio
```

Look for `LD: LONG GUN DRILL PASSED` and the mixer hum check in the new log.
The [capture review](LIMINALITY_REVIEW.md#field-weapons) compares the pack
layout and reload feedback with the earlier, smaller editor frames.

## Separate contexts

**Range loan:** The Service Pistol loan and its practice rounds use a separate
inventory. Borrowing is not a way to equip a field rifle or refill the pack.
Return the loan on leaving the range or ending the run. See [firearm state](../../scripts/expedition_firearm.py)
and the [combat adapter](../../Content/Python/ld_expedition_combat.py).

**Display Carbine (`plat_m4a1`):** Outside an active expedition, **U** toggles
[inspection](../../Content/Python/ld_inspect.py). Left/Right rotates, right
mouse zooms and **L** [lowers](PLAYER_MAGAZINE_OUT.png) or [reseats](PLAYER_MAGAZINE.png)
the display magazine. [J/K and F](ATTACHMENTS.md#display-pieces) change the
prop only. Nothing is granted, fitted to a carried weapon, loaded or fired.
This is not a fifth field weapon. In the field drill, `DisplayCarbine` names
the mesh used for the **Survey Rifle**. The `DISPLAYCARBINE_ADS` capture
shows that equipped rifle, not the **U** inspection prop.

## Future art

Each row is one **planned visual**, not a gameplay specification. Split references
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
