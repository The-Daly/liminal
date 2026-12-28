"""Inspection in centre-relative Slate units, shared by rendering and hit tests."""
from dataclasses import dataclass
from math import cos, hypot, radians, sin

from field_attachments import compatible_parts, slot_for

WIDTH, HEIGHT = 1680, 700
# The image starts below the title. Reserve headroom for the socket controls.
CENTER_Y, REST_Y = -6, 62
ROW_HEIGHT = 62
SELECTOR_WIDTH = 354


@dataclass(frozen=True)
class Mount:
    key: str
    x: int
    y: int = -278

    def selector(self, edge):
        # Cell, gap, name panel, divider and arrow, as drawn by Workbench.
        return self.x-edge/2, self.y-edge/2, edge+4+240+1+40, edge

    def row(self, edge, index):
        return self.x-edge/2, self.y+edge/2+6+index*ROW_HEIGHT, SELECTOR_WIDTH, ROW_HEIGHT-2


MOUNTS = (Mount("optic", 316), Mount("muzzle", -704), Mount("light", -201))


def sockets(weapon):
    available = {slot_for(key) for key in compatible_parts(weapon)}
    return tuple(m for m in MOUNTS if m.key in available)


def choices(run, weapon, mount):
    """A reserved copy stays visible, but cannot be taken off another weapon."""
    bag = run._inventory.carried
    return tuple(p for p in compatible_parts(weapon)
                 if slot_for(p) == mount.key and bag.quantity(p))


def preview_parts(run, fitted, candidate):
    """Simulate the highlighted action without editing the saved loadout."""
    if not candidate:
        return fitted
    if candidate in fitted:
        return tuple(p for p in fitted if p != candidate)
    if run._inventory.carried.quantity(candidate) <= run.fitted_count(candidate):
        return fitted
    slot = slot_for(candidate)
    return tuple(p for p in fitted if slot_for(p) != slot) + (candidate,)


def assembly_label(registry, weapon, fitted, shown, slots):
    """Mass of one displayed assembly, not the pack (which already owns each part)."""
    def mass(parts):
        return registry.item(weapon)["weight"] + sum(registry.item(p)["weight"] for p in parts)

    weight = mass(shown)
    change = f"  ({weight-mass(fitted):+.2f})" if shown != fitted else ""
    return f"{weight:.2f} KG{change}     /     {len(shown)} OF {slots} MOUNTS USED"


def contains(rect, point):
    x, y, w, h = rect
    return x <= point[0] < x+w and y <= point[1] < y+h


def framing(pivot, span, focus=None, part_half=None):
    """Use the same inspection centre and field width for camera and leaders."""
    if focus is None:
        return pivot, span
    field = 65.
    if part_half is not None:
        # Keep room for the neighbouring rail and the selector strip. Use the
        # horizontal diagonal so turning the item never changes magnification.
        x, y, z = part_half
        field = max(34., 3.4*hypot(x,y), 2*z*WIDTH/360)
    return focus, min(span, field * 1.55)


def project(point, pivot, yaw, span, zoom):
    """Project a mesh-local point through the turntable's horizontal-FOV camera."""
    x, y, z = (v-c for v, c in zip(point, pivot))
    a = radians(yaw)
    depth = 180 + x*cos(a) - y*sin(a)
    scale = WIDTH / span * (1.55 if zoom else 1.)
    px = (x*sin(a) + y*cos(a)) * scale * 180/depth
    py = CENTER_Y + ((0 if zoom else REST_Y) - z*scale) * 180/depth
    return px, py
