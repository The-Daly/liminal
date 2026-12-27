# Field preferences | F9

Local PIE adapter, not a packaged settings screen. The right-hand strip leaves
the scene visible for comparison. Up/Down selects, Left/Right previews, Enter
applies and saves. Q or F9 discards the draft. A failed write leaves the panel
open for retry or cancellation.

## Session wiring

1. Construct `Preferences(session)` from `ld_accessibility` after HUD, combat,
   inspection and operator setup. Keep one instance per player session.
2. Feed `tick(dt, pressed, held)` every frame after collecting key edges. It
   returns true when it consumes input, including the dismissal frame. Give an
   already open panel exclusive input. Do not open F9 while F10 is open or
   vice versa. Suppress gameplay actions, not world clocks. The adapter balances
   its own move/look locks. It does not bind keys, pause, or open the pack.
3. Pass the injury summary through `preferences.health(text)` before writing the
   health row. Do not filter unrelated instructions using that same HUD widget.
   Read `preferences.highlight` when drawing available pack operations. This is
   a flag, not a new operation or permission to bypass item checks.
4. Call `close()` before clearing the session or ending PIE. This restores the
   camera defaults, authored grading, field colors, temporary audio mix and any
   native Slate correction. Do not use teardown as the Enter action.

The companion JSON is `session.run._path.parent / "player_preferences.json"`.
Characters in one local save directory share preferences. A disposable profile
in a separate folder gets its own file. No account synchronization or multiplayer
binding. Invalid fields fall back individually. Only Enter replaces the file.
Newton's F10 panel owns `pc_settings.json`, sensitivity, safe inset, quality,
and performance controls. F9 writes no CVars, engine config, assets or saves.

## Live scope

- Vertical view: 50-75 degrees, default 59. Horizontal angle is twice the
  arctangent of aspect times the tangent of half the vertical angle. Pass the
  matching aspect to the PIE player camera manager. Existing ADS fraction
  blends toward 85% tangent scale and returns to the selected framing.
  The operator camera retains its own lens.
- Health: Always, Auto (show when any pool is injured), Hidden. Field ink
  changes ordinary readouts, retaining warning accents. Menu selection uses
  a cursor as well as color.
- Personal PostFX adjusts saturation and RGB gain relative to authored volume
  settings. Warm, Cool and Monochrome are optional. Off bypasses these changes,
  not the map's exposure, pit darkness, or safety cues. Brightness is scene
  gain, not monitor brightness or UI gamma.
- Color correction: Deuteranope, Protanope and Tritanope use native Slate
  correction at 8/10 if editor preview settings and the API are accessible.
  Slate is editor-wide while active. The original editor preview values are
  read, not written, and restored on Off or teardown. Otherwise the label
  changes to HUD color vision: paired text accents only, not scene correction.
- Overall sound uses a transient mix on the engine Master class and children,
  never system volume. No audio device/ambient component means no adjustment.
  Separate voice, effects and ambience buses, custom LUTs, and any automatic
  process or hardware tuning are not implemented.

## Verification

Run `py -3.13 -B -m unittest discover -s tests -p test_player_preferences.py -v`.
Tests cover the model and a mocked session, not rendering. In a disposable PIE
profile, compare 16:9 and ultrawide at standing height, sight and release at
the range, try each grade in a bright office and dark shaft, check text and
sound with Q and Enter, reopen after restart, and verify F10 remains separate.
Check that ending PIE while F9 is open leaves no correction, mix or input lock.
