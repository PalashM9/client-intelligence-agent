"""Evaluation: python eval.py [--offline] [--pause 45]. Runs 4 clients x 2 triggers, re-checks the SAVED briefings for numbers that are
not in the tool outputs, and writes outputs/eval_report.md."""
import argparse
import json
import time
from app import pipeline, verifier
from app.config import OUTPUT_DIR, GROQ_API_KEY

CASES = [("Halden Bet", "at_risk"), ("C001", "renewal"), ("Brenmoor League", "meeting_prep"), ("C003", "renewal"),
         ("C009", "upsell"), ("Pellucid Odds", "at_risk"), ("C007", "renewal"), ("C004", "upsell")]
ap = argparse.ArgumentParser()
ap.add_argument("--offline", action="store_true")
ap.add_argument("--pause", type=int, default=45, help="seconds to wait between cases (Groq free tier: 8000 tokens per minute)")
a = ap.parse_args()
offline = True if a.offline or not GROQ_API_KEY else None
rows = []
for i, (client, trig) in enumerate(CASES):
    if i and not offline:
        time.sleep(a.pause)
    t0 = time.time()
    r = None
    for attempt in range(2):
        try:
            r = pipeline.run(client, trig, offline=offline)
            break
        except Exception as e:
            err = str(e)
            if attempt == 0 and not offline:
                time.sleep(a.pause)
    if r is None:
        rows.append({"case": f"{client} / {trig}", "error": err})
        continue
    saved = (OUTPUT_DIR / f"{r['client_id']}_{trig}" / "briefing.md").read_text(encoding="utf-8")
    body = saved.split("\n---\n## Verification")[0]
    ev = json.loads((OUTPUT_DIR / f"{r['client_id']}_{trig}" / "evidence.json").read_text(encoding="utf-8"))
    final = verifier.check_text(body, ev)
    bad_nums = [v["detail"] for v in final["violations"] if v["type"] == "unsupported_number"]
    rows.append({"case": f"{r['client_id']} / {trig}", "mode": r["mode"], "numbers": final["numbers_checked"],
                 "draft_violations": len(r["verification"]["first_pass_violations"]), "repaired": r["verification"]["repaired"],
                 "removed": len(r["verification"]["removed_lines"]), "final_unsupported_numbers": bad_nums,
                 "final_uncited": sum(v["type"] == "uncited_line" for v in final["violations"]),
                 "repair_error": next((s["error"][:60] for s in r["trace"] if s.get("step") == "repair" and s.get("error")), ""),
                 "seconds": r["total_seconds"], "tokens": sum(sum(s.get("tokens", {}).values()) for s in r["trace"] if s.get("tokens"))})
L = ["# Evaluation report", "", f"Mode: {'offline template writer' if offline else 'Groq LLM writer'}", "",
     "| Case | Numbers checked | Draft violations | Repaired | Lines removed | Unsupported numbers left | Uncited lines left | Seconds | Tokens | Repair error |", "|---|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    if "error" in r:
        L.append(f"| {r['case']} | ERROR: {r['error'][:80]} |||||||||  ")
    else:
        L.append(f"| {r['case']} | {r['numbers']} | {r['draft_violations']} | {r['repaired']} | {r['removed']} | {r['final_unsupported_numbers'] or 0} | {r['final_uncited']} | {r['seconds']} | {r['tokens']} | {r['repair_error'] or '-'} |")
(OUTPUT_DIR / "eval_report.md").write_text("\n".join(L), encoding="utf-8")
print("\n".join(L))