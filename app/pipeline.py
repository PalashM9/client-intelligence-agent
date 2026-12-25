"""Flow: resolve client -> plan -> run tools in parallel -> write -> verify (-> repair once) -> enforce -> save."""
import json
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from .config import AS_OF, GROQ_API_KEY, OUTPUT_DIR
from . import tools, planner, writer, verifier


class RequestError(ValueError):
    pass


def _tok(u):
    return {"prompt": u.get("prompt_tokens", 0), "completion": u.get("completion_tokens", 0)} if u else {}


def run_tools(cid, plan, as_of):
    def one(name):
        t0 = time.time()
        kw = dict(plan["tool_args"].get(name, {}))
        res = tools.TOOLS[name](cid, as_of, **kw) if kw else tools.TOOLS[name](cid, as_of)
        return name, res, {"step": f"tool:{name}", "args": kw, "seconds": round(time.time() - t0, 3)}
    with ThreadPoolExecutor(max_workers=6) as ex:
        results = list(ex.map(one, plan["tools"]))
    return {n: r for n, r, _ in results}, [t for _, _, t in results]


def run(client_text, trigger, rep_context="", as_of=AS_OF, offline=None, save=True):
    offline = (not GROQ_API_KEY) if offline is None else offline
    trace, t_all = [], time.time()
    res = tools.resolve_client(client_text)
    if res["status"] != "ok":
        raise RequestError(f"Client {client_text!r} {res['status']}: candidates {res['candidates']}")
    cid, client = res["client_id"], res
    plan = planner.make_plan(trigger, rep_context, use_llm=not offline)
    trace.append({"step": "plan", "planner": plan["planner"], "tools": plan["tools"], "tokens": _tok(plan["usage"])})
    evidence, tool_trace = run_tools(cid, plan, as_of)
    trace += tool_trace
    evidence = {"resolve_client": {"tool": "resolve_client", "client_id": cid, "data": res, "cite_ids": [f"clients:{cid}"], "warnings": []}, **evidence}

    t0 = time.time()
    if offline:
        draft, usage = writer.write_offline(client, plan, rep_context, evidence)
    else:
        draft, usage = writer.write_llm(client, plan, rep_context, evidence)
    trace.append({"step": "write", "mode": "offline-template" if offline else "llm", "seconds": round(time.time() - t0, 2), "tokens": _tok(usage)})

    draft = verifier.normalize_text(draft)
    report = verifier.check_text(draft, evidence)
    first_report = report
    final, removed, repaired = draft, [], False
    if not report["ok"] and not offline:
        t0 = time.time()
        try:
            fixed, usage = writer.repair_llm(client, plan, rep_context, evidence, draft, report["violations"])
            trace.append({"step": "repair", "seconds": round(time.time() - t0, 2), "tokens": _tok(usage)})
            fixed = verifier.normalize_text(fixed)
            r2 = verifier.check_text(fixed, evidence)
            if len(r2["violations"]) <= len(report["violations"]):
                final, report, repaired = fixed, r2, True
        except Exception as e:
            trace.append({"step": "repair", "error": str(e)})
    if not report["ok"]:
        final, removed = verifier.enforce(final, report)
    trace.append({"step": "verify", "first_pass_violations": len(first_report["violations"]), "repaired": repaired,
                  "final_violations": len(report["violations"]), "lines_removed": len(removed)})

    status = "PASSED" if report["ok"] else f"FAILED {len(report['violations'])} check(s); unsupported lines removed, uncited lines flagged"
    footer = ["", "---", "## Verification",
              f"- Status: {status}.",
              f"- Numbers checked against tool outputs: {report['numbers_checked']}; first-draft violations: {len(first_report['violations'])}; repaired by model: {repaired}.",
              f"- Lines removed: {len(removed)}."] + [f"  - removed: {x[:140]}" for x in removed]
    result = {"client_id": cid, "client_name": client["client_name"], "trigger": trigger, "as_of": as_of, "rep_context": rep_context,
              "briefing": final + "\n" + "\n".join(footer), "verification": {**report, "first_pass_violations": first_report["violations"],
              "repaired": repaired, "removed_lines": removed}, "evidence": evidence, "plan": plan, "trace": trace,
              "total_seconds": round(time.time() - t_all, 2), "mode": "offline-template" if offline else "llm"}
    if save:
        d = OUTPUT_DIR / f"{cid}_{trigger}"
        d.mkdir(parents=True, exist_ok=True)
        (d / "briefing.md").write_text(result["briefing"], encoding="utf-8")
        (d / "evidence.json").write_text(json.dumps(evidence, indent=1, default=str), encoding="utf-8")
        (d / "trace.json").write_text(json.dumps({"plan": plan, "trace": trace, "verification": result["verification"], "total_seconds": result["total_seconds"],
                                                  "run_at": datetime.now().isoformat(timespec="seconds")}, indent=1, default=str), encoding="utf-8")
        result["output_dir"] = str(d)
    return result