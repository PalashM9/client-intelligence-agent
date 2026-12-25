"""Verifier: checks a briefing against the evidence.

Checks (all deterministic):
 1. Every number in the text appears in the evidence (exactly, or equal to an evidence number rounded to the
    number of decimals written, so 18 matches 18.4). Sign is ignored ("-18.4%" matches 18.4 or -18.4).
 2. Every ISO date / month appears in the evidence.
 3. Every citation id exists in the evidence.
 4. Every factual line has a citation. Lines under recommendation-type sections may be uncited if they contain no numbers.
"""
import json
import re
from decimal import Decimal, ROUND_HALF_UP

CITE_RE = re.compile(r"\[\s*([a-z_]+):\s*([^\]\s]+)\s*\]")
DATE_RE = re.compile(r"\b\d{4}-\d{2}(?:-\d{2})?\b")
ID_RE = re.compile(r"\b[A-Z]{1,2}-?\d+\b")
NUM_RE = re.compile(r"(?<![\w.])[-+]?\d[\d,]*(?:\.\d+)?")
SOFT_SECTIONS = ("next step", "talking point", "question", "recommended")
PREFIX = {"K": "contracts", "T": "ticket", "O": "opp", "N": "note", "U": "usage", "L": "contract_line"}


_MAP = {"\u2010": "-", "\u2011": "-", "\u2012": "-", "\u2212": "-", "\u00a0": " ", "\u202f": " ", "\u2009": " ", "\u2007": " ", "\u200b": "",
        "\u3010": "[", "\u3011": "]", "\uff3b": "[", "\uff3d": "]"}


def normalize_text(text):
    """LLMs (notably gpt-oss) emit non-breaking hyphens and narrow no-break spaces; map them to ASCII so dates, ids and citations parse."""
    for k, r in _MAP.items():
        text = text.replace(k, r)
    return re.sub(r"\[\s+", "[", re.sub(r"\s+\]", "]", text))


def _strip(text):
    text = CITE_RE.sub(" ", text)
    text = DATE_RE.sub(" ", text)
    return ID_RE.sub(" ", text)


def _numbers(text):
    out = []
    for m in NUM_RE.findall(_strip(text)):
        s = m.replace(",", "").lstrip("+-").rstrip(".")
        if s:
            out.append((m.strip(), s))
    return out


def evidence_index(evidence):
    """evidence: {tool_key: tool_output}. Returns the sets of numbers, dates and citation ids it supports."""
    nums, dates, cites = set(), set(), set()

    def walk(x):
        if isinstance(x, bool) or x is None:
            return
        if isinstance(x, (int, float)):
            nums.add(abs(float(x)))
        elif isinstance(x, str):
            for dt in DATE_RE.findall(x):
                dates.add(dt)
                dates.add(dt[:7])
            for _, s in _numbers(x):
                nums.add(float(s))
        elif isinstance(x, dict):
            for k, v in x.items():
                if isinstance(k, str):
                    walk(k)
                if k == "cite_ids":
                    cites.update(v)
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(evidence)
    blob = json.dumps(evidence, default=str)
    for t in re.findall(r"\b(?:K-\d+|T-\d+|O-\d+|N-\d+|U-\d+|L-\d+)\b", blob):
        cites.add(f"{PREFIX[t[0]]}:{t}")
    for c in re.findall(r"\bC\d{3}\b", blob):
        cites.add(f"clients:{c}")
    for p in re.findall(r"\b[A-Z]+_[A-Z]+\b", blob):
        cites.add(f"product:{p}")
    return {"nums": nums, "dates": dates, "cites": cites}


def _num_ok(s, nums):
    v = Decimal(s)
    dec = max(0, -v.as_tuple().exponent)
    val = float(v)
    for e in nums:
        if abs(e - val) < 1e-9:
            return True
        if dec <= 3 and float(Decimal(repr(e)).quantize(Decimal(1).scaleb(-dec), rounding=ROUND_HALF_UP)) == val:
            return True
    return False


def check_text(text, evidence, soft=SOFT_SECTIONS):
    text = normalize_text(text)
    idx = evidence_index(evidence)
    violations, section, checked = [], "", 0
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or set(line) <= set("-|: "):
            continue
        if line.startswith("#"):
            section = line.lstrip("# ").lower()
            if line.startswith("# "):
                continue
        cites = CITE_RE.findall(line)
        for p, v in cites:
            if f"{p}:{v}" not in idx["cites"]:
                violations.append({"line": n, "type": "unknown_citation", "detail": f"{p}:{v}", "text": line})
        body = re.sub(r"^([-*>]|\d+\.)\s+", "", line)
        if line.startswith("#"):
            continue
        for dt in DATE_RE.findall(body):
            if dt not in idx["dates"]:
                violations.append({"line": n, "type": "unsupported_date", "detail": dt, "text": line})
        nums = _numbers(body)
        for raw_n, s in nums:
            checked += 1
            if not _num_ok(s, idx["nums"]):
                violations.append({"line": n, "type": "unsupported_number", "detail": raw_n, "text": line})
        if not cites:
            is_soft = any(k in section for k in soft)
            if nums or DATE_RE.search(body) or not is_soft:
                violations.append({"line": n, "type": "uncited_line", "detail": "no citation", "text": line})
    return {"ok": not violations, "numbers_checked": checked, "violations": violations}


def enforce(text, report):
    """Policy after a failed repair: REMOVE lines with unsupported numbers/dates/citations (they could mislead the
    rep); FLAG uncited lines (probably true but unproven) with a visible marker."""
    remove = {v["line"] for v in report["violations"] if v["type"] in ("unsupported_number", "unsupported_date", "unknown_citation")}
    flag = {v["line"] for v in report["violations"] if v["type"] == "uncited_line"} - remove
    out, removed = [], []
    for n, line in enumerate(text.splitlines(), 1):
        if n in remove:
            removed.append(line.strip())
        elif n in flag:
            out.append(re.sub(r"^(\s*(?:[-*]|\d+\.)?\s*)", r"\1⚠️ [unverified] ", line, count=1))
        else:
            out.append(line)
    return "\n".join(out), removed
