"""Portfolio view: ranks every client by renewal risk and by growth potential.
Scores are sums of weighted, explainable drivers (weights in scoring.json). No LLM is involved."""
import json
from concurrent.futures import ThreadPoolExecutor
from . import tools
from .config import AS_OF, CONFIG_DIR
from .db import q

CFG = json.loads((CONFIG_DIR / "scoring.json").read_text(encoding="utf-8"))


def _band(score, c):
    return "high" if score >= c["band_high"] else "medium" if score >= c["band_medium"] else "low"


def score_client(cid, as_of=AS_OF):
    R, G = CFG["risk"], CFG["growth"]
    prof = tools.get_client_profile(cid, as_of)["data"]
    con = tools.get_contract_status(cid, as_of)["data"]
    use = tools.get_usage_trend(cid, as_of)["data"]["products"]
    sup = tools.get_support_summary(cid, as_of, 180)["data"]
    opps = tools.get_opportunities(cid, as_of)["data"]["opportunities"]
    ws = tools.get_whitespace(cid, as_of)["data"]["candidates"]
    nc = tools.get_note_conflicts(cid, as_of)["data"]["items"]
    cur = con.get("in_force")
    held = [u for u in use if u.get("held")]
    risk, rd, growth, gd = 0.0, [], 0.0, []

    def r_add(points, text):
        nonlocal risk
        risk += points
        rd.append((points, text))

    def g_add(points, text):
        nonlocal growth
        growth += points
        gd.append((abs(points), text))

    if not cur:
        r_add(R["no_contract_in_force"], "no signed contract in force")
    else:
        if cur["auto_renew"] == "N" and cur["notice_deadline_passed"] and cur["days_to_end"] > 0:
            r_add(R["notice_deadline_passed_no_autorenew"], f"contract ends {cur['end_date']}, no auto-renew, notice date {cur['notice_deadline']} passed")
        elif not cur["notice_deadline_passed"] and cur["days_to_notice_deadline"] <= 60:
            r_add(R["notice_within_60_days"], f"notice deadline {cur['notice_deadline']} is {cur['days_to_notice_deadline']} days away")
        if cur["auto_renew"] == "N" and cur["days_to_end"] <= 90 and not cur["notice_deadline_passed"]:
            r_add(R["ends_within_90_days_no_autorenew"], f"contract ends in {cur['days_to_end']} days with no auto-renew")
    dec = [u for u in held if str(u.get("trend", "")).startswith("declining")]
    if dec:
        r_add(min(R["declining_product"] * len(dec), R["declining_product_cap"]),
              "declining usage: " + ", ".join(f"{u['product_id']} {u['change_vs_last_year_pct'] if u['change_vs_last_year_pct'] is not None else u['change_vs_previous_3m_pct']}%" for u in dec))
    if sup["p1_in_window"]:
        r_add(min(R["p1_ticket_in_window"] * sup["p1_in_window"], R["p1_ticket_cap"]), f"{sup['p1_in_window']} P1 tickets in the last {sup['window_days']} days")
    a, b = sup["avg_csat_window"], sup["avg_csat_previous_window"]
    if a is not None and b is not None and a < b - 0.5:
        r_add(R["csat_drop_over_half_point"], f"CSAT fell from {b} to {a}")
    if a is not None and a < 3:
        r_add(R["csat_below_3"], f"CSAT {a} is below 3")
    crit = [t for t in sup["open_tickets"] if t["priority"] in ("P1", "P2")]
    if crit:
        r_add(min(R["open_p1_p2_ticket"] * len(crit), R["open_p1_p2_cap"]), f"{len(crit)} open P1/P2 tickets")
    if sup["tickets_previous_window"] >= 1 and sup["tickets_in_window"] >= 4 and sup["tickets_in_window"] >= 1.5 * sup["tickets_previous_window"]:
        r_add(R["ticket_volume_up_50pct"], f"tickets rose from {sup['tickets_previous_window']} to {sup['tickets_in_window']}")
    ren = [o for o in opps if o["opp_type"] == "renewal" and o["is_open"]]
    if ren and cur and ren[-1]["amount_eur"] < cur["arr_eur"] * 0.9:
        r_add(R["renewal_opp_more_than_10pct_below_arr"], f"renewal {ren[-1]['opp_id']} at {ren[-1]['amount_eur']} EUR vs ARR {cur['arr_eur']} EUR")
    ov = [o for o in opps if o["overdue"]]
    if ov:
        r_add(min(R["overdue_open_opp"] * len(ov), R["overdue_cap"]), f"{len(ov)} open opportunities past expected close")
    cf = [i for i in nc if i["status"] == "conflict"]
    if cf:
        r_add(min(R["note_conflict"] * len(cf), R["note_conflict_cap"]), f"{len(cf)} meeting-note claims conflict with the data")
    dg = [i for i in nc if i["signal"] == "downgrade_signal" and i["status"] == "consistent"]
    if dg:
        r_add(min(R["downgrade_signal_corroborated"] * len(dg), R["downgrade_cap"]), f"{len(dg)} downgrade signals in notes are backed by data")

    grow = [u for u in held if str(u.get("trend", "")).startswith("growing")]
    if grow:
        g_add(min(G["growing_product"] * len(grow), G["growing_cap"]), "growing usage: " + ", ".join(f"{u['product_id']} {u['change_vs_last_year_pct']}%" for u in grow if u["change_vs_last_year_pct"] is not None))
    hi = [u for u in held if (u.get("utilisation_pct") or 0) >= 85]
    if hi:
        g_add(min(G["utilisation_85_plus"] * len(hi), G["utilisation_cap"]), "high utilisation: " + ", ".join(f"{u['product_id']} {u['utilisation_pct']}%" for u in hi))
    ov3 = [u for u in held if u.get("months_over_included_last_12", 0) >= 3]
    if ov3:
        g_add(min(G["over_included_3_months_plus"] * len(ov3), G["over_included_cap"]), "over included volume 3+ months: " + ", ".join(f"{u['product_id']} {u['months_over_included_last_12']}" for u in ov3))
    if ws and ws[0]["fit_score"] > 0:
        g_add(min(G["whitespace_per_fit_point"] * ws[0]["fit_score"], G["whitespace_cap"]), f"best white-space {ws[0]['product_id']} (fit score {ws[0]['fit_score']})")
    exp = [o for o in opps if o["is_open"] and o["opp_type"] in ("upsell", "cross_sell")]
    if exp:
        g_add(min(G["open_expansion_opp"] * len(exp), G["expansion_cap"]), f"{len(exp)} open expansion opportunities")
    ok = [i for i in nc if i["signal"] == "usage_claim" and i["status"] == "consistent"]
    if ok:
        g_add(min(G["note_usage_claim_confirmed"] * len(ok), G["note_cap"]), f"{len(ok)} positive usage claims in notes are backed by data")
    if dec:
        pen = max(G["declining_product_penalty"] * len(dec), G["penalty_cap"])
        growth += pen
        gd.append((abs(pen), f"minus {abs(pen)} for declining usage"))
    risk, growth = round(min(100, max(0, risk)), 1), round(min(100, max(0, growth)), 1)
    top = lambda lst: [t for _, t in sorted(lst, key=lambda x: -x[0])[:3]]
    return {"client_id": cid, "client_name": prof["client_name"], "segment": prof["segment"], "tier": prof["tier"], "owner": prof["account_owner"],
            "arr_eur": cur["arr_eur"] if cur else None, "contract_end": cur["end_date"] if cur else None,
            "days_to_end": cur["days_to_end"] if cur else None,
            "risk_score": risk, "risk_band": _band(risk, R), "risk_drivers": top(rd),
            "growth_score": growth, "growth_band": _band(growth, G), "growth_drivers": top(gd)}


def portfolio(as_of=AS_OF, by="risk"):
    ids = [r["client_id"] for r in q("SELECT client_id FROM clients ORDER BY client_id")]
    with ThreadPoolExecutor(max_workers=6) as ex:
        rows = list(ex.map(lambda c: score_client(c, as_of), ids))
    key = "growth_score" if by == "growth" else "risk_score"
    rows.sort(key=lambda r: (-r[key], r["client_id"]))
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    return rows
