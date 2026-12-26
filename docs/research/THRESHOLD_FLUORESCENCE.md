# Threshold | Top-floor fluorescents

**Visual target:** white panel faces, mustard bounce and darker recesses. Keep
the carpet readable between pools. Let the wallpaper supply the yellow; a
second yellow filter on the light would flatten the contrast with the panels.

## Evidence and interpretation

- The [May 2019 post, transcribed](https://bibbase.org/network/publication/anonymous-22662718)
  pairs pervasive yellow with continuous fluorescent noise. It gives no
  exposure values or required strobe. [Wikidot's later Level 0](https://backrooms-wiki.wikidot.com/level-0)
  distinguishes the carpet's beige from its yellow appearance under the lights.
- In `Saved/References/A_Threshold_0055.jpg`, the bright panel centers read
  almost white. The column faces catch yellow light; their returns stay dark.
  In Kane Pixels' *Pitfalls* at [03:52](https://www.youtube.com/watch?v=0XwlWXtpaCM&t=232s)
  and [04:25](https://www.youtube.com/watch?v=0XwlWXtpaCM&t=265s)
  (`B_Pitfalls_0352.jpg`, `J_Pitfalls_0425.jpg`), soft halos stay close to the
  fixtures. Pale crosspieces separate clearly from dark holes. These are
  framing references, not photometric readings or assets to ship.
- The [DOE lighting guide, section 9.12](https://www.energy.gov/sites/default/files/2020/04/f74/omguide_complete_w-eo-disclaimer.pdf#page=262)
  describes ballast factor as a fraction of available output. Here the modest
  loss represents wear; the slight tint difference represents replacement
  batches. Neither is a measured aging curve.

- The [Oshkosh photo via 404 Media](https://www.404media.co/internet-sleuths-trace-the-backrooms-creepypasta-to-an-rc-car-race-track-in-wisconsin/) shows rows of flush light panels rather than fixtures hanging below the ceiling. The 60 cm tile module is our own scale choice.

## Implementation

[The model](../../scripts/model_troffer.py) is 118.8 by 58.8 cm and 2.6 cm deep. Its origin sits at the centre of the ceiling opening. The four assets under `/Game/Expedition/Lighting` are variants of the same mesh with different material assignments:

| Mesh suffix | Bank A | Bank B |
| --- | --- | --- |
| Bright | on | on |
| Flicker | on | two interruptions per 6.4 seconds |
| Half | on | off |
| Dead | off | off |

The [material builder](../../scripts/unreal_threshold_troffers.py) uses game time and a per-instance phase for the faulty bank. All four models can be placed directly in the editor. The map batches them rather than ticking 18,544 actors. They are emissive meshes, not individual light actors: a dead lens can still catch light from its surroundings.

[Top-floor lighting](../../scripts/threshold_fluorescence.py) uses one steady, shadowless fill for each four-panel bay, 10 cm above the tiles. Around the pits the lights retain five output levels, linear RGB (0.94, 1, 0.71) and 45/640 cm source and attenuation radii. Elsewhere three-cell batches share a tint; three worn traverse bays lose 4-8% of output. The ramp has separate lights, with a nine-light moving pool for the lower floors and mazes. The failing lens does not control exposure, the ambient hum or the room fill.

Use the [capture procedure](../technical/THRESHOLD.md) to compare the four fixtures. The static failing-lens image can show both banks on. Use `-LDLampTest` to see the change over time.
