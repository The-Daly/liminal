# Attachments | Field kits and visual studies

[Platform register](GUNS.md) | [First-slice art brief](ARMORY_ART_REGISTER.md#first-slice)

Compatibility here is a game rule, not physical interchangeability. The
`plat_*` and `att_*` identifiers are documentation keys, not loot or save IDs.

## Field kits

**Active expedition only.** Open **I** and
right-click the owned weapon to equip it. Reopen its actions when not
reloading for **Cycle optic** and **Mount light** or **Remove light** where supported. These
removable options are built into the model's field kit. They do not require
attachment drops, consume inventory cells or create parts to sell or store.

| [Field model](GUNS.md#current-expedition) | Optic choices in cycle order | Field light | Distinct fits |
|---|---|---|---:|
| Service Pistol | None (fixed) | Not supported | 1 |
| Survey Rifle | None, Reflex, Scope | Independent mount / remove | 6 |
| Pipe Shotgun | None, Reflex | Independent mount / remove | 4 |
| Sawed-Off | None (fixed) | Mount / remove only | 2 |

With the pack closed, **K** cycles the active model's compatible optics,
including back to None. Only one optic can be visible. **F** fits or removes
the light without changing that optic. **G** controls power to the existing
handheld beam. A fitted light boosts that beam when on; it is not a second
beam or an independent power switch. Check that cycling optics preserves
the mount, and that switching to the pistol removes the boost, not the
handheld control. No new damage bonus or ballistic simulation is implied.

**Integration contract:** Keep the existing [Firearm(run)](../../scripts/expedition_firearm.py)
instance. Read `item_id` and `name` for the active model, `optics` for the
compatible tuple, `optic` for the current string (including `"None"`) and
`light` for the mounted boolean. `equip(item_id)`, `cycle_optic()` and
`toggle_light()` return user messages. Refresh from state, not from message
text. Keep one fit per model across switches during a deployment, not one
per copy, pack cell or mount. Do not carry it into a new deployment, the
practice loan or **U**.

### Field checks in PIE

The [recorded drill](GUNS.md#pie-evidence) sampled these combinations, not
every permutation in the matrix. The [field views](EXPEDITION_GALLERY.md#field-weapons)
are from `Saved/GunReview-0_3whso0/`. In the 1280 x 720 editor frame the
complete inspector fits beside the pack, including the optic and light states.

| Model | Observed fit and scripted check |
|---|---|
| Survey Rifle | `FITTINGS` shows Reflex and light fitted through pack actions. `REFLEX` has an open window; `DISPLAYCARBINE_ADS` shows the round scope instead. The drill checked Reflex was hidden, live field of view narrowed, and Scope plus light returned on reselect without reloading the rifle. |
| Pipe Shotgun | `PIPESHOTGUN` shows Iron and no mount fitted. `PIPESHOTGUN_ADS` shows Reflex and Fitted. The active components included the light. |
| Sawed-Off | The optic request was rejected. `SAWEDOFF_ADS` retains the open iron sights and shows Fitted, with no optic action. The active components included the light. |

**Power is separate.** The drill checked that **G** raised the fitted rifle's
beam intensity above the handheld baseline, then switched it off before
the range views. **F Fitted** alongside **G Light OFF** is consistent.
These images do not compare beam spill or establish physical mouse input.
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
- **F** independently shows or hides the field-light mesh. This does not switch on a gameplay light.

To review, open **U** outside an active expedition, select no optic and light
off, then inspect all three optic states with the light off and on. Rotate with
**Left/Right**. Across the six views, check that every visible piece turns with
the base and that the previous optic disappears. **U** closes the display.
These are checks to run, not test results. Sources: [inspection logic](../../Content/Python/ld_inspect.py)
and [display meshes](../../scripts/model_display_carbine.py).

## Visual matrix

Look up the exact [platform ID](GUNS.md). **F** = approved field-kit option
(not a test result); **D** = inspection display only; **P** = proposed art
pairing only; **-** = no such option. The Service Pistol row covers both
field and loan. Proposed studies do not add equipment, controls or stats.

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
