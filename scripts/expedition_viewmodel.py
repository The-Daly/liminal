"""Camera-local meters for the first-person service pistol and field glove."""

MUZZLE = (.605, .143, -.088)
SIGHT = (.5535, .143, -.043)
ADS_SECONDS = .24


def aim_fraction(current, held, dt):
    """Travel between point firing and the authored sight picture."""
    step = max(0,dt) / ADS_SECONDS
    return min(1,current+step) if held else max(0,current-step)
