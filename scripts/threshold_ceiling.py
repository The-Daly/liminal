"""Upper Level 0 suspended ceiling. All dimensions are in metres."""

HEIGHT = 2.78
PITCH = .60
RAIL = .012
FLANGE = .003
HALF = 5 * PITCH


def fixtures(i, j, x, y):
    """Yield (x, y, z, width, depth, height, finish) for one 6 m bay."""
    yield x, y, HEIGHT + .07, 6, 6, .14, "acoustic"

    # Split the perimeter tees equally between neighbours. The perpendicular
    # runners sit one flange lower, so their intersections never z-fight.
    for row in range(-5, 6):
        offset = row * PITCH
        width = RAIL
        if abs(row) == 5:
            offset -= (1 if row > 0 else -1) * RAIL / 4
            width /= 2
        yield x, y + offset, HEIGHT - FLANGE/2, 6, width, FLANGE, "trim_zero"

    # Keep entire runs of lamps aligned down a corridor. Most occupy two
    # adjoining squares; the occasional single-bay run keeps its centre tee.
    double = i % 4 != 2
    lamp_columns = (-3, 2)
    rows = (-2.5 * PITCH, 2.5 * PITCH)
    runner_z = HEIGHT - 1.5*FLANGE
    for col in range(-5, 5):
        u = x + (col + .5) * PITCH
        start = -HALF
        if double and col in lamp_columns:
            for v in rows:
                end = v - PITCH/2
                yield u, y + (start + end)/2, runner_z, RAIL, end - start, FLANGE, "trim_zero"
                start = v + PITCH/2
        yield u, y + (start + HALF)/2, runner_z, RAIL, HALF - start, FLANGE, "trim_zero"

    # The surrounding grid forms the reveal. One uninterrupted diffuser
    # fills each opening just shy of the lower lip, without a hanging box.
    width = (2 if double else 1) * PITCH - RAIL
    for col, runner in enumerate(lamp_columns):
        u = (runner + (.5 if double else 1)) * PITCH
        for row, v in enumerate(rows):
            dim = (83*i + 29*j + 17*col + 7*row) % 31 < 3
            key = "ballast_dim" if dim else "ballast"
            yield x + u, y + v, HEIGHT - .0025, width, PITCH - RAIL, .005, key
