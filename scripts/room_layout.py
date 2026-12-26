"""Station quarters C. World metres; +X is the gallery wall's facing direction."""

# Floor pivots except for the two display ledges, hanging pegs and wall art.
SITES = {
    "cot":     (-17.82, -69.52, 0., 0),
    "storage": (-14.28, -68.74, 0., -90),
    "cooker":  (-18.02, -75.30, 0., 90),
    "print":   (-19.88, -72., 1.77, 0),
    "lights":  (-19.88, -72., 2.78, 0),
    "lamp":    (-19.13, -68.98, 0., 0),
    "coat":    (-14.92, -75.82, 2.09, 90),
    "sweater": (-13.72, -75.82, 2.09, 90),
    "hat":     (-19.58, -73.62, 1.14, 0),
    "curio":   (-19.58, -70.38, 1.14, 0),
}


def _floor():
    # Inlay the runner rather than stacking colliding layers above the walk plane.
    w, d = 8., 8.
    for inner_w, inner_d, key in (
        (4.16, 2.16, "carpet"), (4.10, 2.10, "skirting"),
        (3.92, 1.92, "blue"), (3.88, 1.88, "trim_zero"),
        (3.82, 1.82, "blue"), (3.78, 1.78, "bone"),
    ):
        for s in (-1, 1):
            yield -16, -72+s*(d+inner_d)/4, -.1, w, (d-inner_d)/2, .2, key
            yield -16+s*(w+inner_w)/4, -72, -.1, (w-inner_w)/2, inner_d, .2, key
        w, d = inner_w, inner_d
    # Paired selvage stripes at the two short ends.
    for span, key in ((.12, "blue"), (.045, "ochre"), (.055, "blue"), (.025, "trim_zero")):
        for s in (-1, 1):
            yield -16+s*(w-span)/2, -72, -.1, span, d, .2, key
        w -= 2*span
    yield -16, -72, -.1, w, d, .2, "blue"


def _entrance():
    # Stop the interior ceiling at the partition. Close its station face up to
    # the taller hall roof, preserving a clear 2.40 x 2.55 m opening.
    yield -12.08, -72, 2.645, .16, 2.4, .19, "metal"
    yield -12.08, -72, 2.904, .16, 2.4, .328, "ink"
    yield -12.08, -72, 3.734, .16, 2.4, 1.332, "metal"
    for s in (-1, 1):
        y = -72+s*2.6
        yield -12.08, y, 2.2, .16, 2.8, 4.4, "bone"
        yield -12.19, -72+s*1.27, 1.275, .06, .14, 2.55, "metal"
        yield -12.228, -72+s*1.29, 1.275, .016, .022, 2.55, "trim_zero"
        for z, h, depth, key in ((.565, .83, .035, "olive"), (.075, .15, .06, "skirting"),
                                 (1.02, .08, .05, "trim_zero"), (2.98, .18, .07, "bone")):
            yield -12.16-depth/2, -72+s*2.61, z, depth, 2.54, h, key
    yield -12.19, -72, 2.625, .06, 2.68, .15, "metal"
    yield -12.228, -72, 2.64, .016, 2.62, .022, "trim_zero"


def _gallery():
    # Keep this field planar for any print and all four wire anchors.
    yield -19.94, -72, 1.7, .12, 8., 3.4, "blue"
    yield -19.855, -72, .405, .05, 4.32, .81, "skirting"
    yield -19.841, -72, .84, .078, 4.32, .06, "trim_zero"
    for s in (-1, 1):
        y = -72+s*3.02
        yield -19.79, y, 1.7, .18, 1.72, 3.4, "bone"
        yield -19.679, y, .075, .042, 1.72, .15, "skirting"
        yield -19.67, -72+s*2.217, 1.645, .06, .114, 2.99, "trim_zero"
        for offset in (.16, .225, .29):
            yield -19.688, -72+s*(2.16+offset), 1.645, .024, .024, 2.99, "olive"
    yield -19.764, -72, 3.27, .232, 4.32, .26, "skirting"
    yield -19.632, -72, 3.17, .032, 4.56, .06, "trim_zero"

    for site in ("hat", "curio"):
        x, y, top, _ = SITES[site]
        yield x, y, top-.025, .6, .76, .05, "bone"
        yield x+.31, y, top-.025, .02, .76, .05, "trim_zero"
        for s in (-1, 1):
            # Dark metal shelf brackets with stepped gussets.
            by = y+s*.272
            yield x-.281, by, top-.15, .038, .055, .2, "metal"
            yield x-.032, by, top-.068, .46, .055, .036, "metal"
            for i in range(3):
                length = .205-i*.06
                yield x-.262+length/2, by, top-.111-i*.05, length, .027, .05, "metal"


def _alcove(x, side, span, finish, depth):
    """Shallow returns and a stepped pelmet on the north (+1) or south wall."""
    wall = -72+side*3.88

    def panel(cx, z, width, h, start, end, key):
        return cx, wall-side*(start+end)/2, z, width, end-start, h, key

    yield panel(x, 1.55, span, 3.1, 0, .06, finish)
    yield panel(x, .07, span, .14, .06, .089, "skirting")
    for s in (-1, 1):
        cx = x+s*(span/2+.055)
        yield panel(cx, 1.55, .11, 3.1, 0, depth, "bone")
        yield panel(cx, 1.55, .032, 3.1, depth, depth+.014, "trim_zero")
        yield panel(cx, .095, .13, .19, depth+.014, depth+.032, "skirting")
    yield panel(x, 3.19, span+.22, .18, 0, depth+.035, "bone")
    yield panel(x, 3.124, span+.22, .048, depth+.035, depth+.057, "trim_zero")


def shell():
    """Yield expedition_scene boxes (x, y, z, width, depth, height, material)."""
    yield from _floor()
    yield from _entrance()
    yield from _gallery()
    yield -16.08, -72, 3.5, 7.84, 8., .2, "acoustic"
    for s in (-1, 1):
        yield -16.02, -72+s*3.94, 1.7, 7.72, .12, 3.4, "wallpaper"
        yield -16.02, -72+s*3.66, 3.34, 7.36, .44, .12, "skirting"
        yield -16.02, -72+s*3.41, 3.37, 7.36, .06, .06, "trim_zero"
        for i in range(1, 4):
            yield -15.904, -72+s*i, 3.389, 7.488, .022, .022, "trim_zero"
    # Shallow ceiling rose and diffuser over the centre of the runner.
    yield -16, -72, 3.357, 1.52, .68, .086, "metal"
    yield -16, -72, 3.295, 1.42, .58, .038, "bone"
    yield -16, -72, 3.265, 1.34, .50, .022, "glow"

    yield from _alcove(-17.85, 1, 3.22, "olive", .32)
    yield from _alcove(SITES["storage"][0], 1, 2.48, "blue", .42)
    yield from _alcove(SITES["cooker"][0], -1, 2.38, "cement", .38)
    yield from _alcove(-14.32, -1, 2.86, "olive", .32)
    # Reeded bed head, picture rail and narrow vent above the utility niche.
    x, y, _, _ = SITES["cot"]
    yield x, y, .39, 1.3, 2.52, .78, "SetCollision"
    for i in range(-8, 9):
        yield x+i*.119, -68.192, .83, .099, .024, 1.38, "trim_zero"
    yield x, -68.204, 1.555, 2.12, .048, .07, "bone"
    yield -14.32, -75.7, 2.365, 2.86, .24, .065, "trim_zero"
    yield -14.32, -75.565, 2.365, 2.86, .03, .065, "bone"
    cx = SITES["cooker"][0]
    yield cx, -75.8, 2.79, 1.72, .04, .36, "ink"
    for i in range(-2, 3):
        yield cx, -75.75, 2.79+i*.062, 1.64, .06, .024, "metal"
