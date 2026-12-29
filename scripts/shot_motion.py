"""Time-based first-person animation. Never feeds back into camera aim or traces."""
from math import cos, radians, sin

from armory_catalog import CASE_CONTACTS, DRUM_CONTACTS, PORTABLE
from long_gun_view import PROFILES, magazine_mesh


# Duration, rear travel and lift multipliers for the animation curves.
FEEL = {
    "Field": (.225, 1., 1.), "Compact": (.19, .82, .9),
    "Marksman": (.28, 1.12, 1.15), "Long": (.34, 1.23, 1.28),
    "Support": (.26, 1.05, .79),
}
TIMING = {key: FEEL[entry.family] for key, entry in PORTABLE.items()}
TIMING.update(weapon_service_pistol=(.185,.68,1.27), weapon_survey_rifle=FEEL["Field"],
              weapon_pipe_shotgun=(.365,1.18,1.22), weapon_sawed_off=(.32,1.09,1.32))


def _ease(x):
    x = min(1., max(0., x))
    return x*x*(3-2*x)


SHOTGUNS = ("weapon_pipe_shotgun", "weapon_sawed_off")


def handle_cycle(age, origin, rest, *, modern):
    """Camera-only handle and firing palm tracks. Settle before the next shot."""
    reach = _ease((age-.035)/.14)*(1-_ease((age-.36)/.15))
    lift = _ease((age-.145)/.055)*(1-_ease((age-.32)/.065))
    pull = _ease((age-.195)/.06)*(1-_ease((age-.27)/.06))
    roll = (49 if modern else 56)*lift
    angle = radians(roll)
    x = origin-3.3*pull
    # Match each handle mesh's knob center, with clearance for the glove.
    dx, width, depth = (.3, 4.3, 3.1) if modern else (1.4, 4.4, 2.9)
    grip = (x-dx, width*cos(angle)+depth*sin(angle)+1, width*sin(angle)-depth*cos(angle)-1.6)
    palm = tuple(a+(b-a)*reach for a,b in zip(rest,grip))
    arc = 4*reach*(1-reach)
    return x, roll, reach, (palm[0],palm[1]+3*arc,palm[2]-1.5*arc)


def round_exchange(t, rest, *, pose_time=None):
    """Keep the hand at the pouch across repeat boundaries, not on the barrel."""
    if pose_time is None:
        pose_time = t
    pouch = (6., -18., -34.)
    release = _ease(pose_time/.17)*(1-_ease((pose_time-.82)/.18))
    start = tuple(a+(b-a)*release for a,b in zip(rest,pouch))
    reach = _ease((t-.18)/.25)*(1-_ease((t-.68)/.25))
    seat = _ease((t-.46)/.2)
    arc = 4*reach*(1-reach)
    target = (1., -10.+7*seat, 6.-4*seat)
    x, y, z = (a+(b-a)*reach for a,b in zip(start, target))
    palm = (x, y-5*arc, z)
    if not .18 <= t < .66:
        return palm, None
    return palm, ((x-1., palm[1]+4.6, z+2.5), -12*(1-seat))


def forearm_travel(item, age):
    """The support hand follows the grip after the initial recoil impulse."""
    if item not in SHOTGUNS:
        return 0.
    duration, travel = (.34, 3.1) if item == SHOTGUNS[0] else (.29, 2.6)
    phase = age / duration
    return travel * _ease((phase-.18)/.32) * (1-_ease((phase-.56)/.44))


def shell_hand(item, t, palm):
    """Move the wrist and prop together before releasing the shell."""
    if item not in SHOTGUNS:
        return palm
    seat = _ease((t-.46)/.19)*(1-_ease((t-.65)/.19))
    x,y,z = palm
    return x-4*seat, y+2*seat, z+6*seat


def shell_pose(item, t, palm):
    """Follow the gloved fingers, then disappear behind the receiver."""
    if item not in SHOTGUNS or not .25 <= t < .65:
        return None
    x,y,z = palm
    seat = _ease((t-.46)/.19)
    return (x+1, y-2, z+4+3*seat), 12*(1-seat)


def slide_travel(age):
    """Camera prop travel in cm. A brief dwell keeps the accent visible at 30 fps."""
    return 3.1 * _ease(age/.026) * (1 - _ease((age-.037)/.061))


def pistol_exchange(t):
    """Grip-local cm, with the support palm following the magazine heel."""
    reach = pistol_reach(t)
    drop = 11*_ease((t-.26)/.16)*(1-_ease((t-.49)/.19))
    arc = 4*reach*(1-reach)
    palm = (40.-6*reach, 10.+4.6*reach-5*arc, -19.-6*reach-drop-3*arc)
    return (35.9,14.3,-14.9-drop), palm


def pistol_reach(t):
    """Release the two-hand pose before the insert moves; recover after seating."""
    return _ease(t/.26)*(1-_ease((t-.68)/.32))


def reload_pose(item, t):
    """Three overlapping tracks: weapon cant, supporting wrist, loose insert."""
    def pulse(start, peak, release, end):
        return _ease((t-start)/(peak-start))*(1-_ease((t-release)/(end-release)))

    if not 0 < t < 1:
        return 0., 0., 0.
    cant = pulse(0., .26, .68, 1.)
    seat = pulse(.55, .68, .7, .82)
    if item == "weapon_service_pistol":
        return .9*cant-.16*seat, 0., 0.
    if item in SHOTGUNS:
        reach = pulse(.06,.44,.66,.94)
        return .86*cant-.08*seat, reach, 0.
    reach = pulse(.045,.28,.72,.96)
    key = item.removeprefix("weapon_ld_")
    if key in CASE_CONTACTS:
        return .9*cant-.13*seat, reach, pulse(.28,.43,.55,.71)
    if key in DRUM_CONTACTS:
        return .86*cant-.11*seat, reach, pulse(.28,.45,.52,.7)
    insert = pulse(.28,.46,.5,.68) if magazine_mesh(PROFILES[item]) else 0.
    return .84*cant-.09*seat, reach, insert


# Art-directed recovery, travel and lift for the fixed range cradles.
MOUNT_TIMING = {
    "nsv": (.31, .90, .74), "m2hb": (.35, 1.03, .63), "kpvt": (.38, 1.1, .56),
    "m240": (.24, .76, .92), "m242": (.41, 1.16, .48),
    "pkmt": (.27, .83, .68), "m60d": (.29, .86, .82),
}


def _timing(item):
    return MOUNT_TIMING[item] if item in MOUNT_TIMING else TIMING[item]


def smoke_profile(item, quiet, aim):
    """Lifetime and peak opacity. Short actions clear faster between shots."""
    duration, travel, _ = _timing(item)
    lifetime = .29 + .66*duration
    density = (.15 + .11*travel)*(1-.22*aim)
    return (lifetime*.7, density*.4) if quiet else (lifetime, density)


def smoke_curl(t, trailing):
    """A short sideways eddy, strongest as the two wisps separate."""
    t = min(1., max(0., t))
    return (1.7 if trailing else -2.8) * sin(6.28*t) * (4*t*(1-t))


def wisp(t, trailing):
    """Forward travel fraction, rise in cm, card scale and opacity envelope."""
    t = min(1., max(0., t))
    spread = t*(2-t)
    if trailing:
        return spread, 17*t+4*t*t, .065+.18*spread, 1-_ease((t-.06)/.94)
    return spread, 30*t+6*t*t, .09+.26*spread, 1-_ease(t)


def motion(item, age, aim, shot, interval=1.):
    # Every playable action settles within two firing intervals. Carry the
    # previous impulse through its natural recovery without stacking forever.
    current = _impulse(item, age, aim, shot)
    if age + interval >= _timing(item)[0]:
        return current
    tail = _impulse(item, age + interval, aim, shot-1)
    return tuple(a+b for a,b in zip(current, tail))


def _impulse(item, age, aim, shot):
    duration, travel, rise = _timing(item)
    t = age/duration
    if t >= 1 or t < 0:
        return 0., 0., 0.
    # Shoulder compression leads the barrel; a small undershoot settles back to zero.
    push = (.33+.67*_ease(t/.12))*(1-_ease((t-.12)/.57))
    lift = (.08+.92*_ease(t/.24))*(1-_ease((t-.24)/.49))
    lift -= .095*_ease((t-.63)/.15)*(1-_ease((t-.78)/.22))
    twist = sin(shot*2.4)*_ease(t/.3)*(1-_ease((t-.3)/.66))
    return travel*push*(1-.33*aim), rise*lift*(1-.39*aim), twist*(1-.55*aim)
