"""Display names in stable SM_LD_Find01 through SM_LD_Find15 order."""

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


def arrangement(slot, cycle):
    index = (cycle + slot*7) % len(FINDS)
    return f"Find{index+1:02d}", FINDS[index]
