"""One local profile dresses the field station; this is not a travel link."""
from dataclasses import dataclass

from starter_packs import ISSUE


@dataclass(frozen=True)
class Workbay:
    model: str
    name: str
    tube_color: tuple[float, float, float]
    candelas: float


BAYS = {
    "meg": Workbay("HubArchive", "Survey archive", (.84, .97, 1.), 185.),
    "bntg": Workbay("HubExchange", "Freight exchange", (1., .91, .78), 175.),
    "clippers": Workbay("HubRoute", "Route desk", (.90, 1., .84), 115.),
}
DIVIDER = "HubDivider"
# World metres. The local -Y front turns west towards the central aisle.
PIVOT = (3.78, -72.)
# Face the archive from the centre of the straight aisle to the Threshold.
STATION_START = (0., PIVOT[1], 0.)  # X, Y, yaw
# World-axis offsets from PIVOT, followed by full XYZ dimensions in metres.
SOLIDS = (
    (.69, 0., .21, 4.17, 4.4),  # back
    (.29, -1.97, .76, .18, 3.83),
    (.29, 1.97, .76, .18, 3.83),
    (0., 0., 1.10, 3.50, 1.9),  # include the eye-height spectator pawn
)
DISPATCH = "Daily dispatch"
PROJECT = "Signal Lamp"


def station_opacity(y, edge):
    """Fade the station readout over the final four metres in either direction."""
    t = max(0., min(1., (y - edge) / 4.))
    return t * t * (3. - 2. * t)


def at_desk(x, y):
    """Only the aisle side of the counter is a usable work surface."""
    return .55 <= PIVOT[0]-x <= 2.75 and abs(y-PIVOT[1]) <= 1.72


def board(team):
    return PROJECT if team == "meg" else DISPATCH


def station_name(team):
    return ISSUE[team].faction.upper() + "   /   " + BAYS[team].name.upper()
