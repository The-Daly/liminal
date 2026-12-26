# Level 1 | Containers and industrial finishes

**Service Halls, bdf1cce.** Make a searchable box recognizable from the next bay by its lid and straps. Let grain, touch wear and labels tell the rest up close.

## References, not game rules

- [Wikidot Level 1, Praetor3005 and DivineAtlas](https://backrooms-wiki.wikidot.com/level-1): plain wooden crates sit on shelving or concrete. Collectors add sorting marks. Contents range from canned food and Almond Water to lights, tools and yarn. A clean label over old timber suggests recent handling.
- [Archived Level 1, etoisle](https://backrooms-wiki.wikidot.com/archived:level-1): condensation and exposed reinforcement accompany batteries, tarps, medical supplies and odd scraps. Use damp contact marks, not a universal wet finish. This is an earlier account, not a second loot table.
- [Desolation, scutoid studios](https://backrooms-wiki.wikidot.com/desolation-backrooms-guide) calls Level 1 Concrete Lots. Objects deteriorate across that canon: photos fade and print becomes unreadable. Apply that idea only to obsolete paperwork, never navigation.
- [Liminal Archives: The Sub-Basement](https://liminal-archives.wikidot.com/the-sub-basement) places work gloves, protective gear and occasional tools in machinery lockers. This is a separate industrial setting, **not** its name for Level 1.

## Proposed finish pass

Preserve the [existing silhouettes and colors](../../scripts/expedition_scene.py). Hex values are proposed sRGB swatches, not linear UE multipliers. Roughness values are target surface responses.

| Prop | Finish and wear |
|---|---|
| Stores cabinet / Utilities security locker | Faded blue enamel `#426678`, roughness 0.50. Keep twin doors, dark vents and ochre pulls. Rub the latch smooth; let rust descend from hinge screws. Keep the field station's personal locker teal with white tags. |
| [Lost Parcel Bay](../../scripts/expedition_wings.py) cargo | Dry timber `#937556`, 0.78. Run grain lengthwise on each brace. Darken skid feet, scuff corners, offset one paper inventory slip. Use crossed shipping bands, no glowing lid. |
| Searchable supply box | Olive `#505D42`, 0.62; ochre lid `#D59B36`, 0.48. Keep parallel dark straps and amber tab. Chip the forward lip, leave the top readable. The [seeded B.N.T.G. crate](../../data/seed/containers.seed.json) needs a crowbar; [ordinary caches](../../scripts/expedition_run.py) do not. |
| Industrial detail | Graphite `#394349`, oxide `#87452E`. Dust horizontal ledges. Put oil at sorter bearings and mineral trails below Sump joints. Keep [mint route strips and amber arrows](../testing/V0_1_SMOKE_TEST.md) clean. |

## Candidate PBR sources

Poly Haven lists **1K JPG Diffuse, Rough and Normal (DX)** on each page. Widths below are starting repeats. Listings checked only; no downloads or seam tests.

| Source / author | Use |
|---|---|
| [Wooden Planks](https://polyhaven.com/a/wooden_planks) / Charlotte Baglioni, Dario Barresi | 200 cm; flat freight faces with board seams. |
| [Plywood](https://polyhaven.com/a/plywood) / Rob Tuytel | 50 cm; continuous grain where modeled boards already define seams. |
| [Blue Metal Plate](https://polyhaven.com/a/blue_metal_plate) / Rob Tuytel | 250 cm; worn painted steel doors. Keep scanned seams off handles. |
| [Green Metal Rust](https://polyhaven.com/a/green_metal_rust) / Rob Tuytel | 100 cm; chipped machine covers. Avoid repeating fastener stains. |

**UE 5.7 fit:** [Media builder](../../scripts/unreal_expedition_media.py) expects `Saved/LevelSurfaces/{id}_{kind}_1k.jpg` with `diff` (sRGB), `rough` and `nor_dx` (linear). `FINISH[key]` holds source ID, repeat cm, linear tint and roughness multiplier. Shared `metal` currently projects concrete. Use separate prop keys, not a global swap. Use [local UVs for moving lids](https://dev.epicgames.com/documentation/en-us/unreal-engine/texturing-material-functions-in-unreal-engine). The builder has no metallic input wired; a future [metallic mask](https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine) should isolate bare steel (1) from paint and wood (0).

**Rights:** [Poly Haven assets](https://polyhaven.com/license) are [CC0](https://creativecommons.org/publicdomain/zero/1.0/), including commercial reuse without required credit. Record creator, URL, license and edits. Site content is separate. Treat lore as reference only: [Backrooms Wiki](https://backrooms-wiki.wikidot.com/licensing-guide) defaults to [BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), the linked Liminal Archives page to [BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Do not copy prose, art or insignia. Any later adaptation needs a per-work rights check, credit, source and license links, change notice and applicable ShareAlike terms.
