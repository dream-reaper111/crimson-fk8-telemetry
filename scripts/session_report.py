#!/usr/bin/env python3
"""Create a local PDF review of independently timestamped bridge measurements."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from session_store import SessionStore
from vehicle_health import dropouts, evaluate, measured_points


def write_report(store, session_id, output):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.backends.backend_pdf import PdfPages
    except ImportError as exc:
        raise RuntimeError("Install requirements-report.txt for PDF export") from exc
    rows = list(store.samples(session_id))
    if not rows:
        raise ValueError("Session has no snapshots")
    stats = store.stats(session_id)
    observations = evaluate(rows)
    quality = dropouts(rows)
    with PdfPages(output) as pdf:
        fig, ax = plt.subplots(figsize=(11.7, 8.3))
        ax.axis("off")
        text = ["CRIMSON FK8 // SESSION REVIEW", f"Session: {session_id}",
                f"Bridge snapshots: {stats['snapshots']}",
                "Source: local OBD bridge; repeated snapshots are not independent ECU readings.",
                "Unsupported and simulated channels are excluded from measurement statistics.", "",
                "INDEPENDENT MEASUREMENTS"]
        for key, summary in sorted(stats["channels"].items()):
            text.append(f"{key}: n={summary['measurements']}  min={summary['min']:.2f}  "
                        f"mean={summary['average']:.2f}  max={summary['max']:.2f}")
        text.extend(["", "SIGNAL DROPOUT SNAPSHOTS"])
        text.extend(f"{key}: {count}" for key, count in quality.items())
        text.extend(["", "INSPECTION PROMPTS — NOT FAULT DIAGNOSES"])
        text.extend(f"{x['signal']}: {x['observed']:.2f}, expected {x['expected_low']:.2f}–{x['expected_high']:.2f}, "
                    f"{x['duration_seconds']:.1f}s, confidence {x['confidence']}" for x in observations)
        if not observations:
            text.append("No configured screening rule produced a sustained prompt.")
        ax.text(.04, .97, "\n".join(text[:48]), transform=ax.transAxes, va="top",
                fontfamily="monospace", fontsize=9, linespacing=1.35)
        pdf.savefig(fig)
        plt.close(fig)
        channels = [("rpm", "Engine speed (rpm)"), ("boost", "Derived boost (psi)"),
                    ("coolant", "Coolant (°F)"), ("oil", "Oil (°F)"), ("voltage", "Module voltage (V)")]
        fig, axes = plt.subplots(len(channels), 1, figsize=(11.7, 8.3), sharex=True)
        first = min(row["captured_at"] for row in rows)
        populated = 0
        for ax, (key, label) in zip(axes, channels):
            points = measured_points(rows, key)
            if points:
                ax.plot([t - first for t, _, _ in points], [v for _, v, _ in points],
                        color="#b5223f", linewidth=1.3)
                populated += 1
            else:
                ax.text(.5, .5, "UNAVAILABLE", transform=ax.transAxes, ha="center", va="center")
            ax.set_ylabel(label)
            ax.grid(alpha=.25)
        axes[-1].set_xlabel("Sensor timestamp relative to first captured snapshot (s)")
        fig.suptitle(f"Measured channel timelines // {populated} populated")
        fig.tight_layout()
        pdf.savefig(fig)
        plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("database", type=Path)
    p.add_argument("session_id")
    p.add_argument("output", type=Path)
    args = p.parse_args()
    if not args.database.is_file() or args.output.suffix.lower() != ".pdf" or args.output.exists():
        p.error("input database must exist and output must be a new .pdf file")
    store = SessionStore(args.database)
    try:
        write_report(store, args.session_id, args.output)
    finally:
        store.close()


if __name__ == "__main__":
    main()
