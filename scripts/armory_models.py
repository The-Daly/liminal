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
