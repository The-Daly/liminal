# Expedition | Field kit and controls

The Windows launchers run **Selected Viewport** in Unreal Editor 5.7 on
`LD_ServiceHalls_Expedition`. This is a local PIE prototype, not a packaged build.
Use [the launchers](../../README.md) for separate M.E.G., B.N.T.G. and Clippers saves.

## Play the loop

1. Press **M** to read the optional [Anchor order](../design/CONVERGENCE.md).
   Find the described site on the top floor, face the beacon and press **F**.
   B.N.T.G. must calibrate after installation. Walk back to the station for
   one locker payment per UTC day. No compass or beacon gate blocks travel.
2. **Shift** sprints. In the offices and Service Halls, hold **Q** to lean
   left or **E** to lean right. Release to centre. Sprinting cancels lean.
   Press **F** to interact, including at the station gate and Receiving cache.
   For a ladder, face the rungs within two metres and **hold F** until the
   climb finishes. Releasing early cancels it.
3. Away from a terminal press **I** for the pack. At the locker or Turnstile,
   **I** opens that terminal instead. A pack view does not freeze the raid.
4. Drag and release or click to pick up and click again to place. Alternatively,
   move with arrows and use **E** to pick up, then **E** again to place.
   **R** rotates the held footprint.
   Green means valid, red means blocked. **Q** cancels. Single cells swap;
   the eight utility pockets take one-cell items only. Long guns can swap
   between mounts or replace a mounted gun if the old one fits the vacated space.
5. Right-click or **Enter** opens actions for the selected stack. Inspect,
   drink, unpack, equip/remove a padded vest, equip/load/unload a gun, change fittings,
   move a gun between mounts and grid, or discard one where allowed.
   A discarded item is lost. Issued kit is protected. Look at the inspection
   rail for quantity, size, mass and value.
6. Extract before ending the run. **Escape** or **Backspace** backs out of the
   current action before opening the field menu. An unsafe exit requires
   confirmation, with Cancel selected first. A confirmed abandonment loses
   carried gear, not the personal locker. There is no online sleeping body or
   offline simulation. The editor Stop button is not an in-game sign-out.

## Drink and refill

Open the pack with **I** away from terminals. Right-click Almond Water and
choose **Drink**, or drag it onto the **operator portrait**. Either action
uses one bottle to restore sanity and leaves an empty bottle in the pack.
Full sanity consumes nothing. The portrait is an action target, not storage.

Carry the empty bottle back to the **hub cooler** (field station, **-3.59,
-70.58** metres). Face the dispenser and press **F** to refill one bottle.
Keep room for a separate 1 x 2 stack when splitting bottles and enough
weight capacity for the water. A refused exchange leaves the bottle unchanged.

**Optional Level 37:** In the separate `L37_Sublimity` PIE visit, stand in
the water on a wet surface and press **F**. A dry ledge beside the water
does not count. The [Poolrooms adapter](../../Content/Python/ld_pool_refill.py)
uses the existing station profile, not a separate visit inventory. Return to
the station first and end the expedition PIE session before using this option.
The hub cooler works without a Level 37 visit.

## Size rules

A stack, not an individual round, occupies a rectangle. Dimensions are gameplay
approximations of packed size, not measurements of a mesh. Width comes first.

| Item | Cells | Notes |
| --- | --- | --- |
| Loose 9mm, rifle rounds or shells, tickets, small parts | 1 x 1 | Fits the utility strip |
| Almond Water, empty bottle, flashlight, scanner, crowbar | 1 x 2 | Turn sideways to fill two adjacent cells |
| Camcorder, salvage kit | 2 x 1 | Can turn upright |
| Small 9mm carton | 2 x 2 | Unpack for 12 rounds |
| 9mm transit case | 3 x 2 | Unpack for 24 rounds |
| Padded vest | 2 x 2 | Equipping changes protection, not ownership |
| Service Pistol | 3 x 2 | Sidearm, not a long gun |
| Sawed-Off | 4 x 1 | Short shotgun; fits across half a row |
| Pipe Shotgun | 6 x 1 | Can stand vertically inside the pack |
| Survey Rifle | 8 x 2 | Full width; vertical in packs with at least eight rows |

## Field weapons

The Turnstile stocks all four [usable guns](../design/GUNS.md#current-expedition).
Sling and Back are storage positions. In Level 0 offices or Service Halls, right-click a
carried gun and choose **Equip**, or close the pack and press **1** Survey
Rifle, **2** Pipe Shotgun, **3** Sawed-Off, **4** Service Pistol. **L** loads
matching loose ammo, hold **RMB** to aim, click **LMB** to fire once.
Right-click a carried part for **Mount** or **Remove**. **K** cycles available
optics. **X** installs or removes a carried Field Light; **G** switches the
beam on/off. In Level 0 it needs a mount. The station and room block gun use.

The active magazine reserves a subset of the pack's rounds. Changing models
releases the reservation and cancels reloads. Only firing debits the pack.
Office shots save immediately. Fittings follow the model, not each physical
copy. Each reserves one carried 1 x 1 part, including its weight. Storing
the last part or gun releases the reservation. Extraction saves valid fits;
death clears carried gear. A failed save must not spend ammunition or parts.
The range loan uses a separate magazine. The **U** preview grants no gear.

- `scripts/expedition_firearm.py`: control gate, magazine and shooting.
- `scripts/field_attachments.py`: compatibility, exclusive reservations and save reconciliation.
- `scripts/expedition_run.py`: the stocked office sites, trades and atomic save boundary.
- `scripts/expedition_viewmodel.py` and `scripts/long_gun_view.py`: input mapping, shot patterns and poses.
- `Content/Python/ld_long_gun_view.py`: first-person meshes, independent of the saved map.
- `Content/Python/ld_expedition_combat.py`: input, reload motion, ADS, sound and hit resolution. All rays trace before the first target changes state.

## Field packs

Every faction starts with an 8 x 6 bag, eight single-cell pockets, two
long-gun mounts and four shortcuts. Sling and Back automatically take the
first two long guns. The third Survey Rifle uses 16 cells, leaving 32 cells
plus pockets before other supplies. Drags between pack and mounts do not
change weight. Drag a supply to a shortcut or pick it up and press **1-4**.
Press that number again in the pack to open its actions. Right-click the
shortcut to clear it. Light, vest and pistol tiles reference carried stacks;
they are not extra capacity. The live portrait uses the saved roster model,
not a socketed representation of every item. No insured or nested bags.

The three lower Level 0 annexes each have one Survey Rifle in a supply
claim. From top to bottom their XY targets (metres) are **(-50.92, -289.76)**,
**(-198, -435)** and **(-342, -579)**. Search once per deployment cycle.
Each rifle case includes six rounds. Find a Pipe Shotgun and three shells
at **(-62.15, -426.76)** on depth 2, a Sawed-Off and four shells at **(-198, -579)**
on depth 3. There is also a rare security locker roll in Level 1 Utilities.

The Field Light is at **(-337.50, -570.59)** on depth 2. The Reflex Sight is at
**(-491, -426.57)** and the trunk's Survey Scope at **(-336, -717.88)** on depth 3.
These are metres, not Unreal centimetres. See the [depth budget](../design/LEVEL_ZERO_LOOT.md).

The outpost doorway is at **(-383.45, -251.08)** on depth 3. Look down to take
loose items. **Drop stack** is recoverable. **Discard one** is destructive.
The field controller reserves fitted parts, equipped weapons, loaded ammunition
and issued gear. Office drops survive a local reload until deployment; raid drops
are not safe storage and disappear on extraction, death or an interrupted run.

Rebuild with Blender Python from the repo root: run the `model_*.py` modules
for office_imprint, office_spill, office_overlap, locker_phases, loot_arrangements,
living_ingress, absorbed_car, street_ingress, crash_trunk, abandoned_outpost and
ground_loot. Import with the legacy static FBX importer in UE 5.7: run
`unreal_office_traces.py`, `unreal_ingress_assets.py`, then `unreal_outpost_assets.py`
after the normal expedition materials exist. The dressing lives in the play world.
See the [character pilot](CHARACTER_PIPELINE.md) before replacing any shared rig.

At the Level 1 Turnstile: **I**, **R** (Packs), **J/K** (select), **E**
(buy and fit). Spend carried Movie Tickets. You may skip tiers but not buy
a downgrade. The replacement bag stays worn through extraction and deposit.
Death or abandonment restores the faction starter. The three existing bag
renders represent the faction families; the tiers do not have unique meshes.

| M.E.G. | B.N.T.G. | Clippers | Cells | Comfort / limit (kg) | Tickets |
| --- | --- | --- | ---: | ---: | ---: |
| Military rucksack | Standard backpack | Small sack pack | 48 | 25 / 40 | Issued |
| Relay Satchel | Parcel Runner | Patchwork Sling | 56 | 28 / 45 | 20 |
| Transect Rig | Ledger Roll | Cutaway Sack | 64 | 31 / 50 | 45 |
| Beacon Frame | Porter Frame | Latchkey Roll | 72 | 35 / 55 | 80 |
| Surveyor Mk IV | Exchange Pannier | Threadbare Mule | 80 | 40 / 60 | 125 |
| Outpost Hauler | Freight Harness | Hideaway Harness | 88 | 45 / 70 | 190 |
| Atlas Expedition | Longshore Carrier | Wayward House | 96 | 50 / 80 | 280 |

Walk and sprint speed fall linearly from 100% at comfort to 60% at the
hard limit. Further weight is refused. The seed's 58 starter slots are an
upper bound, not 58 interchangeable spaces. See `scripts/starter_packs.py`
for the faction offers and movement curve. [PIE comparison](../design/EXPEDITION_GALLERY.md#current-field-kit).

## Changing an item

- Add or edit the item in `data/seed/items.seed.json`. Keep the ID identical in
  the trader, recipes, saves, art and `scripts/pack_layout.py:FOOTPRINTS`.
  Set an explicit rectangle for bulky items; the legacy default is one cell.
- `scripts/inventory_model.py` owns counts and mass. `PackLayout` assigns
  one local ID to each stack, fills a cell matrix and keeps the top-left
  anchor. Never award loot by writing cells. `can_pack` checks carried
  geometry before granting items. Compact only when needed to fit new stock.
- `scripts/expedition_run.py` owns transactions. Unpacking stages removal
  and replacement together; capacity failure keeps the sealed box.
  `pack_positions` stores committed placements, not another inventory.
  Invalid layouts are rebuilt from owned items. A drag is never saved.
- Use `scripts/expedition_panel.py` for actions and `scripts/pack_pointer.py`
  for pointer input. Both keyboard and pointer use the same placement rules.
  `Content/Python/ld_pack_view.py` draws the pack. `ld_kit_portrait.py`
  manages the capture and releases it when the panel closes.
- `scripts/model_pack_studies.py` builds the Blender studies.
  Run `py -3.13 -B scripts/model_pack_studies.py` with Blender Python
  available in Saved/ModelTools. In an editor with PIE stopped,
  `scripts/unreal_pack_studies.py` imports the rendered icons under
  `/Game/Expedition/PackIcons`. Use the item ID as the texture name.
  Model sources and renders in Saved are local build outputs.

## Settings and testing

**F9** opens [player preferences](PLAYER_PREFERENCES.md). **F10** opens
[PC controls](PC_SETTINGS.md). See [input bindings](INPUT_BINDINGS.md)
for overrides and the editor Stop chord. Local profile and preference files
are under `Saved/ServiceHalls`. Do not commit saves or test profiles.

Close Unreal and run both [verification commands](../testing/V0_1_SMOKE_TEST.md#repeatable-verification).
The rendered tool drill builds a sample kit in a disposable profile. It checks
a full-width gun, both sealed boxes, water, loose ammo, pouch transfer, unpacking
and a guarded exit. It does not grant items to a normal profile. For a manual
test, also drag a bottle across the right edge, onto occupied cells, into the
pouch and onto two empty cells. Reopen the pack and verify only the valid
drop persisted. Compare the [PIE captures](../design/EXPEDITION_GALLERY.md#first-person).
