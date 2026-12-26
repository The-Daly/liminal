# Service Pistol | Art and handling vocabulary

Scope: the original Liminal Dominion service sidearm in the Level 1 editor expedition. This is a game asset breakdown, not a parts catalog. [V0.1 scope](MVP_SCOPE_LOCK.md) excludes full weapon attachments. No real firearm specifications or compatibility are implied.

## What the player sees

| Asset or action | Implemented in the expedition |
|---|---|
| SM_LD_ServicePistol | Weathered exterior shell, contoured grip, crown, raised front marker, paired rear references and stamped rear badge. One static prop. No internal mechanism or detachable parts. |
| SM_LD_FieldGlove | Wrapped fingers, padded knuckles, seams, work jacket cuff and field watch. Separate static mesh on the same camera pivot. |
| Point firing | Left click with a loaded pistol. The player sees a center cross. Each rising edge spends one carried Crude 9mm round. |
| Aim down sights (ADS) | Hold right mouse. The pose eases onto the front sight over 0.24 s; the cross disappears when aligned. Release to return. Same FOV and center trace in both poses. No accuracy bonus. |
| Reload | L lowers the viewmodel for a one-second reload. Eight-round magazine. Loaded rounds are a subset of inventory. R is reserved for Stable extraction guidance. |
| Vertical and horizontal recoil | The prop kicks upward with a small lateral rotation, then settles. This is presentation, not accumulating aim displacement. The trace follows the camera. |
| Impact | The first visible blocking surface stops a shot. A plate drops temporarily. A Stalker hit interrupts pursuit for 1.5 s without stacking. Crew take no damage. |

See [seeded weapons](../../data/seed/weapons.seed.json), [firearm state](../../scripts/expedition_firearm.py), [camera pose](../../scripts/expedition_viewmodel.py) and [PIE input and traces](../../Content/Python/ld_expedition_combat.py). Practice equipment is isolated from the economy and does not roll field noise responses.

## Design vocabulary, not implemented systems

- **Ergonomics:** describe handling through ADS time, sight sway and arm stamina drain. Only the fixed ADS transition exists. Distinguish movement of the sight from mechanical spread.
- **MOA (minute of angle):** angular dispersion of the weapon, not recoil or sway. No randomized dispersion in this build.
- **Muzzle velocity:** projectile speed at launch, relevant to travel time and drop. **Zeroing:** chosen sight alignment distance relative to a projectile trajectory. The current trace is instantaneous, with neither a projectile trajectory nor adjustable zero.
- **Durability and overheating:** separate persistent condition from temporary heat. The seeded durability value does not degrade in PIE. No malfunction thresholds or malfunction clearing are active.
- **Armor penetration versus flesh damage:** distinguish the protection check from the unarmored effect when comparing ammunition. Current hits use stagger, not armor or tissue simulation. A vest is cargo, not active protection.
- **Meta builds:** a dominant combination observed in playtests, not an item rarity. Compare player choices, handling, acquisition cost and hard-loss risk before making balance claims.

## Modular vocabulary

| Category | Meaning for future game definitions |
|---|---|
| Vital Parts | A platform-specific set of required slots, such as a receiver, barrel, grip or, where applicable, gas block. Never assume a universal list. |
| Functional Mods | Gameplay-affecting equipment such as muzzle brakes, suppressors, stocks, handguards and foregrips. |
| Gear Mods | Optics, including low-power variable optics (LPVOs), tactical lasers and flashlights. |

Use explicit mounting-interface tags (Picatinny, M-LOK, KeyMod, Dovetail) only when the game defines a corresponding host and accessory. Do not infer compatibility from visual proximity. The current pistol declares no mod slots. Its modeled sights, badge and grip are fixed art, not unlockable inventory items.
