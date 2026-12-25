"""Deterministic regression check (no LLM, no network).

  python regress.py            compare with tests/golden/regression.json, exit 1 on any difference
  python regress.py --update   rewrite the golden file after an intended change

Per case it records a hash of the evidence (all tool outputs), a hash of the offline briefing, numbers checked,
verification status and rubric score. Run it after changing tools, triggers, ingest or the verifier. For prompt changes
use `python eval.py` (it compares with the previous LLM run)."""
import argparse
import hashlib
import json
import sys
from pathlib import Path
from app import pipeline

GOLDEN = Path(__file__).parent / "tests" / "golden" / "regression.json"
CASES = [("C001", "at_risk"), ("C001", "renewal"), ("C003", "meeting_prep"), ("C003", "renewal"), ("C009", "upsell"),
         ("C007", "renewal"), ("C004", "upsell"), ("C002", "qbr_prep"), ("C011", "renewal"), ("C025", "at_risk")]


def snapshot():
    out = {}
    for c, t in CASES:
        r = pipeline.run(c, t, offline=True, save=False)
        h = lambda x: hashlib.sha256(json.dumps(x, sort_keys=True, default=str).encode()).hexdigest()[:16]
        out[f"{c}/{t}"] = {"evidence": h(r["evidence"]), "briefing": h(r["briefing"]), "numbers_checked": r["verification"]["numbers_checked"],
                           "verification_ok": r["verification"]["ok"], "rubric": r["quality"]["rubric"]["score_pct"]}
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--update", action="store_true")
    a = ap.parse_args()
    now = snapshot()
    if a.update or not GOLDEN.exists():
        GOLDEN.parent.mkdir(parents=True, exist_ok=True)
        GOLDEN.write_text(json.dumps(now, indent=1, sort_keys=True), encoding="utf-8")
        print(f"golden file written: {len(now)} cases")
        sys.exit(0)
    old = json.loads(GOLDEN.read_text(encoding="utf-8"))
    bad = [(k, f, old.get(k, {}).get(f), v[f]) for k, v in now.items() for f in v if old.get(k, {}).get(f) != v[f]]
    for k, f, o, n in bad:
        print(f"CHANGED {k} {f}: {o} -> {n}")
    print("regression OK" if not bad else f"{len(bad)} differences (run with --update if intended)")
    sys.exit(1 if bad else 0)
