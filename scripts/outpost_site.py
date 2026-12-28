"""Unstocked south-facing wall in the single-entry layer 3 bay (9, 1)."""
from ingress_sites import Site


# Floor pivot in metres. Allow 15 mm for skirting. Returns at local X +/-3.20
# leave a 6 m furniture span. The opening follows the trail, not the bay centre.
SITE = Site(3, -382.20, -246.08, "Outpost")
DOOR_X = -1.25
WALLS = ((-3.2, -2.5, .16, 5.16), (3.2, -2.5, .16, 5.16),
         (-2.685, -5., .87, .16), (1.435, -5., 3.37, .16))
FURNITURE = ((-2.30, -1.11, 1.21, 2.22), (-1.21, -.36, .86, .72),
             (-1.21, -1.01, .57, .6), (1.85, -.32, 1.98, .64))
LOOSE = {"water": (-.44, -1.48), "battery": (.62, -.78)}
RIFLE_SPOT = (1.88, -1.12)
