# Expedition | Field kit and controls

The Windows launchers run **Selected Viewport** in Unreal Editor 5.7 on
`LD_ServiceHalls_Expedition`. This is a local PIE prototype, not a packaged build.
Use [the launchers](../../README.md) for separate M.E.G., B.N.T.G. and Clippers saves.

## Play the loop

1. Press **M** to read the optional [Anchor order](../design/CONVERGENCE.md).
   Find the described site on the top floor, face the beacon and use **E**.
   B.N.T.G. must calibrate after installation. Walk back to the station for
   one locker payment per UTC day. No compass or beacon gate blocks travel.
2. **Shift** sprints. Face a ladder within two metres and **hold E** to climb.
   At the station, **E** at the gate enters Level 1. Loot at Receiving.
3. Away from a terminal press **I** for the pack. At the locker or Turnstile,
   **I** opens that terminal instead. A pack view does not freeze the raid.
4. Drag and release or click to pick up and click again to place. Alternatively,
   move with arrows and use **E** twice. **R** rotates the held footprint.
   Green means valid, red means blocked. **Q** cancels. Only single cells swap.
   The eight small utility slots take one-cell items only.
5. Right-click or **Enter** opens actions for the selected stack. Inspect,
   drink, unpack, equip/remove a padded vest or discard one where allowed.
   A discarded item is lost. Issued kit is protected. Look at the inspection
   rail for quantity, size, mass and value.
6. Extract before ending the run. **Escape** or **Backspace** backs out of the
   current action before opening the field menu. An unsafe exit requires
   confirmation, with Cancel selected first. A confirmed abandonment loses
   carried gear, not the personal locker. There is no online sleeping body or
   offline simulation. The editor Stop button is not an in-game sign-out.

## Size rules

A stack, not an individual round, occupies a rectangle. Dimensions are gameplay
approximations of packed size, not measurements of a mesh. Width comes first.

| Item | Cells | Notes |
| --- | --- | --- |
| Loose 9mm or shells, tickets, small parts | 1 x 1 | Fits the utility strip |
| Almond Water, flashlight, scanner, crowbar | 1 x 2 | Turn sideways to fill two adjacent cells |
| Camcorder, salvage kit | 2 x 1 | Can turn upright |
| Small 9mm carton | 2 x 2 | Unpack for 12 rounds |
| 9mm transit case | 3 x 2 | Unpack for 24 rounds |
| Padded vest | 2 x 2 | Equipping changes protection, not ownership |
| Service Pistol | 3 x 2 | Sidearm, not a long gun |
| Sawed-Off | 4 x 1 | Short shotgun; fits across half a row |
| Pipe Shotgun | 6 x 1 | Can stand vertically inside the pack |
| Survey Rifle | 8 x 2 | Full width with magazine; too long to stand vertically |

The Turnstile stocks the Survey Rifle and Sawed-Off as recoverable cargo.
The Pipe Shotgun is rare crate loot. The pistol is the usable field weapon;
the three larger silhouettes do not grant new combat actions.

The current kit has an 8 x 6 backpack and a separate 8 x 1 utility strip.
The existing carried stack and weight limits still apply. This is not a
recursive bag system. The operator portrait renders a faction model and the
equipment list reports the loadout. Not all items have socketed 3D models.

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
