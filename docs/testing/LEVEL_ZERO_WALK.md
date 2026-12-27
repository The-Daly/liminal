# Level 0 | Walk from the offices to the court and back

Double-click [Play Liminal.cmd](../../Play%20Liminal.cmd) in the full Windows checkout.
It opens Unreal Editor 5.7 on `LD_ServiceHalls_Expedition`. If you are looking at
the editor rather than the yellow offices, use **Play > Selected Viewport**, one
player, **Default Player Start**. Click the viewport. No console or deployment needed.

Use **WASD** to walk (2.5 m/s), mouse to look. Hold **either Shift** while
moving to sprint (5.5 m/s). Release it before narrow crossings. **R** toggles
directions **to M.E.G.**, not to the court. Leave it off on the way out.
Hold **Z** for the zone reader. **Space** jumps once per press. **Tab** opens
the backpack even at storage. **I** retains contextual access. **Esc** opens the field menu.
In the offices, stop sprinting and hold **Q** to lean left or **E** to lean right.
Release to centre. **F** interacts with the focused object. With the pack closed,
**X** fits or removes a carried Field Light on a compatible equipped gun; **G** toggles the beam.

## M.E.G. headquarters

Open [Play Liminal - MEG Station.cmd](../../Play%20Liminal%20-%20MEG%20Station.cmd)
to start on the ring in the [approved layout](../design/MEG_HQ_PLAN.png).
The regular launcher still begins in Level 0. From the shared station, face
the deployment gate and use **F** on the small **M.E.G. / HQ** panel to its left.
This transfer is available to M.E.G. characters only.

- Facing north from spawn: range, armory and personal storage are left.
  Aim at the west lockers: **I** opens storage, **F** deposits. The range's
  small amber console transfers to the existing practice counter. The
  **01 / DEPLOY** panel by the armory goes to Receiving. Both start a raid;
  extracting from either returns you to the west lockers.
- Aim down at the near end of the briefing table and press **F** for dispatch.
  Comms and research are north. Water and the mess are east.
- Walk down the yellow west hall for Level 0, or go through research to
  containment. Stand on the north lip, look down the rails and hold **F**
  until the descent completes. Neither route spends a ticket or starts a raid.
- The south hall has six rooms. In this single-player slice only C is your
  customizable room. **C** opens the bench. Buy the **Quarters C loft kit**
  at the B.N.T.G. Turnstile in the Service Halls for **40 Movie Tickets**.
  Extract alive, then build the Loft with **8 scrap, 3 wire and 2 cloth**.
  Use the arrows and **E** to confirm in the workbench. The cot moves up,
  freeing the lower floor for a desk and storage. Hold **F** on the ladder
  to climb either way. The loft does not increase the storage cap.

Run `scripts/run_v01_smoke_check.ps1 -Headquarters` for the disposable PIE
drill. It stages the kit and materials to check installation and reload;
the separate `test_loft_economy.py` suite covers purchases and death. Captures
are written to `Saved/MegReview-*/`. The drill positions the camera for each
interaction; `tests/test_meg_plan.py` checks connectivity from the spawn.

## Short routes from the station

Facing the amber gate, use **F** on the lit **Range / Deploy** panel beside it
to arrive facing the loan counter. Use **F** again to borrow the practice pistol.
For ordinary loot, use **F** at the center gate instead and walk across the
threshold to Receiving. Both options start a real expedition. Extract normally
to bring loot home; the range is not a safe return shortcut.

For Level 0, go the opposite way. The two side aisles now open into the
offices and loop back toward the taped route without requiring deployment.

## Find the court

Start facing the way you spawned. The station is ahead, the pits are left.
For the court, **turn completely around**. The desk and filing cabinet should
now be on your left. Look for a sofa interrupting the wall on that side about
12 m in. This route stays on the top floor.

Each small office bay is **6 m**: ten ceiling tiles, or two rows of fluorescent
fittings. Count the fittings even if dark. At full walking speed one bay takes
about 2.4 seconds. Measure from crossing centre to crossing centre, not from
the edges of the walls. Each turn below is relative to the direction you just walked.

| Turn and walk | What to look for |
|---|---|
| Straight 36 m (6 bays) | Stop in the long cross-hall with a clear view both ways. This is also the ramp junction. |
| Right 42 m (7 bays) | Turn before the end: two bays remain to the outer wall. |
| Left 12 m (2 bays) | At the T, take the opening to the left. |
| Left 6 m, right 6 m, right 6 m | A short detour around a partition. You are back in line with the previous run. |
| Left 30 m (5 bays) | Continue to the bend where the only way forward is left. |
| Left 6 m, right 12 m | Go two bays after the right turn. |
| Left 12 m, right 6 m | You should be facing the perimeter wall across the last aisle. |
| Left 24 m (4 bays) | Look right for a broad break in that wall. Do not keep following the aisle. |
| Right through the break | From the aisle centre walk 12 m: 3 m to the break and 9 m into the larger maze. |

Watch the partition immediately on your **right**. Stop at its narrow opening,
turn right and take a few steps through. Look back at the opening before you
explore. It's your way out. For a short taste of the maze, go back through that
opening and keep straight for one large bay (18 m), then turn around and retrace it.

## Walk back to M.E.G.

Toggle **R** anywhere in the upper maze for a route back. For the manual route,
face out through the court's narrow opening. Walk through, then **turn left**
just past the partition and go back through the broad break. Stop in the first
cross-aisle, about 3 m beyond the break. The guide may take different turns.

Facing away from the maze: **left 24 m, right 6 m, left 12 m, right 12 m,
left 6 m, right 30 m**. Reverse the little detour: **right 6 m, left 6 m,
left 6 m**. Then **right 12 m, right 42 m, left 36 m**
to the starting furniture. You're now facing the original spawn direction.

Continue **straight 12 m, left 6 m, right 12 m, right 6 m, left 15 m**.
Look for the last pieces of tape and the warm opening into the station. Walk
through it. Stop at M.E.G.; **F** at a deployment gate leaves Level 0.
If carrying an empty bottle, face the station cooler from within 2 m. Press
**F** at **Refill bottle** to exchange one empty for one Almond Water.

## Optional walks

**Steep hallway.** From spawn turn around and walk the same 36 m to the long
cross-hall. This time go **right 54 m** (9 bays), stopping about 3 m short of
the end wall. Turn **right 6 m**, then **left** through the opening. The carpet
drops 5 m over 8 horizontal metres. Just walk. To stay upstairs, turn around
before the slope and use **R** back in the offices.

**Deeper layers.** At the foot of the slope go another 2 m to the middle of
the landing. Turn **right 6 m**, then **right** down the level return passage.
The HUD should read **Layer 2**, still Level 0. To go deeper, step into the
open office, turn right and keep the outer wall on your right. The next down
passage is 24 m along that wall. Repeat for Layer 4, the bottom. To climb
back, reverse each switchback: enter the return passage, left 6 m at its end,
left up the slope. On intermediate floors the preceding return is 24 m along
the wall to your left. Sanity drains downstairs. **F** searches a case.
To drink, open **I**, right-click Almond Water and choose **Drink**, or drag
it onto the operator portrait. Keep the empty bottle for the station cooler.
Skip any prompt to deploy to 01.

**Pits and bridge.** From the original spawn view turn **left** and walk
**18 m**, passing the tangled chairs. Left leads to a single shaft. Right
leads to nine holes separated by 47 cm strips. Straight ahead, just **3 m**
from the junction, is the near bridge doorway. Both doorways line up: face
the centre of the far opening and walk, don't sprint. The doors are 24 m
apart; the exposed span is **21.4 m long and only 60 cm wide**. You can turn
back at the near doorway without crossing.

**Hotel / Window Court.** This is a different court from the one in the maze.
From the far bridge doorway keep straight **12 m** to the east passage.
Stay centred for the short carpeted steps and low ceiling. The view lowers
automatically. Ignore the thin side gaps. After **19 m** the passage opens
onto an overlook. Facing into the atrium, move **right about 2.25 m** to
find the stairs; walk straight down beside the right wall. Return up the
same stairs. Facing back toward the offices, move **right about 2.25 m**
to the middle of the overlook, then retrace the low passage west to the bridge.

**If you fall.** Look up during the drop: the opening overhead should read
as a dark void. You're still in Level 0. The return ladders are deliberately
away from the landing. Explore the lower offices for **amber floor stripes**
and a metal ladder. Get **within 2 m**, **face the rungs** and **hold F**
until you step onto solid carpet above. Releasing early cancels the climb.

**Lighting check.** Look at the ceiling and carpet together. Light should
spread from the fluorescent panels, with less spill from a half-lit fitting
and no direct light from a dead one. Nearby working panels can still light
the floor below a dead fitting.

## Optional spoilers | Court checks

World metres, upper floor only. Spawn **(0, -123)** faces +Y. Bridge doorways:
**(21, -123)** and **(45, -123)**. The long
crossing is **(0, -159)**. The maze entrance is **(0, -228)**. At **(0, -237)**
face +X through the 2.04 m gap centred at **(1.25, -237)**. The east boundary
is **X = 9**, inside wallpaper face **X = 8.91**. Check the domestic fragment
against that existing wall, not in the middle of the floor.

- At **(-0.31, -236.82)**, then **(1.64, -237.58)**, watch the near jamb shift
  against the distant trim. Strafe a step to check real depth, not a flat picture.
- Check the empty carpet, separate pools of light and the join into the paper.
  No detached house, complete exterior, door, brick infill or marked route.
  The single wall fragment is an original departure, not a scene recreation.

References: [video logbook](../design/VIDEO_LOGBOOK.md) A 18:28 and 40:16,
B 35:14-36:03; [office layout](../../scripts/threshold.py),
[annex](../../scripts/threshold_maze.py), [hotel](../../scripts/threshold_atrium.py),
[switchbacks](../../scripts/threshold_stack.py),
[controls](../../Content/Python/ld_expedition.py). This is a layout-derived walk,
not a recorded PIE result.
