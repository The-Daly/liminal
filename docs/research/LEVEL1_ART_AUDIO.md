# Level 1 | Service Halls art and audio

## In this build

The checked-in assets under `Content/Expedition` are ready to use. They are not copies of another game's assets. The reference survey below is separate from this manifest.

- **Textures:** [Concrete Floor 02](https://polyhaven.com/a/concrete_floor_02), [Concrete Wall 007](https://polyhaven.com/a/concrete_wall_007), [Painted Concrete 02](https://polyhaven.com/a/painted_concrete_02) from Poly Haven under [CC0](https://polyhaven.com/license). Each uses a 1K diffuse, roughness and DirectX normal map. Nine world-aligned finishes share these textures, including painted trim and a lower-roughness floor. World-space projection is for static surfaces, not the moving pistol.
- **Lighting:** paired tubes, occasional failed tubes, local pools of light, height haze and a map-only unbound post-process volume. Bloom intensity 1.48, threshold 0.58. No global renderer changes. Review readability in the [smoke checklist](../testing/V0_1_SMOKE_TEST.md#training-and-field-fire).
- **Audio:** nine original nonmusical effects synthesized by [expedition_sfx.py](../../scripts/expedition_sfx.py), 44.1 kHz mono. Only hum loops. Steps follow distance walked. Flicker ducks the hum locally; a cry signals strike windup. Gunshot, dry click, reload, impact and distant response cues use 2D playback. No downloaded audio or music is included. Gameplay testing checks mixer state, not perceived loudness.

### Rebuilding media

Ordinary map rebuilds need no source files or network. If creating missing assets from source, generate the WAVs with `py -3 scripts/expedition_sfx.py Saved/LevelSounds`. For each source ID above, place the three original JPGs in `Saved/LevelSurfaces` using `{id}_{kind}_1k.jpg` where kind is `diff`, `rough` or `nor_dx`. Poly Haven source path: `https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/{id}/{id}_{kind}_1k.jpg`.

With PIE stopped, use UE 5.7 **Tools > Execute Python Script** and run [unreal_expedition_media.py](../../scripts/unreal_expedition_media.py) in the full editor, not the headless Python commandlet (texture import needs Slate). It reuses existing texture and wave packages and rewrites the generated materials. Use the editor's Reimport action for changed source files. Confirm `LD: MEDIA READY`, then [rebuild geometry](../testing/V0_1_SMOKE_TEST.md#rebuild-only-after-editing-geometry) only if needed.

## Public references only

- [Level 0](https://backrooms-wiki.wikidot.com/level-0): yellow wallpaper, soaked carpet and an oppressive fluorescent buzz. Avoid making that the default palette or soundtrack for Level 1.
- [Level 1](https://backrooms-wiki.wikidot.com/level-1): parking structure scale, warehouse bays, worn concrete pillars, dimmer white service passages. Scattered puddles break up dry cement. Overhead pipes ring; one account pairs failing lights with sudden quiet. The [older entry](https://backrooms-wiki.wikidot.com/archived%3Alevel-1) emphasizes low fog and exposed rebar.
- These are mood references, not free asset packs. The [wiki licensing guide](https://backrooms-wiki.wikidot.com/licensing-guide) describes CC BY-SA 3.0, not CC0. Do not import article text, imagery, recordings or ripped game content.

## Reusable surfaces

Each Poly Haven page lists **1K**, **Diffuse**, **Rough** and **Normal (DX)**. Select 1K explicitly. [Poly Haven's CC0 terms](https://polyhaven.com/license) cover the assets, not site content. Its [tiling standard](https://docs.polyhaven.com/en/technical-standards/textures) allows single-axis exceptions: check a 3 x 3 repeat before committing, especially across trim.

| Source / creator | Width | Proposed use |
|---|---:|---|
| [Smooth Concrete Floor](https://polyhaven.com/a/smooth_concrete_floor) / Dimitrios Savva | 2 m | Four repeats across an 8 m cell. Cool the brown cast; lower roughness only in damp patches. |
| [Concrete](https://polyhaven.com/a/concrete) / Rob Tuytel | 4 m | Two panel widths per bay. Align form lines vertically on pillars. |
| [Plastered Wall 04](https://polyhaven.com/a/plastered_wall_04) / Rob Tuytel | 3.2 m | Matte neutral backing for transit plates and field station interiors. |
| [Concrete Wall 001](https://polyhaven.com/a/concrete_wall_001) / Dimitrios Savva and Rico Cilliers | 1.5 m | Chipped white paint for short returns and door surrounds. |

Alternative: [ambientCG Concrete 034](https://ambientcg.com/view?id=Concrete034), pale smooth finish, roughly 1.1 x 0.55 m. [CC0](https://docs.ambientcg.com/license/); 1K JPG/PNG PBR sets listed, archive contents not checked. Preserve aspect ratio. For UE, use color as sRGB, [roughness masks as linear data](https://dev.epicgames.com/documentation/unreal-engine/using-texture-masks-in-unreal-engine?lang=en-US) and DX normals as normal maps. Offset wear across adjacent cells rather than stretching one scan.

## Reusable ambience

Each linked Freesound upload lists **CC0, WAV, 48 kHz**. Original downloads require login. These are candidates, not verified seamless loops.

| Recording / creator | Duration | Proposed placement |
|---|---:|---|
| [Deep Ventilation](https://freesound.org/people/Kinoton/sounds/503255/) / Kinoton | 3:05 | Quiet bed across Receiving; crossfade at turns rather than restarting per cell. |
| [Factory Fluorescent Light Buzz](https://freesound.org/people/janbezouska/sounds/537769/) / janbezouska | 2:50 | Localize to a few fixtures in Relay Choir. Let it fall away between bays. |
| [Drip Drops Leaky Basement](https://freesound.org/people/antwerpsounddesign/sounds/547253/) / antwerpsounddesign | 0:13 | Sparse individual drops near Sump Gallery drains, not a repeating timer. |
| [Hollow Metal Pipe Hits](https://freesound.org/people/Zott820/sounds/271170/) / Zott820 | 0:14 | Separate the taps for occasional overhead knocks. Keep clear of Stalker warnings. |

[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) permits commercial reuse, edits and redistribution without required credit. It does not clear third-party rights. Retain source URL, author, license and acquisition date; audition for voices, music and abrupt seams before use. No music layer.

## Proposed V0.1 pass

1. **Light the route first.** Alternate pale fluorescent pools with dim gaps. Keep haze low in Fogged Storage Bay. Preserve [mint toward Stable, amber for detours](../testing/V0_1_SMOKE_TEST.md), yellow cache lids and the unadvertised booth. Check arrows head-on at the first split. The [builder](../../scripts/unreal_expedition_build.py) reuses existing materials; changing creation defaults alone may leave old assets intact.
2. **Compare bloom off/on at matched exposure.** Light the concrete independently of the [emissive tubes](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-the-emissive-material-input-in-unreal-engine?application_version=5.7). Raise [bloom threshold](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/PostProcessSettings?application_version=5.7) until only bright cores halo, then trim intensity until lettering and the Stalker's silhouette stay distinct. Bloom is a rendering choice, not lore.
3. **Protect warning timing.** Duck local buzz during the [existing flicker](../../scripts/expedition_threat.py) (last 1.5 s of each 6 s cycle). Keep the separate 1.25 s strike warning audible and visible. No second timer, map-wide blackout or ambient AI noise triggers.
4. **Check readability before polish.** [Vocabulary targets](../design/GAME_VOCABULARY.md): landmark every 90-150 s; the 10-minute check is not the 18-32 minute run target. [Receiving to Stable](../handoff/CURRENT_STATUS.md) is modeled at 9:01 without stops, not measured. [Time Sump first](../handoff/NEXT_CODEX_TASKS.md), then Lost Parcel Bay and the trade-to-booth route. Check both exits with sound muted. Final mix and art polish follow loop validation.
