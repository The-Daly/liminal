"""Distance-driven ladder pose. Metres, degrees, +X toward rungs, +Y right, +Z up."""
from dataclasses import dataclass
from math import acos, atan2, cos, degrees, hypot, pi, radians, sin, sqrt, tau


RUNG_PITCH = .300
FIRST_RUNG = .234
RUNG_X = .48
STRIDE = 2 * RUNG_PITCH
LENGTHS = {("shoulder", "elbow"): .325, ("elbow", "wrist"): .270,
           ("hip", "knee"): .445, ("knee", "ankle"): .440}
LIMITS = {"hip": (0., 120.), "knee": (3., 145.), "ankle": (-38., 42.),
          "shoulder": (0., 170.), "elbow": (3., 150.), "wrist": (0., 40.)}
_GRIP = .095
_BOOT = (.145, 0., -.092)  # ankle to forefoot support axis
_DOWN = (0., 0., -1.)
_SWING = .46  # in rungs; leaves .04 between successive limb releases
Vec = tuple[float, float, float]


def cadence(descending: bool = False) -> float:
    """Suggested travel speed in rungs/second. Hold distance fixed to pause."""
    return 1.25 if descending else 1.50


@dataclass(frozen=True)
class Pose:
    head_xyz: Vec
    torso_yaw: float
    pelvis_yaw: float
    lean: float
    pelvis_xyz: Vec
    hands: dict[int, Vec]
    feet: dict[int, Vec]
    hand_planted: dict[int, bool]
    foot_planted: dict[int, bool]
    joints: dict[int, dict[str, Vec]]
    angles: dict[int, dict[str, float]]


def _add(a, b):
    return a[0]+b[0], a[1]+b[1], a[2]+b[2]


def _sub(a, b):
    return a[0]-b[0], a[1]-b[1], a[2]-b[2]


def _scale(v, s):
    return v[0]*s, v[1]*s, v[2]*s


def _dot(a, b):
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]


def _angle(a, b):
    return degrees(acos(max(-1., min(1., _dot(a,b)/(hypot(*a)*hypot(*b))))))


def _hinge(root, target, first, second, pole):
    """Analytic two-link IK: intersect bone spheres in the pole plane."""
    ray = _sub(target, root)
    d = hypot(*ray)
    if not abs(first-second) < d < first+second:
        raise ValueError("Unreachable ladder contact for these bone lengths")
    axis = _scale(ray, 1./d)
    lateral = _sub(pole, _scale(axis, _dot(pole, axis)))
    along = (first*first - second*second + d*d)/(2*d)
    radius = sqrt(max(0., first*first - along*along))
    return _add(root, _add(_scale(axis, along), _scale(lateral, radius/hypot(*lateral))))


def _pitch(v, angle):
    s, c = sin(angle), cos(angle)
    return v[0]*c-v[2]*s, v[1], v[0]*s+v[2]*c


def _pair(center, offset, yaw):
    turn = radians(yaw)
    return _add(center, (-offset*sin(turn), offset*cos(turn), 0.))


def _pulse(t):
    return sin(pi*t)**2 if 0. < t < 1. else 0.


def _phase(r):
    # Keep plant decisions stable at exact seams after adding whole cycles.
    return round(r % 2., 12) % 2.


def _contact(cycle, side, hand, descending):
    # Touchdowns: L boot, L grip, R boot, R grip. While planted, adding
    # the signed root rise to z recovers one fixed ladder-space rung.
    offset = .5 if hand else 0.
    age = _phase(cycle - offset - (1 if side > 0 else 0))
    swing = (age - (2.-_SWING))/_SWING
    u = max(0., swing)
    reach = u*u*u*(10.+u*(-15.+6.*u))
    z = FIRST_RUNG + ((6 if hand else 1)-offset-age)*RUNG_PITCH + reach*STRIDE
    # Phase in the direction of movement, including anticipation before lift
    # and follow-through after planting. Use the nearest copy of this swing.
    phase = (_phase(age + _SWING/2 + 1.)-1.)/_SWING + .5
    return z, swing <= 0., 1.-phase if descending else phase


def _leg(hip, side, z, phase, descending):
    foot = (RUNG_X, side*.122, z)
    ankle = _sub(foot, _BOOT)
    knee = _hinge(hip, ankle, LENGTHS["hip","knee"], LENGTHS["knee","ankle"],
                  (1., side*.48, 0.))
    if 0. < phase < 1.:
        # Release the planted chain. Drive the thigh first, then fold the
        # lower leg underneath it. FK carries the free boot, not a sliding IK pin.
        wave = _pulse(phase)
        lead = radians(2.5 if descending else 5.) * wave * (1.5-phase)
        fold = radians(19. if descending else 22.) * wave
        thigh, shin = _sub(knee, hip), _sub(ankle, knee)
        knee = _add(hip, _pitch(thigh, lead))
        ankle = _add(knee, _pitch(shin, lead-fold))
        foot = _add(ankle, _BOOT)
    return knee, ankle, foot


def _arm(shoulder, side, z, phase, descending):
    # Scapula lifts before the elbow flares. The wrist settles after gripping.
    shoulder = _add(shoulder, (.009, 0., .020))
    lift = _pulse(phase+.16)
    shoulder = _add(shoulder, _scale((.016, 0., .025), lift))
    flare = _pulse(phase+.065)
    bend = min(LIMITS["wrist"][1], (13. if descending else 10.) + 14.*_pulse(phase-.075))
    peel = _pulse(phase)
    grip = (RUNG_X-.105*peel, side*(.20+.023*peel), z+.018*peel)
    # Treat forearm and palm as one virtual link at the requested wrist
    # angle. Resolve the real wrist on that chord without moving the grip.
    fore = LENGTHS["elbow","wrist"]
    chord = sqrt(fore*fore + _GRIP*_GRIP + 2.*fore*_GRIP*cos(radians(bend)))
    elbow = _hinge(shoulder, grip, LENGTHS["shoulder","elbow"], chord,
                   (-.15, side*(.52+.28*flare), -1.))
    wrist = _hinge(elbow, grip, fore, _GRIP, _sub(shoulder, elbow))
    return shoulder, elbow, wrist, grip


def sample(rungs: float, descending: bool = False) -> Pose:
    """Sample distance from mount, not elapsed time. Backtrack with the same flag."""
    cycle = _phase(-rungs if descending else rungs)
    beat = pi*cycle
    pelvis_yaw = 5.5*cos(beat+.40)
    torso_yaw = -7.2*cos(beat+.56)
    lean = (9. if descending else 12.) + 1.1*cos(2.*beat+.35)
    pelvis = ((-.018 if descending else -.005)+.006*sin(2.*beat),
              -.029*cos(beat-.45), .902+.009*cos(2.*beat))
    chest = _add(pelvis, _pitch((0., 0., .49), -radians(lean)))
    head = (.004*sin(2.*beat-.16), pelvis[1]*.24, .003*cos(2.*beat-.22))
    hands, feet = {}, {}
    planted_hands, planted_feet = {}, {}
    joints, angles = {}, {}
    for side in (-1, 1):
        hip = _pair(pelvis, side*.096, pelvis_yaw)
        shoulder = _pair(chest, side*.183, torso_yaw)
        z, planted_feet[side], phase = _contact(cycle, side, False, descending)
        knee, ankle, feet[side] = _leg(hip, side, z, phase, descending)
        z, planted_hands[side], phase = _contact(cycle, side, True, descending)
        shoulder, elbow, wrist, hands[side] = _arm(shoulder, side, z, phase, descending)
        joints[side] = dict(hip=hip, knee=knee, ankle=ankle,
                            shoulder=shoulder, elbow=elbow, wrist=wrist)
        thigh, shin = _sub(knee, hip), _sub(ankle, knee)
        arm, fore = _sub(elbow, shoulder), _sub(wrist, elbow)
        angles[side] = dict(hip=_angle(_DOWN, thigh), knee=_angle(thigh, shin),
                            ankle=degrees(atan2(-shin[0], -shin[2])),
                            shoulder=_angle(_DOWN, arm), elbow=_angle(arm, fore),
                            wrist=_angle(fore, _sub(hands[side], wrist)))
        # Do not paper over a bad rig edit by clamping reported angles while
        # leaving a hyperextended chain or moving the rung under a planted hand.
        for name, angle in angles[side].items():
            low, high = LIMITS[name]
            if not low <= angle <= high:
                raise ValueError(f"Ladder {name} angle outside rig limits: {angle}")
    return Pose(head, torso_yaw, pelvis_yaw, lean, pelvis, hands, feet,
                planted_hands, planted_feet, joints, angles)
