# PIE input bindings

The [input translator](../../scripts/input_bindings.py) reads one optional UTF-8
JSON file at construction. The [expedition adapter](../../Content/Python/ld_expedition.py)
uses `Saved/ServiceHalls/input_bindings.json`, separate from graphics settings and the
character save. A missing file leaves all controls unchanged. Recreate the
translator with the controls released to reload it.

## Example

Left of the colon is the **original action key**; right is the physical UE key
to poll. A string means Press. Unlisted actions keep their original keys.

```json
{
  "E": "ThumbMouseButton",
  "I": { "key": "Tab", "mode": "Release" },
  "Z": { "key": "MiddleMouseButton", "mode": "Press" },
  "Down": { "key": "Down", "mode": "Continuous" },
  "U": { "key": "X", "mode": "Double-click" }
}
```

This puts interaction and ladder hold on the side button, opens the pack
on Tab release, holds the reader on the middle button, repeats Down and
opens inspection on a double tap of X. To exchange two occupied keys, assign
both in the same file, for example `{"I":"U","U":"I"}`.

## Triggers

The logical key stays in **held** for every sample its physical key is down,
regardless of mode. Modes change **pressed** only:

| Mode | When the logical action fires |
| --- | --- |
| Press | Once on the down edge. This is the default. |
| Release | Once on the up edge, when it is no longer held. |
| Continuous | Every update while down, including the first. Avoid for toggles or single actions. |
| Double-click | On the second down edge within 200 ms of the first, with a release between. Each pair is consumed separately. |

For example, Release on E delays a tap interaction but does not delay the
ladder hold. Neither sprint key, reader hold nor aim needs Continuous.
The click window follows the current [input configuration](../../Config/DefaultInput.ini).

## Validation

- Names are case-sensitive. Use actual UE names, not labels like Ctrl or LMB.
  Supported targets include letters, Zero through Nine, NumPadZero through
  NumPadNine, F1 through F8, F12, navigation keys, modifiers and mouse buttons.
  See `_KEYS` for the exact list. The adapter must own a logical action before
  it can be remapped. Native WASD movement is not remapped here.
- Escape is reserved for back/menu, F9 and F10 for settings. Do not list them
  or native WASD movement on either side. When polled, these keys pass through
  unchanged, including W and S for panel navigation.
- One physical key per action, including unchanged defaults. Unknown actions,
  duplicate JSON fields, conflicting keys, unknown modes, unsupported fields,
  malformed data and files over 32 KiB discard **all** overrides. The translator
  exposes a message in `error` and never writes or repairs the file.

## Adapter contract

Construct `InputBindings(path, defaults)` once per session. Poll the physical
names in `bindings.keys`. If the adapter captures sub-frame clicks, merge those
**physical** names into the down sample before translation, including remapped
mouse buttons. Call `held, pressed = bindings.update(raw_held, dt)` once per
frame with elapsed seconds. Use both returned sets directly; recomputing
`held - previous_held` would lose Release, Continuous and Double-click.

This translator does not add gameplay actions, movement axes, a rebinding UI
or automatic prompt relabeling. Stance changes, crouch, prone and leaning
are not implemented by adding names to JSON. The adapter and PIE behavior
require separate integration checks.

## Pack and menu integration

1. Include `*MENU_KEYS` in the adapter's key dictionary before passing
   `tuple(KEYS)` to the translator. The dictionary deduplicates existing keys.
   Poll both mouse buttons and Escape for short taps as well as down state
   (`pc.was_input_key_just_pressed(k)` or `pc.is_input_key_down(k)` on each
   physical key, including replacements). Do not sample a second time for UI.
2. Route Escape to the topmost panel first. Cancel a pending move or context
   action before closing the pack. Otherwise back out one level or open the
   pause menu. Never treat Escape as confirmation, extraction or quitting.
3. Pass `menu_pressed(pressed)` to the active panel only. Escape wins over
   simultaneous Enter or clicks. W/S become Up/Down; arrows, RightMouseButton,
   R and Enter keep their logical names for navigation, item actions, rotation
   and confirmation. Verify bounds and occupied cells before committing a move.
   Do not use a repeated trigger for a destructive confirmation.
4. Consume panel input before guidance, interaction, deployment, aim or fire.
   Balance move/look locks on open, close and teardown. Do not resume held
   combat clicks on close until released. The translator itself does not pause
   the simulation, change focus or suppress native movement.

## Escape in UE 5.7 PIE

Restart the editor after updating this project. [DefaultEditorSettings.ini](../../Config/DefaultEditorSettings.ini)
moves the project default for PlayWorld.StopPlaySession to Ctrl+Shift+F12.
Escape can then reach the player controller. Backspace is an alternate
menu key. The Stop button still works.

UE resolves the PlayWorld shortcut before the viewport sends keys to
the player controller. A personal Editor Preferences shortcut can override
the project default. If Escape stops PIE, use Backspace and check the
Stop tooltip. No shared editor configuration is edited by the launcher.

Test a physical Escape press with and without Shift, in the pack, in a
confirmation and on an empty screen. Verify Ctrl+Shift+F12 stops PIE. The
scripted controller drill tests the menu logic, not OS or Slate routing.
