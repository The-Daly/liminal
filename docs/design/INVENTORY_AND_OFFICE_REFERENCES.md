# Inventory and office references

The 14 user-supplied images in `Saved/Reference` are private direction, not game assets. Numbers follow the supplied sequence; IDs are filename prefixes after `codex-clipboard-`. These notes describe what to borrow as an idea, not a layout to trace. Use original art, typography, spaces and copy. See the [Overwatch decisions](LIMINALITY_REVIEW.md#player-captures) for what was actually pictured.

## Inventory

| Image | Useful cue | Application to the field kit |
|---|---|---|
| 1 / `11d40fff` | Operator, carried grid and inspection share one view. | Keep equipment identity visible when the selection changes. Inspection follows the selected item, not the bag. |
| 2 / `5e53cd6d` | A long object and a small supply visibly occupy different areas. | Draw one object across its footprint, one quantity, one owner. Distinguish carried gear from the accessible container. No remote stash. |
| 3 / `561430d8` | Irregular gaps make remaining space easy to judge. | Retain the visible grid under a held footprint. Discard ornate borders, jewel colors and fantasy rarity effects. |
| 4 / `d69e3207` | The operator separates nearby items from worn equipment. | Keep the source and destination named during a transfer. An empty space is not an unequipped body slot. |
| 5 / `736c88ba` | A small strip of parts sits with its parent item. | Group only supported parts together. Keep previews behind the text, not across it. A display model does not grant a usable weapon. |
| 6 / `8a2572ba` | Sparse sections, large inspection image and short input hint. | Give the selected item room. Use pale text on charcoal and one amber focus cue, not torn edges, glass effects or copied imagery. |

### Spatial pack and Escape

**Source layout, not a rendered verdict.** The [captured pack](PLAYER_INVENTORY.png) is a 4 x 3 baseline. The [spatial model](../../scripts/pack_layout.py#L44) has an **8 x 6 pack** (cells 0-47) and a separate **8 x 1 pouch** (48-55) for 1 x 1 footprints only. Both share **12 carried stacks total**. Show the section break and distinguish occupied area from quantity and kg. The pouch is neither extra capacity nor protection on death. Saved positions do not grant items. Follow the [inventory model](../../scripts/inventory_model.py) and [loss rules](GAME_VOCABULARY.md#run-and-survival).

**Footprint check (width x height):** Loose rounds 1 x 1; water and scanner 1 x 2; 12-round carton 2 x 2; Service Pistol and 24-round case 3 x 2; pipe shotgun 8 x 1. The shotgun needs an entire pack row. Show a blocked preview for 1 x 8 without drawing outside the pack. Label rounds per box separately from the number of boxes.

- **Move:** Select any occupied part of an item. Show the whole proposed footprint and its origin. Distinguish valid, conflicting and off-grid drops with a contour or symbol as well as color. An invalid drop must not wrap, overwrite a neighbor or lose a stack.
- **Boundary example:** In an otherwise clear last pack row, a vertical 1 x 2 scanner cannot start at cell 46. Rotated to 2 x 1 it fits 46-47, but never 47-48. Neither orientation belongs in the pouch. Keep the held scanner in the preview even when hovering a different item.
- **Back out:** Give Escape one effect per press. Cancel a held move before dismissing its panel. From play, open a menu with a clear return to play. Never treat Escape as confirmation, extraction, banking or an immediate quit. Explain consequences before a destructive exit and default to staying.
- **Verify:** Try the last row and column, a full pack with only separated holes, and a rejected move with both mouse and keyboard. Compare contents, positions, kg and Movie Tickets after cancellation and reload. Check that opening, dismissing and resuming do not also buy, fire, drink, deploy or leave the editor session. Do not imply the world pauses or the player is protected without a separate test.

## Office variations

The [primary office and enclosed court](LEVEL_ZERO_REFERENCE.md) establish the baseline. Vary one spatial property at a time and leave stretches of ordinary empty carpet between exceptions. These are not eight required rooms or a sequence of objectives.

| Image | Spatial cue | Limit |
|---|---|---|
| 7 / `f8d12e18` | Long receding fluorescent banks, deep margins and carpet tracks. | Keep the lens glow local. Avoid a permanent camera cant, heavy vignette or scripted silhouette. |
| 8 / `e79845d7` | A low capped partition opens a second sightline beside a deep return. | Let a player see across without turning the divider into a staffed counter. |
| 9 / `1923984f` | Soft carpet rises contrast with hard, stepped ceiling planes. | Keep any experiment off the mandatory line. Never round off a real shaft lip or conceal collision. |
| 10 / `0fb319c9` | A lone seat gives way to empty corners and a dark opening across the examples. | Use subtraction, not a compulsory transformation sequence or a new exit. |
| 11 / `c5af691a` | Misplaced chairs interrupt a narrow office before a patch of domestic warmth. | Keep the existing isolated chair anomaly; no repeated furniture trail or furnished house reveal. |
| 12 / `dd0ed830` | Split stairs and a short timber cap lead past one warm lamp toward darkness. | Keep the step edges readable. Borrow the contrast, not a second safe room. |
| 13 / `ef280fe7` | An ordinary beam, exposed conduit and small radiator establish office scale. | Use service details sparingly. Leave most partitions unmarked and the floor open. |
| 14 / `e7127090` | A high ledge overlooks a lower bay under a row of dark recesses. | Separate decorative depth from traversable edges. An overlook must not expose a fall landing. |

**Exposure comparison:** Start with 8 and 13 for ordinary midtones. Compare 7 for darker returns and 14 for restrained bloom. Keep cream distinct from mustard, visible grid between lenses, carpet nap in the light and a grounded shadow under props. Retain the last gallery return instead of a white exit-shaped patch. Compare matched cameras before walking both ways with normal exposure; inspect dark-to-light transitions and listen separately.
