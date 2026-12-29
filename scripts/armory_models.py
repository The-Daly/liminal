"""One visual identity across field weapons, armory racks and dropped stacks."""
from long_gun_view import PROFILES, magazine_mesh, muzzle_offset, optic_offset
from field_attachments import LIGHT, MUZZLES, OPTICS

PARTS = {**OPTICS, **MUZZLES, LIGHT: "FieldLight"}


def fitting_offset(profile, mesh):
    if mesh in OPTICS.values():
        return optic_offset(profile)
    if mesh in MUZZLES.values():
        return muzzle_offset(profile)
    return (0., 0., 0.)

MESHES = {key: tuple(filter(None, (profile.mesh, magazine_mesh(profile))))
          for key, profile in PROFILES.items()}
MESHES["weapon_service_pistol"] = ("ServicePistol",)

# Centre of the displayed silhouette, in station metres. The service pistol
# uses a first-person camera pivot, so never place any of these by pivot.
RACK = (
    ("weapon_survey_rifle", -4.952, 2.04),
    ("weapon_pipe_shotgun", -4.952, 1.66),
    ("weapon_sawed_off", -4.952, 1.34),
    ("weapon_service_pistol", -4.952, 1.01),
)
RACK_Y = -5.145


def cradle_pose(body_center, assembly_center, half):
    """Return uniform scale and translation from the upper rack pivot, in cm.

    Keep the bare silhouette on the hooks. Slide only as far as necessary
    to clear a frame edge; shrink only if the whole assembly cannot fit.
    """
    scale = min(1., 73./half[0], 17./half[2])
    shift = [-v*scale for v in body_center]
    for axis, limit in ((0,73.), (2,17.)):
        spare = max(0., limit-half[axis]*scale)
        center = assembly_center[axis]*scale
        shift[axis] = max(-spare-center, min(spare-center, shift[axis]))
    return scale, tuple(shift)
