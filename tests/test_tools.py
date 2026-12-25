import sqlite3
from app import tools, verifier
from app.config import DB_PATH


def test_resolve_informal_name():
    assert tools.resolve_client("Brenmoor League")["client_id"] == "C003"
    assert tools.resolve_client("c009")["client_id"] == "C009"
    assert tools.resolve_client("zzzz qqq")["status"] == "not_found"


def test_duplicate_contract_removed_and_logged():
    con = sqlite3.connect(DB_PATH)
    assert con.execute("select count(*) from contracts where contract_id='K-0010'").fetchone()[0] == 1
    assert con.execute("select count(*) from data_issues where issue_type like '%duplicate%'").fetchone()[0] >= 2


def test_notice_deadline_arithmetic():
    c = tools.get_contract_status("C001")["data"]["in_force"]
    assert c["notice_deadline"] == "2026-12-02" and c["days_to_end"] == 91


def test_pending_contract_is_not_in_force():
    r = tools.get_contract_status("C007")
    assert r["data"]["in_force"] is None and r["data"]["pending_contracts"][0]["contract_id"] == "K-0045"


def test_short_history_flagged():
    assert any("short history" in w for w in tools.get_usage_trend("C004")["warnings"])


def test_missing_month_is_unknown_not_zero():
    p = tools.get_usage_trend("C005")["data"]["products"]
    assert any(x["missing_months"] for x in p)


def test_verifier_catches_fabricated_number_and_uncited_line():
    ev = {"t": {"cite_ids": ["contracts:K-0002"], "data": {"arr": 752000}, "warnings": []}}
    ok = verifier.check_text("## A\n- ARR is \u20ac752,000 [contracts:K-0002]", ev)
    bad = verifier.check_text("## A\n- ARR is \u20ac999,000 [contracts:K-0002]\n- Churn likely", ev)
    assert ok["ok"]
    assert {v["type"] for v in bad["violations"]} >= {"unsupported_number", "uncited_line"}
