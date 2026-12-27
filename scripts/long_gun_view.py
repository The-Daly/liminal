"""Field viewmodel art direction. Camera-local UE centimetres, +X forward."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Profile:
    mesh: str
    muzzle_x: float
    crest: float
    grip: tuple[float, float, float]
    support: tuple[float, float, float]
    recoil: float


PROFILES = {
    "weapon_survey_rifle": Profile("DisplayCarbine", 44.66, 4.75, (-11.9, 0, -11.8),
                                   (13.4, -1., -4.4), 1.),
    "weapon_pipe_shotgun": Profile("PipeShotgun", 53.9, 3.4, (-18.4, 0, -6.2),
                                   (12.1, -1., -4.95), 1.22),
    "weapon_sawed_off": Profile("SawedOff", 32.7, 3.4, (-18.4, 0, -6.2),
                                (12.1, -1., -4.95), 1.4),
}

# Only the hollow field meshes have an open centre at this shared height.
OPTIC_MESH = {"Reflex": "FieldReflex", "Scope": "FieldScope"}
OPTIC_CENTER = 7.6


def mounted(profile, optic, light):
    parts = {profile.mesh, "Glove", "Support"}
    if profile.mesh == "DisplayCarbine":
        parts.add("SurveyMagazine")
    if optic in OPTIC_MESH:
        parts.add(optic)
    if light:
        parts.add("FieldLight")
    return parts


def pose(profile, optic, aim, kick, lower):
    """Return a pivot offset and (pitch, yaw, roll) relative to the camera."""
    blend = aim * aim * (3 - 2 * aim) * (1 - lower)
    hip = 1 - blend
    impulse = profile.recoil * (kick / .17) ** 2
    sight = OPTIC_CENTER if optic in OPTIC_MESH else profile.crest + .55
    offset = (38 + 5 * hip - 3.2 * impulse + 4 * lower,
              14 * hip + .65 * impulse - 5 * lower,
              -13.3 * hip - sight * blend + 1.35 * impulse - 3 * lower)
    angles = (2.2 * hip + 4.1 * impulse + 3 * lower,
              -9.5 * hip + .95 * impulse - 15 * lower,
              -3 * hip - 2.1 * impulse + 57 * lower)
    return offset, angles


def loading(profile, lower):
    """Cosmetic motion only. Keep the support sleeve with the moving insert."""
    x, y, z = profile.support
    if profile.mesh == "DisplayCarbine":
        drop = 6 * lower
        return drop, (x + (3.5 - x) * lower, y,
                      z + (-14 - z) * lower - drop - 18 * lower * (1 - lower))
    return 0., (x - 7 * lower, y, z - 4 * lower)
