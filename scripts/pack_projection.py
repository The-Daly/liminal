"""Compose studio crops in centimetres before mapping to Slate coordinates."""
import json
from pathlib import Path

from armory_models import PARTS, PROFILES, fitting_offset


BOUNDS = json.loads(Path(__file__).with_name("pack_projections.json").read_text(encoding="ascii"))


def compose(weapon, parts, width, height, vertical=False):
    """Yield (brush, centre x/y offset, pixels per studio pixel) for each layer."""
    boxes = [(weapon, *BOUNDS[weapon])]
    for part in parts:
        left, right, bottom, top = BOUNDS[part]
        x, _, z = fitting_offset(PROFILES[weapon], PARTS[part])
        # Blender's camera looks slightly down and the barrel points left.
        dx, dz = -.99849*x, .99413*z - .00594*x
        boxes.append(("mounted_"+part, left+dx, right+dx, bottom+dz, top+dz))
    x0 = min(b[1] for b in boxes)
    x1 = max(b[2] for b in boxes)
    y0 = min(b[3] for b in boxes)
    y1 = max(b[4] for b in boxes)
    if vertical:
        width, height = height, width
    scale = min(width/(x1-x0), height/(y1-y0))
    for key, left, right, bottom, top in boxes:
        x = (left+right-x0-x1)*scale/2
        y = (y0+y1-bottom-top)*scale/2
        if vertical:
            x, y = -y, x
        yield key, x, y, scale/min(238/(right-left), 164/(top-bottom))
