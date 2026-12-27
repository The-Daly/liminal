"""Three cold radiators on the original Level 0 floor. UE metres, yaw degrees."""
from math import cos, radians, sin


MODEL = "OfficeRadiator"
# Wallpaper face at the floor, not wall centre. Local -Y points into the room.
# First the west return seen from spawn, then the north faces of two piers.
# Leave the entire cable clear of the new low return and overhead fascia.
SITES = ((-2.520, -118.680, 90),
         (-16.240, -178.535, 180),
         (37.760, -172.535, 180))

# Body and valve only. The thin wall conduit isn't a freestanding obstacle.
# Width and depth are local to the mesh, even when rotated in world space.
BLOCK = (0., -.109, 1.10, .218, .862)


def radiators(layer=0):
    """Yield (mesh suffix, x, y, yaw), as in threshold_furniture.offices."""
    if layer == 0:
        for x, y, yaw in SITES:
            yield MODEL, x, y, yaw


def footprints(eye):
    """Pawn contacts for furniture_footprints(scene), already in world space."""
    dx, dy, w, d, _ = BLOCK
    for x, y, yaw in SITES:
        a = radians(yaw)
        yield x+dx*cos(a)-dy*sin(a), y+dx*sin(a)+dy*cos(a), eye, w, d, yaw
