import json
import sqlite3
from flask import Flask, jsonify, render_template, request
from . import pipeline, tools, ingest, portfolio as pf
from .config import ENV_FILE, AS_OF, DATA_DIR, DB_PATH, GROQ_API_KEY, GROQ_MODEL, OUTPUT_DIR, BASE
from .db import q
from .planner import TRIGGERS

app = Flask(__name__, template_folder=str(BASE / "templates"))

SAMPLES = [
    {"client": "Halden Bet", "trigger": "at_risk", "rep_context": "Usage feels down and they have been complaining. How worried should I be?"},
    {"client": "Corvane Media", "trigger": "upsell", "rep_context": "Seeing their head of digital next week. What could we grow?"},
    {"client": "Brenmoor League", "trigger": "meeting_prep", "rep_context": "Lunch with their commercial director to close the renewal."},
    {"client": "Oakhurst Cricket Board", "trigger": "renewal", "rep_context": "Renewal proposal goes out this month."},
    {"client": "C009", "trigger": "upsell", "rep_context": "They are growing fast. What should I pitch?"},
]
ROW_TABLES = {"contracts": ("contracts", "contract_id"), "contract_line": ("contract_lines", "line_id"), "usage": ("usage_monthly", "usage_id"),
              "ticket": ("support_tickets", "ticket_id"), "opp": ("crm_opportunities", "opp_id"), "note": ("meeting_notes", "note_id"),
              "clients": ("clients", "client_id"), "product": ("products", "product_id"), "issue": ("data_issues", "issue_id")}


def _samples():
    p = DATA_DIR / "sample_requests.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else SAMPLES


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/meta")
def meta():
    return jsonify(env_file=str(ENV_FILE), env_file_found=ENV_FILE.exists(), as_of=AS_OF, mode="llm" if GROQ_API_KEY else "offline", model=GROQ_MODEL if GROQ_API_KEY else None,
                   triggers={k: {"description": v["description"], "tools": v["tools"], "optional_tools": v.get("optional_tools", []), "sections": v["sections"]} for k, v in TRIGGERS.items()},
                   clients=q("SELECT client_id, client_name, segment, tier, account_owner FROM clients ORDER BY client_id"), samples=_samples())


@app.post("/api/briefing")
def briefing():
    b = request.get_json(force=True) or {}
    if not b.get("client") or b.get("trigger") not in TRIGGERS:
        return jsonify(error=f"client and trigger (one of {sorted(TRIGGERS)}) are required"), 400
    try:
        return jsonify(pipeline.run(b["client"], b["trigger"], b.get("rep_context", ""), offline=True if b.get("offline") else None, judge_llm=bool(b.get("judge"))))
    except pipeline.RequestError as e:
        return jsonify(error=str(e)), 404
    except Exception as e:
        return jsonify(error=f"{type(e).__name__}: {e}"), 500


@app.get("/api/explore/<cid>")
def explore(cid):
    """Run every deterministic tool for a client (no LLM). Used by the Explore tab."""
    res = tools.resolve_client(cid)
    if res["status"] != "ok":
        return jsonify(error=f"{res['status']}: {res['candidates']}"), 404
    c = res["client_id"]
    return jsonify(client=res, evidence={n: f(c, AS_OF) for n, f in tools.TOOLS.items()})


@app.get("/api/portfolio")
def portfolio_view():
    by = request.args.get("by", "risk")
    return jsonify(by=by, rows=pf.portfolio(by=by if by in ("risk", "growth") else "risk"))


@app.get("/api/row")
def row():
    prefix, _, val = request.args.get("id", "").partition(":")
    if prefix not in ROW_TABLES:
        return jsonify(error="not a row citation"), 404
    t, pk = ROW_TABLES[prefix]
    rows = q(f"SELECT * FROM {t} WHERE {pk}=?", (val,))
    return (jsonify(table=t, row=rows[0]) if rows else (jsonify(error="row not found"), 404))


@app.get("/api/issues")
def issues():
    return jsonify(q("SELECT * FROM data_issues ORDER BY severity, table_name, issue_id"))


@app.post("/api/ingest")
def reingest():
    ingest.issues.clear()
    ingest.main()
    con = sqlite3.connect(DB_PATH)
    counts = {t: con.execute(f"select count(*) from {t}").fetchone()[0] for t in ["clients", "products", "contracts", "contract_lines", "usage_monthly", "support_tickets", "crm_opportunities", "meeting_notes", "data_issues"]}
    con.close()
    return jsonify(counts=counts)


@app.get("/api/runs")
def runs():
    out = []
    for d in sorted(OUTPUT_DIR.glob("*_*/briefing.md"), key=lambda p: -p.stat().st_mtime):
        out.append({"name": d.parent.name, "modified": int(d.stat().st_mtime)})
    return jsonify(out)


@app.get("/api/runs/<name>")
def run_detail(name):
    d = OUTPUT_DIR / name
    if not d.is_dir() or "/" in name or ".." in name:
        return jsonify(error="not found"), 404
    tr = json.loads((d / "trace.json").read_text(encoding="utf-8")) if (d / "trace.json").exists() else {}
    return jsonify(briefing=(d / "briefing.md").read_text(encoding="utf-8"), evidence=json.loads((d / "evidence.json").read_text(encoding="utf-8")), **tr)


@app.get("/api/eval")
def eval_report():
    p = OUTPUT_DIR / "eval_report.md"
    return jsonify(report=p.read_text(encoding="utf-8") if p.exists() else "No evaluation run yet. Run: python eval.py")


if __name__ == "__main__":
    app.run(debug=False, port=5000)
