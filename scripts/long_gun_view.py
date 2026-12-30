"""Field viewmodel art direction. Camera-local UE centimetres, +X forward."""
from dataclasses import dataclass
from math import cos, radians, sin
from armory_catalog import (CASE_CONTACTS, COMPACT_GRIPS, CURVED_CONTACTS, DRUM_CONTACTS, GRIP_X,
                            FIXED_FEED, LONG_GRIPS, MAG_CONTACTS, MARKS_GRIPS, PORTABLE,
                            SHADOW_GRIPS, mesh_name)
from field_attachments import DRIFT, DRIFT_LIFT, MUZZLES


@dataclass(frozen=True)
class Profile:
    mesh: str
    muzzle_x: float
    crest: float
    grip: tuple[float, float, float]
    support: tuple[float, float, float]
    recoil: float
    rise: float = 0.
    forward: float = 0.
    optic_x: float = 0.


PROFILES = {
    "weapon_survey_rifle": Profile("DisplayCarbine", 44.66, 4.75, (-11.9, 0, -11.8),
                                   (13.4, -1., -4.4), 1., optic_x=3.5),
    "weapon_pipe_shotgun": Profile("PipeShotgun", 53.9, 3.4, (-18.4, 0, -6.2),
                                   (12.1, -1., -4.95), 1.22),
    "weapon_sawed_off": Profile("SawedOff", 32.7, 3.4, (-18.4, 0, -6.2),
                                (12.1, -1., -4.95), 1.4),
}

# Local art anchors sampled on the study FBXs, not their overall bounding boxes.
# (X shift, supporting surface Z) in cm for the shared field and preview plinths.
# Offset long bases past raised details so both feet contact the same surface.
_SEATS = {
    "m16a2": (-3., 8.), "727": (-1., 7.1), "m4a1": (5.5, 3.3),
    "416a5": (5.5, 4.4), "mcx": (9., 3.3), "spear": (5., 4.4),
    "scar_l": (0., 4.4), "scar_h": (5.5, 4.4), "mdr": (0., 4.08),
    "aug_a3": (6.5, 7.18), "g36": (0., 9.3), "qbz191": (4.5, 3.68),
    "type20": (11., 3.3), "ak74": (0., 3.1), "ak74u": (0., 3.),
    "ak101": (1., 3.), "ak102": (0., 3.), "ak103": (0., 3.),
    "ak104": (0., 3.), "ak105": (4., 3.), "ak12": (0., 3.9),
    "sa58": (0., 2.3), "velociraptor": (1.5, 4.85), "nl545": (0., 3.9),
    "mk47": (0., 4.5), "rd704": (0., 3.1), "val": (-3., 3.),
    "ash12": (0., 8.38), "op_sks": (0., 4.5), "adar": (-5., 3.4),
    "tx15": (5., 3.3), "vepr_hunter": (1., 2.24), "vsk94": (4., 3.95),
    "svd": (-5.5, 2.2), "svds": (-1.5, 4.03), "m21_sws": (0., 3.5),
    "m1a": (5., 2.), "sr25": (0., 3.5), "rsass": (0., 3.5),
    "vss": (-3.5, 3.), "m700": (2.5, 2.2), "sv98": (-2., 3.63),
    "dvl10": (-1., 3.23), "t5000": (-2.5, 3.83), "axmc": (-4.5, 4.13),
    "ak50": (-5.5, 5.03), "rpk74": (-7., 4.78), "rpk16": (0., 6.46),
    "pkm": (-8.3, 6.2), "m249": (-5.6, 7.33), "m60": (-13.4, 6.54),
    "rpdn": (-1.5, 6.26),
}
# The common plinth underside sits at 3.25 cm; seat it slightly into the ridges.
_SEAT_Z = 3.4

# Mid-grip points after model_armory_support's per-model span normalization.
_SUPPORT_GRIPS = {
    "rpk74": (-18.14, 0., -10.50), "rpk16": (-15.75, 0., -11.55),
    "pkm": (-21.76, 0., -12.58), "m249": (-19.42, 0., -13.43),
    "m60": (-13.42, 0., -12.79), "uk59l": (-18.31, 0., -13.11),
    "rpd": (-17.48, 0., -11.39), "rpdn": (-17.48, 0., -11.39),
}

_GRIP_CENTERS = {key: (x, -10.2) for key, x in GRIP_X.items()}
_GRIP_CENTERS.update(COMPACT_GRIPS | LONG_GRIPS | MARKS_GRIPS | SHADOW_GRIPS)

for item, art in PORTABLE.items():
    scale = art.half_span / 45
    reach = min(19, 13*scale)
    key = item.removeprefix("weapon_ld_")
    optic_x, surface = _SEATS.get(key, (0., _SEAT_Z))
    if key in _SUPPORT_GRIPS:
        palm = _SUPPORT_GRIPS[key]
    else:
        # Leave room for the curled finger pads in front of the grip.
        x, z = _GRIP_CENTERS[key]
        palm = (x - .95, 0., z)
    # The AUG's support glove wraps the angled handle, not the shell above it.
    support = (12.2, -.35, -8.8) if key == "aug_a3" else (reach, -1., -4.5)
    PROFILES[item] = Profile(mesh_name(item), float(art.half_span), art.crown,
                             palm, support, 1.,
                             rise=round(surface-_SEAT_Z, 2),
                             forward=min(10., max(0.,art.half_span-45.)), optic_x=optic_x)

# Only the hollow field meshes have an open centre at this shared height.
OPTIC_MESH = {"Reflex": "FieldReflex", "Scope": "FieldScope"}
OPTIC_CENTER = 7.6
REAR_FEED = {"Study_aug_a3", "Study_ash12", "Study_mdr"}


FIXED_MESHES = {PROFILES[item].mesh for item in FIXED_FEED}


def optic_offset(profile) -> tuple[float, float, float]:
    """Field and turntable placement in mesh-local UE centimetres."""
    return profile.optic_x, 0., profile.rise


def _scope_blend(aim, lower):
    t = max(0., min(1., (aim * (1 - lower) - .82) / .18))
    return t * t * (3 - 2 * t)


def _scope_clearance(profile, blend):
    # Keep the SA58's tall rear ring below the projected glass at full zoom.
    return 3.2 * blend if profile.mesh == "Study_sa58" else 0.


def scope_projection(profile, aim, lower):
    """Collapse optical depth only once the camera lines up with the eyepiece."""
    blend = _scope_blend(aim, lower)
    depth = 1 - .91 * blend
    # Project the rear ring (mesh X = -17.4) at a consistent camera distance.
    aligned_x = 17.5 - (38 + profile.forward) + 17.4 * depth
    clearance = _scope_clearance(profile, blend)
    return (profile.optic_x * (1 - blend) + aligned_x * blend, 0., profile.rise + clearance), depth


def muzzle_offset(profile) -> tuple[float, float, float]:
    """Centre of the cosmetic end face, before applying the parent's pose."""
    return float(profile.muzzle_x), 0., .2 if profile.mesh == "Study_tkpd" else 0.


def magazine_mesh(profile):
    if profile.mesh == "DisplayCarbine":
        return "SurveyMagazine"
    if profile.mesh.removeprefix("Study_") in MAG_CONTACTS:
        return profile.mesh + "_Mag"


def mounted(profile, optic, light, muzzle=None):
    parts = {profile.mesh, "Glove", "Support"}
    if magazine := magazine_mesh(profile):
        parts.add(magazine)
    if optic in OPTIC_MESH:
        parts.add(optic)
    if light:
        parts.add("FieldLight")
    if muzzle in MUZZLES.values():
        parts.add(muzzle)
    return parts


# These guards extend above the notch. Frame the gap, not the mesh bounds.
_NOTCH = {"Study_rpk74": 7.09, "Study_pkm": 7.74, "Study_m249": 8.96,
          "Study_m60": 7.95, "Study_uk59l": 8.68, "Study_rpk16": 8.03,
          "Study_rpd": 7.50, "Study_rpdn": 7.78, "Study_ash12": 10.08}


def pose(profile, optic, aim, kick, lower, motion=None, tip=None):
    """Return a pivot offset and (pitch, yaw, roll) relative to the camera."""
    blend = aim * aim * (3 - 2 * aim) * (1 - lower)
    hip = 1 - blend
    push, lift, twist = motion if motion is not None else ((kick/.17)**2, (kick/.17)**2, 0.)
    impulse = profile.recoil * lift * (DRIFT_LIFT if tip == MUZZLES[DRIFT] else 1.)
    sight = (OPTIC_CENTER + profile.rise if optic in OPTIC_MESH
             else _NOTCH.get(profile.mesh, profile.crest + .55))
    # Present the magazine beside the receiver, above the lower HUD edge.
    shotgun = lower if profile.mesh in ("PipeShotgun","SawedOff") else 0.
    present = lower if magazine_mesh(profile) else shotgun
    fixed = lower if profile.mesh in FIXED_MESHES else 0.
    rear = present if profile.mesh in REAR_FEED else 0.
    clearance = _scope_clearance(profile, _scope_blend(aim, lower)) if optic == "Scope" else 0.
    # Keep raised cheek pads behind the camera near plane while aiming.
    tuck = 10. * blend if profile.mesh == "Study_tkpd" else 0.
    if profile.mesh == "Study_sv98" and optic not in OPTIC_MESH:
        # The saddle lip is 34.6 cm behind the centered mesh pivot.
        tuck = 5. * blend
    elif profile.mesh == "Study_type20" and optic != "Scope":
        tuck = 7. * blend
    elif profile.mesh == "Study_mdr":
        tuck = 13. * blend
    offset = (38 + profile.forward + 5 * hip - 3.2 * profile.recoil * push + 4 * lower + 7 * present + 10 * rear + 9 * fixed - tuck,
              14 * hip + .45 * twist - 5 * lower - 5 * rear,
              -13.3 * hip - sight * blend + 1.35 * impulse - 3 * lower + 12 * present + 8 * rear + 6 * shotgun + 5 * fixed - clearance)
    # Show the rear magazine beside the firing wrist, not directly behind it.
    angles = (2.2 * hip + 4.1 * impulse + 3 * lower,
              -9.5 * hip + .72 * twist - 15 * lower - 29 * shotgun - 15 * rear,
              -3 * hip - 1.35 * twist + 57 * lower + 21 * present - 34 * shotgun - 64 * fixed)
    return offset, angles


def magazine_transform(profile, drop):
    """Pitch the shell about its palm contact, not the shared rifle pivot."""
    key = profile.mesh.removeprefix("Study_")
    contact = CURVED_CONTACTS.get(key) or DRUM_CONTACTS.get(key) or CASE_CONTACTS.get(key)
    if not drop or not contact:
        return (0., 0., -drop), 0.
    x, z = contact
    # Let the broad case clear the body before tipping it toward the viewer.
    if key in CASE_CONTACTS:
        travel = max(0., (drop-3.)/8.)
        pitch = -9.*travel*travel*(3.-2.*travel)
    else:
        pitch = (-13. if key in DRUM_CONTACTS else 17.)*sin(radians(90.*drop/11.))
    c, s = cos(radians(pitch)), sin(radians(pitch))
    return (x*(1-c)+z*s, 0., z*(1-c)-x*s-drop), pitch


def loading(profile, lower, insert=None):
    """Cosmetic motion only. Keep the support sleeve with the moving insert."""
    x, y, z = profile.support
    if magazine_mesh(profile):
        key = profile.mesh.removeprefix("Study_")
        px, pz = MAG_CONTACTS.get(key, (3.5, -14.))
        drop = 6 * lower if insert is None else 11 * insert
        if key in CASE_CONTACTS or key in DRUM_CONTACTS:
            y -= (4.6 if key in CASE_CONTACTS else 4.) * lower
        # Route the hand around the near side of the grip on rear-fed models.
        if profile.mesh in REAR_FEED:
            y -= 10 * (4 * lower * (1-lower))
        return drop, (x + (px - x) * lower, y,
                      z + (pz - z) * lower - drop - 18 * lower * (1 - lower))
    if profile.mesh in ("PipeShotgun","SawedOff"):
        return 0., (x-15*lower, y-1.5*lower, z-11*lower)
    travel = 4*lower*(1-lower)
    return 0., (x + (3-x)*lower, y-3.5*travel, z-6*lower-3*travel)
