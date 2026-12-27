"""Six sealed cabinets per cycle. No search claims or random re-roll on load."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Pose:
    name: str
    roll: float = 0.       # lean across the wallpaper
    pitch: float = 0.      # lean into the room
    yaw: float = 0.
    inset: float = .03     # depth swallowed by the wall, metres
    rise: float = 0.       # negative = swallowed by carpet
    lateral: float = 0.


# Each group is one corner on the survey. No two adjacent layers repeat a pose.
PHASES = (
    Pose("Carbon copy", inset=.357, rise=.36),
    Pose("Left leaf only", yaw=39, inset=.65),
    Pose("Lifting from the paper", pitch=18, inset=.66, rise=.12),
    Pose("Side seam", yaw=-75, inset=.32, lateral=-.39),
    Pose("Inverted register", roll=180, inset=.27, rise=.69),
    Pose("Hanging lintel", roll=90, inset=.26, rise=1.82),

    Pose("Fallen bracket", roll=-64, inset=.18, rise=.64),
    Pose("Buried hinge", yaw=-34, inset=.58, rise=.20),
    Pose("Wedged high", roll=22, pitch=-15, inset=.46, rise=.51),
    Pose("Sideways letter slot", roll=-90, inset=.36, rise=.93),
    Pose("Tilted return", roll=-24, pitch=13, inset=.38),
    Pose("Second ceiling", roll=160, inset=.15, rise=.56),

    Pose("Ankle vents", rise=-1.63),
    Pose("Waist deep", yaw=-18, rise=-.88),
    Pose("Sunken lid", roll=90, rise=-.54, inset=.12),
    Pose("Shallow diagonal", roll=-41, rise=-1.21),
    Pose("Drowned crown", roll=180, rise=-1.27, inset=.16),
    Pose("Diving edge", pitch=-27, rise=-1.16, inset=.44),

    Pose("Canted grille", roll=31, pitch=11, rise=-1.63),
    Pose("Half a face", roll=-90, rise=-.26, inset=.08),
    Pose("Folded down", pitch=41, inset=.63, rise=-.57),
    Pose("Just the plinth", roll=169, rise=-1.60),
    Pose("Carpet bite", roll=-17, yaw=-23, rise=-.60),
    Pose("Slipping backwards", pitch=-16, rise=-.59, inset=.38),

    Pose("Right jamb", lateral=.68, inset=.006),
    Pose("Far corner", yaw=45, lateral=.62),
    Pose("On its side", roll=90, lateral=.15),
    Pose("Leaning stock", roll=-18, lateral=.4),
    Pose("Pinned face", yaw=109, lateral=.58),
    Pose("Side on", yaw=80, lateral=.73),

    Pose("Left jamb", lateral=-.67, yaw=-16),
    Pose("Wrong way round", yaw=180, lateral=-.65),
    Pose("Lying across both walls", roll=-90, yaw=-12, lateral=-.1),
    Pose("Corner wedge", yaw=-53, roll=7, lateral=-.36),
    Pose("Heels up", roll=180, yaw=-38, lateral=-.54),
    Pose("Falling out", pitch=19, lateral=-.63),
)


def phase(slot, cycle):
    return f"Phase{slot*6 + cycle%6 + 1:02d}"
