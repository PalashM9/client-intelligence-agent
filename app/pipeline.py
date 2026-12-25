"""Flow: resolve client -> plan -> run tools in parallel -> write -> verify (-> repair once) -> enforce -> quality -> save."""
import json
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from .config import AS_OF, CONFIG_DIR, GROQ_API_KEY, OUTPUT_DIR
from . import tools, planner, writer, verifier, judge

PRICES = json.loads((CONFIG_DIR / "prices.json").read_text(encoding="utf-8"))


class RequestError(ValueError):
    pass


def _cost(u):
    if not u:
        return 0.0
    p = PRICES.get(u.get("model"), PRICES["default"])
    return round(u.get("prompt_tokens", 0) / 1e6 * p["input_per_m"] + u.get("completion_tokens", 0) / 1e6 * p["output_per_m"], 6)


def _llm_step(step, usage, seconds, **extra):
    u = usage or {}
    return {"step": step, "type": "llm", "model": u.get("model"), "seconds": round(seconds, 2),
            "prompt_tokens": u.get("prompt_tokens", 0), "completion_tokens": u.get("completion_tokens", 0),
            "tokens": {"prompt": u.get("prompt_tokens", 0), "completion": u.get("completion_tokens", 0)} if u else {},
            "cost_usd": _cost(u), **extra}


def run_tools(cid, plan, as_of):
    def one(name):
        t0 = time.time()
        kw = dict(plan["tool_args"].get(name, {}))
        res = tools.TOOLS[name](cid, as_of, **kw) if kw else tools.TOOLS[name](cid, as_of)
        return name, res, {"step": f"tool:{name}", "type": "tool", "args": kw, "seconds": round(time.time() - t0, 3),
                           "source_rows": max(len(res["cite_ids"]) - 1, 0), "warnings": len(res["warnings"])}
    with ThreadPoolExecutor(max_workers=6) as ex:
        results = list(ex.map(one, plan["tools"]))
    return {n: r for n, r, _ in results}, [t for _, _, t in results]


def run(client_text, trigger, rep_context="", as_of=AS_OF, offline=None, save=True, judge_llm=False):
    offline = (not GROQ_API_KEY) if offline is None else offline
    trace, t_all = [], time.time()
    res = tools.resolve_client(client_text)
    if res["status"] != "ok":
        raise RequestError(f"Client {client_text!r} {res['status']}: candidates {res['candidates']}")
    cid, client = res["client_id"], res
    t0 = time.time()
    plan = planner.make_plan(trigger, rep_context, use_llm=not offline)
    trace.append(_llm_step("plan", plan["usage"], time.time() - t0, planner=plan["planner"], tools=plan["tools"]) if plan["usage"] else
                 {"step": "plan", "type": "config", "planner": plan["planner"], "tools": plan["tools"], "seconds": round(time.time() - t0, 3)})
    evidence, tool_trace = run_tools(cid, plan, as_of)
    trace += tool_trace
    evidence = {"resolve_client": {"tool": "resolve_client", "client_id": cid, "data": res, "cite_ids": [f"clients:{cid}"], "warnings": []}, **evidence}

    t0 = time.time()
    if offline:
        draft, usage = writer.write_offline(client, plan, rep_context, evidence)
        trace.append({"step": "write", "type": "template", "mode": "offline-template", "seconds": round(time.time() - t0, 3)})
    else:
        draft, usage = writer.write_llm(client, plan, rep_context, evidence)
        trace.append(_llm_step("write", usage, time.time() - t0, mode="llm"))

    draft = verifier.normalize_text(draft)
    report = verifier.check_text(draft, evidence)
    first_report = report
    final, removed, repaired = draft, [], False
    if not report["ok"] and not offline:
        t0 = time.time()
        try:
            fixed, usage = writer.repair_llm(client, plan, rep_context, evidence, draft, report["violations"])
            trace.append(_llm_step("repair", usage, time.time() - t0))
            fixed = verifier.normalize_text(fixed)
            r2 = verifier.check_text(fixed, evidence)
            if len(r2["violations"]) <= len(report["violations"]):
                final, report, repaired = fixed, r2, True
        except Exception as e:
            trace.append({"step": "repair", "type": "llm", "error": str(e), "seconds": round(time.time() - t0, 2)})
    if not report["ok"]:
        final, removed = verifier.enforce(final, report)
    trace.append({"step": "verify", "type": "code", "first_pass_violations": len(first_report["violations"]), "repaired": repaired,
                  "final_violations": len(report["violations"]), "lines_removed": len(removed)})

    quality = {"rubric": judge.rubric(final, plan, evidence), "judge": None}
    if judge_llm and not offline:
        t0 = time.time()
        scores, ju = judge.llm_judge(final, trigger, plan, evidence)
        quality["judge"] = scores
        trace.append(_llm_step("judge", ju, time.time() - t0))

    status = "PASSED" if report["ok"] else f"FAILED {len(report['violations'])} check(s); unsupported lines removed, uncited lines flagged"
    footer = ["", "---", "## Verification",
              f"- Status: {status}.",
              f"- Numbers checked against tool outputs: {report['numbers_checked']}; first-draft violations: {len(first_report['violations'])}; repaired by model: {repaired}.",
              f"- Lines removed: {len(removed)}.",
              f"- Rubric quality score: {quality['rubric']['score_pct']}%."] + [f"  - removed: {x[:140]}" for x in removed]
    llm_steps = [s for s in trace if s.get("type") == "llm" and "error" not in s]
    totals = {"seconds": round(time.time() - t_all, 2), "tool_calls": sum(s.get("type") == "tool" for s in trace), "llm_calls": len(llm_steps),
              "prompt_tokens": sum(s["prompt_tokens"] for s in llm_steps), "completion_tokens": sum(s["completion_tokens"] for s in llm_steps),
              "tokens": sum(s["prompt_tokens"] + s["completion_tokens"] for s in llm_steps), "cost_usd": round(sum(s["cost_usd"] for s in llm_steps), 6)}
    result = {"client_id": cid, "client_name": client["client_name"], "trigger": trigger, "as_of": as_of, "rep_context": rep_context,
              "briefing": final + "\n" + "\n".join(footer), "verification": {**report, "first_pass_violations": first_report["violations"],
              "repaired": repaired, "removed_lines": removed}, "quality": quality, "evidence": evidence, "plan": plan, "trace": trace, "totals": totals,
              "total_seconds": totals["seconds"], "mode": "offline-template" if offline else "llm"}
    if save:
        d = OUTPUT_DIR / f"{cid}_{trigger}"
        d.mkdir(parents=True, exist_ok=True)
        (d / "briefing.md").write_text(result["briefing"], encoding="utf-8")
        (d / "evidence.json").write_text(json.dumps(evidence, indent=1, default=str), encoding="utf-8")
        (d / "trace.json").write_text(json.dumps({"plan": plan, "trace": trace, "totals": totals, "verification": result["verification"], "quality": quality,
                                                  "total_seconds": totals["seconds"], "run_at": datetime.now().isoformat(timespec="seconds")}, indent=1, default=str), encoding="utf-8")
        result["output_dir"] = str(d)
    return result
