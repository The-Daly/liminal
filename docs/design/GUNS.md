# Guns | Platform register

[Visual compatibility matrix](ATTACHMENTS.md#visual-matrix) | [Art briefs](ARMORY_ART_REGISTER.md) | [Service Pistol presentation](WEAPON_PRESENTATION.md)

Use `plat_*` keys to track art, screenshots and review notes. They are stable
documentation IDs, not inventory IDs, save keys or promises of playable weapons.
The reference names identify the requested studies. Design original silhouettes,
materials and markings rather than copying another game's assets.

## Current expedition

| Platform ID | Presentation | What the player gets |
|---|---|---|
| `plat_m4a1` | Display Carbine, an original M4A1-inspired visual | Outside an active expedition, **U** opens inspection. Rotate with **Left/Right**. The [three visual pieces](ATTACHMENTS.md#display-pieces) change the preview only. No weapon enters the pack. |
| `plat_service_pistol` | Service Pistol, field gameplay | On deployment the playable pistol uses carried item `weapon_service_pistol` and weapon record `weapon_service_pistol_v0`. The inspection choices do not apply. |
| `plat_service_pistol` | Service Pistol, practice loan | The range offers the same platform using a separate practice inventory. Leaving the range or ending the run clears the loan. It does not become field gear. |
| `plat_survey_rifle` | Survey Rifle, 8 x 2 | Lower Level 0 survey cases, Level 1 security locker roll or trader cargo. A render based on the display prop, not a second working field gun. |
| `plat_pipe_shotgun` | Pipe Shotgun, 6 x 1 | Crate loot. Rotates into a full column. Inventory only. |
| `plat_sawed_off` | Sawed-Off, 4 x 1 | Trader cargo with its own short silhouette. Inventory only. |

Outside a raid use **U**, hold right mouse to zoom and press **L** to
[lower](PLAYER_MAGAZINE_OUT.png) or [reseat](PLAYER_MAGAZINE.png) the
Blender-built magazine. In the pack, the owned Service Pistol's load and
unload actions work on a subset of the existing loose rounds, not a second
ammo stack. [Loaded pistol](PLAYER_LOADED_CHECK.png).

The loan is a second context, not another platform. The display is not a field
loadout. See [inspection](../../Content/Python/ld_inspect.py), [weapon records](../../data/seed/weapons.seed.json),
[practice inventory](../../scripts/expedition_firearm.py) and [loan return](../../Content/Python/ld_expedition_combat.py).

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
