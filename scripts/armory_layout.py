"""Inspection in centre-relative Slate units, shared by rendering and hit tests."""
from dataclasses import dataclass
from itertools import product
from math import cos, hypot, radians, sin

from field_attachments import (DRIFT, DRIFT_LIFT, HUSH, LIGHT, OPTICS, SIGHT_ZOOM,
                               compatible_parts, slot_for)


def socket_effect(mount, parts):
    """Share gameplay values between individual options and the comparison strip."""
    if mount.key == "optic":
        optic = next((OPTICS[p] for p in parts if p in OPTICS), "None")
        return f"{SIGHT_ZOOM[optic]:.2f}x ADS"
    if mount.key == "light":
        return "Weapon light" if LIGHT in parts else "Hand light"
    if HUSH in parts:
        return "Low smoke / no flash"
    if DRIFT in parts:
        return f"{DRIFT_LIFT:.0%} visual lift"
    return "Standard"


def mount_effect(mount, fitted, shown):
    """Compare the selected socket only; previewing never edits inventory."""
    current, proposed = socket_effect(mount, fitted), socket_effect(mount, shown)
    return current if current == proposed else f"{current}   >   {proposed}"

WIDTH, HEIGHT = 1680, 700
# The image starts below the title. Reserve headroom for the socket controls.
CENTER_Y, REST_Y = -6, 30
CLEAN_Y = -29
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
        # Open below the name, leaving the inventory cell's column for the leader.
        return self.x+edge/2+4, self.y+edge/2+6+index*ROW_HEIGHT, SELECTOR_WIDTH, ROW_HEIGHT-2


MOUNTS = (Mount("optic", 316), Mount("muzzle", -704), Mount("light", -201))


def selector_positions(mounts, yaw):
    """Mirror the control columns, not the socket identities or keyboard order."""
    reverse = 0 < yaw % 360 < 180
    columns = sorted(m.x for m in mounts)
    ordered = sorted(mounts, key=lambda m: m.x, reverse=reverse)
    return {m: Mount(m.key, x, m.y) for m, x in zip(ordered, columns)}


def leader_elbow(mount, edge, rows):
    """Keep every diagonal below the controls, including adjacent open menus."""
    if rows:
        return mount.row(edge, rows)[1] + 6
    return mount.y + edge/2 + 12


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


def pin_at(pins, point, radius=27):
    """Pick the nearest visible diamond, even when viewed end-on."""
    x, y = point
    if abs(x) >= WIDTH/2 or not CENTER_Y-HEIGHT/2 <= y < 284:
        return None
    nearest = None
    for mount, (px, py) in pins.items():
        distance = hypot(px-x, py-y)
        if distance <= radius:
            nearest, radius = mount, distance
    return nearest


def combined_bounds(boxes):
    """Enclose both fitting states in weapon space before the turntable rotates."""
    low = [min(center[i]-half[i] for center, half in boxes) for i in range(3)]
    high = [max(center[i]+half[i] for center, half in boxes) for i in range(3)]
    return (tuple((a+b)/2 for a,b in zip(low,high)),
            tuple((b-a)/2 for a,b in zip(low,high)))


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


def rotate_local(point, yaw, roll):
    """Unreal Rotator with zero pitch: roll around the barrel, then yaw."""
    x, y, z = point
    a, b = radians(yaw), radians(roll)
    y, z = y*cos(b)+z*sin(b), z*cos(b)-y*sin(b)
    return x*cos(a)-y*sin(a), x*sin(a)+y*cos(a), z


def far_side(mount, yaw, roll):
    """The light sits on the negative Y rail. The camera looks along +X."""
    if not mount or mount.key != "light":
        return False
    # Keep edge-on views selectable despite rounding at 90 degrees.
    return rotate_local((0, -1, 0), yaw, roll)[0] > 1e-6


def view_width(span, zoom):
    """Centimetres across the plane of the turntable pivot, not the backdrop."""
    return span / (1.55 if zoom else 1.)


def detail_pan(boxes, pivot, yaw, roll, span, offset):
    """Clamp drag in screen units so a rotated assembly can't leave the frame."""
    scale = WIDTH / view_width(span, True)
    points = []
    for center, half in boxes:
        for signs in product((-1, 1), repeat=3):
            local = (c+s*h-p for c,s,h,p in zip(center, signs, half, pivot))
            _, y, z = rotate_local(local, yaw, roll)
            points.append((-y*scale, z*scale))
    return tuple(max(min(axis), min(max(axis), value))
                 for value, axis in zip(offset, zip(*points)))


def scale_bar(span, zoom):
    """Largest round reference distance fitting the centre of the footer."""
    width = view_width(span, zoom)
    cm = next(d for d in (20, 10, 5, 2, 1, .5, .2, .1) if d*WIDTH <= 220*width)
    return f"{cm:g} cm", cm*WIDTH/width


def stage_layout(clean, rows=0):
    """Vertical camera shift and first clear model pixel below the controls."""
    if clean:
        return CLEAN_Y, -HEIGHT/2+22
    return REST_Y + rows*ROW_HEIGHT/2, -208 + rows*ROW_HEIGHT


def assembly_span(boxes, pivot, yaw, roll, clean, rows=0):
    """Fit rotated corners, including the nearer end of a tilted magazine.

    Keep the broadside width as a lower bound so turning end-on never
    magnifies the model. Hidden alternatives share the same camera.
    """
    offset, top = stage_layout(clean, rows)
    bottom = 286-22
    span = 0.
    for center, half in boxes:
        for signs in product((-1, 1), repeat=3):
            point = tuple(c+s*h-p for c,s,h,p in zip(center, signs, half, pivot))
            x, y, z = rotate_local(point, yaw, roll)
            depth = (180+x)/180
            margin = (CENTER_Y-top)*depth+offset if z > 0 else (bottom-CENTER_Y)*depth-offset
            span = max(span, abs(point[0])*2.14, abs(y)*WIDTH/(790*depth), abs(z)*WIDTH/margin)
    return span


def project(point, pivot, yaw, span, zoom, roll=0, *, clean=False, rows=0):
    """Project a mesh-local point through the turntable's horizontal-FOV camera."""
    x, y, z = rotate_local((v-c for v, c in zip(point, pivot)), yaw, roll)
    depth = 180 + x
    scale = WIDTH / view_width(span, zoom)
    px = y * scale * 180/depth
    offset = 0 if zoom and not rows else stage_layout(clean, rows)[0]
    py = CENTER_Y + (offset - z*scale) * 180/depth
    return px, py
