import json
from .config import PROMPT_DIR
from . import llm


def prompt_evidence(evidence):
    """Compact copy of the evidence for the model (the full copy is saved to evidence.json and used by the verifier)."""
    slim = {}
    for k, e in evidence.items():
        data = json.loads(json.dumps(e["data"], default=str))
        for c in data.get("candidates", []) if isinstance(data, dict) else []:
            c["description"] = (c.get("description") or "")[:220]
        if k == "get_note_conflicts":
            for it in data.get("items", []):
                if it.get("question"):
                    it.pop("facts", None)
                    it.pop("note_text", None)
        slim[k] = {"data": data, "warnings": e["warnings"],
                   "cite_ids": [c for c in e["cite_ids"] if not c.startswith(("usage:", "contract_line:"))]}
    return slim


def _payload(client, plan, rep_context, evidence):
    return json.dumps({"client": client, "trigger": plan["trigger"], "rep_context": rep_context, "emphasis": plan["emphasis"],
                       "planner_focus": plan["focus"], "questions_to_resolve": plan["questions_to_resolve"],
                       "SECTIONS": plan["sections"], "EVIDENCE": prompt_evidence(evidence)}, separators=(",", ":"), default=str)


def write_llm(client, plan, rep_context, evidence):
    text, usage = llm.chat([{"role": "system", "content": (PROMPT_DIR / "writer.md").read_text(encoding="utf-8")},
                            {"role": "user", "content": _payload(client, plan, rep_context, evidence)}])
    return text.strip(), usage


def repair_llm(client, plan, rep_context, evidence, draft, violations):
    probs = "\n".join(f"- line {v['line']}: {v['type']} ({v['detail']}): {v['text'][:160]}" for v in violations[:25])
    text, usage = llm.chat([{"role": "system", "content": (PROMPT_DIR / "repair.md").read_text(encoding="utf-8")},
                            {"role": "user", "content": f"PROBLEMS:\n{probs}\n\nDRAFT:\n{draft}\n\nCONTEXT:\n{_payload(client, plan, rep_context, evidence)}"}])
    return text.strip(), usage


def write_offline(client, plan, rep_context, evidence):
    """Template writer with no LLM. Used for tests, for demos without a key and as a fallback. Values are copied from evidence."""
    g = lambda k: evidence.get(k, {"data": {}, "warnings": []})
    prof, con = g("get_client_profile")["data"], g("get_contract_status")["data"]
    L = [f"# {client['client_name']}: {plan['trigger'].replace('_', ' ')} briefing", ""]
    sec = {s: [] for s in plan["sections"]}
    first = plan["sections"][0]
    sec[first].append(f"- {prof.get('segment')} client in {prof.get('country')}, {prof.get('tier')} tier, account owner {prof.get('account_owner')}, customer since {prof.get('customer_since')}. [clients:{prof.get('client_id')}]")
    cur = con.get("in_force")
    csec = next((s for s in plan["sections"] if "ontract" in s or "snapshot" in s.lower()), first)
    if cur:
        sec[csec].append(f"- Contract {cur['contract_id']} in force: ARR €{cur['arr_eur']:,}, ends {cur['end_date']} ({cur['days_to_end']} days), auto-renew {cur['auto_renew']}, notice period {cur['notice_period_days']} days. [contracts:{cur['contract_id']}][calc:contract_status]")
        state = "already passed" if cur["notice_deadline_passed"] else f"in {cur['days_to_notice_deadline']} days"
        sec[csec].append(f"- Notice deadline {cur['notice_deadline']} ({state}). {cur['renewal_mechanics']} [calc:contract_status]")
        if con.get("arr_change_at_last_renewal_pct") is not None:
            sec[csec].append(f"- ARR changed {con['arr_change_at_last_renewal_pct']}% at the last renewal. [calc:contract_status]")
    else:
        sec[csec].append("- No signed contract is in force on the as-of date. [calc:contract_status]")
    for p in con.get("pending_contracts", []):
        sec[csec].append(f"- Pending unsigned contract {p['contract_id']} (ARR €{p['arr_eur']:,}, start {p['start_date']}) is not in force. [contracts:{p['contract_id']}]")
    usec = next((s for s in plan["sections"] if "sage" in s or "olume" in s), first)
    u12 = g("get_usage_trend")["data"].get("history_window_months")
    for p in g("get_usage_trend")["data"].get("products", []):
        if p.get("trend") in (None, "no_usage_data"):
            continue
        ch = p["change_vs_last_year_pct"]
        txt = f"{p['change_vs_last_year_pct']}% vs same {g('get_usage_trend')['data'].get('recent_window_months')} months last year" if ch is not None else "no year-on-year comparison possible"
        u = f", utilisation {p['utilisation_pct']}% of included volume" if p.get("utilisation_pct") is not None else ""
        sec[usec].append(f"- {p['product_id']}: trend {p['trend']} ({txt}){u}; {p['months_over_included_last_12']} month(s) over included volume in the last {u12} months. [calc:usage_trend]")
    if "get_whitespace" in evidence:
        wsec = next((s for s in plan["sections"] if "product" in s.lower()), first)
        for c in g("get_whitespace")["data"].get("candidates", [])[:3]:
            sec[wsec].append(f"- {c['product_id']}: fit score {c['fit_score']}; {c['peers_in_segment_holding']} of {c['peers_in_segment_total']} segment peers hold it. [calc:whitespace][product:{c['product_id']}]")
    ssec = next((s for s in plan["sections"] if "upport" in s), first)
    s = g("get_support_summary")["data"]
    if s:
        sec[ssec].append(f"- {s['tickets_in_window']} tickets in the last {s['window_days']} days (previous window: {s['tickets_previous_window']}), {s['p1_in_window']} at P1, average CSAT {s['avg_csat_window']} from {s['csat_responses_window']} responses. [calc:support_summary]")
        for t in s["open_tickets"]:
            sec[ssec].append(f"- Open ticket {t['ticket_id']} ({t['priority']}, {t['category']}): {t['subject']}, opened {t['opened_date']}. [ticket:{t['ticket_id']}]")
    osec = next((s for s in plan["sections"] if "pportunit" in s or "ipeline" in s or "commercial" in s.lower()), first)
    for o in g("get_opportunities")["data"].get("opportunities", []):
        sec[osec].append(f"- {o['opp_id']} {o['opp_type']} {o['product_id'] or ''} {o['stage']}, €{o['amount_eur']:,}, expected close {o['expected_close_date']}: {o['next_step'] or 'no next step recorded'}. [opp:{o['opp_id']}]".replace("  ", " "))
    nsec = next((s for s in plan["sections"] if "eeting" in s or "elationship" in s or "otes" in s), first)
    notes = g("get_meeting_notes")["data"].get("notes", [])
    for n in notes[-3:]:
        sec[nsec].append(f"- {n['meeting_date']} {n['title']} (author {n['author']}) is on file; read it before the meeting. [note:{n['note_id']}]")
    if not notes:
        sec[nsec].append("- No meeting notes on file for this client. [calc:meeting_notes]")
    qsec = next((s for s in plan["sections"] if "uestion" in s or "alking" in s), nsec)
    for it in g("get_note_conflicts")["data"].get("items", []):
        if it["status"] in ("conflict", "unconfirmed"):
            sec[qsec].append(f"- Question for the rep ({it['status']}): {it['question']} [note:{it['note_id']}][calc:note_conflicts]")
        else:
            sec[nsec].append(f"- Note {it['note_id']} claim is consistent with the data: {'; '.join(it['facts'])} [note:{it['note_id']}][calc:note_conflicts]")
    dq = g("check_data_quality")["data"]
    last = plan["sections"][-1]
    sec[last].append(f"- Overall confidence: {dq.get('confidence')} ({dq.get('issue_count')} issues). [calc:data_quality]")
    for i in dq.get("issues", []):
        sec[last].append(f"- {i['severity']}: {i['detail']} [calc:data_quality]")
    for k, e in evidence.items():
        for w in e["warnings"]:
            sec[last].append(f"- {w} [calc:{e['tool']}]")
    for name in plan["sections"]:
        L += [f"## {name}"] + (sec[name] or ["- Nothing to report from the available data. [calc:data_quality]"]) + [""]
    return "\n".join(L).strip(), {}
