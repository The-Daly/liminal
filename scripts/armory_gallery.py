"""Build an offline, single-frame gallery beside the catalog drill's floor PNGs."""

import argparse
import json
import os
from pathlib import Path
import struct
from urllib.parse import quote, unquote

from armory_catalog import ANIMATED_ACTION, FIXED_FEED, PORTABLE, STUDIES, selected_studies
from armory_models import MESHES, PARTS, RACK
from field_attachments import OPTICS, compatible_parts, slot_for

HIP_SEQUENCE = ("Ready", "Flash", "Rise", "Wisp", "Recovery", "Clear")
FLOOR_ANGLE = "Floor angle"


def captures(folder, baseline=None, selection=None, *, parts=False, require_views=False,
             originals=False, require_optics=False, bench=None, require_smoke=False, bench_updates=(),
             require_angles=False, baseline_bench=None, combat_updates=(), require_grips=False,
             floor_updates=(), require_detail=False, racks=()):
    """Mirror unreal_catalog_drill's order, not a directory glob of every view."""
    seed = Path(__file__).resolve().parents[1] / "data/seed/items.seed.json"
    labels = {item["item_id"]: item["display_name"]
              for item in json.loads(seed.read_text(encoding="utf-8"))}
    rows = [(key, entry.label, entry.family, "weapon_ld_"+key in PORTABLE)
            for key, entry in STUDIES.items() if "weapon_ld_"+key in PORTABLE]
    rows.extend((MESHES[item][0], labels[item], "Original", True) for item, *_ in RACK)
    if parts:
        if baseline:
            raise ValueError("Attachment review requires a standalone -LDPartReview run")
        host = selection or "m4a1"
        if not set(PARTS).issubset(compatible_parts("weapon_ld_"+host)):
            raise ValueError("Select a single host supporting all attachments")
        rows = [(key, labels[key], slot_for(key).title(), True) for key in PARTS]
    elif selection is not None:
        chosen = set(selected_studies(selection))
        rows = [row for row in rows if row[0] in chosen or (originals and row[2] == "Original")]
    shots = []
    for key, name, family, portable in rows:
        floor = next((root for root in reversed(floor_updates)
                      if (root / (key + ".png")).is_file()), folder)
        path = floor / (key + ".png")
        with path.open("rb") as stream:
            header = stream.read(24)
        if len(header) != 24 or not header.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"):
            raise ValueError(f"Expected a PNG floor capture: {path}")
        width, height = struct.unpack(">II", header[16:])
        shots.append(dict(file=path.name, name=name, family=family, portable=portable,
                          width=width, height=height))
        # Keep the stable filename for search and URL fragments.
        if floor != folder:
            shots[-1]["floor"] = quote(Path(os.path.relpath(path, folder)).as_posix())
        if parts:
            shots[-1]["host"] = STUDIES[host].label
            fitted = folder / ("fitted_"+path.name)
            with fitted.open("rb") as stream:
                if stream.read(24) != header:
                    raise ValueError(f"Fitted capture needs matching dimensions: {fitted}")
            shots[-1]["fitted"] = fitted.name
            aimed = folder / ("aimed_"+path.name)
            if aimed.is_file():
                with aimed.open("rb") as stream:
                    if stream.read(24) != header:
                        raise ValueError(f"Aimed capture needs matching dimensions: {aimed}")
                shots[-1]["aimed"] = aimed.name
            continue
        title = key if family == "Original" else name
        # Keep each firing sequence together even when a later run is incomplete.
        combat = next((root for root in reversed(combat_updates)
                       if any((root / f"{prefix}_{title}.png").is_file()
                              for prefix in ("RELOAD", "READY", "ADS", "FIRE"))), folder)

        def combat_link(frame):
            return quote(Path(os.path.relpath(frame, folder)).as_posix())

        reload_path = combat / ("RELOAD_"+title+".png")
        if portable:
            views = {}
            if racks:
                # Catalog previews and the four owned rows are separate PIE runs.
                filename = "RACK_" + path.name
                frame = next((root / filename for root in reversed(racks)
                              if (root / filename).is_file()), None)
                if frame is None:
                    raise FileNotFoundError(f"Missing wall rack capture: {filename}")
                with frame.open("rb") as stream:
                    if stream.read(24) != header:
                        raise ValueError(f"Rack capture needs matching dimensions: {frame}")
                views["Wall rack"] = quote(Path(os.path.relpath(frame, folder)).as_posix())
            angle = floor / ("REST_" + path.name)
            if require_angles or angle.is_file():
                with angle.open("rb") as stream:
                    if stream.read(24) != header:
                        raise ValueError(f"Floor angle needs matching dimensions: {angle}")
                views[FLOOR_ANGLE] = quote(Path(os.path.relpath(angle, folder)).as_posix())
            # A replacement session owns every angle for that weapon. Mixing
            # profiles from different mesh revisions makes visual review unreliable.
            inspection_views = set()
            source = next((root for root in reversed(bench_updates)
                           if (root / f"BENCH_{title}.png").is_file()), bench)
            if require_detail and source is None:
                source = folder
            if source is not None:
                for prefix, label in (("BENCH","Bench"), ("CLEAN","Fitted"), ("REVERSE","Reverse"),
                                      ("TILTED","Angled"), ("DETAIL","3x detail"),
                                      ("CHOICE_OPTIC","Optics"), ("DETAIL_OPTIC","Optic detail"),
                                      ("INSTALLED_OPTIC","Installed optic"),
                                      ("CHOICE_MUZZLE","Muzzles"), ("DETAIL_MUZZLE","Muzzle detail"),
                                      ("INSTALLED_MUZZLE","Installed muzzle"),
                                      ("LIGHT_DETAIL","Light detail")):
                    frame = source / f"{prefix}_{title}.png"
                    required_frame = prefix == "BENCH" or (require_detail and prefix == "DETAIL")
                    if not required_frame and not frame.is_file():
                        continue
                    with frame.open("rb") as stream:
                        if stream.read(24) != header:
                            raise ValueError(f"Bench capture needs matching dimensions: {frame}")
                    inspection_views.add(label)
                    views[label] = quote(Path(os.path.relpath(frame, folder)).as_posix())
            required = {"ADS", "FIRE"} if require_views or require_grips else set()
            if require_grips:
                required.add("READY")
                if key in ANIMATED_ACTION:
                    required.update(("REACH", "ACTION", "RELEASE", "RETURN"))
                if "weapon_ld_" + key in FIXED_FEED:
                    required.add("POUCH")
                if key in ("PipeShotgun", "SawedOff"):
                    required.add("CYCLE")
                if key == "ServicePistol":
                    required.add("SLIDE")
            if require_smoke:
                required.update(("ADS", "FIRE", "FOLLOW"))
            if require_optics:
                item = (next(item for item, *_ in RACK if MESHES[item][0] == key)
                        if family == "Original" else "weapon_ld_" + key)
                required.update(OPTICS[p].upper() for p in compatible_parts(item) if p in OPTICS)
            for prefix, label in (("READY","Ready"), ("ADS","Aim"), ("REFLEX","Reflex"), ("SCOPE","Scope"),
                                  ("PRESHOT","Before shot"), ("ONSET","Flash"), ("FIRE","Fire"),
                                  ("CYCLE","Pump"), ("SLIDE","Slide"), ("REACH","Reach"),
                                  ("FOLLOW","Smoke"), ("ACTION","Cycle"),
                                  ("RELEASE","Release"), ("RETURN","Back on grip"),
                                  ("POUCH","Between rounds")):
                frame = combat / f"{prefix}_{title}.png"
                if not frame.is_file():
                    if prefix in required:
                        raise FileNotFoundError(frame)
                    continue
                with frame.open("rb") as stream:
                    if stream.read(24) != header:
                        raise ValueError(f"Action view needs matching dimensions: {frame}")
                views[label] = combat_link(frame)
            # The drill records the independent hip-fire sequence only for the M4A1.
            if key == "m4a1" and (require_smoke or (combat / "HIP_READY.png").is_file()):
                for stage in HIP_SEQUENCE:
                    frame = combat / f"HIP_{stage.upper()}.png"
                    with frame.open("rb") as stream:
                        if stream.read(24) != header:
                            raise ValueError(f"Hip capture needs matching dimensions: {frame}")
                    views["Hip " + stage.lower()] = combat_link(frame)
            if views:
                shots[-1]["views"] = views
            if (require_views or require_grips) and not reload_path.is_file():
                raise FileNotFoundError(reload_path)
        if portable and reload_path.is_file():
            with reload_path.open("rb") as stream:
                if stream.read(24) != header:
                    raise ValueError(f"Reload capture needs matching dimensions: {reload_path}")
            shots[-1]["reload"] = combat_link(reload_path)
            second = combat / reload_path.name.replace("RELOAD_", "SECOND_", 1)
            if require_grips and (key == "SawedOff" or "weapon_ld_" + key in FIXED_FEED):
                if not second.is_file():
                    raise FileNotFoundError(second)
            if second.is_file():
                with second.open("rb") as stream:
                    if stream.read(24) != header:
                        raise ValueError(f"Second shell needs matching dimensions: {second}")
                shots[-1]["second"] = combat_link(second)
        if baseline is not None:
            prior = baseline / path.name
            with prior.open("rb") as stream:
                if stream.read(24) != header:
                    raise ValueError(f"Comparison needs matching PNG dimensions: {prior}")
            shots[-1]["before"] = quote(Path(os.path.relpath(prior, folder)).as_posix())
            if portable and shots[-1].get("views"):
                frames = dict(shots[-1]["views"])
                if "reload" in shots[-1]:
                    frames["Reload"] = shots[-1]["reload"]
                if "second" in shots[-1]:
                    frames["Next shell"] = shots[-1]["second"]
                previous = {}
                for label, filename in frames.items():
                    root = baseline_bench if baseline_bench and label in inspection_views else baseline
                    prior = root / Path(unquote(filename)).name
                    if baseline_bench and label == "Bench" and not prior.is_file():
                        raise FileNotFoundError(prior)
                    if prior.is_file():
                        with prior.open("rb") as stream:
                            if stream.read(24) != header:
                                raise ValueError(f"Comparison needs matching dimensions: {prior}")
                        previous[label] = quote(Path(os.path.relpath(prior, folder)).as_posix())
                shots[-1]["beforeViews"] = previous
    if len({shot["file"] for shot in shots}) != len(rows):
        raise ValueError("Duplicate floor capture in catalog")
    return shots


PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark">
<title>Armory gallery | Liminal Dominion</title>
<style>
:root {
  --ink:#f4f0e7; --soft:#adafae; --line:#383b3c; --amber:#ffb555;
  --mono:"Cascadia Mono",Consolas,"Liberation Mono",monospace;
  --title:Bahnschrift,"Avenir Next Condensed","Franklin Gothic Medium",sans-serif;
}
* { box-sizing:border-box }
[hidden] { display:none !important }
body {
  margin:0; height:100vh; height:100dvh; display:grid; grid-template-rows:66px minmax(0,1fr);
  background:radial-gradient(ellipse at 28% 42%,#262729 0%,#141618 70%);
  color:var(--ink); font:15px "Trebuchet MS","Avenir Next",sans-serif;
}
button,input,a { font:inherit; color:inherit }
button,a { cursor:pointer; text-decoration:none; -webkit-tap-highlight-color:transparent }
button { background:none; border:0; padding:0 }
button:disabled { cursor:default; opacity:.46 }
button:focus-visible,a:focus-visible,input:focus-visible { outline:2px solid var(--amber); outline-offset:-2px }
svg { width:20px; height:20px; fill:none; stroke:currentColor; stroke-width:1.7; flex:none }
.row { display:flex; align-items:center; gap:12px }
.small { font:12px var(--mono); letter-spacing:.11em; text-transform:uppercase }
header { background:#101214; border-bottom:1px solid var(--line); padding:0 3vw }
.mark { color:var(--amber); width:34px; height:36px; stroke-width:2.6 }
.brand { font:700 17px var(--title); text-transform:uppercase; letter-spacing:.13em }
.section { font:18px var(--title); color:#cccac6; padding-left:22px; margin-left:10px; border-left:1px solid #484949 }
.location { margin-left:auto; color:var(--soft) }
.location b { color:var(--amber); font-weight:400 }
.switch { color:var(--amber); font:15px var(--title); margin-left:auto; text-underline-offset:4px }
main { display:grid; grid-template-columns:minmax(0,1fr) clamp(290px,24vw,380px); min-height:0 }
.theater { display:grid; place-items:center; min-height:0; padding:0 clamp(24px,3vw,72px) }
.sheet { width:100%; max-width:max(510px,calc((100dvh - 248px) * 16 / 9)); min-width:0 }
.heading { justify-content:space-between; align-items:flex-end; margin-bottom:17px; flex-wrap:wrap; gap:8px }
.tagline { color:var(--soft); font-size:11px; margin-bottom:7px }
#kind { color:var(--amber); font-weight:bold; display:inline-flex; gap:8px; align-items:center }
#kind:before { content:""; background:currentColor; width:7px; height:7px; transform:rotate(45deg) }
#kind.display { color:#c1cfd9 }
#kind.display:before { background:none; border:1px solid; width:6px; height:6px }
#family { padding-left:12px; border-left:1px solid #626364 }
h1 { margin:0; font:650 clamp(34px,3.6vw,61px)/1 var(--title); letter-spacing:-.035em }
.tools { gap:13px; flex-wrap:wrap }
#action, #sight { background:#17191a; color:var(--amber); padding:0 8px; font:12px var(--mono) }
#sight { width:100%; height:32px; border:1px solid var(--line); margin-bottom:10px }
#original { color:#c3c4c2; font:12px var(--mono); gap:6px; min-height:40px }
#original svg { width:16px }
#original:hover { color:var(--amber) }
.control { display:inline-flex; align-items:center; justify-content:center; gap:10px;
  padding:0 15px; min-height:42px; font-weight:bold; font-size:14px;
  border:1px solid #505253; border-radius:5px; background:#25282a }
.control:enabled:hover { border-color:var(--amber); color:var(--amber) }
#expand { width:42px; padding:0 }
#compare,#reload { padding:0 9px; font:12px var(--mono) }
.tools [aria-pressed=true] { color:var(--amber); border-color:currentColor }
@media(max-width:580px) {
  .heading:has(#reload:not([hidden])) { flex-wrap:wrap }
}
#next { border-color:var(--amber); color:#20190f; background:var(--amber) }
#next:enabled:hover { background:#ffcb83; color:#151410 }
#next:focus-visible { outline-color:#101214; outline-offset:-5px }
.frame { display:block; width:100%; position:relative; background:#101112; cursor:zoom-in;
  box-shadow:0 18px 52px #0004,0 0 0 1px #ffffff15; touch-action:pan-y pinch-zoom }
.frame img { display:block; width:100%; height:auto; object-fit:contain }
.frame:focus-visible { outline-offset:3px }
.transport { margin-top:20px; gap:clamp(14px,2vw,34px) }
.transport button { min-width:110px }
#grip { min-width:0; padding:0 10px; gap:6px; font:12px var(--mono); color:var(--amber) }
@media(max-width:470px) {
  .transport:has(#grip:not([hidden])) { flex-wrap:wrap; justify-content:space-between; gap:6px }
  .transport:has(#grip:not([hidden])) .count { margin:0 }
  #grip { order:1; width:100%; min-height:34px }
}
.count { color:var(--soft); font:14px var(--mono); white-space:nowrap }
#position { color:var(--ink); font-size:17px; font-weight:bold }
.timeline { flex:1; height:14px; background:repeating-linear-gradient(90deg,#666868 0 1px,transparent 1px 7px);
  mask-image:linear-gradient(0deg,#000 60%,transparent 60%) }
#progress { height:100%; background:repeating-linear-gradient(90deg,var(--amber) 0 2px,transparent 2px 7px) }
.empty { padding:45px 20px; text-align:center; color:var(--soft) }
.empty button { display:block; margin:18px auto; color:var(--amber); text-decoration:underline }
aside { display:flex; flex-direction:column; min-height:0; background:#1c1e20; border-left:1px solid var(--line) }
.filters { padding:23px 20px 14px; border-bottom:1px solid var(--line) }
h2 { margin:0; font:600 21px var(--title); letter-spacing:-.015em }
#total { margin-left:auto; color:var(--soft); font:12px var(--mono) }
.search { margin:17px 0 12px; background:#111315; border:1px solid #3c3e3f;
  border-radius:5px; padding:0 11px; gap:9px; color:var(--soft) }
.search svg { width:17px }
.search:focus-within { border-color:var(--amber) }
#search { background:none; border:0; outline:none; color:var(--ink); width:100%; height:40px; min-width:0 }
#search::placeholder { color:#9fa1a3 }
#list { min-height:0; overflow-y:auto; position:relative; scrollbar-width:thin; scrollbar-color:#555758 transparent }
.entry { width:100%; min-height:46px; display:grid; grid-template-columns:25px 1fr auto;
  text-align:left; align-items:center; padding:0 20px; gap:10px; border-bottom:1px solid #ffffff0d }
.entry span { font:12px var(--mono); color:#9d9fa0 }
.entry small { color:var(--soft); font-size:12px }
.entry:hover { background:#26292b }
.entry[aria-current=true] { background:linear-gradient(90deg,#403223,#2b2824); box-shadow:inset 3px 0 var(--amber) }
.entry[aria-current=true],.entry[aria-current=true] span { color:var(--amber) }
.hint { border-top:1px solid var(--line); padding:14px 20px; color:var(--soft); font-size:12px; gap:6px }
kbd { padding:2px 5px; border:1px solid #535657; border-radius:3px; font:12px var(--mono) }
.hint kbd:nth-of-type(3) { margin-left:auto }
@media(max-width:850px) {
  body { grid-template-rows:54px minmax(0,1fr) }
  header { padding:0 16px }
  .brand { font-size:14px; letter-spacing:.09em }
  .section { font-size:16px; margin-left:0; padding-left:12px }
  .mark { width:26px }
  .location,.hint { display:none }
  main { grid-template-columns:100%; grid-template-rows:auto minmax(0,1fr) }
  .theater { padding:18px 16px }
  .sheet { max-width:min(100%,max(340px,70dvh)) }
  .heading { margin-bottom:12px }
  h1 { font-size:clamp(25px,6.8vw,37px) }
  .tools { gap:10px }
  #dimensions { display:none }
  .tagline { font-size:10px; gap:8px; margin-bottom:5px }
  #family { padding-left:8px }
  .transport { margin-top:14px; gap:12px }
  .transport button { min-width:auto; padding:0 11px; gap:6px }
  .timeline { display:none }
  .count { margin:auto }
  aside { border-left:0; border-top:1px solid var(--line) }
  .filters { padding:12px 16px }
  .filters .row:first-child { display:none }
  .search { margin:0 0 9px }
  #search { font-size:16px }
  .entry { min-height:48px }
}
@media(max-height:650px),(max-width:850px) and (max-height:850px) and (min-width:520px) {
  body { height:auto; min-height:100dvh }
  .theater { padding-block:18px }
  aside { height:calc(100dvh - 66px); min-height:330px }
}
@media(max-width:380px) {
  .section { font-size:14px }
  .heading { gap:6px }
  .transport { gap:6px }
  .transport button { padding:0 8px; font-size:13px }
}
@media(min-width:630px) and (max-height:570px) {
  body { height:100dvh; grid-template-rows:44px minmax(0,1fr) }
  main { grid-template: minmax(0,1fr) / minmax(0,1fr) clamp(228px,31vw,280px) }
  aside { height:auto; min-height:0 }
  .theater { padding:5px 13px }
  .sheet { max-width:calc((100dvh - 154px) * 16 / 9) }
  .heading { margin-bottom:6px }
  h1 { font-size:22px }
  .tagline { margin-bottom:3px; font-size:10px }
  .filters { padding:9px }
  .filters .row:first-child,.hint,#dimensions,.timeline { display:none }
  .search { margin:0 0 6px }
  .entry { padding:0 10px; gap:6px; font-size:14px; min-height:42px }
  .control { min-height:37px }
  .transport { justify-content:space-between; margin-top:7px }
  .transport button { padding:0 9px; min-width:0 }
}
body.expanded { background:#0e1011; height:100dvh; grid-template-rows:minmax(0,1fr) }
.expanded header,.expanded aside,.expanded #enlarge,.expanded .tagline { display:none }
.expanded main { display:block }
.expanded .theater { height:100%; padding:8px 12px }
.expanded .sheet { max-width:calc((100dvh - 120px) * 16 / 9) }
.expanded .frame { cursor:zoom-out }
.expanded .heading { margin-bottom:8px; align-items:center }
.expanded h1 { font-size:clamp(18px,4vw,28px) }
.expanded .transport { margin-top:8px }
body:not(.expanded) #shrink { display:none }
@media(min-aspect-ratio:17/10) and (max-height:570px) {
  .expanded .sheet { max-width:calc((100dvh - 16px) * 16 / 9 + 126px);
    display:grid; grid-template:1fr 1fr / minmax(0,1fr) 116px; gap:10px }
  .expanded .frame { grid-area:1 / 1 / 3 / 2; align-self:center }
  .expanded .heading,.expanded .transport { flex-direction:column; margin:0; gap:10px }
  .expanded .heading { justify-content:end; text-align:center }
  .expanded h1 { font-size:17px }
  .expanded .transport { justify-content:start }
  .expanded .count { margin:0 }
  .expanded .timeline,.expanded #dimensions { display:none }
}
@media(prefers-reduced-motion:no-preference) {
  #progress { transition:width .18s ease-out }
  .control { transition:background .15s,border-color .15s }
  .frame img { animation:reveal .3s ease-out }
  @keyframes reveal { from { opacity:.45 } to { opacity:1 } }
}
</style>
</head>
<body>
<header class="row">
  <svg class="mark" viewBox="0 0 36 36" aria-hidden="true">
    <path d="M3 31V4h26v27H12V12h9v12H3M25 31v-4h8V8"/>
  </svg>
  <strong class="brand">Liminal Dominion</strong><span class="section">Armory</span>
  <span class="location row small"><b>Level 0</b> / Floor captures</span>
  <!-- companion -->
</header>
<main>
  <section class="theater" aria-label="Floor photograph">
    <div class="sheet">
      <div class="row heading">
        <div aria-live="polite" aria-atomic="true">
          <div class="tagline small row"><span id="kind"></span><span id="family"></span></div>
          <h1 id="name"></h1>
        </div>
        <div class="tools row">
          <select id="action" class="control" hidden aria-label="Weapon view"></select>
          <button id="reload" class="control" hidden aria-pressed="false" title="Toggle reload view (R)">Reload</button>
          <button id="compare" class="control" hidden aria-pressed="false" title="Toggle previous capture (B)">Before</button>
          <a id="original" class="row" target="_blank" rel="noopener" aria-label="Open full-size PNG in a new tab">
            <span id="dimensions"></span> PNG
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 19 19 5M6 5h13v13"/></svg>
          </a>
          <button id="expand" class="control" aria-label="Expand view" title="Expand view">
            <svg id="enlarge" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 4H4v5m11-5h5v5M4 15v5h5m6 0h5v-5"/></svg>
            <svg id="shrink" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9h5V4m6 0v5h5M4 15h5v5m6 0v-5h5"/></svg>
          </button>
        </div>
      </div>
      <button class="frame" aria-label="Expand photograph"><img id="photo" alt=""></button>
      <div class="row transport">
        <button class="control" id="prev" title="Previous (Left arrow)">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 12H4m7-7-7 7 7 7"/></svg>Previous
        </button>
        <span class="count"><b id="position"></b> / <span id="length"></span></span>
        <div class="timeline" aria-hidden="true"><div id="progress"></div></div>
        <button class="control" id="grip" hidden title="Step through recorded grip frames (G)" aria-keyshortcuts="G">Step grip &#9655;</button>
        <button class="control" id="next" title="Next (Right arrow)">Next
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h16m-7-7 7 7-7 7"/></svg>
        </button>
      </div>
    </div>
    <div class="empty" hidden>No matching captures.<button>Clear filters</button></div>
  </section>
  <aside aria-label="Catalog">
    <div class="filters">
      <div class="row"><h2>Index</h2><span id="total"></span></div>
      <label class="search row">
        <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/></svg>
        <input type="search" id="search" placeholder="Find a model or family" aria-label="Find a model or family" autocomplete="off">
      </label>
      <select id="sight" aria-label="Filter by sight or motion" hidden><option value="">All weapons</option></select>
    </div>
    <nav id="list" aria-label="Select a capture"></nav>
    <div class="hint row"><kbd>&larr;</kbd><kbd>&rarr;</kbd> Browse <kbd>/</kbd> Search</div>
  </aside>
</main>
<script>
const catalog = __CAPTURES__;
let before = false, reloadFrame = 0, aiming = false;
const $ = selector => document.querySelector(selector);
const number = n => String(n).padStart(2, "0");
const list = $("#list"), photo = $("#photo"), search = $("#search");
const sight = $("#sight");
for (const label of ["Wall rack", "3x detail", "Reflex", "Scope", "Cycle", "Pump", "Slide", "Between rounds"]) {
  const count = catalog.filter(item => item.views?.[label]).length;
  if (count) sight.add(new Option(label + " / " + count, label));
}
sight.hidden = sight.length === 1;
let matches = [], current = 0;
const rows = catalog.map((item, index) => {
  const button = document.createElement("button");
  button.className = "entry";
  const id = document.createElement("span"), group = document.createElement("small");
  id.textContent = number(index+1);
  group.textContent = item.family;
  button.append(id, item.name, group);
  button.onclick = () => {
    show(matches.indexOf(index));
    if (window.scrollY > 0) window.scrollTo(0, 0);
  };
  list.append(button);
  return button;
});

function show(pos) {
  if (!matches.length) return;
  pos = (pos + matches.length) % matches.length;
  const index = matches[pos], item = catalog[index], row = rows[index];
  // A fitted or aimed comparison belongs to the previous part, not the next one.
  if (item.fitted && index !== current) {
    reloadFrame = 0;
    aiming = false;
  }
  if (list.contains(document.activeElement)) row.focus({preventScroll:true});
  rows[current].removeAttribute("aria-current");
  current = index;
  row.setAttribute("aria-current", "true");
  if (row.offsetTop < list.scrollTop || row.offsetTop + row.offsetHeight > list.scrollTop + list.clientHeight)
    list.scrollTop = row.offsetTop - (list.clientHeight-row.offsetHeight)/2;
  $("#kind").textContent = item.fitted
    ? (aiming || reloadFrame ? "Mounted" : "Loose part")
    : ("Portable");
  $("#kind").classList.toggle("display", !item.portable);
  $("#family").textContent = item.family;
  $("#dimensions").textContent = item.width + " \u00d7 " + item.height;
  const alternate = item.fitted || item.reload;
  const inHand = reloadFrame > 0 && !!alternate;
  const second = reloadFrame === 2 && !!item.second;
  reload.hidden = !alternate || !!item.views;
  reload.setAttribute("aria-pressed", String(inHand));
  reload.textContent = item.fitted ? (inHand ? "Loose" : "Fitted") : (inHand ? "Floor" : "Reload");
  if (inHand && item.second && !second) reload.textContent = "Next shell";
  reload.title = item.fitted ? "Toggle fitted view (R)" : "Toggle reload view (R)";
  const aimed = aiming && !!item.aimed;
  const frames = {...item.views};
  if (item.reload) frames.Reload = item.reload;
  if (item.second) frames["Next shell"] = item.second;
  const selected = Object.hasOwn(frames, action.value) ? action.value : "";
  const prior = selected ? item.beforeViews?.[selected] : item.before;
  if (!prior) before = false;
  $("#name").textContent = item.name + (before ? " (before)" : "");
  compare.hidden = !prior && !item.aimed;
  compare.title = item.aimed ? "Toggle aimed view (B)" : "Toggle previous capture (B)";
  compare.setAttribute("aria-pressed", String(before || aimed));
  compare.textContent = item.aimed ? (aimed ? "Loose" : "Aim") : (before ? "After" : "Before");
  action.hidden = !item.views;
  $("#grip").hidden = !frames.Ready;
  action.replaceChildren(new Option("Floor",""), ...Object.keys(frames).map(label => new Option(label,label)));
  action.value = selected;
  action.title = ["Weapon view", frames["Floor angle"] && "Angle (A)", frames.Bench && "Inspect (I)",
                  frames["Wall rack"] && "Wall rack (W)", frames.Ready && "Step grip (G)"]
    .filter(Boolean).join(" / ");
  const src = before ? prior : frames[selected] || (aimed ? item.aimed : second ? item.second : inHand ? alternate : item.floor || item.file);
  $("#original").href = src;
  const detail = item.fitted ? " fitted to " + item.host : " during reload";
  if (item.host && (aimed || inHand)) $("#family").textContent += " / " + item.host;
  photo.alt = item.name + (aimed ? " while aiming" : inHand ? detail : " on the Level 0 floor") + (before ? " (previous)" : "");
  if (selected) photo.alt = item.name + " / " + selected + (before ? " (previous)" : "");
  photo.width = item.width;
  photo.height = item.height;
  if (photo.getAttribute("src") !== src) photo.src = src;
  const link = new URLSearchParams({item: item.file.slice(0,-4)});
  if (selected) link.set("view", selected);
  if (sight.value) link.set("sight", sight.value);
  if (before) link.set("before","1");
  if (aimed) link.set("aim","1");
  if (inHand && !selected) link.set("frame", String(reloadFrame));
  if (location.hash !== "#" + link) history.replaceState(null, "", "#" + link);
  $("#position").textContent = number(pos+1);
  $("#length").textContent = number(matches.length);
  $("#progress").style.width = (pos+1)/matches.length*100 + "%";
}

function refresh() {
  const query = search.value.trim().toLowerCase();
  matches = [];
  catalog.forEach((item, index) => {
    const visible = (!sight.value || item.views?.[sight.value]) &&
      [item.name, item.family, item.file].some(text => text.toLowerCase().includes(query));
    rows[index].hidden = !visible;
    if (visible) matches.push(index);
  });
  $("#total").textContent = matches.length + " / " + catalog.length;
  $(".sheet").hidden = !matches.length;
  $(".empty").hidden = !!matches.length;
  $("#prev").disabled = $("#next").disabled = matches.length < 2;
  show(Math.max(0, matches.indexOf(current)));
}

function expand() {
  const big = document.body.classList.toggle("expanded");
  const label = big ? "Restore view (Esc)" : "Expand view";
  $("#expand").title = label;
  $("#expand").setAttribute("aria-label", label);
  $(".frame").setAttribute("aria-label", label);
  if (!big) show(matches.indexOf(current));
}

const step = direction => show(matches.indexOf(current)+direction);
const compare = $("#compare");
const reload = $("#reload");
const action = $("#action");
action.onchange = () => {
  before = aiming = false;
  reloadFrame = 0;
  show(matches.indexOf(current));
};
reload.onclick = () => {
  action.value = "";
  aiming = false;
  before = false;
  reloadFrame = reloadFrame === 0 ? 1 : reloadFrame === 1 && catalog[current].second ? 2 : 0;
  show(matches.indexOf(current));
};
compare.onclick = () => {
  if (catalog[current].aimed) aiming = !aiming;
  else before = !before;
  reloadFrame = 0;
  show(matches.indexOf(current));
};
$("#prev").onclick = () => step(-1);
$("#next").onclick = () => step(1);
$("#grip").onclick = () => {
  const sequence = ["Ready", "Aim", "Fire", "Slide", "Reach", "Pump", "Smoke", "Cycle",
                    "Release", "Back on grip"].filter(label => catalog[current].views[label]);
  action.value = sequence[(sequence.indexOf(action.value) + 1) % sequence.length];
  action.onchange();
};
$("#expand").onclick = $(".frame").onclick = expand;
search.oninput = refresh;
sight.onchange = () => {
  action.replaceChildren(new Option(sight.value, sight.value));
  before = false;
  reloadFrame = 0;
  refresh();
  sight.blur();
};
$(".empty button").onclick = () => { search.value = ""; sight.value = ""; refresh(); search.focus(); };
document.addEventListener("keydown", event => {
  if (event.altKey || event.ctrlKey || event.metaKey) return;
  const key = event.key;
  const view = {a:"Floor angle", i:"Bench", d:"3x detail", w:"Wall rack"}[key.toLowerCase()];
  const toggleView = view && matches.length && catalog[current].views?.[view];
  const grip = key.toLowerCase() === "g" && matches.length && catalog[current].views?.Ready;
  if (event.target === sight || (event.target === action && !toggleView && !grip && key.toLowerCase() !== "b")) return;
  if (event.target === search) {
    if (key === "Enter" && matches.length) rows[current].focus();
    if (key === "Escape") { search.value = ""; refresh(); search.blur(); }
    return;
  }
  if (key === "ArrowRight" || key === "ArrowDown") step(1);
  else if (key === "ArrowLeft" || key === "ArrowUp") step(-1);
  else if (key === "Home") show(0);
  else if (key === "End") show(matches.length-1);
  else if (grip) $("#grip").click();
  else if (toggleView) {
    action.value = action.value === view ? "" : view;
    action.onchange();
  }
  else if (key.toLowerCase() === "b" && !compare.hidden && matches.length) compare.click();
  else if (key.toLowerCase() === "r" && matches.length && !action.hidden && catalog[current].reload) {
    const item = catalog[current];
    const sequence = ["Reload"];
    if (item.views?.["Between rounds"]) sequence.push("Between rounds");
    if (item.second) sequence.push("Next shell");
    action.value = sequence[sequence.indexOf(action.value) + 1] ?? "";
    action.onchange();
  }
  else if (key.toLowerCase() === "r" && !reload.hidden && matches.length) reload.click();
  else if (key === "Escape" && document.body.classList.contains("expanded")) expand();
  else if (key === "/" && !document.body.classList.contains("expanded")) search.focus();
  else return;
  event.preventDefault();
});
function openCapture() {
  // Resolve only known IDs and view names, never a path supplied by the URL.
  const link = new URLSearchParams(location.hash.slice(1));
  const index = catalog.findIndex(item => item.file === link.get("item") + ".png");
  rows[current].removeAttribute("aria-current");
  current = Math.max(0, index);
  search.value = "";
  const filter = link.get("sight");
  sight.value = index >= 0 && catalog[index].views?.[filter] ? filter : "";
  before = index >= 0 && link.get("before") === "1";
  aiming = index >= 0 && link.get("aim") === "1";
  reloadFrame = index >= 0 && ["1","2"].includes(link.get("frame")) ? Number(link.get("frame")) : 0;
  const view = index >= 0 ? link.get("view") : "";
  action.replaceChildren(new Option(view || "", view || ""));
  refresh();
}
window.addEventListener("hashchange", openCapture);
openCapture();
</script>
</body>
</html>
"""


def verify_floor_views(folder, shots):
    """Catch blank frames and repeated images in the fixed carpet review setup."""
    from PIL import Image, ImageStat

    seen = {}
    def verify(name, filename):
        with Image.open(folder / filename) as image:
            image.verify()
        with Image.open(folder / filename) as image:
            sample = image.convert("L").resize((160,90))
        # This threshold is specific to the lit carpet and dark prop silhouettes.
        if ImageStat.Stat(sample).stddev[0] < 10:
            raise ValueError(f"{name}: low contrast floor capture; check for missing model")
        pixels = sample.tobytes()
        if pixels in seen:
            raise ValueError(f"{name}: duplicate floor capture of {seen[pixels]}")
        seen[pixels] = name

    for shot in shots:
        verify(shot["name"], unquote(shot.get("floor", shot["file"])))
        for view in ("fitted", "aimed"):
            if view in shot:
                verify(shot["name"] + " " + view, unquote(shot[view]))
        if angle := shot.get("views", {}).get(FLOOR_ANGLE):
            verify(shot["name"] + " angle", unquote(angle))


def verify_rack_views(folder, shots):
    """Compare the row in focus, excluding the overhead lamp and static guns."""
    from PIL import Image, ImageChops, ImageStat

    seen = {}
    for shot in shots:
        path = folder / unquote(shot["views"]["Wall rack"])
        with Image.open(path) as image:
            image.verify()
        with Image.open(path) as image:
            w, h = image.size
            sample = image.crop((w//5, h*3//10, w*4//5, h*6//10)).convert("L").resize((192,54))
        if ImageStat.Stat(sample).stddev[0] < 5:
            raise ValueError(f"{path}: blank rack row")
        for name, prior in seen.items():
            # Allow small temporal noise between frames from a stationary camera.
            if ImageStat.Stat(ImageChops.difference(sample, prior)).mean[0] < 1:
                raise ValueError(f"{path}: repeated rack row from {name}")
        seen[shot["file"]] = sample


def verify_optic_views(folder, shots):
    """Check the fixed Level 0 sight picture, not arbitrary gameplay lighting."""
    from PIL import Image, ImageStat

    for shot in shots:
        for optic in ("Reflex", "Scope"):
            filename = shot.get("views", {}).get(optic)
            if not filename:
                continue
            with Image.open(folder / unquote(filename)) as image:
                frame = image.convert("RGB")
            x, y = frame.width // 2, frame.height // 2
            scale = frame.height / 720
            label = f"{shot['name']} / {optic}"
            # The target is lit wallpaper. Sample either side of the HUD dot,
            # inside the scope's central gap, clear of the dot's drop shadow.
            for side in (-1, 1):
                cx = x + round(side * 12 * scale)
                radius = max(1, round(4 * scale))
                patch = frame.crop((cx-radius, y-radius, cx+radius, y+radius))
                if ImageStat.Stat(patch.convert("L")).median[0] < 75:
                    raise ValueError(f"{label}: blocked sightline")
                if optic == "Scope":
                    cx = x + round(side * 35 * scale)
                    tick = frame.crop((cx-1, y-radius, cx+2, y+radius+1))
                    if tick.convert("L").getextrema()[0] > 55:
                        raise ValueError(f"{label}: missing horizontal reticle")
            center = frame.crop((x-2, y-2, x+3, y+3))
            red = any(r > 190 and g < 90 and b < 90 for _, (r,g,b) in center.getcolors())
            if red != (optic == "Reflex"):
                raise ValueError(f"{label}: incorrect center dot")


def verify_grip_views(folder, shots):
    """Catch repeated poses even when only the ammo count or muzzle flash changes."""
    from PIL import Image, ImageChops

    for shot in shots:
        views = {**shot["views"], "Reload": shot["reload"]}
        # The second round and the returned grip can legitimately match earlier poses.
        seen = {}
        for label in ("Ready", "Aim", "Reload", "Between rounds", "Reach", "Cycle",
                      "Release", "Pump", "Slide"):
            if label not in views:
                continue
            with Image.open(folder / unquote(views[label])) as frame:
                w, h = frame.size
                pose = frame.crop((w//4, h*3//5, w*9//10, h*4//5)).convert("L").resize((160,40))
            for previous, other in seen.items():
                difference = ImageChops.difference(pose, other)
                if difference.getextrema()[1] < 5:
                    raise ValueError(f"{shot['name']} / {label}: repeated {previous} grip frame")
            seen[label] = pose


def verify_firing_views(folder, shots):
    """Reject stray editor viewport captures in the fixed Level 0 firing drill."""
    from PIL import Image

    def background(path):
        # Sample the outer walls above the HUD, avoiding hands, recoil and muzzle flash.
        with Image.open(path) as image:
            gray = image.convert("L")
            return [gray.getpixel((gray.width*x//40, gray.height*y//20))
                    for x in (*range(2, 11), *range(30, 39)) for y in range(2, 13)]

    for shot in shots:
        if not shot["portable"]:
            continue
        views = shot["views"]
        start_view = "Before shot" if "Before shot" in views else "Aim"
        sequences = {start_view: ("Fire", "Reach", "Smoke", "Flash", "Slide", "Pump",
                                  "Cycle", "Release", "Back on grip")}
        if "Hip ready" in views:
            sequences["Hip ready"] = ["Hip " + stage.lower() for stage in HIP_SEQUENCE[1:]]
        for start, labels in sequences.items():
            reference = background(folder / unquote(views[start]))
            for label in labels:
                if label not in views:
                    continue
                frame = background(folder / unquote(views[label]))
                agreement = sum(abs(a-b) < 24 for a,b in zip(reference,frame)) / len(reference)
                if agreement < .70:
                    raise ValueError(f"{shot['name']} / {label}: background matches only {agreement:.0%} of {start}; recapture")


def attachment_page(folder, source):
    """Link a complete part run without mixing it into the weapon index."""
    host = (source / "attachment-host.txt").read_text(encoding="ascii").strip()
    if host not in STUDIES or "weapon_ld_"+host not in PORTABLE:
        raise ValueError("Missing or invalid attachment host")
    shots = captures(source, parts=True, selection=host)
    for shot in shots:
        if "aimed" not in shot:
            raise ValueError("Missing aimed attachment: " + shot["file"])
        for view in ("floor", "fitted", "aimed"):
            path = source / shot.get(view, shot["file"])
            shot[view] = quote(Path(os.path.relpath(path, folder)).as_posix())
    return shots


def write_page(output, shots, companion=""):
    payload = json.dumps(shots, separators=(",", ":")).replace("<", r"\u003c")
    page = PAGE.replace("<!-- companion -->", companion)
    output.write_text(page.replace("__CAPTURES__", payload), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Folder with the floor captures")
    parser.add_argument("--baseline", type=Path, help="Earlier Unreal captures kept beside the gallery folder")
    parser.add_argument("--baseline-bench", type=Path, help="Separate earlier inspection run for comparison")
    parser.add_argument("--studies", help="Comma-separated IDs from the -LDStudies review")
    parser.add_argument("--originals", action="store_true", help="Also include the original rack (-LDOriginals)")
    parser.add_argument("--check-floor", action="store_true", help="Check contrast and distinct floor images without requiring combat views (Pillow)")
    parser.add_argument("--require-angles", action="store_true", help="Require and check paired overhead and angled floor shots (-LDFloorAngles)")
    parser.add_argument("--require-optics", action="store_true", help="Require every compatible sight (-LDAllOptics)")
    parser.add_argument("--parts", action="store_true", help="Pair loose and fitted -LDPartReview captures")
    parser.add_argument("--attachments", type=Path, help="Link a complete -LDPartReview folder")
    parser.add_argument("--require-views", action="store_true", help="Require reload, aim and fire for each portable weapon (-LDAllWeaponViews)")
    parser.add_argument("--bench", type=Path, help="Require portable inspection frames from -LDInspectCatalog")
    parser.add_argument("--bench-update", action="append", type=Path, default=[],
                        help="Use newer inspection sets for selected weapons; last matching folder wins")
    parser.add_argument("--check-firing", action="store_true", help="Check fixed-camera firing backgrounds (Pillow)")
    parser.add_argument("--combat-update", action="append", type=Path, default=[],
                        help="Link whole firing sequences from separate Unreal runs; last matching folder wins")
    parser.add_argument("--require-smoke", action="store_true", help="Require follow-through on every portable weapon (-LDShotSequence)")
    parser.add_argument("--require-grips", action="store_true", help="Require all model-specific -LDGripReview frames")
    parser.add_argument("--require-detail", action="store_true", help="Require a 3x inspection for each weapon (-LDDetailReview)")
    parser.add_argument("--rack", action="append", type=Path, default=[],
                        help="Require per-model wall views; repeat for -LDRackViews and -LDStationBench")
    parser.add_argument("--floor-update", action="append", type=Path, default=[],
                        help="Use both floor angles from a newer drop run; last matching folder wins")
    args = parser.parse_args()
    if args.parts and args.rack:
        parser.error("Wall views require a weapon review, not --parts")
    if args.parts and args.require_detail:
        parser.error("Detail views require a weapon review, not --parts")
    if args.baseline_bench and not (args.baseline and args.bench):
        parser.error("--baseline-bench requires --baseline and --bench")
    if args.parts and (args.require_angles or args.floor_update):
        parser.error("Floor angles require a weapon review, not --parts")
    for update in args.floor_update:
        if not any((update / (key + ".png")).is_file() for key in
                   [*STUDIES, *(MESHES[item][0] for item, *_ in RACK)]):
            parser.error(f"No weapon floor captures in {update}")
    for update in args.bench_update:
        if not any(update.glob("BENCH_*.png")):
            parser.error(f"No inspection captures in {update}")
    for update in args.combat_update:
        if not any(update.glob("ADS_*.png")):
            parser.error(f"No aiming captures in {update}")
    if (args.check_firing or args.require_smoke or args.combat_update or args.require_grips) and args.parts:
        parser.error("Firing checks need weapon captures, not --parts")
    folder = args.folder
    shots = captures(folder, args.baseline, args.studies, parts=args.parts,
                     require_views=args.require_views or args.check_firing,
                     originals=args.originals, require_optics=args.require_optics, bench=args.bench,
                     require_smoke=args.require_smoke, bench_updates=args.bench_update,
                     require_angles=args.require_angles, baseline_bench=args.baseline_bench,
                     combat_updates=args.combat_update, require_grips=args.require_grips,
                     floor_updates=args.floor_update, require_detail=args.require_detail, racks=args.rack)
    if args.check_floor or args.check_firing or args.require_angles:
        verify_floor_views(folder, shots)
    if args.rack:
        verify_rack_views(folder, shots)
    if args.require_grips:
        verify_grip_views(folder, shots)
    if args.check_firing:
        verify_firing_views(folder, shots)
        if args.require_optics:
            verify_optic_views(folder, shots)
    companion = ""
    if args.attachments:
        if args.parts:
            parser.error("--attachments belongs to a weapon gallery, not --parts")
        parts = attachment_page(folder, args.attachments)
        verify_floor_views(folder, parts)
        write_page(folder / "attachments.html", parts,
                   '<a class="switch" href="index.html">Weapons</a>')
        companion = '<a class="switch" href="attachments.html">Attachments</a>'
    output = folder / "index.html"
    write_page(output, shots, companion)
    portable = sum(shot["portable"] for shot in shots)
    print(f"{output}: {len(shots)} captures ({portable} portable)")


if __name__ == "__main__":
    main()
