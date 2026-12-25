import json
from .config import CONFIG_DIR, PROMPT_DIR
from . import llm

TRIGGERS = json.loads((CONFIG_DIR / "triggers.json").read_text(encoding="utf-8"))


def make_plan(trigger, rep_context="", use_llm=True):
    """Default plan comes from triggers.json (config only). The LLM may add optional tools and set focus."""
    if trigger not in TRIGGERS:
        raise ValueError(f"Unknown trigger {trigger!r}. Options: {sorted(TRIGGERS)}")
    cfg = TRIGGERS[trigger]
    plan = {"trigger": trigger, "tools": list(cfg["tools"]), "tool_args": cfg.get("tool_args", {}), "sections": cfg["sections"],
            "emphasis": cfg["emphasis"], "focus": "", "questions_to_resolve": [], "planner": "config", "usage": {}}
    if not use_llm or not (rep_context or "").strip():
        return plan
    try:
        res, usage = llm.chat_json([
            {"role": "system", "content": (PROMPT_DIR / "planner.md").read_text(encoding="utf-8")},
            {"role": "user", "content": json.dumps({"trigger": trigger, "default_tools": cfg["tools"], "optional_tools": cfg.get("optional_tools", []), "rep_context": rep_context})}])
        for t in res.get("extra_tools", []):
            if t in cfg.get("optional_tools", []) and t not in plan["tools"]:
                plan["tools"].append(t)
        plan.update(focus=str(res.get("focus", ""))[:400], questions_to_resolve=[str(x)[:200] for x in res.get("questions_to_resolve", [])][:5],
                    planner="config+llm", usage=usage)
    except Exception as e:
        plan["planner"] = f"config (llm planner failed: {e})"
    return plan
