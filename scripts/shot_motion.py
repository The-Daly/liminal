"""Time-based first-person animation. Never feeds back into camera aim or traces."""
from math import sin

from armory_catalog import PORTABLE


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


def motion(item, age, aim, shot):
    duration, travel, rise = TIMING[item]
    t = age/duration
    if t >= 1 or t < 0:
        return 0., 0., 0.
    # Shoulder compression leads the barrel; a small undershoot settles back to zero.
    push = (.33+.67*_ease(t/.12))*(1-_ease((t-.12)/.57))
    lift = (.08+.92*_ease(t/.24))*(1-_ease((t-.24)/.49))
    lift -= .095*_ease((t-.63)/.15)*(1-_ease((t-.78)/.22))
    twist = sin(shot*2.4)*_ease(t/.3)*(1-_ease((t-.3)/.66))
    return travel*push*(1-.33*aim), rise*lift*(1-.39*aim), twist*(1-.55*aim)
