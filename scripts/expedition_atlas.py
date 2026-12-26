"""Render a standalone Service Halls field sheet. Run with Python 3.9+."""

import json
from collections import deque
from itertools import combinations, groupby
from pathlib import Path
from xml.sax.saxutils import escape

if __package__:
    from .service_halls_plan import CELL, RANGE, WINGS, Point, build_plan
else:
    from service_halls_plan import CELL, RANGE, WINGS, Point, build_plan


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs/design/SERVICE_HALLS_ATLAS.svg"
GATE = "hub_arrival_gate"
STEP = 10
INK, PAPER, MUTED = "#0a1517", "#f0f4ed", "#a5bbc7"
GOLD, MINT, CYAN = "#ffce78", "#87e5c2", "#8adce4"
FACTIONS = {"meg": ("M.E.G.", "#88c4f6"), "bntg": ("B.N.T.G.", "#f1b883"),
            "clippers": ("Clippers", "#deb0da")}

# Leader offsets from the real centers, in page pixels. No floor geometry here.
# (horizontal offset, vertical offset, text anchor)
LABELS = {
    GATE: (42, 69, "start"),
    "range": (22, -34, "start"),
    "main_service_spine": (45, -104, "start"),
    "service_hall_north": (56, -156, "start"),
    "fogged_storage_bay": (-135, -106, "end"),
    "meg_archive_office": (-77, 15, "end"),
    "flicker_corridor": (123, -50, "start"),
    "utility_room_cluster": (67, 0, "start"),
    "bntg_broken_trader_kiosk": (73, 0, "start"),
    "abandoned_theater_corner": (-95, 144, "end"),
    "crawlspace_route": (25, -55, "start"),
    "clippers_route_wall": (76, 0, "start"),
    "stable_extraction": (-52, 0, "end"),
    "hidden_ticket_booth_exit": (90, 0, "start"),
    "hub": (0, 92, "middle"),
    "Sump Gallery": (0, 145, "middle"),
    "Lost Parcel Bay": (65, 87, "start"),
    "Relay Choir": (60, 65, "start"),
    "Condensate Court": (-106, -140, "start"),
}


def walks(cells: set[Point], start: Point) -> dict[Point, float]:
    """Shortest center-to-center walks in meters, including unlisted bypasses."""
    queue = deque([start])
    distance = {start: 0.0}
    while queue:
        x, y = queue.popleft()
        for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if p in cells and p not in distance:
                distance[p] = distance[x, y] + CELL
                queue.append(p)
    if distance.keys() != cells:
        raise ValueError("Disconnected Service Halls floor")
    return distance


def page(point: Point) -> Point:
    x, y = point
    return 635 + STEP * x, 820 - STEP * y


def floor_path(cells: set[Point]) -> str:
    """Merge adjacent cells into horizontal strips without adding any floor."""
    strips = []
    for y, row in groupby(sorted((y, x) for x, y in cells), key=lambda p: p[0]):
        for _, run in groupby(enumerate(row), key=lambda item: item[1][1] - item[0]):
            xs = [point[1] for _, point in run]
            x0, y0 = page((xs[0], y))
            width = len(xs) * STEP
            strips.append(f"M{x0 - STEP // 2} {y0 - STEP // 2}h{width}v{STEP}h-{width}Z")
    return " ".join(strips)


def route_path(cells, origin, destination):
    """Follow the same reverse search and tie order as the in-game guide."""
    costs = walks(cells,destination)
    if origin not in cells or destination not in cells:
        raise ValueError("Origin and destination must be floor cells")
    x,y = origin
    path = [page(origin)]
    # Prefer the earliest visited predecessor from the destination's BFS.
    order = {point:i for i,point in enumerate(costs)}
    while (x,y)!=destination:
        x,y = min(((x+1,y),(x-1,y),(x,y+1),(x,y-1)),key=lambda p:order.get(p,len(costs)))
        path.append(page((x,y)))
    return "M"+"L".join(f"{px} {py}" for px,py in path)


def marker(kind, x, y, color):
    shape = {
        "zone": '<circle r="9"/>',
        "wing": '<path d="M-13 0L-6.5 -11H6.5L13 0 6.5 11H-6.5Z"/>',
        "foothold": '<rect x="-11" y="-11" width="22" height="22" rx="2"/>',
        "exit": '<path d="M0 -15L15 0 0 15 -15 0Z"/>',
        "gate": '<circle r="13"/><circle r="7"/>',
        "hub": '<path d="M-13 12V-3L0 -14 13 -3V12Z"/>',
    }[kind]
    return (f'<g transform="translate({x} {y})" fill="{INK}" stroke="{color}" stroke-width="3">'
            f'{shape}<circle r="3" fill="{color}" stroke="none"/></g>')


def render() -> str:
    cells, zones = build_plan()
    layouts = json.loads((ROOT / "data/seed/level_layouts.seed.json").read_text(encoding="utf-8"))
    layout = next(row for row in layouts if row["level_id"] == "level1_service_halls")
    names = {z["zone_id"]: z["display_name"] for z in layout["zones"]}
    factions = {f["zone_id"]: f["faction_id"] for f in layout["faction_footholds"]}
    if names.keys() != zones.keys() or set(LABELS) != set(zones) | set(WINGS) | {"hub", "range"}:
        raise ValueError("Update atlas callouts for the current floor plan")
    for name, center in WINGS.items():
        if center not in cells:
            raise ValueError(f"{name} is not on the expedition floor")
        zones[name], names[name] = center, name
    zones["range"] = (RANGE[0]-2,RANGE[1])
    names["range"] = "Training Range"
    names[GATE] = "Receiving"
    gate = zones[GATE]
    x, y = gate
    while (x, y - 1) in cells:
        y -= 1
    if y == gate[1] or (x - 1, y) in cells or (x + 1, y) in cells:
        raise ValueError("Expected a terminal stem south of Hub Arrival Gate")
    cells.update((x + i, y - j) for i in (-1, 0, 1) for j in (1, 2, 3))
    zones["hub"], names["hub"] = (x, y - 2), "Field Station"
    distances = walks(cells, gate)

    svg = [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1800 1660"
 width="1800" height="1660" role="img" aria-labelledby="title description">
<title id="title">Liminal Dominion | Level 1 Service Halls</title>
<desc id="description">North is positive Y. Shortest walks from Receiving
follow shared edges of {CELL:g} meter cells. The hub is at the south end of the gate stem.</desc>
<defs>
 <style>
 text {{ font-family: "Segoe UI", "DejaVu Sans", sans-serif; font-weight: 600 }}
 .mono {{ font-family: Consolas, "DejaVu Sans Mono", monospace; font-weight: 400 }}
 </style>
 <radialGradient id="paper"><stop stop-color="#1b3335"/><stop offset="1" stop-color="{INK}"/></radialGradient>
 <pattern id="grid" width="100" height="100" patternUnits="userSpaceOnUse" x="35" y="20">
  <path d="M0 100V0H100" stroke="#2e4544" fill="none"/>
  <path d="M0 5V0H5M95 0H100V5M0 95V100H5M95 100H100V95" stroke="#58717e" fill="none"/>
 </pattern>
</defs>
<rect width="1800" height="1660" fill="{INK}"/>
<rect x="32" y="158" width="1736" height="1440" fill="url(#paper)"/>
<rect x="32" y="158" width="1736" height="1440" fill="url(#grid)" stroke="#455a66"/>''']
    add = svg.append

    def label(x, y, value, size=20, color=PAPER, anchor="start", mono=False):
        style = ' class="mono"' if mono else ""
        add(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}"'
            f' fill="{color}"{style}>{escape(value)}</text>')

    def line(d, color=MUTED, width=2):
        add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"/>')

    label(60, 48, "L I M I N A L   D O M I N I O N    /    EXPEDITION ATLAS", 18, GOLD, mono=True)
    label(56, 122, "Service Halls", 66)
    add('<g id="navigation">')
    for y, key, action in [(64, "N", "cycles destinations.   [T] Training range."),
                           (113, "R", "guides you to Stable Extraction.")]:
        add(f'<rect x="673" y="{y - 26}" width="36" height="36" rx="5"'
            f' fill="none" stroke="{GOLD}" stroke-width="1.5"/>')
        label(691, y, key, 23, GOLD, "middle", True)
        label(726, y, action, 22)
    add("</g>")
    label(1740, 65, "LEVEL   01", 34, GOLD, "end", True)
    label(1740, 117, "Shortest walks from Receiving", 25, PAPER, "end")
    label(1650, 236, "N", 28, PAPER, "middle")
    add(f'<path d="M1650 250L1625 326 1650 310 1675 326Z" fill="{PAPER}"/>')
    add(f'<path d="M1650 259V309L1671 321Z" fill="#526c7d"/>')
    label(1650, 357, "+Y", 20, MUTED, "middle", True)

    add(f'<path id="floor" fill="#86a09d" shape-rendering="crispEdges" d="{floor_path(cells)}"/>')
    add('<g id="deck"><rect x="606" y="658" width="218" height="63" fill="#344f51"/>')
    for i in range(13):
        for j in range(4):
            add(f'<circle cx="{651+i*10}" cy="{592+j*13}" r="2" fill="{INK}"/>')
    label(715,685,"CONCRETE DECK",19,PAPER,"middle",True)
    label(715,707,"184 x 56 m",16,CYAN,"middle",True)
    add("</g>")
    for key,color in (("stable_extraction",MINT),("hidden_ticket_booth_exit",GOLD)):
        route = route_path(cells,gate,zones[key])
        add(f'<path id="route-{key}" d="{route}" stroke="{color}" fill="none" stroke-width="7" stroke-linejoin="round"/>')
    for key, center in zones.items():
        px, py = page(center)
        dx, dy, anchor = LABELS[key]
        tx, ty = px + dx, py + dy
        kind, color = "zone", PAPER
        marker_id = key
        detail = f"{distances[center]:,.0f} m"
        if key in WINGS:
            kind, color = "wing", CYAN
            marker_id = "wing_" + key.lower().replace(" ", "_")
        elif key in factions:
            kind, color = "foothold", FACTIONS[factions[key]][1]
        elif key in ("stable_extraction", "hidden_ticket_booth_exit"):
            kind, color = "exit", MINT if key=="stable_extraction" else GOLD
            detail += "  /  " + ("No item" if key == "stable_extraction" else "Movie Ticket")
        elif key=="flicker_corridor":
            color = "#ff9377"
            detail += "  /  Stalker"
        elif key=="range":
            color = CYAN
            detail += "  /  T"
        elif key in (GATE, "hub"):
            kind, color = ("gate" if key == GATE else "hub"), GOLD

        add(f'<g id="{marker_id}" data-cell="{center[0]},{center[1]}" data-kind="{kind}" data-metres="{distances[center]:g}">')
        add(f'<title>{escape(names[key])} | {detail}</title>')
        end = tx - 12 if dx > 0 else tx + 12 if dx < 0 else tx
        end_y = ty if dx else ty - 30
        if key == "Condensate Court":
            end = tx+148
            end_y = ty+16
        leader = f"M{px} {py}L{end} {end_y}"
        line(leader, INK, 5)
        line(leader, color, 1.6)
        add(marker(kind, px, py, color))
        label(tx, ty, names[key], 24, color, anchor)
        label(tx, ty + 26, detail, 20, MUTED, anchor, True)
        add("</g>")

    # Use empty margins for the key and distances between the three footholds.
    line("M76 1172H355M1344 1122H1724", "#58717e")
    label(76, 1213, "MAP KEY", 22, GOLD, mono=True)
    add('<rect x="82" y="1240" width="28" height="10" fill="#a1b7c1"/>')
    label(134, 1253, "Walkable floor", 22)
    for i, (kind, color, title) in enumerate([
        ("zone", PAPER, "Named zone"), ("wing", CYAN, "Optional wing"),
        ("foothold", MUTED, "Faction foothold"),
        ("exit", MINT, "Extraction"), ("gate", GOLD, "Distance origin"),
        ("hub", GOLD, "Field station"),
    ]):
        y = 1281 + i * 36
        add(marker(kind, 96, y, color))
        label(134, y + 8, title, 22)
    bar = STEP * 10
    for i in range(3):
        add(f'<rect x="{76 + i * bar}" y="1500" width="{bar}" height="10" '
            f'fill="{PAPER if i != 1 else INK}" stroke="{PAPER}"/>')
    for i in range(4):
        label(76 + i * bar, 1540, f"{i * 10 * CELL:g}", 18, MUTED, "middle", True)
    label(397, 1540, "m", 18, MUTED, mono=True)
    label(1344, 1164, "BETWEEN FOOTHOLDS", 22, GOLD, mono=True)
    for i, (a, b) in enumerate(combinations(factions, 2)):
        y = 1214 + i * 49
        for zone, x in ((a, 1344), (b, 1474)):
            name, color = FACTIONS[factions[zone]]
            label(x, y, name, 21, color)
        line(f"M1441 {y - 7}h20", MUTED)
        meters = walks(cells, zones[a])[zones[b]]
        label(1724, y, f"{meters:,.0f} m", 21, PAPER, "end", True)
    label(56, 1637, f"{len(cells):,} FLOOR CELLS   /   {CELL:g} m PER CELL   /   {len(cells)*CELL**2:,.0f} m2", 18, MUTED, mono=True)
    label(1744, 1637, "CENTER TO CENTER   /   SHARED EDGES ONLY", 18, MUTED, "end", True)
    label(75, 220, "RETURN ROUTES", 22, GOLD, mono=True)
    for i,(key,name,color) in enumerate((("stable_extraction","Stable",MINT),
                                        ("hidden_ticket_booth_exit","Ticket Booth",GOLD))):
        y = 267+i*44
        line(f"M76 {y-7}h42",color,7)
        label(138,y,name,23,color)
        minutes,seconds = divmod(round(distances[zones[key]]/2.5),60)
        label(411,y,f"{minutes}:{seconds:02d}",22,PAPER,"end",True)
    label(75,344,"FROM RECEIVING  /  EST. AT 2.5 m/s",17,MUTED,mono=True)
    add("</svg>")
    return "\n".join(svg) + "\n"


if __name__ == "__main__":
    OUTPUT.write_bytes(render().encode("utf-8"))
    print(f"Wrote {OUTPUT}")
