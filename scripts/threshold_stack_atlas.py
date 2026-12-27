"""Render the four Level 0 surveys with Python and Saved/MapTools' resvg-js."""

from pathlib import Path
from subprocess import run
from xml.etree import ElementTree

import threshold as floor
import threshold_maze as maze
import threshold_suites as suites
import threshold_stack as stack
from expedition_run import OFFICE_CASES


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/design/LEVEL_ZERO_STACK.svg"
INK, PAPER, MUTED = "#101a1c", "#f3ecd5", "#a4b8b2"
GOLD, MINT, BLUE, RED = "#ffca61", "#76e3c4", "#76bfff", "#ff876f"
WIDTH, HEIGHT = 3120, 2536
LAND, MAZE = 4, 930 / maze.WIDTH
LEFT = min(floor.COLUMNS) * floor.STEP - floor.STEP / 2
RIGHT = LEFT + len(floor.COLUMNS) * floor.STEP


def text(x, y, label, size=24, color=PAPER, anchor="start", bold=False):
    font = "Segoe UI" if bold else "Consolas"
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" '
            f'font-weight="{700 if bold else 400}" text-anchor="{anchor}" '
            f'fill="{color}">{label}</text>')


def box(x, y, w, h, color):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{color}"/>'


def path(d, color, width):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"/>'


def mark(name, x, y, scale=1):
    return f'<use href="#{name}" transform="translate({x:.2f} {y:.2f}) scale({scale})"/>'


def landing(x, y):
    return 28 + LAND * (x - LEFT), 140 + LAND * (floor.EDGE - y)


def annex(x, y):
    return 538 + MAZE * (x - maze.WEST), 140 + MAZE * (maze.NORTH - y)


def partitions(rows, project, scale, elevation):
    # Sample at eye height: omit skirting, ceiling beams and slabs.
    runs = []
    for x, y, z, w, d, h, key in rows:
        if key not in ("wallpaper", "paper_pale") or not z - h/2 < elevation + 1.58 < z + h/2:
            continue
        a, b = project(x, y)
        u, v = max(1.55, w*scale), max(1.55, d*scale)
        runs.append(f"M{a-u/2:.2f} {b-v/2:.2f}h{u:.2f}v{v:.2f}h-{u:.2f}Z")
    return f'<path fill="#e6d6a5" d="{"".join(runs)}"/>'


def ruler(x, y, meters, scale):
    w = meters * scale
    return (box(x, y-6, w, 5, PAPER) + box(x+w/3, y-6, w/3, 5, "#677975")
            + text(x+w+12, y, f"{meters} m", 20, MUTED))


def panel(layer, x, y):
    number = layer + 1
    title = "Home" if not layer else f"Lower {layer}"
    height = -layer * floor.DEPTH
    fixtures = [site for site in stack.fixtures(layer)
                if site[0] != "case" or (layer, site[1]) in OFFICE_CASES]
    cases = sum(k == "case" for k, *_ in fixtures)
    gates = len(fixtures) - cases
    down = layer < len(stack.RAMPS)
    parts = [f'<g id="floor-{number}" transform="translate({x} {y})">',
             box(0, 0, 1496, 1100, "#1a292b"),
             box(0, 0, 8, 72, GOLD if not layer else MINT),
             text(28, 59, f"0{number}", 43, GOLD if not layer else MINT),
             text(110, 59, title, 46, PAPER, bold=True),
             text(493, 57, f"{height:g} m" if layer else "0 m", 34, PAPER, "end"),
             text(538, 55, "Maze wing", 36, PAPER, bold=True),
             text(1468, 55, f"{maze.SIZE} x {maze.SIZE} CELLS    /    {maze.STEP} m PITCH", 23, MUTED, "end"),
             text(28, 108, f"LANDING  {(RIGHT-LEFT):g} x {floor.EDGE-maze.NORTH:g} m", 21, MUTED),
             ruler(290, 108, 30, LAND),
             text(538, 108, f"{maze.WIDTH} x {maze.WIDTH} m", 22, MUTED),
             ruler(1196, 108, 90, MAZE),
             box(28, 140, (RIGHT-LEFT)*LAND, (floor.EDGE-maze.NORTH)*LAND, "#393b2d"),
             box(28, 140, (RIGHT-LEFT)*LAND, (floor.EDGE-maze.NORTH)*LAND, "url(#mesh)"),
             box(538, 140, 930, 930, "#293834"),
             box(538, 140, 930, 930, "url(#bays)")]
    add = parts.append
    if layer:
        up = stack.RAMPS[layer-1]
        for a, b, z, w, d, h, finish in stack.landing(layer):
            if finish == "carpet" and a > RIGHT:
                add(box(*landing(a-w/2, b+d/2), w*LAND, d*LAND, "#393b2d"))
        add(box(*landing(RIGHT, up+1.6), 8*LAND, 3.2*LAND, "#655335"))
        add(partitions(stack.landing(layer), landing, LAND, height))
        add(partitions(suites.pieces(layer), landing, LAND, height))
        add(mark("up", *landing(RIGHT+5, up+6), .86))
    else:
        add(partitions(floor.walls(), landing, LAND, 0))
        home = [landing(*floor.center(c)) for c in floor.HOME] + [landing(0, floor.EDGE)]
        add(path("M"+"L".join(f"{a} {b}" for a, b in home), GOLD, 5))
        add(mark("spawn", *landing(*floor.START)))
        add(mark("gate", *landing(0, floor.EDGE)))
    if down:
        mid = stack.RAMPS[layer]
        add(box(*landing(RIGHT, mid+1.6), 8*LAND, 3.2*LAND, "#655335"))
        add(mark("down", *landing(RIGHT+5, mid), .86))
        for w, e, s, n in floor.OPENINGS:
            add(box(*landing(w + floor.OFFSETS[layer], n), (e-w)*LAND, (n-s)*LAND, RED))
    for a, b in floor.ladders(layer):
        add(mark("ladder", *landing(a, b), .85))
    add(partitions(maze.scenery(layer), annex, MAZE, 0))
    for kind, key, a, b in fixtures:
        project = annex if b < maze.NORTH else landing
        add(mark(kind, *project(a, b), .83 if project == landing else .75))
    # Match the same physical door on the two differently scaled plans.
    entry_x = maze.center(maze.ENTRY)[0]
    for project, offset in ((landing, 16), (annex, -16)):
        a, b = project(entry_x, maze.NORTH)
        add(mark("join", a, b+offset))
    add(path("M28 773H491", "#536663", 1))
    add(text(28, 815, "SUPPLY SITES", 22, MUTED))
    add(text(491, 815, str(cases), 28, GOLD, "end"))
    add(text(28, 863, "TO SERVICE HALLS", 22, MUTED))
    add(text(491, 863, f"{gates} doors" if gates > 1 else "1 door" if gates else "Station", 26, BLUE, "end"))
    add(text(28, 911, "DROPS BELOW", 22, MUTED))
    add(text(491, 911, str(len(floor.OPENINGS) if down else 0), 28, RED, "end"))
    add(path("M28 941H491", "#536663", 1))
    add(text(28, 983, "VERTICAL LINKS", 21, MUTED))
    if layer:
        add(text(28, 1024, f"Ramp + ladders to floor 0{layer}", 24, MINT))
    else:
        add(text(28, 1024, "Gold path to field station", 24, GOLD))
    add(text(28, 1064, f"Ramp + drops to floor 0{number+1}" if down else "Lowest floor / no descent", 24))
    add("</g>")
    return "".join(parts)


def render():
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">',
             '<title>Level 0 / The Threshold | Four-floor survey</title>',
             '<desc>North is positive Y. Each landing joins its own maze at A. Different scales.</desc>',
             f'''<defs>
<pattern id="mesh" width="24" height="24" x="28" y="140" patternUnits="userSpaceOnUse"><path d="M0 24V0H24" stroke="#555645" fill="none"/></pattern>
<pattern id="bays" width="30" height="30" x="538" y="140" patternUnits="userSpaceOnUse"><path d="M0 30V0H30" stroke="#3b4c45" fill="none"/></pattern>
<g id="case"><path d="M0 -14L14 0 0 14 -14 0Z" fill="{GOLD}" stroke="{INK}" stroke-width="3"/><path d="M-5 0H5M0 -5V5" stroke="{INK}" stroke-width="3"/></g>
<g id="gate"><rect x="-14" y="-14" width="28" height="28" rx="4" fill="{BLUE}" stroke="{INK}" stroke-width="3"/><path d="M-6 8V-7H6V8" stroke="{INK}" stroke-width="4" fill="none"/></g>
<g id="ladder"><circle r="15" fill="{INK}" stroke="{GOLD}" stroke-width="2"/><path stroke="{GOLD}" stroke-width="3" d="M-5 -10V10M5 -10V10M-5 -6H5M-5 0H5M-5 6H5"/></g>
<g id="down"><circle r="13" fill="{INK}"/><path d="M-10 -6H10L0 9Z" fill="{MINT}"/></g>
<g id="up"><use href="#down" transform="rotate(180)"/></g>
<g id="spawn"><circle r="11" fill="{GOLD}" stroke="{INK}" stroke-width="3"/><circle r="4" fill="{INK}"/></g>
<g id="drop"><rect x="-11" y="-11" width="22" height="22" fill="{RED}"/></g>
<g id="join"><circle r="15" fill="{MINT}"/>{text(0, 8, "A", 22, INK, "middle", True)}</g>
</defs>''',
             box(0, 0, WIDTH, HEIGHT, INK),
             text(50, 51, "L I M I N A L   D O M I N I O N     /     FIELD CARTOGRAPHY", 24, GOLD),
             text(46, 135, "Level 0   /   The Threshold", 72, PAPER, bold=True),
             text(2888, 72, "FOUR-FLOOR SURVEY", 34, PAPER, "end", True),
             text(2888, 121, "LOCAL METRES    /    NORTH +Y", 25, MUTED, "end"),
             '<path d="M3009 60L2981 138 3009 117 3037 138Z" fill="#76e3c4"/>',
             text(3009, 48, "N", 30, PAPER, "middle", True),
             path("M48 166H3072", "#485e5a", 2)]
    for x, icon, label in (
        (64, "spawn", "Home start"), (403, "drop", "Floor opening"),
        (784, "down", "Ramp down"), (1128, "up", "Ramp up"), (1435, "ladder", "Ladder up"),
        (1768, "case", "Supply site"), (2124, "gate", "Service exit"),
        (2520, "join", "Maze door on this floor"),
    ):
        parts.extend((mark(icon, x, 208, 1.15), text(x+32, 218, label, 29, PAPER, bold=True)))
    for layer in floor.LAYERS:
        parts.append(panel(layer, 48 + 1528*(layer % 2), 252 + 1128*(layer // 2)))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    svg = render()
    ElementTree.fromstring(svg)
    OUT.write_bytes(svg.encode())
    run(["node", "-e", """
const fs = require('fs');
const {Resvg} = require('./Saved/MapTools/node_modules/@resvg/resvg-js');
const image = new Resvg(fs.readFileSync(process.argv[1]), {fitTo:{mode:'zoom',value:2}}).render();
fs.writeFileSync(process.argv[2], image.asPng());
console.log(image.width, image.height);
""", str(OUT), str(OUT.with_suffix(".png"))], cwd=ROOT, check=True)
