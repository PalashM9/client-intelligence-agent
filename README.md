# Client Intelligence Agent: Aster Vale Sports Data

A sales rep picks a client and a reason (a **trigger**). The application gathers evidence from the client data, analyses it with deterministic code, has an LLM write a short briefing, and then **verifies every number, date and citation** against the evidence before showing the result. It also compares what the meeting notes say with what the data shows, scores briefing quality, and ranks the whole portfolio by renewal risk and growth potential.

![alt text](<Screenshot 2026-12-25 173626.png>)

> All figures come from code and SQL, never from the language model. The model plans, interprets and writes. Where data is missing, sparse or inconsistent, the briefing says so.

**Contents**
1. Quick start
2. Project structure
3. How a request flows
4. File-by-file explanation
5. The user interface
6. Data handling rules
7. Meeting-note conflicts
8. Portfolio view
9. Trace, cost and quality scoring
10. Tests, regression and evaluation
11. Extending the application
12. Known limitations
13. Production next steps
14. How I built it

---

## 1. Quick start

Requires Python 3.9 or newer.

```bash
# 1. Install
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. Configure the LLM (Groq). Create a file named .env in the project root:
cp .env.example .env                 # Windows: copy .env.example .env
#    GROQ_API_KEY=gsk_...
#    GROQ_MODEL=openai/gpt-oss-120b

# 3. Data: put the provided client_intel.db in data/
#    (if it is absent, the CSV files in data/ are used instead)

# 4. Build the cleaned working database
python -m app.ingest

# 5a. Web UI
python -m app.web                    # open http://127.0.0.1:5000

# 5b. Or the command line
python run.py --client "Halden Bet" --trigger at_risk --context "Usage feels down"
python run.py --client C003 --trigger renewal --offline     # no LLM
python portfolio.py --by risk --top 10                      # portfolio ranking

# 6. Tests, regression and evaluation
python -m pytest -q tests            # unit tests
python regress.py                    # deterministic regression check
python eval.py --judge --pause 60    # LLM evaluation with quality scoring
```

If `GROQ_API_KEY` is missing, the app starts in **offline mode**. A template writer (no LLM) produces the briefing, so everything else still works.

Triggers: `renewal`, `meeting_prep`, `upsell`, `at_risk` and `qbr_prep`.

---

## 2. Project structure

```
client_intel_agent/
├── data/                      Source data (read-only)
│   ├── client_intel.db        Provided SQLite file (preferred source)
│   ├── *.csv                  Same data as CSV (fallback source)
│   └── meeting_notes/         N-001.md ... (used only by the CSV fallback)
├── db/
│   └── client_intel.db        Cleaned working database (created by ingest)
├── app/
│   ├── config.py              Settings, .env loader
│   ├── db.py                  SQLite helper
│   ├── ingest.py              Source -> cleaned, typed database + data_issues log
│   ├── tools.py               Deterministic analysis tools (incl. note conflicts)
│   ├── triggers.json          Per-trigger tools, sections and emphasis (config only)
│   ├── note_signals.json      Phrase lists and tolerances for note-vs-data checks
│   ├── scoring.json           Weights for the portfolio risk and growth scores
│   ├── prices.json            Token prices used for cost estimates
│   ├── planner.py             Chooses tools for the request
│   ├── llm.py                 Groq client (retry-after handling, model fallback)
│   ├── writer.py              LLM writer, repair step, offline template writer
│   ├── verifier.py            Checks briefing against evidence
│   ├── judge.py               Rubric scoring and optional LLM judge
│   ├── portfolio.py           Risk and growth scoring for all clients
│   ├── pipeline.py            Orchestrates all steps, trace, cost, saves outputs
│   └── web.py                 Flask server and JSON API
├── templates/index.html       The single-page UI
├── prompts/                   Run-time prompts
│   ├── writer.md
│   ├── repair.md
│   ├── planner.md
│   └── judge.md
├── tests/
│   ├── test_tools.py          Core tool and verifier tests
│   ├── test_features.py       Conflicts, triggers, portfolio, quality, trace, cost
│   └── golden/regression.json Golden snapshot for regress.py
├── outputs/                   Generated briefings (one folder per client+trigger)
├── run.py                     Command-line entry point
├── portfolio.py               Command-line portfolio ranking
├── regress.py                 Deterministic regression check
├── eval.py                    LLM evaluation and prompt-regression run
├── CLAUDE.md                  Rules for AI coding tools working on this repo
├── requirements.txt
└── .env.example
```

---

## 3. How a request flows

```
 client + trigger (+ rep context)
          |
 1. resolve_client --> client_id (stop if unknown or ambiguous)
          |
 2. Planner ---------> tools to run, sections, emphasis   (config; LLM may add optional tools)
          |
 3. Tools (parallel) > evidence = structured JSON with source-row IDs and warnings
          |
 4. Writer (LLM) ----> draft briefing with citations
          |
 5. Verifier --------> numbers, dates, citation IDs, uncited lines
          |   fail?
          |--> one repair attempt by the LLM, then verify again
          |   still failing?
          '--> remove lines with unsupported facts, flag uncited lines
          |
 6. Quality ---------> rubric score (always), LLM judge (optional)
          |
 7. Save ------------> briefing.md + evidence.json + trace.json
```

Which parts use the LLM:

| Step | LLM? | Why |
|---|---|---|
| Client resolution | No | Exact match and fuzzy name match in code |
| Planning | Optional | Config picks the tools. The LLM only adds optional tools when the rep gave free-text context |
| Tools, numbers, note conflicts, portfolio scores | **Never** | Numbers must be reproducible |
| Writing | Yes | Turns evidence into readable prose |
| Verification | No | Deterministic checks |
| Repair | Yes | Fixes only the listed problems |
| Rubric score | No | Deterministic checks |
| Judge score | Optional | Rates usefulness from 1 to 5 |

---

## 4. File-by-file explanation

### `app/config.py`
Central settings. It reads `<project>/.env` with a small built-in reader. That reader handles quotes, a leading byte-order mark and `export ` prefixes, and needs no extra package.

| Variable | Default | Meaning |
|---|---|---|
| `GROQ_API_KEY` | empty | Groq key. Empty or `your_key...` means offline mode |
| `GROQ_MODEL` | `openai/gpt-oss-120b` | Model name |
| `AS_OF` | `2026-11-01` | "Today" for all calculations (the data extract date) |
| `DATA_DIR` | `data/` | Where source data lives |
| `SOURCE_DB` | `data/client_intel.db` | Provided database (read-only source) |
| `DB_PATH` | `db/client_intel.db` | Cleaned working database |
| `OUTPUT_DIR` | `outputs/` | Where briefings are saved |

### `app/db.py`
`connect()` opens the working database. `q(sql, params)` runs a query and returns a list of dictionaries. Each call opens its own connection, so the parallel tools are thread-safe.

### `app/ingest.py`
Builds the working database from the source. Run it with `python -m app.ingest`, or use the **Rebuild database** button in the UI.

1. **Read.** It opens `data/client_intel.db` read-only. If that file is missing, it reads the CSVs. Everything is read as text, and blanks become `NULL`.
2. **Deduplicate.**
   - Exact duplicate rows are removed.
   - Rows with the same primary key but different content are logged, and the first is kept.
   - Usage rows with the same client, product and month but different values are logged as conflicts, and the first is kept.
3. **Convert types.** Numeric columns are converted. Values that cannot be parsed are logged.
4. **Validate.** Unknown clients and orphan contract lines are dropped and logged. Other checks:
   - contract ARR against the sum of its line fees,
   - `pending_signature` contracts,
   - active contracts with no signed date,
   - closed tickets without a close date,
   - open tickets with a close date,
   - blank included volumes in usage rows.
5. **Write.** It creates typed tables with primary keys, foreign keys, a unique constraint on `(client_id, product_id, month)` and indexes. It also creates `data_issues`, which logs everything found above.

Issue types in `data_issues`: `exact_duplicate_row`, `duplicate_primary_key`, `duplicate_business_key`, `non_numeric_value`, `unknown_client`, `orphan_line`, `arr_mismatch`, `pending_contract`, `active_but_unsigned`, `closed_without_date`, `open_with_close_date`, `blank_included_units`, `missing_note_body`, `missing_note_file`.

Expected effect on the provided data: 46 to 45 contracts, 1991 to 1990 usage rows, 289 to 288 tickets.

### `app/tools.py`
Every tool returns the same shape:

```json
{ "tool": "usage_trend", "client_id": "C001", "as_of": "2026-11-01",
  "data": { }, "cite_ids": ["usage:U-00001", "calc:usage_trend"], "warnings": [] }
```

`cite_ids` lists the source rows used, plus `calc:<tool>` for the computed values. The writer cites them and the verifier checks them.

| Tool | What it computes |
|---|---|
| `resolve_client` | Matches an ID, an exact name, or a fuzzy name by token overlap and string similarity. Score below 0.6 gives `not_found`. Two candidates within 0.08 of each other give `ambiguous`. |
| `get_client_profile` | Segment, country, owner, tier and customer-since date. |
| `get_contract_status` | The signed contract in force. It also covers: end date, days to end, notice deadline (end date minus notice days) and whether that deadline has passed; auto-renew mechanics in plain words; products, fees, included volumes and overage rates; the previous contract and the ARR change at the last renewal (%); pending unsigned contracts; and contracts marked active but past their end date. A pending contract is never treated as in force. |
| `get_usage_trend` | Per product: average of the last 3 complete months against the same 3 months last year and the previous 3 months, with the % changes. Also utilisation against included volume, months over included volume in the last 12, missing months, the last 6 months, a `trend` label and a code-written `summary` sentence. The label is `declining` or `growing` when the year-on-year change exceeds +/-10%, otherwise `stable`. It is `insufficient_data` when a comparison isn't possible. |
| `get_whitespace` | Products not on the current contract, ranked by `2*segment_fit + 2*peer_share + related_products_held + 1 if an open opportunity - 2 if a lost opportunity`. It also reports how many segment peers hold each product, related products already held, related opportunities and tickets about the product. |
| `get_support_summary` | Tickets in the last N days (default 180) against the previous window, by priority and category, P1 count, average CSAT with the response count, open tickets with age, and notable P1/P2 tickets. |
| `get_opportunities` | CRM rows with `is_open`, days to expected close and `overdue` flags. |
| `get_meeting_notes` | Notes with their dates and ages in days, and full text. |
| `get_note_conflicts` | Compares claims in the notes with the data (see section 7). |
| `check_data_quality` | Combines `data_issues` for the client with warnings from the other tools. Confidence is `low` with two or more high-severity issues, `medium` with one high or three or more medium, otherwise `high`. |

Data rules built into the tools:
- A month with no usage row is **unknown, not zero**, and is listed in `missing_months`.
- Usage is never summed across products, because the units differ.
- A short history (fewer than 6 months) is flagged.

### `app/triggers.json`
This is configuration only. For each trigger it defines:
- `tools`: the tools that always run.
- `optional_tools`: tools the LLM planner may add.
- `tool_args`: for example the support window (180 days, 90 for `meeting_prep` and `qbr_prep`).
- `emphasis`: what the briefing should lead with.
- `sections`: the headings, in order. The last one is always "Data gaps and confidence".

Triggers: `renewal`, `meeting_prep`, `upsell`, `at_risk` and `qbr_prep` (quarterly business review). `qbr_prep` was added by configuration alone, which shows the design: a new trigger needs no Python changes.

### `app/planner.py`
Starts from the trigger's configuration. If the rep supplied context and the app isn't offline, it asks the LLM (JSON mode) for `extra_tools` (only from the optional list), a `focus` sentence and `questions_to_resolve`. Invented tool names are ignored. If the LLM fails, the config plan is used.

### `app/llm.py`
Calls the Groq chat API.
- On HTTP 429 it waits for the time Groq asks for (the `retry-after` header, or "try again in X s" in the message, capped at 65 seconds) and retries, up to four times per model.
- It tries `GROQ_MODEL`, then `openai/gpt-oss-120b`, then `openai/gpt-oss-20b` if a model returns 400 or 404, or keeps failing.
- For gpt-oss models it sets low reasoning effort and a generous completion-token limit.
- It raises a clear error for rejected keys (401/403) and for empty answers.

### `app/writer.py`
- `write_llm`: sends the system prompt (`prompts/writer.md`) and the evidence as compact JSON. Long product descriptions are truncated, long lists of usage-row and contract-line IDs are left out, and note-conflict items carry only their question. The full evidence is still saved and used by the verifier.
- `repair_llm`: sends the draft plus the list of violations and asks only for fixes (`prompts/repair.md`).
- `write_offline`: a template writer with no LLM. It copies values from the evidence with citations, including the note-conflict questions. It is used for tests, demos without a key and the `--offline` flag.

### `prompts/`
- `writer.md`: eleven rules. The writer may use only the evidence, must not calculate or round, must cite every factual line (headline bullets included), writes ISO dates and plain ASCII brackets, takes trend direction only from the trend fields, treats meeting notes as subjective, and must raise every note conflict as a question.
- `repair.md`: fix only the listed problems; delete anything unsupported.
- `planner.md`: choose optional tools and a focus; return JSON only.
- `judge.md`: the scoring rubric for the LLM judge.

### `app/verifier.py`
Runs deterministic checks on the draft:
1. **Numbers.** Every number in the text must appear in the evidence. A number also matches when it equals an evidence value rounded to the same number of decimals (18 matches 18.4). Signs are ignored.
2. **Dates.** Every ISO date or month must appear in the evidence.
3. **Citations.** Every `[prefix:id]` must exist in the evidence.
4. **Uncited lines.** Every factual line needs a citation. Lines in recommendation-style sections (next steps, talking points, questions, recommended) may be uncited only if they contain no numbers or dates.

Before checking, text is normalised: non-breaking hyphens, narrow spaces and full-width brackets that some models emit are converted to plain ASCII, and stray spaces inside brackets are removed.

`enforce` is the policy after a failed repair:
- Lines with unsupported numbers, dates or citations are **removed**, because they could mislead the rep.
- Lines that are merely uncited are **kept and marked** `[unverified]`.

Citation prefixes: `clients`, `contracts`, `contract_line`, `usage`, `ticket`, `opp`, `note`, `product`, `issue`, `calc`.

### `app/judge.py`
Rubric scoring and the optional LLM judge (section 9).

### `app/portfolio.py`
Risk and growth scoring for all clients (section 8).

### `app/pipeline.py`
`run(client, trigger, rep_context, offline=None, judge_llm=False)` performs the whole flow. If `offline` is not given, it is chosen from whether a key exists. Tools run in parallel (up to 6 threads). The result contains the briefing, verification report, quality scores, evidence, plan, a trace with one entry per step, and totals. Each run saves three files to `outputs/<client_id>_<trigger>/`:

| File | Content |
|---|---|
| `briefing.md` | Final briefing plus a verification footer |
| `evidence.json` | Every tool output used |
| `trace.json` | Plan, steps, totals, verification report, quality scores |

Re-running the same client and trigger overwrites that folder.

### `app/web.py`
Flask server (port 5000). JSON API:

| Route | Purpose |
|---|---|
| `GET /` | The UI (`templates/index.html`) |
| `GET /api/meta` | Mode, model, as-of date, triggers, clients, sample requests |
| `POST /api/briefing` | Run the pipeline. Body: `client`, `trigger`, `rep_context`, `offline`, `judge` |
| `GET /api/explore/<client>` | Run all deterministic tools with no LLM |
| `GET /api/portfolio?by=risk\|growth` | Scores and ranks all clients |
| `GET /api/row?id=prefix:value` | Fetch the source row behind a citation |
| `GET /api/issues` | All `data_issues` rows |
| `POST /api/ingest` | Rebuild the working database |
| `GET /api/runs`, `GET /api/runs/<name>` | List and load saved runs |
| `GET /api/eval` | Contents of `outputs/eval_report.md` |

### `run.py`, `portfolio.py`, `regress.py`, `eval.py`
Command-line entry points.
- `python run.py --client "<name or ID>" --trigger <trigger> [--context "..."] [--offline]` prints the briefing and the saved path.
- `python portfolio.py [--by risk|growth] [--top N]` prints the ranking with the top drivers.
- `python regress.py [--update]` runs the deterministic regression check (section 10).
- `python eval.py [--offline] [--judge] [--pause N]` runs the LLM evaluation (section 10).

---

## 5. The user interface (`templates/index.html`)

A single page served by Flask. It has no external libraries and calls the JSON API above.

### Header
Three pills show the mode (`Groq: <model>` or offline mode), the as-of date and the number of clients. Hover over the offline pill to see whether `.env` was found.

### Left panel: inputs
![alt text](image.png)
- **Client:** type a name or ID; the suggestions come from the 25 clients.
- **Trigger:** one of the five triggers, with a description and the tools it uses.
- **Rep context:** optional free text. It can make the planner add tools and set a focus.
- **Offline template writer (checkbox):** builds the briefing from a template with no Groq call. It is instant and free, with correct numbers but plain text. Leave it unticked for the real model-written briefing. It is ticked automatically when no key is configured.
- **Score quality with LLM judge (checkbox):** after the briefing is written, one extra small Groq call rates it from 1 to 5 on five criteria. It is ignored when the offline box is ticked. The free rubric score is shown either way.
- **Generate briefing:** runs the full pipeline.
- **Explore data (no LLM):** runs only the deterministic tools for the client and opens the Evidence tab.
- **Sample requests:** five one-click buttons that fill in client, trigger and context.
- **Admin:** *Rebuild database* re-runs ingest, and *Show eval report* opens the evaluation in the History tab.

### Right panel: tabs
![alt text](image-1.png)
1. **Briefing.** The rendered briefing. Citations appear as chips: blue for source rows, green for `calc:` values.
   - Click a source chip to see the database row in a pop-up.
   - Click a `calc:` chip to see the tool's output from this run.
   - Unverified lines are highlighted in yellow.
   - Buttons: download `briefing.md`, download `evidence.json`, copy markdown.
2. **Verification.** The final status (PASSED or ISSUES), numbers checked, first-draft violations, whether the model repaired them, and lines removed. It also shows the **Quality** block: rubric score with each check, and the judge scores when enabled. Below are tables of first-draft violations, remaining violations and removed lines.
3. **Evidence.** One expandable block per tool. Tables or lists are shown for usage trend, contract status, white-space, support, opportunities, meeting notes (full text), note conflicts (status, facts and the question) and data quality, with the tool's warnings. Each block also has a cite-ID list and the raw JSON.
4. **Plan & trace.** The planner mode, chosen tools and sections, focus and questions to resolve. Totals show time, tool calls, LLM calls, tokens and estimated cost. The step table lists each step with its type, model, time, tokens and cost.
5. **Data issues.** Everything the ingest step found while cleaning.
6. **Portfolio.** All clients ranked by renewal risk or by growth potential. Click a row to fill in the client and a suitable trigger (`at_risk` or `upsell`), then click Generate briefing. A button downloads the ranking as CSV.
7. **History & eval.** Saved runs you can reopen, and the evaluation report.

### Status line
Above the tabs, it shows the client and trigger, the verification result, the mode (`llm`, `offline-template` or `saved`), the run time, tokens, estimated cost and the output folder.

---

## 6. Data handling rules

| Situation | Behaviour |
|---|---|
| Duplicate rows or conflicting usage rows | Cleaned in `ingest.py`, logged in `data_issues`, shown in "Data gaps and confidence" |
| Missing usage month | Treated as unknown, never zero |
| Short history (fewer than 6 months) | Flagged, and trends may be marked `insufficient_data` |
| Pending unsigned contract | Reported, never treated as in force |
| Open opportunity past its close date | Flagged as overdue |
| Meeting note and data disagree | Flagged by `get_note_conflicts`; the writer raises it as a question for the rep |
| Meeting note older than 300 days | Not tested; listed as skipped |
| No notes or tickets for a client | The briefing says so |
| Writer number not found in evidence | Repair attempt, then the line is removed |
| Writer line has no citation | Kept and marked unverified |

---

## 7. Meeting-note conflicts

`get_note_conflicts` reads each bullet of each recent note, finds the claims in it with the phrase lists in `app/note_signals.json`, and checks them against the data. Every item has a status: `conflict`, `unconfirmed` or `consistent`. Conflict and unconfirmed items carry a ready-made question for the rep, built from tool values only.

| Claim type | Checked against |
|---|---|
| Usage up ("up massively", "growing", "record") | Usage trend of the named products, or of all held products if none is named. Declining is a conflict; growing is consistent; anything else is unconfirmed. |
| Steady usage | Usage trend (conflict if declining or growing) |
| Renewal agreed | CRM renewal opportunity (stage, amount versus current ARR, the percentage stated in the note), contract status and pending contracts |
| Positive sentiment | Tickets opened since the note (P1/P2 count, CSAT), for notes up to 120 days old |
| Downgrade signals (reduced scope, competitor trial, budget pressure) | CRM renewal amount versus ARR and usage of the named products; consistent when the data backs the note |

Example (Brenmoor): the note says streaming usage is "up massively", but the data shows STREAM down 22.6% against the same months last year. The same note says the renewal is "basically agreed", but the CRM opportunity is still at the Proposal stage and the contract does not auto-renew. Both become questions.

Edit the phrase lists, the 300-day age limit and the tolerances in `app/note_signals.json`; no code change is needed. The writer must raise every conflict and unconfirmed item (rule 11), and the rubric checks that it did.

---

## 8. Portfolio view

`app/portfolio.py` scores every client from 0 to 100 on two scales. Each score is a sum of weighted drivers, and the top three drivers are shown with their numbers. Weights and bands are in `app/scoring.json`.

**Renewal risk drivers:** no signed contract; passed notice deadline on a contract that does not auto-renew; notice deadline within 60 days; contract ending within 90 days without auto-renew; declining products; P1 tickets; CSAT drop of more than half a point or CSAT below 3; open P1/P2 tickets; ticket volume up 50 percent or more; renewal opportunity more than 10 percent below ARR; overdue opportunities; note conflicts; downgrade signals backed by data.

**Growth drivers:** growing products; utilisation of 85 percent or more; months over included volume; best white-space fit; open expansion opportunities; confirmed positive usage claims in notes; minus a penalty for declining products.

Bands: high at 50 or more, medium at 25 or more. The scores are explainable heuristics, not a validated model.

Use it from the Portfolio tab, from `python portfolio.py --by risk --top 10`, or from `GET /api/portfolio`.

---

## 9. Trace, cost and quality scoring

### Trace
`trace.json` holds one entry per step: `config` (planning), `tool` (time, source rows used, warnings), `template` or `llm` (writer, repair, judge: model, prompt and completion tokens, estimated cost), and `code` (verification). The totals give time, tool calls, LLM calls, tokens and cost. Cost uses the per-million-token prices in `app/prices.json`. These are estimates, so check Groq's pricing page.

### Rubric (always, free, deterministic)
Eight checks, weighted: required sections present and in order, confidence value stated in the gaps section, about one page (120 to 650 words), an actionable section exists, citation density, note conflicts raised, warnings surfaced, no unverified lines.

### LLM judge (optional)
Scores relevance, actionability, insight, honesty and clarity from 1 to 5, with a short comment on the biggest weakness. Enable it with the checkbox in the UI or `python eval.py --judge`. The judge does not check numbers; the verifier does.

---

## 10. Tests, regression and evaluation

### Unit tests: `python -m pytest -q tests`
28 tests covering name resolution, duplicate removal and logging, notice-deadline arithmetic, pending contracts, short history, missing months, usage values, white-space, support counts against raw SQL, overdue opportunities, meeting notes, note conflicts, configuration validity of every trigger, the new trigger, all 25 clients with all 5 triggers, portfolio ranking, rubric determinism, trace contents, cost calculation and verifier edge cases (fabricated numbers, uncited lines, unknown citations, unicode characters).

### Deterministic regression: `python regress.py`
Runs 10 cases offline and compares hashes of the evidence and the briefing, numbers checked, verification status and rubric score with `tests/golden/regression.json`. It exits with 1 on any difference. Run it after changing tools, triggers, ingest or the verifier, and use `--update` only after an intended change.

### LLM evaluation and prompt regression: `python eval.py`
Runs 9 cases across clients C001, C003, C009, C007, C004 and C002 and all five triggers. For each case it re-checks the saved briefing against the saved evidence, adds the rubric score, the optional judge score, tokens and cost, and writes `outputs/eval_report.md`. It appends a summary line, with a hash of the prompt files, to `outputs/eval_history.jsonl` and prints the change against the previous run. After editing a prompt, run it again and read the change column. Use `--pause 60` on Groq's free tier, which allows about 8,000 tokens per minute for `openai/gpt-oss-120b`.

### Results of the first Groq run (8 cases, before the second iteration)
The run used `openai/gpt-oss-120b` on C001 (at_risk, renewal), C003 (meeting_prep, renewal), C009 (upsell, at_risk), C007 (renewal) and C004 (upsell).

| Measure | Result |
|---|---|
| Numbers checked | 272 |
| Unsupported numbers left in final briefings | 0 |
| Cases with first-draft violations | 7 of 8 (34 violations in total) |
| Repaired by the model's repair step | 7 of 7 |
| Briefings with nothing removed or flagged | 4 of 8 |
| Lines removed after a failed repair | 5 |
| Uncited lines left, marked unverified | 4 |
| Typical cost per briefing | 4,495 tokens without repair; about 10,000 to 12,000 with repair; 12 to 35 seconds |

Findings: the model's first drafts regularly break the rules (rounded numbers, uncited headline lines, full-width brackets), and the verifier plus one repair attempt catch them. The weakest cases were C009 at_risk (11 first-draft violations) and C004 upsell (12). An earlier run exposed a verifier bug with non-breaking hyphens and full-width brackets, which is fixed by text normalisation. A separate problem was a narrative error (a usage rise described as a fall) that the verifier cannot catch; code-written per-product summaries reduce it. 

---

## 11. Extending the application

- **New trigger:** add an entry to `app/triggers.json` with `tools`, `sections` and `emphasis`. It then appears in the UI, CLI and evaluation.
- **New tool:** write a function in `app/tools.py` that returns the standard shape, register it in `TOOLS`, and add its name to a trigger. Add a renderer in `index.html` if you want a custom table in the Evidence tab.
- **New note claim phrases:** edit `app/note_signals.json`.
- **Different score weights:** edit `app/scoring.json`.
- **Different model or prices:** set `GROQ_MODEL` in `.env`; edit `app/prices.json`.
- **Different as-of date:** set `AS_OF` in `.env`.

---

## 12. Known limitations

- The verifier proves that a number, date or citation exists in the evidence. It cannot prove the sentence around it is correct or attached to the right claim. Code-written summaries reduce this risk but do not remove it.
- Note-conflict detection uses phrase lists, so a claim worded in an unlisted way is not tested. Sentiment is checked only for notes up to 120 days old.
- Fuzzy client matching is simple (token overlap and string similarity).
- The 10% trend threshold, the 3-month comparison window, the white-space score weights and the portfolio weights are heuristics.
- The LLM judge is itself a model and can be inconsistent; treat it as a second opinion next to the rubric.
- Meeting notes are free text. The model interprets them, and they may be outdated or subjective.
- The offline writer is a template: accurate, but less readable than the LLM version.
- Cost figures are estimates from configured prices. There is no authentication and no deployment configuration.

---

## 13. Production next steps

- Replace SQLite and the in-process pipeline with a managed database, a job queue and caching of tool results per client and day.
- Move secrets to a secret manager, add authentication and per-rep access control, and keep an audit log of every briefing and its evidence.
- Add structured monitoring: verification failure rate, repair rate, latency, token cost and judge scores per prompt version, with alerts on regressions.
- Run `regress.py` and `eval.py` in continuous integration, and block prompt changes that increase unsupported numbers.
- Replace phrase lists for note claims with a reviewed extraction step, and add human feedback ("this was wrong") that feeds the golden cases.
- Validate the portfolio weights against real renewal outcomes, and add a calibration report.
- Use a paid model tier or a self-hosted model to remove rate-limit waits, and stream the briefing to the page.
- Add scheduled refresh of the data extract, data-contract tests on the incoming exports, and an alert when duplicates or missing months rise.

---

## 14. How I built it

I designed and built this project myself in small, tested steps. I drew the architecture on paper first, then went through the data on my own and decided which structured files (database tables, configuration files and prompts) would be useful. After that I implemented everything step by step. For routine parts I started from boilerplate code and adapted it, and I used an AI coding assistant for testing support, treating it as a fast pair programmer. The design decisions and the final code are mine.

1. **Architecture first.** I sketched the flow before writing code: resolve the client, plan, run deterministic tools, write, verify, repair, save. The rule that drove the design is that numbers come from code and the model only plans and writes.
2. **Data first.** I went through the starter data myself before writing any analysis and found the duplicate contract, the duplicate ticket, the conflicting usage row, the pending contract and the missing notes. I put the cleaning in `ingest.py` with a `data_issues` log so every fix is visible.
3. **Useful structured files.** I decided which files the system needs and kept behaviour in configuration rather than code: `triggers.json` for triggers, `note_signals.json` for note claims, `scoring.json` for portfolio weights, `prices.json` for cost, and the prompts in `prompts/`.
4. **Tools before the model.** Each analysis is a deterministic function with a fixed output shape and source-row IDs. Tests check known values against raw SQL.
5. **Writer and verifier as separate jobs.** The model writes; code checks every number, date and citation. I decided what happens on failure (one repair attempt, then remove unsupported lines and flag uncited ones) because a wrong figure can mislead a rep, while an uncited line is only unproven.
6. **Boilerplate, then adaptation.** I used boilerplate for the Flask server, the SQLite helper, the Groq client and the test setup, and then adapted it to this project's rules and data.
7. **A test loop driven by real failures.** Running against Groq showed problems that offline tests could not: non-breaking hyphens and full-width brackets that hid valid dates and citations, rounded numbers, uncited headline lines, a retired model name, rate limits, and a Windows encoding error. Each became a code fix, a prompt rule or a test.
8. **Evaluation and regression.** `eval.py` re-checks saved briefings and compares each run with the previous one; `regress.py` pins the deterministic parts with a golden file.
9. **Stretch goals last.** I added the UI, note-vs-data conflicts, the portfolio view, cost tracking, quality scoring and a configuration-only trigger once the core was stable.

The AI assistant helped most with testing support, repetitive edits and checking my work. I made the decisions on the verification policy, the data-quality rules, and which failures were real defects and which were acceptable limitations.

