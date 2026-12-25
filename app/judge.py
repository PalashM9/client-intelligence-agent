"""Quality scoring that sits next to the factual checks.
 1. rubric(): deterministic, free, always available.
 2. llm_judge(): rubric-based LLM-as-judge (optional, costs one small model call)."""
import json
import re
from .config import PROMPT_DIR
from . import llm

CRITERIA = ["relevance", "actionability", "insight", "honesty", "clarity"]


def _sections(text):
    return [l.lstrip("# ").strip() for l in text.splitlines() if l.startswith("## ")]


def _body(briefing):
    return briefing.split("\n---\n## Verification")[0]


def rubric(briefing, plan, evidence):
    body = _body(briefing)
    heads = _sections(body)
    want = plan["sections"]
    items = []

    def add(name, ok, weight, detail):
        items.append({"check": name, "passed": bool(ok), "weight": weight, "detail": detail})

    pos = [heads.index(w) for w in want if w in heads]
    add("required_sections_present_in_order", len(pos) == len(want) and pos == sorted(pos), 3, f"{len(pos)} of {len(want)} sections found")
    gaps = body.lower().split("data gaps and confidence")[-1] if "data gaps and confidence" in body.lower() else ""
    conf = (evidence.get("check_data_quality", {}).get("data", {}) or {}).get("confidence")
    add("data_gaps_section_states_confidence", bool(gaps) and bool(conf) and conf.lower() in gaps.lower(), 3, f"confidence value: {conf}")
    words = len(re.findall(r"\w+", body))
    add("about_one_page", 120 <= words <= 650, 2, f"{words} words")
    acts = [h for h in heads if re.search(r"next|recommend|talking|question|action", h, re.I)]
    add("has_actionable_section", bool(acts), 2, ", ".join(acts) or "none")
    cites = len(re.findall(r"\[[a-z_]+:[^\]]+\]", body))
    bullets = len([l for l in body.splitlines() if l.strip().startswith(("-", "*"))])
    add("citation_density", bullets > 0 and cites >= bullets * 0.8, 2, f"{cites} citations on {bullets} bullets")
    conflicts = [i for i in evidence.get("get_note_conflicts", {}).get("data", {}).get("items", []) if i["status"] in ("conflict", "unconfirmed")]
    raised = [i for i in conflicts if i["note_id"] in body]
    add("note_conflicts_raised", len(raised) == len(set(i["note_id"] for i in conflicts)) or not conflicts, 3,
        f"{len(set(i['note_id'] for i in raised))} of {len(set(i['note_id'] for i in conflicts))} notes with conflicts mentioned")
    warn_n = sum(len(e.get("warnings", [])) for e in evidence.values())
    add("warnings_surfaced", warn_n == 0 or len(gaps.strip()) > 80, 2, f"{warn_n} tool warnings, gaps section {len(gaps.strip())} characters")
    add("no_unverified_lines", "[unverified]" not in body, 2, "all lines cited" if "[unverified]" not in body else "some lines unverified")
    total = sum(i["weight"] for i in items)
    got = sum(i["weight"] for i in items if i["passed"])
    return {"score_pct": round(100 * got / total, 1), "items": items}


def llm_judge(briefing, trigger, plan, evidence):
    dq = evidence.get("check_data_quality", {}).get("data", {})
    conflicts = [{"note": i["note_id"], "status": i["status"]} for i in evidence.get("get_note_conflicts", {}).get("data", {}).get("items", [])
                 if i["status"] in ("conflict", "unconfirmed")]
    payload = json.dumps({"TRIGGER": trigger, "SECTIONS": plan["sections"], "KNOWN_DATA_ISSUES": [i["detail"] for i in dq.get("issues", [])][:8],
                          "NOTE_CONFLICTS": conflicts, "BRIEFING": _body(briefing)}, ensure_ascii=True)
    try:
        res, usage = llm.chat_json([{"role": "system", "content": (PROMPT_DIR / "judge.md").read_text(encoding="utf-8")}, {"role": "user", "content": payload}])
    except Exception as e:
        return {"error": str(e)[:200]}, {}
    scores = {k: int(res.get(k, 0)) for k in CRITERIA}
    scores["mean"] = round(sum(scores.values()) / len(CRITERIA), 2)
    scores["comments"] = str(res.get("comments", ""))[:300]
    return scores, usage
