"""Display names and visible search surfaces for SM_LD_Find01 through Find15."""

FINDS = (
    "Lifted carpet seam",
    "Loose skirting",
    "Coiled conduit",
    "Drawing tubes",
    "Detached grille",
    "Overturned in-tray",
    "Missing desk drawer",
    "Archive carton",
    "Canvas tool roll",
    "Domed lunch tin",
    "Letter sorter",
    "Covered pail",
    "Transit case",
    "Slatted basket",
    "Courier satchel",
)

# Relative to the wall/floor mesh pivot in metres, not the use point 68 cm out.
# Keep these with the model, not the room: both corners rotate through every mesh.
FIND_CUES = {
    "Find01": ( .060, -.314, .046),  # parcel exposed below the lifted seam
    "Find02": ( .113, -.125, .146),  # wrapping behind the skirting
    "Find03": (-.071, -.246, .151),  # parcel in the coil
    "Find04": (-.042, -.230, .633),  # cap of the forward upright tube
    "Find05": ( .000, -.115, .322),  # grille top rail
    "Find06": ( .035, -.286, .130),  # upper folder
    "Find07": ( .000, -.464, .116),  # drawer pull
    "Find08": ( .000, -.399, .266),  # near lip of the carton
    "Find09": ( .000, -.301, .043),  # central pocket snap
    "Find10": ( .000, -.235, .331),  # lunch tin grip
    "Find11": ( .000, -.212, .370),  # brass label holder
    "Find12": (-.039, -.369, .341),  # draped cloth
    "Find13": (-.193, -.405, .195),  # case latch
    "Find14": ( .000, -.271, .401),  # top fabric roll
    "Find15": (-.062, -.336, .194),  # satchel pocket
}


def arrangement(slot, cycle):
    index = (cycle + slot*7) % len(FINDS)
    return f"Find{index+1:02d}", FINDS[index]
