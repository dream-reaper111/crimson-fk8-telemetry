#!/usr/bin/env python3
"""Owner-local multi-source PDF dossier; never infers a mechanical fault."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gps_store import GPSStore
from intelligence_store import observations
from maintenance_store import MaintenanceStore
from receiver_store import ReceiverStore
from session_store import SessionStore
from vehicle_health import dropouts, evaluate

ROOT = Path(__file__).resolve().parents[1]
RED = "#e32245"
CYAN = "#14c9d8"


def _page(pdf, title, subtitle=""):
    import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(11.7, 8.3), facecolor="#09090d")
    fig.text(.04, .95, "CRIMSON // FK8", color=RED, fontsize=17, weight="bold")
    fig.text(.04, .90, title, color="white", fontsize=18, weight="bold")
    fig.text(.04, .865, subtitle, color="#c2bac0", fontsize=9)
    return fig


def _finish(pdf, fig):
    import matplotlib.pyplot as plt
    pdf.savefig(fig, facecolor=fig.get_facecolor())
    plt.close(fig)


def write_report(session_store, session_id, output, *, vehicle_id="fk8-2017-2019",
                 compare_id=None, gps_store=None, route_id=None,
                 maintenance_store=None, receiver_store=None, readiness=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages

    rows = list(session_store.samples(session_id))
    if not rows:
        raise ValueError("Session has no snapshots")
    compared = list(session_store.samples(compare_id)) if compare_id else []
    stats = session_store.stats(session_id)
    with PdfPages(output) as pdf:
        fig = _page(pdf, "Vehicle and session dossier", "Recorded bridge data; not an inspection or diagnosis")
        image = ROOT / "docs/owner-fk8.webp"
        if image.exists():
            from PIL import Image
            ax = fig.add_axes([.51,.20,.45,.55])
            ax.imshow(Image.open(image));ax.axis("off")
        lines = [f"Vehicle profile: {vehicle_id}", f"Session ID: {session_id}",
                 f"Bridge snapshots: {stats['snapshots']}",
                 f"Independent channels: {len(stats['channels'])}",
                 "Source: stored OBD bridge payloads",
                 "Bench fixture status is retained from input provenance.",
                 "Repeated bridge polls are not new ECU measurements."]
        if compare_id:lines.append(f"Comparison session: {compare_id}")
        fig.text(.04,.76,"\n".join(lines),color="white",fontsize=10,linespacing=1.8,family="monospace",va="top")
        _finish(pdf,fig)

        fig = _page(pdf,"Telemetry and provenance","Only independent MEASURED values appear in plotted trends")
        keys=[("rpm","Engine RPM"),("coolant","Coolant °F"),("voltage","Module V"),("iat","Intake °F")]
        for index,(key,title) in enumerate(keys):
            ax=fig.add_axes([.09,.65-index*.18,.84,.135],facecolor="#11151b")
            points=observations(rows,key)
            other=observations(compared,key) if compared else []
            if points:
                origin=points[0][0]
                ax.plot([(t-origin)/60 for t,_ in points],[v for _,v in points],color=RED,label="primary")
            else:
                ax.text(.5,.5,"UNAVAILABLE",color="white",ha="center",va="center",transform=ax.transAxes)
            if other:
                origin=other[0][0]
                ax.plot([(t-origin)/60 for t,_ in other],[v for _,v in other],color=CYAN,label="comparison")
                ax.legend(loc="upper right",fontsize=7)
            ax.set_ylabel(title,color="white",fontsize=8)
            ax.tick_params(colors="#c2bac0",labelsize=7)
            ax.grid(alpha=.2)
        fig.text(.09,.035,"Minutes since first independent sensor reading · quality MEASURED only",
                 color="#c2bac0",fontsize=8)
        _finish(pdf,fig)

        warnings=evaluate(rows)
        quality=dropouts(rows)
        fig=_page(pdf,"Data quality and inspection prompts","Prompts are screening observations, not confirmed faults")
        lines=["SIGNAL DROPOUT SNAPSHOTS"]+[f"{key}: {value}" for key,value in quality.items()]
        lines+=["","INSPECTION PROMPTS"]
        if warnings:
            lines += [f"{w['signal']}: {w['observed']:.2f}; range {w['expected_low']:.2f}–{w['expected_high']:.2f}; "
                      f"{w['duration_seconds']:.1f}s; {w['confidence']}" for w in warnings[:15]]
        else:lines.append("No sustained configured screening prompt.")
        fig.text(.06,.79,"\n".join(lines),color="white",fontsize=10,family="monospace",va="top",linespacing=1.5)
        _finish(pdf,fig)

        fig=_page(pdf,"GPS route","Private local history · unavailable if no route was supplied")
        if gps_store and route_id:
            route=gps_store.route(route_id)
            if route.points:
                ax=fig.add_axes([.07,.16,.55,.58],facecolor="#11151b")
                ax.plot([p["lon"] for p in route.points],[p["lat"] for p in route.points],color=RED)
                ax.set_xlabel("Longitude",color="white");ax.set_ylabel("Latitude",color="white")
                ax.tick_params(colors="white");ax.grid(alpha=.2)
                summary=route.summary()
                fig.text(.66,.68,f"Points: {len(route.points)}\nDistance: {summary['distance_m']/1000:.2f} km\n"
                         f"Closed course: {route.closed_course}\nLaps: {len(route.laps)}",
                         color="white",fontsize=11,family="monospace",va="top")
                altitude=[p["altitude_m"] for p in route.points if p["altitude_m"] is not None]
                if altitude:fig.text(.66,.47,f"Altitude min/max:\n{min(altitude):.1f} / {max(altitude):.1f} m",
                                     color="white",fontsize=10)
            else:fig.text(.1,.5,"NO GPS POINTS",color="white",fontsize=16)
        else:fig.text(.1,.5,"GPS ROUTE UNAVAILABLE",color="white",fontsize=16)
        _finish(pdf,fig)

        fig=_page(pdf,"Service and receiver history","Owner-entered service and authorized external receiver feeds")
        services=maintenance_store.history(vehicle_id) if maintenance_store else []
        alerts=receiver_store.events(limit=10000) if receiver_store else []
        lines=[f"SERVICE ENTRIES: {len(services)}",f"Recorded service cost: ${sum(x['cost_cents'] for x in services)/100:,.2f}"]
        lines += [f"{x['kind']} · {x['odometer_mi'] if x['odometer_mi'] is not None else '—'} mi · ${x['cost_cents']/100:.2f}"
                  for x in services[:12]]
        lines += ["",f"RECEIVER EVENTS: {len(alerts)}"]
        lines += [f"{a['timestamp']:.0f} · {a['band']} · {a['source']} · {a['direction']}" for a in alerts[:12]]
        if not services:lines.insert(1,"SERVICE HISTORY UNAVAILABLE")
        if not alerts:lines.append("RECEIVER HISTORY UNAVAILABLE")
        fig.text(.06,.79,"\n".join(lines),color="white",fontsize=9,family="monospace",va="top",linespacing=1.35)
        _finish(pdf,fig)

        fig=_page(pdf,"Hardware and source limits","Readiness results reflect only the host on which checks were run")
        if readiness:
            statuses=readiness.get("checks",{})
            lines=[f"{name}: {entry.get('status','UNKNOWN')}" for name,entry in sorted(statuses.items())]
        else:lines=["HARDWARE READINESS UNAVAILABLE"]
        lines += ["","Live FK8, Pi power, head-unit wiring and direct Cobra alerts are not",
                  "validated by this PDF. Original source labels remain authoritative."]
        fig.text(.06,.79,"\n".join(lines[:25]),color="white",fontsize=9,family="monospace",va="top",linespacing=1.35)
        _finish(pdf,fig)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sessions",type=Path)
    parser.add_argument("session_id")
    parser.add_argument("output",type=Path)
    parser.add_argument("--vehicle",default="fk8-2017-2019")
    parser.add_argument("--compare-session")
    parser.add_argument("--gps-db",type=Path)
    parser.add_argument("--route-id")
    parser.add_argument("--maintenance-db",type=Path)
    parser.add_argument("--receiver-db",type=Path)
    parser.add_argument("--readiness",type=Path)
    args=parser.parse_args()
    if args.output.exists() or args.output.suffix.lower()!=".pdf":parser.error("Output must be a new PDF")
    for path in (args.sessions,args.gps_db,args.maintenance_db,args.receiver_db,args.readiness):
        if path and not path.is_file():parser.error(f"Input not found: {path}")
    stores=[]
    try:
        sessions=SessionStore(args.sessions);stores.append(sessions)
        gps=GPSStore(args.gps_db) if args.gps_db else None
        maintenance=MaintenanceStore(args.maintenance_db) if args.maintenance_db else None
        receiver=ReceiverStore(args.receiver_db) if args.receiver_db else None
        stores += [s for s in (gps,maintenance,receiver) if s]
        readiness=json.loads(args.readiness.read_text()) if args.readiness else None
        write_report(sessions,args.session_id,args.output,vehicle_id=args.vehicle,
                     compare_id=args.compare_session,gps_store=gps,route_id=args.route_id,
                     maintenance_store=maintenance,receiver_store=receiver,readiness=readiness)
    finally:
        for store in stores:store.close()


if __name__=="__main__":main()
