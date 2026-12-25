"""CLI: python run.py --client "Halden Bet" --trigger at_risk [--context "..."] [--offline]"""
import argparse
from app import pipeline
from app.planner import TRIGGERS

ap = argparse.ArgumentParser()
ap.add_argument("--client", required=True, help="client name or ID")
ap.add_argument("--trigger", required=True, choices=sorted(TRIGGERS))
ap.add_argument("--context", default="", help="free-text context from the rep")
ap.add_argument("--offline", action="store_true", help="skip the LLM (template writer)")
a = ap.parse_args()
try:
    r = pipeline.run(a.client, a.trigger, a.context, offline=True if a.offline else None)
except pipeline.RequestError as e:
    raise SystemExit(f"Error: {e}")
print(r["briefing"])
print(f"\n[saved to {r['output_dir']} | mode={r['mode']} | {r['total_seconds']}s]")
