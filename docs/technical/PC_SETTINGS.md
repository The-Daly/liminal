# PC settings | Windows PIE

Session-local controls for the expedition adapter (N12, F15). This is not a
packaged preferences service or a GPU profiler.

## Player controls

Open **F10** outside terminals, operator fitting and transit. Up/Down selects
a row (wraps). Left/Right edits a draft. Enter on a preference applies the
whole draft and saves it. Q or F10 closes without applying the draft. Movement
and look input are suppressed while open; this is not a world pause command.

| Row | Behavior |
|---|---|
| Look sensitivity | Controller multiplier 0.050 to 5.000, initially 1.000. Steps of 0.010, Shift for 0.001, hold to repeat. Decimal arithmetic until the controller API. Both axes retain their original sign and ratio. |
| Center HUD | Bring the outer field HUD and metrics inward toward a centered 16:9 area with a small inset where space permits. Reticle, aim, item hit tests and menu anchors do not move. |
| Show FPS / Show frame time | Independent, off by default. Frames per elapsed second and mean milliseconds per frame over approximately half a second. |
| Graphics | View distance, anti-aliasing quality, shadows, global illumination, reflections, post processing, textures, effects, foliage, shading and landscape each have Session default, Low, Medium, High and Epic. These are quality groups, not algorithm or vendor selectors. |
| 60 second benchmark | Enter starts a sample and closes the panel; Enter on this row again stops an incomplete sample. Apply or discard edits first. The benchmark does not save preferences or change quality. |

The benchmark counts positive, finite world deltas passed to the closed panel.
The first whole frame reaching 60 seconds completes it. Skipped calls, including
time in other modal views, are not measured. Average FPS = frame count / elapsed
seconds. Each low is the reciprocal of the mean duration of the slowest 1% or
0.1% of frames, rounded up to at least one frame. A notification and the panel
show the latest result for this session. Caps, pauses, time dilation and PIE
callback pacing can affect it. This measures neither wall-clock presentation
nor CPU/GPU time separately. It cannot establish F15 by itself.

## Profile and lifecycle

- [pc_settings.py](../../scripts/pc_settings.py) validates version 1 JSON. The
  path is **session.run._path.parent / pc_settings.json**, never a fixed game
  directory. Profiles sharing a save directory share preferences. The game
  save itself is not read or edited by this module.
- Stored preferences open as a draft on a new session. Enter is required to
  reapply them. Loading, cancellation and benchmarking do not write files.
  Invalid profiles are reported, not overwritten on startup. Saving uses a
  temporary sibling directory and replacement; a failed apply or save attempts
  to restore the last confirmed values and leaves the panel open.
- [ld_settings.py](../../Content/Python/ld_settings.py) uses UE 5.7 tagged
  Preview overrides of an allow-list of sg.* variables. These affect rendering
  process-wide while applied. Session default and close remove this session's
  tag, rather than forcing new permanent console values. A higher-priority
  override can reject an adjustment. No GameUserSettings save, INI edit,
  fullscreen, resolution or window command is issued.
- The current project enables legacy input scales in DefaultInput.ini. Only
  the current controller is scaled. Revisit this when moving to Enhanced Input.

## Integration and checks

Construct `Settings(session)` after pc, run, HUD and world exist. Route
`settings.tick(dt, pressed, held)` before inspection and other gameplay input
when eligible. The return value is true on opening, every menu frame and the
closing key. Treat **Q** as cancel on that frame, not a left lean. Keep calling while open.
Call `settings.close()` on session replacement, PIE exit and failure, ideally
before releasing the controller. No background saving or engine tick is registered.

Run `py -3.13 -B -m unittest discover -s tests -p test_pc_settings.py`.
Tests use temporary profiles and mock Unreal calls. For integration, redirect
the save path to a disposable directory **before** constructing the session.
Check Q cancellation, Shift+Right then Enter (1.001), an independent graphics
row, centered HUD and reticle at 720p/1080p, then a repeatable 60 s walk with
retrace. Inspect `settings.benchmark.result` for frames, seconds, average,
low_1 and low_01. Verify graphics values and controller scales after close.

## Pending, not implemented

- **Display:** monitor selection, window/fullscreen modes, resolution, refresh,
  HDR, VSync, frame caps, ultrawide aspect policy and full ultrawide UI validation.
- **Rendering:** vendor upscalers and frame generation, Reflex, Anti-Lag,
  hardware detection, automatic presets, shader compilation and cache controls.
- **Input:** keybinds, raw input, per-optic sensitivity, monitor-distance
  matching and controller remapping.
- **Audio:** master and category levels, mute, background mute and device selection.
- **Diagnostics:** frame graphs, CPU/GPU breakdown, VRAM, thermal and network
  telemetry, crash reporting, exported traces and repeatable automated routes.
- **Online:** regions, latency tests, matchmaking and server controls.
