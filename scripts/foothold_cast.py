"""Level 1 cast. All boxes are local, center-based meters, facing -X."""

import json
from pathlib import Path


_ROSTER = Path(__file__).resolve().parents[1] / "data/seed/npc_roster.seed.json"
_HOME = {
    "meg": "meg_archive_office",
    "bntg": "bntg_broken_trader_kiosk",
    "clippers": "clippers_route_wall",
}
# Neutral guest stations are placements only, not changes to allegiance.
_STATIONS = {
    "marrow_vell": "hub",
    "ozra_candle": "hub",
    "harlan_nightdesk": _HOME["bntg"],
    "maud_static": _HOME["clippers"],
    "calder_bellmark": _HOME["meg"],
    "elian_palecheck": _HOME["meg"],
}


def _figure(coat, trim, headwear, *gear, side=1, stance=.105, trousers="ink"):
    # Author tools above the bent palm at (-.29, .25, 1.15), then mirror
    # the entire pose for left-handed operators, including the lead boot.
    boxes = [
        (0, 0, .90, .27, .37, .11, "metal"),
        (0, 0, 1.19, .26, .39, .54, coat),
        (0, 0, 1.48, .28, .32, .09, trim),
        (-.03, 0, 1.635, .22, .22, .25, "skin"),
        (0, -.25, 1.20, .17, .13, .50, coat),
        (-.015, -.25, .90, .13, .11, .15, "ink"),
        (0, .25, 1.265, .17, .13, .37, coat),
        (-.095, .25, 1.095, .32, .14, .13, coat),
        (-.29, .25, 1.10, .115, .115, .11, "ink"),
    ]
    for sign in (-1, 1):
        boxes.extend([
            (-.04 - sign * .055, sign * stance, .08, .30, .16, .16, "ink"),
            (-sign * .035, sign * stance, .51, .19, .15, .74, trousers),
            (-.145, sign * .05, 1.645, .025, .04, .026, "ink"),
        ])

    hats = {
        "cap": [
            (-.02, 0, 1.755, .26, .25, .09, coat),
            (-.17, 0, 1.73, .12, .27, .025, trim),
        ],
        "hood": [
            (.07, 0, 1.65, .16, .31, .32, coat),
            (-.055, 0, 1.775, .26, .31, .09, coat),
            (-.13, 0, 1.55, .10, .26, .105, trim),
        ],
        "bun": [
            (.058, 0, 1.67, .13, .24, .24, "ink"),
            (-.03, 0, 1.755, .24, .24, .08, "ink"),
            (.085, 0, 1.805, .125, .135, .12, trim),
        ],
        "helmet": [
            (-.015, 0, 1.76, .30, .30, .14, "metal"),
            (-.05, 0, 1.71, .36, .34, .035, trim),
        ],
        "wrap": [
            (-.025, 0, 1.755, .25, .25, .105, trim),
            (.075, -.115, 1.61, .09, .075, .27, trim),
        ],
        "bob": [
            (-.02, 0, 1.755, .25, .25, .095, "ink"),
            (.055, 0, 1.605, .16, .27, .26, "ink"),
        ],
    }
    boxes.extend(hats[headwear])
    boxes.extend(gear)
    return tuple((x, side * y, z, dx, dy, dz, color)
                 for x, y, z, dx, dy, dz, color in boxes)


# Each kit is attached to a hand, shoulder or garment, never to the room.
_ROLES = {
    "marrow_vell": (
        "First run? Bring back one Almond Water. I need the bottle and the person carrying it.",
        _figure("blue", "bone", "cap",
                (0, 0, .79, .31, .42, .30, "blue"),
                (-.14, -.11, 1.32, .035, .085, .12, "white"),
                (-.32, .19, 1.23, .045, .25, .32, "rust"),
                (-.35, .19, 1.23, .02, .21, .27, "bone"),
                (-.365, .19, 1.37, .025, .09, .04, "metal")),
    ),
    "ozra_candle": (
        "Take two Almond Waters if you can. One for the walk, one for the way back.",
        _figure("olive", "white", "hood",
                (-.13, 0, 1.03, .07, .32, .64, "bone"),
                (-.29, .25, 1.26, .105, .105, .22, "teal"),
                (-.29, .25, 1.385, .065, .065, .045, "white"),
                (-.345, .25, 1.26, .018, .09, .075, "bone"),
                side=-1, stance=.09),
    ),
    "sera_latch": (
        "Watch your sanity, love. Drink Almond Water before the halls get a vote.",
        _figure("white", "teal", "bun",
                (0, -.25, 1.30, .19, .15, .095, "teal"),
                (-.29, .23, 1.23, .15, .26, .17, "teal"),
                (-.37, .23, 1.23, .025, .16, .05, "white"),
                (-.385, .23, 1.23, .02, .055, .13, "white"),
                side=-1, trousers="blue"),
    ),
    "orin_mapwake": (
        "Sketch the way out facing home. Every junction looks different on the return.",
        _figure("blue", "white", "bob",
                (.175, -.15, 1.23, .13, .13, .93, "bone"),
                (.175, -.15, 1.61, .15, .15, .07, "teal"),
                (-.28, .125, 1.18, .19, .42, .055, "white"),
                (-.29, .045, 1.215, .14, .025, .02, "blue"),
                stance=.09, trousers="metal"),
    ),
    "june_brightwire": (
        "Pack a spare battery before you leave the archive. This radio's called Last Words.",
        _figure("teal", "bone", "wrap",
                (0, -.14, 1.635, .14, .08, .15, "blue"),
                (-.29, .25, 1.26, .11, .14, .22, "ink"),
                (-.35, .25, 1.31, .02, .10, .05, "amber"),
                (-.27, .29, 1.545, .025, .025, .36, "metal"),
                side=-1),
    ),
    "voss_halden": (
        "Count the exits first, then your people. Keep one route clear of the Stalker.",
        _figure("blue", "amber", "helmet",
                (0, 0, 1.25, .355, .41, .38, "ink"),
                (-.185, 0, 1.34, .025, .34, .055, "amber"),
                (0, -.26, 1.42, .25, .20, .15, "metal"),
                (-.28, .25, 1.16, .28, .11, .105, "metal"),
                (-.42, .25, 1.16, .04, .13, .13, "white"),
                stance=.145),
    ),
    "the_turnstile": (
        "Movie Tickets accepted. Keep one for the hidden booth or walk to the service door.",
        _figure("rust", "amber", "cap",
                (-.15, 0, 1.58, .065, .22, .085, "metal"),
                (-.19, 0, 1.58, .025, .14, .02, "ink"),
                (-.15, 0, 1.16, .10, .31, .32, "ink"),
                (-.205, 0, 1.25, .025, .21, .055, "amber"),
                (-.29, .25, 1.195, .035, .17, .10, "amber"),
                side=-1),
    ),
    "cass_bracket": (
        "Hear that ring? Good scrap. Leave room for it if you're planning to craft ammo.",
        _figure("olive", "amber", "helmet",
                (-.135, 0, 1.055, .065, .34, .67, "rust"),
                (-.29, .25, 1.21, .055, .055, .38, "bone"),
                (-.29, .25, 1.395, .13, .25, .11, "metal"),
                (0, -.27, .91, .23, .20, .16, "rust"),
                stance=.14, trousers="metal"),
    ),
    "iva_lockgrail": (
        "Find a crowbar before you try our supply crates. I like a clean break.",
        _figure("rust", "ink", "bun",
                (-.15, 0, .94, .075, .38, .13, "amber"),
                (-.19, -.11, .83, .04, .085, .17, "metal"),
                (-.29, .25, 1.17, .055, .055, .68, "metal"),
                (-.29, .21, 1.50, .065, .13, .055, "metal"),
                side=-1, stance=.125),
    ),
    "bram_fusewick": (
        "Easy with the trigger. Sometimes the halls answer a shot with footsteps.",
        _figure("ink", "rust", "wrap",
                (-.15, 0, 1.645, .05, .255, .075, "amber"),
                (-.135, 0, 1.09, .065, .31, .62, "olive"),
                (-.29, .25, 1.19, .15, .21, .08, "metal"),
                (-.29, .20, 1.27, .05, .05, .10, "amber"),
                (-.29, .30, 1.27, .05, .05, .10, "amber"),
                trousers="rust"),
    ),
    "milo_pawnlight": (
        "Budget for the return trip. A pocket full of tickets buys nothing if you die.",
        _figure("metal", "amber", "bob",
                (-.145, 0, 1.295, .045, .055, .33, "amber"),
                (-.29, .25, 1.02, .06, .16, .15, "ink"),
                (-.29, .21, .82, .15, .35, .28, "rust"),
                (-.37, .21, .90, .035, .08, .07, "amber"),
                side=-1, stance=.09),
    ),
    "tessa_rivet": (
        "Please keep the cargo lane clear. If the Stalker comes, that's your way out.",
        _figure("rust", "ink", "helmet",
                (0, -.28, 1.395, .28, .21, .22, "metal"),
                (0, .265, 1.42, .23, .18, .14, "olive"),
                (-.14, 0, 1.29, .09, .385, .29, "metal"),
                (-.19, -.105, 1.31, .035, .09, .20, "amber"),
                (-.33, .25, 1.04, .09, .25, .48, "ink"),
                (-.38, .25, 1.12, .025, .24, .075, "amber"),
                stance=.15),
    ),
    "rook_twine": (
        "Lay Trail String at the forks. Only you and your squad can see the way back.",
        _figure("teal", "red", "hood",
                (-.14, -.12, 1.29, .06, .09, .41, "red"),
                (-.29, .25, 1.24, .13, .13, .155, "red"),
                (-.29, .25, 1.17, .17, .17, .04, "bone"),
                (-.29, .25, 1.33, .17, .17, .04, "bone"),
                (-.305, .32, 1.055, .025, .025, .39, "red"),
                stance=.14, trousers="olive"),
    ),
    "veya_skipjack": (
        "Buy chalk, not yesterday's map. Mark the side of the turn you'll see coming back.",
        _figure("olive", "teal", "cap",
                (.155, -.17, 1.24, .105, .11, .75, "white"),
                (.165, -.27, 1.14, .11, .11, .68, "bone"),
                (.16, -.22, 1.23, .15, .27, .09, "red"),
                (-.29, .25, 1.235, .04, .04, .18, "white"),
                side=-1, stance=.13),
    ),
    "hollis_camber": (
        "Film the doorway before you drop through a weak floor. You'll want that frame later.",
        _figure("teal", "amber", "bob",
                (0, .245, 1.48, .25, .165, .14, "ink"),
                (-.21, .24, 1.36, .375, .18, .20, "metal"),
                (-.39, .24, 1.36, .10, .145, .155, "ink"),
                (-.445, .24, 1.36, .02, .085, .09, "teal"),
                (-.29, .25, 1.21, .07, .075, .13, "ink"),
                (-.235, .30, 1.48, .06, .055, .055, "red"),
                stance=.135),
    ),
    "dax_understep": (
        "Check behind you before you take a shortcut. Someone else found it first.",
        _figure("ink", "teal", "hood",
                (.17, 0, 1.21, .21, .38, .55, "olive"),
                (.17, 0, 1.53, .17, .53, .14, "teal"),
                (-.14, -.125, 1.21, .045, .06, .49, "olive"),
                (-.26, .25, 1.18, .28, .08, .08, "metal"),
                (-.40, .25, 1.18, .035, .09, .09, "red"),
                side=-1, stance=.15, trousers="metal"),
    ),
    "noma_reel": (
        "Keep a spare battery with the camera. A tape that ends at the fork is no help.",
        _figure("rust", "teal", "bun",
                (-.29, .25, 1.22, .095, .23, .145, "ink"),
                (-.34, .19, 1.22, .025, .055, .055, "white"),
                (-.34, .31, 1.22, .025, .055, .055, "white"),
                (0, -.255, 1.34, .20, .165, .11, "teal"),
                (-.14, -.115, .94, .105, .12, .22, "metal"),
                trousers="blue"),
    ),
    "harlan_nightdesk": (
        "Leave valuables in personal storage. The shared shelves have no such guarantee.",
        _figure("ink", "bone", "cap",
                (0, 0, .80, .32, .40, .37, "ink"),
                (-.145, 0, 1.34, .04, .065, .22, "rust"),
                (-.29, .185, 1.20, .16, .32, .115, "bone"),
                (-.29, .185, 1.27, .18, .34, .035, "rust"),
                side=-1, trousers="metal"),
    ),
    "maud_static": (
        "Yes, I heard you. Agree on a meeting point before the radio cuts out.",
        _figure("metal", "red", "bob",
                (0, 0, 1.65, .12, .36, .145, "red"),
                (.19, 0, 1.255, .17, .39, .55, "ink"),
                (.19, -.17, 1.685, .03, .03, .38, "metal"),
                (-.29, .25, 1.24, .095, .115, .21, "ink"),
                (-.345, .25, 1.29, .025, .08, .035, "teal"),
                side=-1, trousers="olive"),
    ),
    "calder_bellmark": (
        "Hear that bell? That's how far a sound can travel. Save your shots.",
        _figure("olive", "bone", "wrap",
                (0, 0, 1.24, .335, .40, .36, "metal"),
                (0, -.26, 1.355, .215, .185, .165, "ink"),
                (-.29, .25, 1.17, .21, .21, .055, "ink"),
                (-.29, .25, 1.235, .16, .16, .095, "amber"),
                (-.29, .25, 1.30, .055, .055, .055, "metal"),
                stance=.15),
    ),
    "elian_palecheck": (
        "Lost your last Movie Ticket? The service door still lets you out for free.",
        _figure("bone", "blue", "bun",
                (-.14, -.115, 1.32, .04, .095, .145, "amber"),
                (-.29, .20, 1.255, .185, .335, .215, "olive"),
                (-.29, .20, 1.36, .205, .355, .05, "bone"),
                (-.39, .22, 1.27, .025, .135, .075, "white"),
                side=-1, stance=.09, trousers="blue"),
    ),
}


def cast() -> list[dict]:
    """Return fresh rows in master roster order, retaining the full seed IDs."""
    rows = []
    for npc in json.loads(_ROSTER.read_text(encoding="utf-8")):
        roster_id = npc["npc_roster_id"]
        key = roster_id.removeprefix("npc_roster_")
        line, parts = _ROLES[key]
        zone = _STATIONS[key] if key in _STATIONS else _HOME[npc["faction_id"]]
        rows.append({
            "id": roster_id,
            "name": npc["display_name"],
            "zone": zone,
            "line": line,
            "parts": list(parts),
        })
    return rows
