"""Draw the opening office directly from the same partitions as the Unreal map."""
from pathlib import Path
import threshold as level

OUT = Path(__file__).resolve().parents[1]/"docs/design/THRESHOLD.svg"


def point(x,y):
    return 612+9*x, 177+(level.EDGE-y)*9


def render():
    parts = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1632" height="1560" viewBox="0 0 1632 1560">
<title>Level 0 / The Threshold | Home floor</title>
<desc>The yellow rooms, with the route from spawn to the M.E.G. station traced in amber.</desc>
<style>text{font-family:"Segoe UI",sans-serif;fill:#eeeacb;font-weight:600}
.small{font-family:Consolas,monospace;font-weight:normal;fill:#c7c49e}
.hot{fill:#ffcb63}.note{font-weight:400;fill:#c0c8b7}</style>
<defs><pattern id="grid" width="54" height="54" x="99" y="177" patternUnits="userSpaceOnUse">
<path d="M54 0H0V54" fill="none" stroke="#6a6848" stroke-opacity=".45"/></pattern></defs>
<rect width="1632" height="1560" fill="#101913"/>
<path d="M75 140H1558M1160 155V1475M75 1510H1558" stroke="#646950"/>
<rect x="99" y="177" width="1026" height="1296" fill="#373826"/>
<rect x="99" y="177" width="1026" height="1296" fill="url(#grid)"/>''']
    add = parts.append

    def text(x,y,s,size=24,style=""):
        add(f'<text x="{x}" y="{y}" font-size="{size}" class="{style}">{s}</text>')

    text(78,58,"L I M I N A L   D O M I N I O N    /    HOME FLOOR",20,"small")
    text(75,115,"The Threshold",52)
    text(1195,104,"LEVEL   00",42,"hot")
    text(75,1541,"NORTH  /  +Y      6 m GRID      114 x 144 m",20,"small")
    text(1194,1541,"00   /   FIELD SURVEY",20,"small")
    for x,y,z,w,d,h,color in level.walls():
        if color != "wallpaper" or not z-h/2 < 1.58 < z+h/2:
            continue
        a,b = point(x,y)
        width,height = max(3,w*9),max(3,d*9)
        add(f'<rect x="{a-width/2:.2f}" y="{b-height/2:.2f}" width="{width:.2f}" height="{height:.2f}" fill="#e2d596"/>')
    coords = [point(*level.center(c)) for c in level.HOME]+[point(0,level.EDGE)]
    path = "M"+"L".join(f"{x} {y}" for x,y in coords)
    add(f'<path d="{path}" stroke="#ffb334" stroke-width="6" fill="none" stroke-linejoin="round"/>')
    add('<path d="M612 153L626 172H598Z" fill="#ffb334"/>')
    for i,node in enumerate((level.ORIGIN,(-5,7),(5,5),(1,12),(-4,18)),1):
        x,y = point(*level.center(node))
        fill = "#ffb334" if i==1 else "#eeeacb"
        add(f'<circle cx="{x}" cy="{y}" r="19" fill="#101913" stroke="{fill}" stroke-width="3"/>')
        text(x-6,y+8,str(i),22,"hot" if i==1 else "")
    for w,e,s,n in level.OPENINGS:
        x,y = point(w,n)
        fill = "#ffb334" if (w,e,s,n)==level.BREAKAWAY else "#091522"
        add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{(e-w)*9:.1f}" height="{(n-s)*9:.1f}" fill="{fill}" stroke="#75dadb" stroke-width="1.5"/>')
    for cell in level.SHAFTS:
        x,y = point(*level.center(cell))
        text(x-6,y+6,"H",18,"hot")
    text(1194,198,"FIELD STATION",28,"hot")
    text(1194,239,"Follow the amber route",24,"note")
    text(1194,271,"north from marker 1.",24,"note")
    text(1194,318,"R   /   Toggle guidance",21,"small")
    text(1194,351,"E   /   Deploy at the gate",21,"small")
    for i,(title,line,extra) in enumerate((
            ("Home","Start on the carpet.","No active expedition."),
            ("Partitions","Short turns break","the line of sight."),
            ("Pillar room","A 36 x 42 m grid","of papered columns."),
            ("Long aisle","A continuous 114 m","east-west traverse."),
            ("Dim offices","Lower ceiling bands","and weaker lights.")),1):
        y = 286+i*169
        text(1194,y,f"{i}    {title}",26)
        text(1194,y+40,line,23,"note")
        text(1194,y+72,extra,23,"note")
    add('<rect x="1195" y="1244" width="22" height="25" fill="#091522" stroke="#75dadb" stroke-width="3"/>')
    text(1235,1265,"Lower gallery  /  -5 m",23)
    text(1194,1300,"H   /   Return ladder [E]",18,"small")
    text(1194,1322,"Amber square: weak floor",18,"hot")
    text(1194,1344,"East: sloped descent",20,"small")
    text(1194,1374,"South: 558 m maze wing",20,"small")
    add('<path d="M612 1497L599 1478H625Z M1149 798L1130 785V811Z" fill="#75dadb"/>')
    add('<path d="M1196 1410h270" stroke="#e2d596" stroke-width="8"/><path d="M1286 1410h90" stroke="#696a50" stroke-width="8"/>')
    text(1194,1450,"0       10      20      30 m",18,"small")
    add("</svg>")
    return "\n".join(parts)+"\n"


if __name__=="__main__":
    OUT.write_bytes(render().encode("utf-8"))
