"""Level 1 cast. Wardrobe, voice lines and placements for the seeded roster."""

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


# Kit, height and posture vary by individual, independently from allegiance.
_ROLES = {
    "marrow_vell": ("Patrol", 0, 0.958, 0.936,
        "First run? Bring back one Almond Water. I need the bottle and the person carrying it."),
    "ozra_candle": ("Worker", -14, 1.007, 1.040,
        "Take two Almond Waters if you can. One for the walk, one for the way back."),
    "sera_latch": ("Worker", 6, 0.965, 1.008,
        "Watch your sanity, love. Drink Almond Water before the halls get a vote."),
    "orin_mapwake": ("Scout", 12, 1.014, 0.976,
        "Sketch the way out facing home. Every junction looks different on the return."),
    "june_brightwire": ("Worker", -7, 0.972, 0.944,
        "Pack a spare battery before you leave the archive. This radio's called Last Words."),
    "voss_halden": ("Patrol", 3, 1.021, 1.048,
        "Count the exits first, then your people. Keep one route clear of the Stalker."),
    "the_turnstile": ("Worker", -11, 0.979, 1.016,
        "Movie Tickets accepted. Keep one for the hidden booth or walk to the service door."),
    "cass_bracket": ("Scout", 0, 1.028, 0.984,
        "Hear that ring? Good scrap. Leave room for it if you're planning to craft ammo."),
    "iva_lockgrail": ("Patrol", -14, 0.986, 0.952,
        "Find a crowbar before you try our supply crates. I like a clean break."),
    "bram_fusewick": ("Worker", 6, 1.035, 1.056,
        "Easy with the trigger. Sometimes the halls answer a shot with footsteps."),
    "milo_pawnlight": ("Scout", 12, 0.993, 1.024,
        "Budget for the return trip. A pocket full of tickets buys nothing if you die."),
    "tessa_rivet": ("Patrol", -7, 1.042, 0.992,
        "Please keep the cargo lane clear. If the Stalker comes, that's your way out."),
    "rook_twine": ("Scout", 3, 1.000, 0.960,
        "Lay Trail String at the forks. Only you and your squad can see the way back."),
    "veya_skipjack": ("Worker", -11, 0.958, 1.064,
        "Buy chalk, not yesterday's map. Mark the side of the turn you'll see coming back."),
    "hollis_camber": ("Scout", 0, 1.007, 1.032,
        "Film the doorway before you drop through a weak floor. You'll want that frame later."),
    "dax_understep": ("Patrol", -14, 0.965, 1.000,
        "Check behind you before you take a shortcut. Someone else found it first."),
    "noma_reel": ("Worker", 6, 1.014, 0.968,
        "Keep a spare battery with the camera. A tape that ends at the fork is no help."),
    "harlan_nightdesk": ("Worker", 12, 0.972, 0.936,
        "Leave valuables in personal storage. The shared shelves have no such guarantee."),
    "maud_static": ("Scout", -7, 1.021, 1.040,
        "Yes, I heard you. Agree on a meeting point before the radio cuts out."),
    "calder_bellmark": ("Patrol", 3, 0.979, 1.008,
        "Hear that bell? That's how far a sound can travel. Save your shots."),
    "elian_palecheck": ("Scout", -11, 1.028, 0.976,
        "Lost your last Movie Ticket? The service door still lets you out for free."),
}


def cast() -> list[dict]:
    """Return fresh rows in master roster order, retaining the full seed IDs."""
    rows = []
    for npc in json.loads(_ROSTER.read_text(encoding="utf-8")):
        roster_id = npc["npc_roster_id"]
        key = roster_id.removeprefix("npc_roster_")
        model, yaw, height, width, line = _ROLES[key]
        team = npc["faction_id"] or "neutral"
        zone = _STATIONS[key] if key in _STATIONS else _HOME[team]
        rows.append({
            "id": roster_id, "name": npc["display_name"], "zone": zone, "line": line,
            "model": model, "team": team, "height": height, "width": width, "yaw": yaw,
            "patch": {"Patrol":"khaki","Worker":"reflect","Scout":"leather"}[model],
        })
    return rows
