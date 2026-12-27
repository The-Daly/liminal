"""Hand-placed Level 0 traces. Metres, floor pivots on south-facing walls."""
from dataclasses import dataclass
from crash_site import KEY as TRUNK, SITE as CRASH

# The turn toward the station. No case ID, inventory reward or solid obstacle.
IMPRINT = (1.12, -108.08)


@dataclass(frozen=True)
class Trace:
    layer: int
    x: float
    wall_y: float
    label: str
    stocked: str
    remnant: str
    width: float
    depth: float
    cue: tuple[float, float, float]  # local offset from target and floor, metres

    @property
    def target(self):
        """Front of the object, shared by the interact prompt and map survey."""
        return self.x, self.wall_y - self.depth

    def accessible(self, y):
        # The thin wall can be inside normal interaction range from behind.
        return y < self.wall_y - self.depth


# These replace existing claims in the SAME maze bays, not new rolls.
# The bag stays put behind removable loose supplies; the locker changes pose.
TRACES = {
    TRUNK: Trace(CRASH.layer, CRASH.x, CRASH.y, "Wrecked sedan trunk",
                 "CrashClosed", "CrashOpen", 2.16, 3.80, (0., .15, .81)),
    "annex-1-3-0": Trace(1, -50.92, -289.254, "Stranded survey bag",
                         "SpillWater", "Spill", .72, .51, (-.23, .26, .39)),
    "annex-2-1-2": Trace(2, -337.50, -570.08, "Stranded survey bag",
                         "SpillLight", "Spill", .72, .51, (-.23, .26, .39)),
    "annex-3-0-1": Trace(3, -491.00, -426.08, "Recessed locker",
                         "Overlap", "OverlapOpen", 1.46, .49, (-.10, .06, 1.01)),
}
