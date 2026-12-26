"""Regenerate the offline Level 1 route viewer with py -3 scripts/halls_viewer.py."""

import json
from pathlib import Path
from xml.etree import ElementTree

if __package__:
    from . import expedition_atlas as atlas
else:
    import expedition_atlas as atlas


OUTPUT = Path(__file__).resolve().parents[1] / "docs/design/HALLS_VIEWER.html"


def render() -> str:
    svg = atlas.render()
    root = ElementTree.fromstring(svg)
    markers = {g.attrib["id"]: g for g in root.findall(".//*[@data-cell]")}
    centers = {key: tuple(map(int, g.attrib["data-cell"].split(",")))
               for key, g in markers.items()}
    cells, _ = atlas.build_plan()
    # The atlas adds a 3x3 field station beyond build_plan's terminal stem.
    hx, hy = centers["hub"]
    cells.update((hx + i, hy + j) for i in (-1, 0, 1) for j in (-1, 0, 1))
    routes = {}
    for key, cell in centers.items():
        path = atlas.route_path(cells, centers[atlas.GATE], cell)
        if path.count("L") * atlas.CELL != float(markers[key].attrib["data-metres"]):
            raise ValueError(f"Route length differs from atlas: {key}")
        routes[key] = path
    data = json.dumps(routes, separators=(",", ":")).replace("<", r"\u003c")
    return PAGE.replace("@@ROUTES@@", data).replace("@@ATLAS@@", svg)


PAGE = r"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Service Halls / Level 01 / Liminal Dominion</title>
<style>
:root{color-scheme:dark;--ink:#071113;--paper:#e9f1e6;--dim:#9fb9b3;--line:#304846;
 --gold:#ffce78;--mint:#87e5c2;--code:Consolas,"Liberation Mono",monospace}
*{box-sizing:border-box}
body{margin:0;height:100vh;height:100dvh;background:var(--ink);color:var(--paper);
 font:15px "Trebuchet MS","DejaVu Sans",sans-serif;display:grid;grid-template-rows:auto minmax(0,1fr)}
button{border:0;background:none;color:inherit;cursor:pointer;font:inherit}
button:focus-visible,#stage:focus-visible{outline:2px solid var(--gold);outline-offset:-3px}
header,nav,.row,.readings,.tools,footer{display:flex;align-items:center}
header{gap:22px;flex-wrap:wrap;padding:12px 22px;border-bottom:1px solid var(--line);background:#101f20}
.instrument{font: bold 12px var(--code);letter-spacing:.13em;text-transform:uppercase}
header b{display:flex;align-items:center;gap:12px}
header b:before{content:"";width:30px;height:22px;
 background:repeating-linear-gradient(110deg,var(--gold) 0 4px,transparent 4px 8px)}
.spoiler{font:13px var(--code);color:var(--gold)}
.tools{gap:4px;margin-left:auto}
.tools button{border:1px solid #415956;padding:0 11px;min-height:35px;font:14px var(--code)}
.tools button:hover{background:var(--mint);color:var(--ink)}
#scale{width:58px;text-align:center;font:14px var(--code)}
main{display:grid;grid-template-columns:minmax(0,1fr) clamp(340px,27vw,428px);min-height:0}
.plot{display:grid;grid-template-rows:minmax(0,1fr) auto;min-width:0;min-height:0}
#stage{position:relative;overflow:hidden;touch-action:none;cursor:grab;user-select:none;
 background:repeating-linear-gradient(135deg,#ffffff04 0 1px,transparent 1px 9px),
 radial-gradient(ellipse,#223938,#081315 76%)}
#stage.drag{cursor:grabbing}
#sheet{position:absolute;transform-origin:0 0;will-change:transform}
#sheet>svg{display:block;width:100%;height:100%}
#overlay{position:absolute;inset:0;pointer-events:none;overflow:visible}
#sheet [data-cell]{cursor:pointer}
#sheet [data-cell] text{pointer-events:bounding-box;paint-order:stroke;stroke:#071113;stroke-width:4;stroke-linejoin:round}
#sheet [data-cell].selected text{fill:#fff6bf;stroke-width:5}
#sheet [data-cell].selected>g{stroke:#fff6bf}
#sheet.tracing [id^="route-"]{opacity:.13}
#track{fill:none;stroke-linecap:round;stroke-linejoin:round}
#march{animation:advance 1.4s linear infinite}
@keyframes advance{to{stroke-dashoffset:-38}}
@media(prefers-reduced-motion:reduce){#march{animation:none}}
footer{justify-content:space-between;gap:12px;padding:10px 18px;color:var(--dim);font:12px var(--code);
 border-top:1px solid var(--line)}
aside{display:flex;flex-direction:column;min-height:0;background:#0e1e20;border-left:1px solid var(--line)}
.brief{padding:20px 20px 16px;background:linear-gradient(120deg,#193331,#0f2325);border-bottom:1px solid #55736a}
.brief .instrument{display:flex;justify-content:space-between;color:var(--mint)}
#mode{color:var(--gold)}
h1{font:700 clamp(23px,1.9vw,30px)/1.1 "Bahnschrift Condensed","Arial Narrow","Trebuchet MS",sans-serif;
 margin:12px 0;letter-spacing:-.025em;min-height:2.2em}
.readings{gap:24px;font:700 26px var(--code);color:var(--gold)}
.readings small{display:block;font:12px var(--code);color:var(--dim);margin-top:4px}
#note{margin:14px 0 0;font:13px var(--code);color:var(--paper)}
nav{justify-content:space-between;padding:12px 20px;color:var(--dim);border-bottom:1px solid var(--line)}
nav button{color:var(--mint);text-decoration:underline;text-underline-offset:3px;letter-spacing:0}
#list{overflow:auto;scrollbar-color:#54736d transparent;flex:1}
.row{width:100%;min-height:41px;gap:11px;text-align:left;padding:9px 17px;border-bottom:1px solid #243938;
 border-left:3px solid transparent;font-size:14px}
.row span{margin-left:auto;white-space:nowrap;color:var(--dim);font:13px var(--code)}
.row:before{content:"";width:8px;height:8px;flex:none;border:2px solid var(--mark);border-radius:50%}
.row[data-kind=exit]:before{border-radius:0;transform:rotate(45deg)}
.row[data-kind=foothold]:before,.row[data-kind=hub]:before{border-radius:0}
.row[data-kind=wing]:before{border-radius:0;clip-path:polygon(25% 0,75% 0,100% 50%,75% 100%,25% 100%,0 50%);background:var(--mark)}
.row[aria-pressed=true]{border-color:var(--gold);background:#27342c}
.row.preview,.row:hover{background:#274340;color:white}
.row.preview:before{background:var(--mark)}
@media(max-width:900px){
 header{padding:8px 12px;gap:7px 14px}.spoiler{font-size:12px}
 .tools{width:100%;margin:0;justify-content:center}.tools button{padding:0 9px}
 main{grid-template-columns:1fr;grid-template-rows:minmax(0,58%) minmax(0,42%)}
 footer{display:none}aside{border-left:0;border-top:1px solid var(--line)}
 .brief{padding:10px 14px}.brief .instrument{font-size:10px}
 h1{font-size:21px;min-height:0;margin:6px 0}.readings{gap:16px;font-size:18px}
 .readings small{display:inline;margin-left:6px;font-size:11px}#note{font-size:12px;margin:6px 0 0}
 nav{padding:8px 14px}.row{min-height:44px}main{min-height:480px}
}
@media(max-width:540px){header{justify-content:center}.tools{gap:3px}.tools button{padding:0 7px}}
</style>
<body>
<header>
 <b class="instrument">Level 01 / Service Halls</b>
 <div class="spoiler">Spoilers: hidden paths and exits shown</div>
 <div class="tools">
  <button id="minus" aria-label="Zoom out">&minus;</button><output id="scale">100%</output>
  <button id="plus" aria-label="Zoom in">+</button>
  <button id="fit">Fit map</button><button id="focusRoute">Fit route</button><button id="reset">Reset</button>
 </div>
</header>
<main>
 <section class="plot" aria-label="Level 1 map">
  <div id="stage" tabindex="0" aria-label="Drag or use arrows to pan. Zoom with plus and minus.">
   <div id="sheet">@@ATLAS@@
    <svg id="overlay" aria-hidden="true">
     <g id="track">
      <path id="edge" stroke="#061411" stroke-width="11"/>
      <path id="trace" stroke="#ffce78" stroke-width="7"/>
      <path id="march" stroke="#fff9dc" stroke-width="3" stroke-dasharray="7 31"/>
     </g>
     <circle id="ring" r="22" fill="none" stroke="#ffce78" stroke-width="4"/>
    </svg>
   </div>
  </div>
  <footer><span>Hover to preview. Click to pin. Drag to pan. Scroll to zoom.</span>
   <span>Shared edges only / 2.5 m/s</span></footer>
 </section>
 <aside>
  <div class="brief" aria-live="polite">
   <div class="instrument">From Receiving <span id="mode"></span></div>
   <h1 id="name"></h1>
   <div class="readings"><div><span id="distance"></span><small>walk</small></div>
    <div><span id="time"></span><small>est. min:sec</small></div></div>
   <p id="note"></p>
  </div>
  <nav class="instrument">Destinations <button id="clear">Clear route</button></nav>
  <div id="list" aria-label="Pin a destination"></div>
 </aside>
</main>
<script>
"use strict";
const routes=@@ROUTES@@;
const get=id=>document.getElementById(id);
const stage=get("stage"), sheet=get("sheet"), atlas=sheet.querySelector("svg");
const box=atlas.viewBox.baseVal, width=box.width, height=box.height;
get("overlay").setAttribute("viewBox",atlas.getAttribute("viewBox"));
const markers=[...atlas.querySelectorAll("[data-cell]")];
const origin=markers.find(m=>m.dataset.kind==="gate");
const rows=new Map(), names=m=>m.querySelector("text").textContent;
const metres=m=>Number(m.dataset.metres).toLocaleString("en-US")+" m";
let pinned=null, current=null, drag=null;
function show(m){
  current=m;
  const chosen=m!==origin;
  const seconds=Math.round(Number(m.dataset.metres)/2.5);
  get("name").textContent=names(m);
  get("mode").textContent=m===pinned?"Pinned":chosen?"Preview":"Origin";
  get("distance").textContent=metres(m);
  get("time").textContent=Math.floor(seconds/60)+":"+String(seconds%60).padStart(2,"0");
  const note=m.querySelectorAll("text")[1].textContent.split("/")[1]?.trim();
  get("note").textContent=({exit:"Return / "+note,foothold:"Faction foothold",
    wing:"Optional wing",gate:"Select a destination to trace a walk.",hub:"Field station / Deployment"})[m.dataset.kind]
    || (note==="T"?"Training / Blue counter":note==="Stalker"?"Caution / Flicker Stalker":"Service Halls / Waypoint");
  sheet.classList.toggle("tracing",chosen);
  const ink=m.dataset.kind==="exit"?m.querySelector("g").getAttribute("stroke"):"#ffce78";
  get("trace").setAttribute("stroke",ink);
  get("ring").setAttribute("stroke",ink);
  for(const path of get("track").children) path.setAttribute("d",routes[m.id]);
  get("ring").setAttribute("transform",m.querySelector("g").getAttribute("transform"));
  for(const [marker,row] of rows){
    marker.classList.toggle("selected",marker===m);
    row.classList.toggle("preview",marker===m);
    row.setAttribute("aria-pressed",marker===pinned);
  }
}
function pin(m){
  pinned=m===origin?null:m;
  show(m);
}
const rank={exit:0,foothold:1,zone:2,wing:3,hub:4,gate:5};
markers.sort((a,b)=>rank[a.dataset.kind]-rank[b.dataset.kind]||a.dataset.metres-b.dataset.metres);
for(const m of markers){
  const row=document.createElement("button");
  row.className="row";
  row.dataset.kind=m.dataset.kind;
  row.style.setProperty("--mark",m.querySelector("g").getAttribute("stroke"));
  row.textContent=names(m);
  const distance=document.createElement("span");
  distance.textContent=metres(m);
  row.append(distance);
  get("list").append(row);
  rows.set(m,row);
  for(const el of [m,row]){
    el.onpointerenter=e=>{if(!drag && e.pointerType==="mouse")show(m)};
    el.onpointerleave=()=>{if(!drag)show(pinned||origin)};
    el.onclick=()=>pin(m);
  }
}
let zoom=1,x=0,y=0,base=1;
function paint(){
  const w=stage.clientWidth,h=stage.clientHeight,s=base*zoom;
  x=Math.max(45-width*s,Math.min(x,w-45));
  y=Math.max(45-height*s,Math.min(y,h-45));
  sheet.style.width=width*s+"px";
  sheet.style.height=height*s+"px";
  sheet.style.transform="translate("+x+"px,"+y+"px)";
  get("scale").value=Math.round(zoom*100)+"%";
}
function fit(bounds=box,padding=0){
  const w=stage.clientWidth,h=stage.clientHeight;
  base=Math.min(w/width,h/height);
  zoom=Math.max(1,Math.min(10,w/(bounds.width+padding)/base,h/(bounds.height+padding)/base));
  x=w/2-(bounds.x+bounds.width/2)*base*zoom;
  y=h/2-(bounds.y+bounds.height/2)*base*zoom;
  paint();
}
function scale(factor,cx=stage.clientWidth/2,cy=stage.clientHeight/2){
  const next=Math.min(10,Math.max(1,zoom*factor));
  if(next===1){fit();return}
  x=cx+(x-cx)*next/zoom;y=cy+(y-cy)*next/zoom;
  zoom=next;paint();
}
get("plus").onclick=()=>scale(1.35);
get("minus").onclick=()=>scale(1/1.35);
get("fit").onclick=()=>fit();
get("focusRoute").onclick=()=>current===origin?fit():fit(get("trace").getBBox(),110);
get("clear").onclick=()=>pin(origin);
get("reset").onclick=()=>{pin(origin);fit();get("list").scrollTop=0};
stage.addEventListener("wheel",e=>{
  e.preventDefault();
  const r=stage.getBoundingClientRect();
  scale(e.deltaY<0?1.16:1/1.16,e.clientX-r.left,e.clientY-r.top);
},{passive:false});
stage.onpointerdown=e=>{
  if(e.button===0 && e.isPrimary)drag={id:e.pointerId,x:e.clientX,y:e.clientY,left:x,top:y};
};
stage.onpointermove=e=>{
  if(!drag||drag.id!==e.pointerId)return;
  const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
  if(!drag.moved && Math.hypot(dx,dy)<5)return;
  if(!drag.moved){
    drag.moved=true;stage.setPointerCapture(e.pointerId);stage.classList.add("drag");
    show(pinned||origin);
  }
  x=drag.left+dx;y=drag.top+dy;paint();
};
function release(){drag=null;stage.classList.remove("drag")}
window.addEventListener("pointerup",release);
window.addEventListener("pointercancel",release);
stage.onkeydown=e=>{
  const step={ArrowLeft:[60,0],ArrowRight:[-60,0],ArrowUp:[0,60],ArrowDown:[0,-60]}[e.key];
  if(step){e.preventDefault();x+=step[0];y+=step[1];paint()}
  if(e.key==="+"||e.key==="=")scale(1.35);
  if(e.key==="-")scale(1/1.35);
};
document.addEventListener("keydown",e=>{if(e.key==="Escape")get("reset").click()});
new ResizeObserver(()=>fit()).observe(stage);
pin(get("stable_extraction"));fit();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    OUTPUT.write_bytes(render().encode("utf-8"))
    print(f"Wrote {OUTPUT}")
