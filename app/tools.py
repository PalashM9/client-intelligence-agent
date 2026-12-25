"""Deterministic analysis tools. All numbers in a briefing come from here.

Every tool returns {tool, client_id, as_of, data, cite_ids, warnings}. cite_ids lists the source rows
("contracts:K-0002") plus the tool itself ("calc:usage_trend") so the writer can cite and the verifier can check.
"""
import re
from datetime import datetime, timedelta
from difflib import SequenceMatcher
from .config import AS_OF
from .db import q

TREND_THRESHOLD_PCT = 10.0


def d(s):
    return datetime.strptime(s, "%Y-%m-%d").date() if s else None


def add_months(ym, n):
    y, m = int(ym[:4]), int(ym[5:7])
    t = y * 12 + (m - 1) + n
    return f"{t // 12:04d}-{t % 12 + 1:02d}"


def month_range(a, b):
    out, cur = [], a
    while cur <= b:
        out.append(cur)
        cur = add_months(cur, 1)
    return out


def last_full_month(as_of):
    return (d(as_of) - timedelta(days=1)).strftime("%Y-%m")


def pct(new, old):
    return None if old in (None, 0) or new is None else round((new - old) / old * 100, 1)


def out(tool, cid, as_of, data, cites, warnings=None):
    return {"tool": tool, "client_id": cid, "as_of": as_of, "data": data,
            "cite_ids": sorted(set(cites)) + [f"calc:{tool}"], "warnings": warnings or []}


def _tokens(s):
    return re.sub(r"[^a-z0-9 ]", " ", s.lower()).split()


def resolve_client(text):
    t = text.strip()
    rows = q("SELECT client_id, client_name FROM clients")
    for r in rows:
        if r["client_id"].lower() == t.lower() or r["client_name"].lower() == t.lower():
            return {"status": "ok", "client_id": r["client_id"], "client_name": r["client_name"], "confidence": 1.0, "candidates": []}
    qt = set(_tokens(t))
    scored = []
    for r in rows:
        nt = set(_tokens(r["client_name"]))
        cover = len(qt & nt) / len(qt) if qt else 0
        score = max(SequenceMatcher(None, t.lower(), r["client_name"].lower()).ratio(), cover * 0.95)
        scored.append((round(score, 2), r["client_id"], r["client_name"]))
    scored.sort(reverse=True)
    cands = [{"client_id": c, "client_name": n, "score": s} for s, c, n in scored[:3]]
    if not scored or scored[0][0] < 0.6:
        return {"status": "not_found", "candidates": cands}
    if len(scored) > 1 and scored[1][0] >= 0.6 and scored[0][0] - scored[1][0] < 0.08:
        return {"status": "ambiguous", "candidates": cands}
    return {"status": "ok", "client_id": scored[0][1], "client_name": scored[0][2], "confidence": scored[0][0], "candidates": cands}


def get_client_profile(cid, as_of=AS_OF):
    r = q("SELECT * FROM clients WHERE client_id=?", (cid,))[0]
    return out("client_profile", cid, as_of, r, [f"clients:{cid}"])


def _lines(contract_id):
    return q("SELECT * FROM contract_lines WHERE contract_id=? ORDER BY line_id", (contract_id,))


def _current_contract(cid, as_of):
    ao = d(as_of)
    cs = q("SELECT * FROM contracts WHERE client_id=? ORDER BY start_date", (cid,))
    live = [c for c in cs if c["status"] == "active" and d(c["start_date"]) <= ao <= d(c["end_date"])]
    return cs, (live[-1] if live else None)


def get_contract_status(cid, as_of=AS_OF):
    ao = d(as_of)
    cs, cur = _current_contract(cid, as_of)
    warns, cites = [], [f"contracts:{c['contract_id']}" for c in cs]
    pending = [c for c in cs if c["status"] == "pending_signature"]
    stale = [c for c in cs if c["status"] == "active" and d(c["end_date"]) < ao]
    data = {"in_force": None, "pending_contracts": pending, "previous_contract": None, "stale_active_contracts": stale}
    if pending:
        warns.append("Pending (unsigned) contract exists; it is not in force.")
    if stale:
        warns.append("Contract marked active but past its end date.")
    prev_pool = [c for c in cs if c["status"] == "expired" and (cur is None or d(c["end_date"]) < d(cur["start_date"]))]
    prev = prev_pool[-1] if prev_pool else None
    if prev:
        data["previous_contract"] = {k: prev[k] for k in ["contract_id", "start_date", "end_date", "arr_eur", "status"]}
    if cur is None:
        warns.append("No signed contract in force on the as-of date.")
        if prev:
            data["last_expired_contract_lines"] = _lines(prev["contract_id"])
            cites += [f"contract_line:{l['line_id']}" for l in data["last_expired_contract_lines"]]
        return out("contract_status", cid, as_of, data, cites, warns)
    end, notice = d(cur["end_date"]), cur["notice_period_days"]
    deadline = end - timedelta(days=notice)
    lines = _lines(cur["contract_id"])
    cites += [f"contract_line:{l['line_id']}" for l in lines]
    mech = (f"Auto-renews for {cur['term_months']} months unless notice is given by the notice deadline."
            if cur["auto_renew"] == "Y" else "Does not auto-renew; ends on the end date unless a renewal is signed.")
    data["in_force"] = {**cur, "days_to_end": (end - ao).days, "notice_deadline": deadline.isoformat(),
                        "days_to_notice_deadline": (deadline - ao).days, "notice_deadline_passed": deadline < ao,
                        "renewal_mechanics": mech, "lines": lines, "line_fee_sum_eur": round(sum(l["annual_fee_eur"] for l in lines))}
    if prev:
        data["arr_change_at_last_renewal_pct"] = pct(cur["arr_eur"], prev["arr_eur"])
    if abs(data["in_force"]["line_fee_sum_eur"] - cur["arr_eur"]) > 1:
        warns.append("ARR on contract header differs from sum of line fees.")
    return out("contract_status", cid, as_of, data, cites, warns)


def _held_products(cid, as_of):
    cs, cur = _current_contract(cid, as_of)
    if cur:
        return {l["product_id"] for l in _lines(cur["contract_id"])}, True
    return set(), False


def get_usage_trend(cid, as_of=AS_OF):
    last = last_full_month(as_of)
    rows = q("SELECT * FROM usage_monthly WHERE client_id=? ORDER BY product_id, month", (cid,))
    prods = {p["product_id"]: p for p in q("SELECT * FROM products")}
    held, _ = _held_products(cid, as_of)
    by = {}
    for r in rows:
        by.setdefault(r["product_id"], {})[r["month"]] = r
    cites, warns, result = [], [], []
    win12 = month_range(add_months(last, -11), last)

    def avg(months, ser):
        v = [ser[m]["units_used"] for m in months if m in ser]
        return (round(sum(v) / len(v), 1), len(v)) if v else (None, 0)

    for pid in sorted(set(by) | held):
        ser = by.get(pid, {})
        if not ser:
            result.append({"product_id": pid, "held": pid in held, "trend": "no_usage_data"})
            warns.append(f"{pid}: held but no usage rows.")
            continue
        first = min(ser)
        missing = [m for m in month_range(first, last) if m not in ser]
        r3, p3, y3 = month_range(add_months(last, -2), last), month_range(add_months(last, -5), add_months(last, -3)), month_range(add_months(last, -14), add_months(last, -12))
        a_r, n_r = avg(r3, ser); a_p, n_p = avg(p3, ser); a_y, n_y = avg(y3, ser)
        vs_ly = pct(a_r, a_y) if n_r >= 2 and n_y >= 2 else None
        vs_prev = pct(a_r, a_p) if n_r >= 2 and n_p >= 2 else None
        inc = next((ser[m]["included_units"] for m in reversed(r3) if m in ser and ser[m]["included_units"] is not None), None)
        over = [m for m in win12 if m in ser and ser[m]["included_units"] is not None and ser[m]["units_used"] > ser[m]["included_units"]]
        no_inc = [m for m in win12 if m in ser and ser[m]["included_units"] is None]
        t12 = [ser[m]["units_used"] for m in win12 if m in ser]
        trend = "insufficient_data" if vs_ly is None else ("declining" if vs_ly < -TREND_THRESHOLD_PCT else "growing" if vs_ly > TREND_THRESHOLD_PCT else "stable")
        if trend == "insufficient_data" and vs_prev is not None:
            trend = "declining" if vs_prev < -TREND_THRESHOLD_PCT else "growing" if vs_prev > TREND_THRESHOLD_PCT else "stable"
            trend += "_vs_previous_3m_only"
        item = {"product_id": pid, "product_name": prods[pid]["product_name"], "usage_unit": prods[pid]["usage_unit"], "held": pid in held,
                "first_month": first, "months_of_data": len(ser), "missing_months": missing,
                "avg_last_3m": a_r, "months_in_last_3m": n_r, "avg_same_3m_last_year": a_y, "months_in_same_3m_last_year": n_y,
                "avg_previous_3m": a_p, "change_vs_last_year_pct": vs_ly, "change_vs_previous_3m_pct": vs_prev,
                "included_units_monthly": inc, "utilisation_pct": round(a_r / inc * 100, 1) if a_r and inc else None,
                "months_over_included_last_12": len(over), "months_over_included_list": over,
                "months_without_included_volume_last_12": no_inc, "trend": trend,
                "last_6_months": {m: (ser[m]["units_used"] if m in ser else None) for m in month_range(add_months(last, -5), last)}}
        item["summary"] = (f"{pid}: average of last 3 months {a_r} vs {a_y} in the same 3 months last year ({vs_ly}%) and {a_p} in the previous 3 months ({vs_prev}%); trend {trend}"
                           if vs_ly is not None else f"{pid}: average of last 3 months {a_r}; year-on-year comparison not possible; trend {trend}")
        if len(ser) < 6:
            warns.append(f"{pid}: short history ({len(ser)} months).")
        if missing:
            warns.append(f"{pid}: missing months {', '.join(missing)} (unknown, not zero).")
        if pid not in held:
            warns.append(f"{pid}: usage exists but product not on the contract in force.")
        result.append(item)
        cites += [f"usage:{ser[m]['usage_id']}" for m in win12 + y3 if m in ser]
    return out("usage_trend", cid, as_of, {"last_complete_month": last, "recent_window_months": 3, "history_window_months": 12, "products": result, "trend_threshold_pct": TREND_THRESHOLD_PCT}, cites, warns)


def get_whitespace(cid, as_of=AS_OF):
    prof = q("SELECT * FROM clients WHERE client_id=?", (cid,))[0]
    prods = q("SELECT * FROM products")
    held, in_force = _held_products(cid, as_of)
    warns = [] if in_force else ["No contract in force; held products unknown, so white-space is unreliable."]
    peers = [c["client_id"] for c in q("SELECT client_id FROM clients WHERE segment=? AND client_id!=?", (prof["segment"], cid))]
    peer_hold = {p["product_id"]: 0 for p in prods}
    for pc in peers:
        for pid in _held_products(pc, as_of)[0]:
            peer_hold[pid] += 1
    opps = q("SELECT * FROM crm_opportunities WHERE client_id=? AND product_id IS NOT NULL", (cid,))
    cites, items = [], []
    for p in prods:
        pid = p["product_id"]
        if pid in held:
            continue
        seg_fit = prof["segment"] in (p["typical_segments"] or "").split(";")
        related = [x for x in (p["often_bought_with"] or "").split(";") if x in held]
        po = [o for o in opps if o["product_id"] == pid]
        tix = q("SELECT ticket_id, category, subject, opened_date FROM support_tickets WHERE client_id=? AND product_id=?", (cid, pid))
        lost = any(o["stage"] == "Closed Lost" for o in po)
        openo = any(not o["stage"].startswith("Closed") for o in po)
        share = round(peer_hold[pid] / len(peers), 2) if peers else 0
        score = round(2 * seg_fit + 2 * share + len(related) + (1 if openo else 0) - (2 if lost else 0), 2)
        items.append({"product_id": pid, "product_name": p["product_name"], "description": p["description"], "segment_fit": seg_fit,
                      "peers_in_segment_holding": peer_hold[pid], "peers_in_segment_total": len(peers), "peer_share": share,
                      "related_products_held": related, "opportunities": [{k: o[k] for k in ["opp_id", "stage", "amount_eur", "next_step", "expected_close_date"]} for o in po],
                      "tickets_about_product": tix, "fit_score": score})
        cites += [f"product:{pid}"] + [f"opp:{o['opp_id']}" for o in po] + [f"ticket:{t['ticket_id']}" for t in tix]
    items.sort(key=lambda x: -x["fit_score"])
    return out("whitespace", cid, as_of, {"held_products": sorted(held), "candidates": items,
               "score_formula": "2*segment_fit + 2*peer_share + related_products_held + 1 if open opp - 2 if lost opp"}, cites, warns)


def get_support_summary(cid, as_of=AS_OF, window_days=180):
    ao = d(as_of)
    ts = q("SELECT * FROM support_tickets WHERE client_id=? ORDER BY opened_date", (cid,))
    w0, p0 = ao - timedelta(days=window_days), ao - timedelta(days=2 * window_days)
    win = [t for t in ts if w0 < d(t["opened_date"]) <= ao]
    prev = [t for t in ts if p0 < d(t["opened_date"]) <= w0]
    cnt = lambda rows, k: {v: sum(1 for t in rows if t[k] == v) for v in sorted({t[k] for t in rows})}
    cs = [t["csat_score"] for t in win if t["csat_score"] is not None]
    pcs = [t["csat_score"] for t in prev if t["csat_score"] is not None]
    opn = [{**{k: t[k] for k in ["ticket_id", "priority", "category", "subject", "opened_date"]}, "age_days": (ao - d(t["opened_date"])).days}
           for t in ts if t["status"] == "open"]
    notable = [{k: t[k] for k in ["ticket_id", "priority", "category", "subject", "opened_date", "csat_score"]} for t in win if t["priority"] in ("P1", "P2")]
    data = {"window_days": window_days, "tickets_all_time": len(ts), "tickets_in_window": len(win), "tickets_previous_window": len(prev),
            "change_vs_previous_window_pct": pct(len(win), len(prev)), "by_priority": cnt(win, "priority"), "by_category": cnt(win, "category"),
            "p1_in_window": sum(1 for t in win if t["priority"] == "P1"), "avg_csat_window": round(sum(cs) / len(cs), 2) if cs else None,
            "csat_responses_window": len(cs), "avg_csat_previous_window": round(sum(pcs) / len(pcs), 2) if pcs else None,
            "open_tickets": opn, "notable_p1_p2_in_window": notable[:10]}
    warns = []
    if not ts:
        warns.append("No support tickets on record.")
    if win and len(cs) < len(win) / 2:
        warns.append("CSAT answered for fewer than half of tickets in window; treat CSAT as weak evidence.")
    cites = [f"ticket:{t['ticket_id']}" for t in win + prev if t["ticket_id"] in {n["ticket_id"] for n in notable} | {o["ticket_id"] for o in opn}]
    return out("support_summary", cid, as_of, data, cites, warns)


def get_opportunities(cid, as_of=AS_OF):
    ao = d(as_of)
    rows = q("SELECT * FROM crm_opportunities WHERE client_id=? ORDER BY created_date", (cid,))
    for r in rows:
        r["is_open"] = not r["stage"].startswith("Closed")
        r["days_to_expected_close"] = (d(r["expected_close_date"]) - ao).days
        r["overdue"] = r["is_open"] and d(r["expected_close_date"]) < ao
    warns = [f"{r['opp_id']} is open but expected close date has passed." for r in rows if r["overdue"]]
    return out("opportunities", cid, as_of, {"opportunities": rows}, [f"opp:{r['opp_id']}" for r in rows], warns)


def get_meeting_notes(cid, as_of=AS_OF, query=None):
    ao = d(as_of)
    rows = q("SELECT note_id, meeting_date, author, title, body FROM meeting_notes WHERE client_id=? ORDER BY meeting_date", (cid,))
    if query:
        rows = [r for r in rows if query.lower() in (r["body"] or "").lower()]
    for r in rows:
        r["age_days"] = (ao - d(r["meeting_date"])).days
    warns = [] if rows else ["No meeting notes on file for this client."]
    return out("meeting_notes", cid, as_of, {"notes": rows}, [f"note:{r['note_id']}" for r in rows], warns)


def check_data_quality(cid, as_of=AS_OF):
    issues, cites = [], []
    for r in q("SELECT * FROM data_issues WHERE client_id=? AND issue_type!='blank_included_units'", (cid,)):
        issues.append({"type": r["issue_type"], "severity": r["severity"], "detail": r["detail"], "table": r["table_name"], "key": r["record_key"]})
        cites.append(f"issue:{r['issue_id']}")
    n_blank = q("SELECT count(*) n FROM data_issues WHERE client_id=? AND issue_type='blank_included_units'", (cid,))[0]["n"]
    if n_blank:
        issues.append({"type": "blank_included_units", "severity": "low", "detail": f"{n_blank} usage rows have no included volume (no signed contract covered the month)", "table": "usage_monthly", "key": None})
    for tool in (get_contract_status, get_usage_trend, get_opportunities, get_meeting_notes):
        for w in tool(cid, as_of)["warnings"]:
            sev = "high" if w.startswith(("No signed contract", "Contract marked active")) else "medium" if "missing" in w.lower() or "short history" in w.lower() or "overdue" in w.lower() else "low"
            issues.append({"type": f"{tool.__name__}_warning", "severity": sev, "detail": w, "table": None, "key": None})
    u = q("SELECT count(DISTINCT month) n FROM usage_monthly WHERE client_id=?", (cid,))[0]["n"]
    high = sum(i["severity"] == "high" for i in issues)
    med = sum(i["severity"] == "medium" for i in issues)
    conf = "low" if high >= 2 else "medium" if high == 1 or med >= 3 else "high"
    return out("data_quality", cid, as_of, {"issues": issues, "issue_count": len(issues), "usage_months_on_record": u, "confidence": conf,
               "confidence_rule": "low if 2+ high issues; medium if 1 high or 3+ medium; else high"}, cites)


_NOTE_CFG = None


def _note_cfg():
    global _NOTE_CFG
    if _NOTE_CFG is None:
        import json
        from .config import CONFIG_DIR
        _NOTE_CFG = json.loads((CONFIG_DIR / "note_signals.json").read_text(encoding="utf-8"))
    return _NOTE_CFG


def _has(text, phrases):
    return [p for p in phrases if re.search(r"\b" + re.escape(p), text)]


def get_note_conflicts(cid, as_of=AS_OF):
    """Compare claims in meeting notes with the data. Returns items with status conflict / unconfirmed / consistent.
    Every number in an item comes from the tools; the lexicon of claim phrases is in note_signals.json."""
    cfg = _note_cfg()
    ao = d(as_of)
    notes = get_meeting_notes(cid, as_of)["data"]["notes"]
    usage = {p["product_id"]: p for p in get_usage_trend(cid, as_of)["data"]["products"]}
    contract = get_contract_status(cid, as_of)["data"]
    opps = get_opportunities(cid, as_of)["data"]["opportunities"]
    held = {p for p, u in usage.items() if u.get("held")}
    cur = contract.get("in_force")
    arr = cur["arr_eur"] if cur else None
    ren = [o for o in opps if o["opp_type"] == "renewal"]
    ren_open = [o for o in ren if o["is_open"]]
    ren_opp = (ren_open or ren or [None])[-1]
    tickets = q("SELECT * FROM support_tickets WHERE client_id=? ORDER BY opened_date", (cid,))
    items, skipped, cites = [], [], []

    def add(n, bullet, signal, status, facts, question, products, extra_cites=()):
        items.append({"note_id": n["note_id"], "meeting_date": n["meeting_date"], "age_days": n["age_days"], "signal": signal, "status": status,
                      "note_text": bullet, "products": products, "facts": facts, "question": question})
        cites.extend([f"note:{n['note_id']}"] + list(extra_cites))

    for n in notes:
        if n["age_days"] > cfg["max_age_days"]:
            skipped.append({"note_id": n["note_id"], "reason": f"older than {cfg['max_age_days']} days, not tested"})
            continue
        for raw in (n["body"] or "").splitlines():
            if not raw.strip().startswith("-"):
                continue
            bullet = raw.strip().lstrip("-").strip().replace("**", "")
            low = bullet.lower()
            prods = []
            for k in sorted(cfg["product_keywords"], key=len, reverse=True):
                if k in low:
                    prods += [p for p in cfg["product_keywords"][k] if p not in prods]
            target = [p for p in prods if p in usage] or sorted(held)
            head = f"Note {n['note_id']} ({n['meeting_date']}) says: \"{bullet}\""

            if _has(low, cfg["usage_up"]) or _has(low, cfg["usage_steady"]):
                steady = bool(_has(low, cfg["usage_steady"])) and not _has(low, cfg["usage_up"])
                bad, good, other = [], [], []
                for p in target:
                    tr = str(usage.get(p, {}).get("trend", ""))
                    if steady:
                        (bad if tr.startswith(("declining", "growing")) else good if tr.startswith("stable") else other).append(p)
                    else:
                        (bad if tr.startswith("declining") else good if tr.startswith("growing") else other).append(p)
                if bad:
                    facts = [usage[p]["summary"] for p in bad if "summary" in usage[p]]
                    q_ = (f"{head}. The usage data points the other way: {'; '.join(facts)}. "
                          f"Ask the client what explains the difference (different product, period or measure?).")
                    add(n, bullet, "usage_claim", "conflict", facts, q_, bad)
                elif good and not other:
                    add(n, bullet, "usage_claim", "consistent", [usage[p]["summary"] for p in good if "summary" in usage[p]], None, good)
                else:
                    facts = [usage[p]["summary"] for p in (other or target) if p in usage and "summary" in usage[p]]
                    add(n, bullet, "usage_claim", "unconfirmed", facts, f"{head}. The data does not clearly confirm this: {'; '.join(facts)}. Ask for the numbers behind the claim.", other or target)

            if _has(low, cfg["renewal_agreed"]):
                facts, status = [], "consistent"
                ex = []
                pcts = re.findall(r"([+-]?\d+(?:\.\d+)?)\s*%", bullet)
                if ren_opp:
                    ex.append(f"opp:{ren_opp['opp_id']}")
                    facts.append(f"CRM {ren_opp['opp_id']} is at stage {ren_opp['stage']} with amount {ren_opp['amount_eur']} EUR, expected close {ren_opp['expected_close_date']}")
                    if ren_opp["is_open"]:
                        status = "unconfirmed"
                    implied = pct(ren_opp["amount_eur"], arr) if arr else None
                    if implied is not None:
                        facts.append(f"the CRM amount is {implied}% versus current ARR {arr} EUR")
                        if pcts and abs(implied - float(pcts[0])) > cfg["percent_tolerance_points"]:
                            status = "conflict"
                else:
                    status = "unconfirmed"
                    facts.append("no renewal opportunity exists in the CRM")
                if cur:
                    ex.append(f"contracts:{cur['contract_id']}")
                    facts.append(f"contract {cur['contract_id']} ends {cur['end_date']}, auto-renew {cur['auto_renew']}, notice deadline {cur['notice_deadline']}"
                                 + (" (already passed)" if cur["notice_deadline_passed"] else ""))
                else:
                    status = "unconfirmed" if status == "consistent" else status
                    facts.append("no signed contract is in force")
                    for pc in contract.get("pending_contracts", []):
                        ex.append(f"contracts:{pc['contract_id']}")
                        facts.append(f"pending contract {pc['contract_id']} is not signed")
                q_ = None if status == "consistent" else (f"{head}. Records show: {'; '.join(facts)}. Has the client confirmed in writing or signed, and what is still open?")
                add(n, bullet, "renewal_claim", status, facts, q_, [], ex)

            if _has(low, cfg["positive_sentiment"]) and not _has(low, cfg["downgrade"]) and n["age_days"] <= cfg.get("sentiment_max_age_days", 120):
                after = [t for t in tickets if t["opened_date"] > n["meeting_date"]]
                crit = [t for t in after if t["priority"] in ("P1", "P2")]
                cs = [t["csat_score"] for t in after if t["csat_score"] is not None]
                avg = round(sum(cs) / len(cs), 2) if cs else None
                facts = [f"since {n['meeting_date']} the client opened {len(after)} tickets, {len(crit)} at P1 or P2, "
                         + (f"average CSAT {avg} from {len(cs)} responses" if cs else "no CSAT responses")]
                if len(crit) >= 2 or (avg is not None and len(cs) >= 2 and avg < cfg["csat_floor"]):
                    add(n, bullet, "sentiment_claim", "conflict", facts, f"{head}. Since then: {facts[0]}. Is the sentiment still as positive, and has anyone checked in after those tickets?", [],
                        [f"ticket:{t['ticket_id']}" for t in crit[:5]])
                elif after:
                    add(n, bullet, "sentiment_claim", "consistent", facts, None, [])

            if _has(low, cfg["downgrade"]):
                facts, status = [], "unconfirmed"
                ex = []
                if ren_opp and arr:
                    ex.append(f"opp:{ren_opp['opp_id']}")
                    implied = pct(ren_opp["amount_eur"], arr)
                    facts.append(f"CRM renewal {ren_opp['opp_id']} is {ren_opp['amount_eur']} EUR against current ARR {arr} EUR ({implied}%)")
                    if implied is not None and implied < -5:
                        status = "consistent"
                for p in [p for p in prods if p in usage]:
                    if "summary" in usage[p]:
                        facts.append(usage[p]["summary"])
                        if str(usage[p].get("trend", "")).startswith("declining"):
                            status = "consistent"
                q_ = None if status == "consistent" else f"{head}. The data does not yet show this: {'; '.join(facts) or 'no matching records'}. Is the risk already priced into the renewal forecast?"
                add(n, bullet, "downgrade_signal", status, facts, q_, [p for p in prods if p in usage], ex)

    warns = [f"{s['note_id']}: {s['reason']}" for s in skipped]
    return out("note_conflicts", cid, as_of, {"items": items, "skipped_notes": skipped,
               "conflict_count": sum(i["status"] == "conflict" for i in items), "unconfirmed_count": sum(i["status"] == "unconfirmed" for i in items),
               "consistent_count": sum(i["status"] == "consistent" for i in items)}, cites, warns)


TOOLS = {"get_client_profile": get_client_profile, "get_contract_status": get_contract_status, "get_usage_trend": get_usage_trend,
         "get_whitespace": get_whitespace, "get_support_summary": get_support_summary, "get_opportunities": get_opportunities,
         "get_meeting_notes": get_meeting_notes, "get_note_conflicts": get_note_conflicts, "check_data_quality": check_data_quality}
