# Attachments | Visual compatibility

[Platform register](GUNS.md) | [First-slice art brief](ARMORY_ART_REGISTER.md#first-slice)

**Compatibility here means which optional mesh to show in a game art review.**
It says nothing about physical interchangeability. The IDs below are stable
documentation keys; runtime actor names are listed separately.

## Display pieces

| Attachment ID | Display mesh | Actor tag | Review cue |
|---|---|---|---|
| `att_reflex` | `SM_LD_Reflex` | `LD_Inspect_Reflex` | Open window and hood against light and dark backgrounds |
| `att_scope` | `SM_LD_Scope` | `LD_Inspect_Scope` | Longer outline and restrained glass reflection |
| `att_field_light` | `SM_LD_FieldLight` | `LD_Inspect_FieldLight` | Side housing visible in three-quarter view |

Only `plat_m4a1` currently has these three visual options. Its base mesh is
`SM_LD_DisplayCarbine` (`LD_Inspect_DisplayCarbine`). There are **two controls**:

- **J/K** cycles one optic choice: none, reflex or scope. Never show both optics.
- **F** independently shows or hides the field-light mesh. This does not switch on a gameplay light.

To review, open **U** outside an active expedition, select no optic and light
off, then inspect all three optic states with the light off and on. Rotate with
**Left/Right**. Across the six views, check that every visible piece turns with
the base and that the previous optic disappears. **U** closes the display.
These are checks to run, not test results. Sources: [inspection logic](../../Content/Python/ld_inspect.py)
and [display meshes](../../scripts/model_display_carbine.py).

## Visual matrix

Look up the exact [platform ID](GUNS.md). **D** = implemented display option;
**P** = proposed art pairing only; **-** = not included in this art brief.
A row of dashes calls for a bare study only. The Service Pistol row covers both
field and loan contexts; neither inherits the carbine display. Planned pairings
apply the same one-optic rule. They do not add controls, inventory items or stats.

| Platform ID | `att_reflex` | `att_scope` | `att_field_light` |
|---|:---:|:---:|:---:|
| `plat_m4a1` | D | D | D |
| `plat_service_pistol` | - | - | - |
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
