#!/usr/bin/env python3
"""Embed the tested WebGL twin in the offline single-file dashboard."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
target = ROOT / "FK8_R_Telemetry.html"
source = (ROOT / "frontend/digital_twin.js").read_text()
page = target.read_text()


def replace_once(old, new):
    global page
    if page.count(old) != 1:
        raise SystemExit(f"Expected one HTML anchor, found {page.count(old)}: {old[:70]}")
    page = page.replace(old, new)


if 'id="twinCanvas"' not in page:
    replace_once("CRIMSON // FK8 — V10 / NIGHT RUN", "CRIMSON // FK8 — V11 / DIGITAL TWIN")
    replace_once('<canvas id="sceneCanvas" aria-label="Personalized FK8 vehicle photo or interactive technical model"></canvas>',
                 '<canvas id="sceneCanvas" aria-label="Personalized FK8 vehicle photo or interactive technical model"></canvas>'
                 '<canvas id="twinCanvas" aria-label="Interactive conceptual WebGL FK8 digital twin" style="display:none"></canvas>'
                 '<div id="twinStatus" class="twin-status" style="display:none"></div>')
    replace_once('<button id="viewModel" aria-pressed="false">3D model</button>',
                 '<button id="viewModel" aria-pressed="false">3D model</button><button id="viewTwin" aria-pressed="false">WebGL twin</button>')
    replace_once('</div></div>\n   <div id="rxControls"',
                 '</div></div><div id="twinControls" class="twin-controls" style="display:none">'
                 '<button id="twinExplode">Explode</button><button id="twinTransparent">Transparent</button>'
                 '<select id="twinLayer" aria-label="Digital twin component layer">'
                 '<option value="all">All systems</option><option value="body">Body</option>'
                 '<option value="engine">Engine</option><option value="drivetrain">Drivetrain</option>'
                 '<option value="suspension">Suspension</option><option value="brakes">Brakes</option>'
                 '<option value="tires">Tires</option><option value="cooling">Cooling</option>'
                 '<option value="exhaust">Exhaust</option><option value="electrical">Electrical</option>'
                 '</select></div>\n   <div id="rxControls"')
    replace_once('</style>', '#twinCanvas{position:absolute;inset:0;width:100%;height:100%;touch-action:none;z-index:0}'
                 '.twin-status{position:absolute;bottom:56px;left:12px;z-index:2;font:10px var(--mono);'
                 'color:var(--cool);background:#08090cdd;padding:5px;pointer-events:none}'
                 '.twin-controls{position:absolute;top:52px;right:12px;display:flex;gap:5px;z-index:3}'
                 '.twin-controls button,.twin-controls select{font-size:10px;padding:5px 6px;background:#08090cdd}'
                 '@media(max-width:760px){.twin-controls{top:84px;left:12px;right:auto}}'
                 '</style>')
    replace_once('const viewMap={wire:"viewWire",scan:"viewScan",photo:"viewPhoto",model:"viewModel"}',
                 'const viewMap={wire:"viewWire",scan:"viewScan",photo:"viewPhoto",model:"viewModel",twin:"viewTwin"}')
    replace_once('$("rotateTools").style.display=vehicleView==="model"?"flex":"none";',
                 '$("rotateTools").style.display=["model","twin"].includes(vehicleView)?"flex":"none";'
                 '$("twinControls").style.display=page==="home"&&vehicleView==="twin"?"flex":"none";')
    replace_once('vehicleView==="model"?["YOUR FK8 / 3D SCHEMATIC","APPROXIMATE GEOMETRY · NOT A SCAN"]:',
                 'vehicleView==="twin"?["YOUR FK8 / WEBGL DIGITAL TWIN","CONCEPTUAL GEOMETRY · NOT OEM CAD"]:'
                 'vehicleView==="model"?["YOUR FK8 / 3D SCHEMATIC","APPROXIMATE GEOMETRY · NOT A SCAN"]:')
    replace_once('if(vehicleView==="model"){drawCar(c,w,h,C,t)}else if(vehicleView==="wire")',
                 'if(vehicleView==="model"||vehicleView==="twin"){drawCar(c,w,h,C,t)}else if(vehicleView==="wire")')
    replace_once('if(modelSpin&&vehicleView==="model"&&page==="home"&&!liveLock)',
                 'if(modelSpin&&["model","twin"].includes(vehicleView)&&page==="home"&&!liveLock)')
    replace_once('drawScene(C);drawCommandSparks(C)',
                 'drawScene(C);if(typeof window!=="undefined"&&window.crimsonTwin){window.crimsonTwin.onRotate=delta=>{if(!liveLock){modelYaw+=delta;modelSpin=false}};'
                 'window.crimsonTwin.render({active:page==="home"&&vehicleView==="twin",yaw:modelYaw,frame,quality,lowPower,source})}'
                 'drawCommandSparks(C)')
    replace_once('$("viewModel").onclick=()=>chooseVehicleView("model");',
                 '$("viewModel").onclick=()=>chooseVehicleView("model");$("viewTwin").onclick=()=>chooseVehicleView("twin");')

start = '<script id="digitalTwinModule">'
end = '</script>'
block = start + source + end
if start in page:
    prefix, remainder = page.split(start, 1)
    _, suffix = remainder.split(end, 1)
    page = prefix + block + suffix
else:
    replace_once('</body>', block + '</body>')

if 'id="vehicleProfileSelect"' not in page:
    replace_once('<span>Visual prompts only; factory warnings remain authoritative.</span>',
                 '<label>Vehicle profile preview <select id="vehicleProfileSelect"></select>'
                 '<small id="vehicleProfileState" class="tiny"></small></label>'
                 '<span>Visual prompts only; factory warnings remain authoritative.</span>')
profiles = json.loads((ROOT / "vehicle_profiles/profiles.json").read_text())["profiles"]
profile_source = (ROOT / "frontend/profile_selector.js").read_text()
profile_block = '<script id="profileSelectorModule">window.CRIMSON_PROFILES=' + json.dumps(profiles, separators=(",", ":")) + ';' + profile_source + '</script>'
if '<script id="profileSelectorModule">' in page:
    prefix, remainder = page.split('<script id="profileSelectorModule">', 1)
    _, suffix = remainder.split('</script>', 1)
    page = prefix + profile_block + suffix
else:
    replace_once('</body>', profile_block + '</body>')

if 'id="routeReplayCanvas"' not in page:
    replace_once('<div id="gpsLapList" class="v7-list"></div>',
                 '<div id="gpsLapList" class="v7-list"></div>'
                 '<div class="route-replay"><div class="v7-inline">'
                 '<label>Local route <input id="routeReplayFile" type="file" accept=".gpx,.geojson,.json"></label>'
                 '<label>Compare <input id="routeCompareFile" type="file" accept=".gpx,.geojson,.json"></label>'
                 '<button id="routeReplayPlay">Play</button>'
                 '<input id="routeReplayPosition" type="range" min="0" max="0" value="0" aria-label="Route playback position">'
                 '</div><small id="routeReplayStatus" class="tiny">LOCAL FILE ONLY · NO ROUTE LOADED</small>'
                 '<canvas id="routeReplayCanvas" aria-label="Imported local GPS route playback and elevation"></canvas></div>')
    replace_once('</style>', '.route-replay{margin-top:12px;border:1px solid var(--line);padding:8px}'
                 '.route-replay .v7-inline{display:flex;gap:6px;flex-wrap:wrap;align-items:center}'
                 '.route-replay input[type=file]{max-width:180px;font-size:10px}'
                 '#routeReplayPosition{flex:1;min-width:90px}'
                 '#routeReplayCanvas{display:block;width:100%;height:220px;margin-top:8px;border:1px solid var(--line)}'
                 '</style>')
if 'routeDisplayPath=' not in page:
    replace_once('function drawGPS(c,w,h,C){if(gpsPath.length<2){txt(c,"WAITING FOR LOCAL GPS TRACE",w/2,h/2,C.muted,12,"center");return}let first=gpsPath[0],pts=gpsPath.map(',
                 'function drawGPS(c,w,h,C){let imported=typeof window!=="undefined"?window.crimsonRoutePlayback:null;'
                 'let routeDisplayPath=gpsPath.length>=2?gpsPath:(imported?.preview||[]);'
                 'if(routeDisplayPath.length<2){txt(c,"WAITING FOR LOCAL GPS TRACE",w/2,h/2,C.muted,12,"center");return}'
                 'let first=routeDisplayPath[0],pts=routeDisplayPath.map(')
    replace_once('circle(c,...line.at(-1),5,C.accent,C.accent);if(gpsLine){',
                 'circle(c,...line[gpsPath.length>=2?line.length-1:Math.min(imported.index,line.length-1)],5,C.accent,C.accent);'
                 'if(gpsPath.length<2)txt(c,"IMPORTED LOCAL ROUTE · NOT LIVE GPS",w/2,22,C.accent2,10,"center");if(gpsLine){')
route_source = (ROOT / "frontend/route_playback.js").read_text()
route_block = '<script id="routePlaybackModule">' + route_source + '</script>'
if '<script id="routePlaybackModule">' in page:
    prefix, remainder = page.split('<script id="routePlaybackModule">', 1)
    _, suffix = remainder.split('</script>', 1)
    page = prefix + route_block + suffix
else:
    replace_once('</body>', route_block + '</body>')
target.write_text(page)
