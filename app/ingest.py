"""Load every CSV in data/ into a typed, constrained SQLite database.

Cleaning is done in code and every problem found is written to the
data_issues table, so nothing is silently fixed or hidden.
Run: python -m app.ingest
"""
import sqlite3
import pandas as pd
from .config import DATA_DIR, DB_PATH, SOURCE_DB

DDL = """
CREATE TABLE clients(client_id TEXT PRIMARY KEY, client_name TEXT NOT NULL, segment TEXT, country TEXT,
  account_owner TEXT, customer_since TEXT, tier TEXT);
CREATE TABLE products(product_id TEXT PRIMARY KEY, product_name TEXT, category TEXT, usage_unit TEXT,
  list_price_from_eur INTEGER, typical_segments TEXT, description TEXT, often_bought_with TEXT);
CREATE TABLE contracts(contract_id TEXT PRIMARY KEY, client_id TEXT REFERENCES clients(client_id), contract_type TEXT,
  start_date TEXT, end_date TEXT, term_months INTEGER, auto_renew TEXT, notice_period_days INTEGER, arr_eur INTEGER,
  currency TEXT, status TEXT, signed_date TEXT);
CREATE TABLE contract_lines(line_id TEXT PRIMARY KEY, contract_id TEXT REFERENCES contracts(contract_id),
  product_id TEXT REFERENCES products(product_id), annual_fee_eur REAL, included_units_monthly REAL,
  overage_rate_eur_per_unit REAL);
CREATE TABLE usage_monthly(usage_id TEXT PRIMARY KEY, client_id TEXT REFERENCES clients(client_id),
  product_id TEXT REFERENCES products(product_id), month TEXT, units_used REAL, included_units REAL, source TEXT,
  UNIQUE(client_id, product_id, month));
CREATE TABLE support_tickets(ticket_id TEXT PRIMARY KEY, client_id TEXT REFERENCES clients(client_id), product_id TEXT,
  opened_date TEXT, closed_date TEXT, status TEXT, priority TEXT, category TEXT, subject TEXT, csat_score REAL);
CREATE TABLE crm_opportunities(opp_id TEXT PRIMARY KEY, client_id TEXT REFERENCES clients(client_id), opp_type TEXT,
  product_id TEXT, stage TEXT, amount_eur INTEGER, created_date TEXT, expected_close_date TEXT, owner TEXT, next_step TEXT);
CREATE TABLE meeting_notes(note_id TEXT PRIMARY KEY, client_id TEXT REFERENCES clients(client_id), meeting_date TEXT,
  author TEXT, title TEXT, file TEXT, body TEXT);
CREATE TABLE data_issues(issue_id INTEGER PRIMARY KEY AUTOINCREMENT, table_name TEXT, record_key TEXT, client_id TEXT,
  issue_type TEXT, severity TEXT, detail TEXT);
CREATE INDEX ix_usage ON usage_monthly(client_id, product_id, month);
CREATE INDEX ix_tickets ON support_tickets(client_id, opened_date);
CREATE INDEX ix_contracts ON contracts(client_id);
"""

NUMERIC = {
    "products": ["list_price_from_eur"],
    "contracts": ["term_months", "notice_period_days", "arr_eur"],
    "contract_lines": ["annual_fee_eur", "included_units_monthly", "overage_rate_eur_per_unit"],
    "usage_monthly": ["units_used", "included_units"],
    "support_tickets": ["csat_score"],
    "crm_opportunities": ["amount_eur"],
}
PK = {"clients": "client_id", "products": "product_id", "contracts": "contract_id", "contract_lines": "line_id",
      "usage_monthly": "usage_id", "support_tickets": "ticket_id", "crm_opportunities": "opp_id"}
BUSINESS_KEY = {"usage_monthly": ["client_id", "product_id", "month"]}
issues = []


def log(table, key, client, typ, sev, detail):
    issues.append((table, str(key), client, typ, sev, detail))


def read(name):
    """Read a source table as text. Prefers the provided client_intel.db (opened read-only); falls back to the CSV files."""
    if SOURCE_DB.exists():
        src = sqlite3.connect(f"file:{SOURCE_DB}?mode=ro", uri=True)
        try:
            df = pd.read_sql(f"SELECT * FROM {name.replace('.csv', '')}", src)
        finally:
            src.close()
        df = df.astype(object).where(df.notna(), None)
        return df.apply(lambda c: c.map(lambda v: None if v is None else (str(v).strip() or None)))
    df = pd.read_csv(DATA_DIR / name, dtype=str, keep_default_na=False)
    df = df.apply(lambda c: c.str.strip())
    return df.replace({"": None})


def dedupe(df, table):
    pk = PK[table]
    exact = df.duplicated(keep="first")
    for _, r in df[exact].iterrows():
        log(table, r[pk], r.get("client_id"), "exact_duplicate_row", "medium", "Identical duplicate row removed (first kept)")
    df = df[~exact]
    for keys, typ in [([pk], "duplicate_primary_key"), (BUSINESS_KEY.get(table), "duplicate_business_key")]:
        if not keys:
            continue
        dup = df[df.duplicated(keys, keep=False)]
        for _, grp in dup.groupby(keys):
            vals = "; ".join(f"{r[pk]}: " + ", ".join(f"{c}={r[c]}" for c in df.columns if c not in keys and c != pk) for _, r in grp.iterrows())
            log(table, "/".join(str(grp.iloc[0][k]) for k in keys), grp.iloc[0].get("client_id"), typ, "high",
                f"Conflicting rows for the same key, first kept: {vals}")
        df = df.drop_duplicates(keys, keep="first")
    return df


def to_numeric(df, table):
    for c in NUMERIC.get(table, []):
        conv = pd.to_numeric(df[c], errors="coerce")
        bad = df[c].notna() & conv.isna()
        for _, r in df[bad].iterrows():
            log(table, r[PK[table]], r.get("client_id"), "non_numeric_value", "medium", f"{c}={r[c]!r} could not be parsed")
        df[c] = conv
    return df


def insert(con, table, df):
    df = df.astype(object).where(df.notna(), None)
    cols = list(df.columns)
    con.executemany(f"INSERT INTO {table}({','.join(cols)}) VALUES({','.join('?' * len(cols))})", df.values.tolist())


def main():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()
    con = sqlite3.connect(DB_PATH)
    con.executescript(DDL)
    tables = {}
    for t in PK:
        df = read(f"{t}.csv")
        df = dedupe(df, t)
        tables[t] = to_numeric(df, t)

    ids = set(tables["clients"].client_id)
    for t in ["contracts", "usage_monthly", "support_tickets", "crm_opportunities"]:
        for _, r in tables[t][~tables[t].client_id.isin(ids)].iterrows():
            log(t, r[PK[t]], r.client_id, "unknown_client", "high", "client_id not in clients.csv; row dropped")
        tables[t] = tables[t][tables[t].client_id.isin(ids)]
    cids = set(tables["contracts"].contract_id)
    bad = ~tables["contract_lines"].contract_id.isin(cids)
    for _, r in tables["contract_lines"][bad].iterrows():
        log("contract_lines", r.line_id, None, "orphan_line", "medium", f"contract {r.contract_id} missing; row dropped")
    tables["contract_lines"] = tables["contract_lines"][~bad]

    c, l = tables["contracts"], tables["contract_lines"]
    sums = l.groupby("contract_id").annual_fee_eur.sum()
    for _, r in c.iterrows():
        s = sums.get(r.contract_id)
        if s is not None and pd.notna(r.arr_eur) and abs(s - r.arr_eur) > 1:
            log("contracts", r.contract_id, r.client_id, "arr_mismatch", "medium", f"arr_eur={r.arr_eur} but line fees sum to {s}")
        if r.status == "pending_signature":
            log("contracts", r.contract_id, r.client_id, "pending_contract", "medium", "Drafted, not signed, not in force")
        if r.status == "active" and pd.isna(r.signed_date):
            log("contracts", r.contract_id, r.client_id, "active_but_unsigned", "high", "status active but signed_date blank")
    t = tables["support_tickets"]
    for _, r in t[(t.status == "closed") & t.closed_date.isna()].iterrows():
        log("support_tickets", r.ticket_id, r.client_id, "closed_without_date", "medium", "status closed but closed_date blank")
    for _, r in t[(t.status == "open") & t.closed_date.notna()].iterrows():
        log("support_tickets", r.ticket_id, r.client_id, "open_with_close_date", "medium", "status open but closed_date set")
    u = tables["usage_monthly"]
    for _, r in u[u.included_units.isna()].iterrows():
        log("usage_monthly", r.usage_id, r.client_id, "blank_included_units", "low",
            f"{r.product_id} {r.month}: no signed contract line covered this month (or blank)")

    if SOURCE_DB.exists():
        notes = read("meeting_notes")
        for _, r in notes[notes.body.isna()].iterrows():
            log("meeting_notes", r.note_id, r.client_id, "missing_note_body", "medium", "note text is blank")
    else:
        notes = read("meeting_notes_index.csv")
        bodies = []
        for _, r in notes.iterrows():
            cands = [DATA_DIR / r.file, DATA_DIR / "meeting_notes" / r.file.split("/")[-1], DATA_DIR / r.file.split("/")[-1]]
            p = next((x for x in cands if x.exists()), None)
            if p is None:
                log("meeting_notes", r.note_id, r.client_id, "missing_note_file", "medium", f"{r.file} not found")
            bodies.append(p.read_text(encoding="utf-8") if p else None)
        notes["body"] = bodies
    tables["meeting_notes"] = notes[["note_id", "client_id", "meeting_date", "author", "title", "body"]].drop_duplicates("note_id")
    tables["meeting_notes"]["file"] = tables["meeting_notes"].note_id.map(lambda n: f"meeting_notes/{n}.md")
    tables["meeting_notes"] = tables["meeting_notes"][["note_id", "client_id", "meeting_date", "author", "title", "file", "body"]]

    order = ["clients", "products", "contracts", "contract_lines", "usage_monthly", "support_tickets", "crm_opportunities", "meeting_notes"]
    for name in order:
        insert(con, name, tables[name])
    con.executemany("INSERT INTO data_issues(table_name,record_key,client_id,issue_type,severity,detail) VALUES(?,?,?,?,?,?)", issues)
    con.commit()
    for name in order + ["data_issues"]:
        print(f"{name:20s}{con.execute(f'select count(*) from {name}').fetchone()[0]:6d}")
    con.close()


if __name__ == "__main__":
    main()
