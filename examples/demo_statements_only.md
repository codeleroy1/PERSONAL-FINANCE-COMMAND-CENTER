# Demo — statements + screenshots only (no budgeting app)

**Persona:** Rosa Delgado · **Sources:** **two bank/card statements** (one is a ZIP‑disguised PDF) + **one screenshot** of a store‑card app · **Twist:** Rosa uses **no budgeting app at all** — the entire ledger is built from statements and OCR/vision.

> All data is **mock**. This is the universal fallback: it works with **zero** connected apps.

---

## 0 · What you send

```text
I don't use any budgeting app. Here are two statements and a screenshot of my store card. Build my dashboard.
```

## 1 · Ingest — cracking the files

- **Statement A** downloads as `statement.pdf` but is a **ZIP archive** of page images + OCR text. `scripts/read_statement_zip.py` extracts **APR, due date, minimum, statement balance, credit limit** from the text pages.
- **Statement B** is a real PDF — text extracted directly.
- **Store‑card screenshot** — read with **vision**: balance $612, limit $1,000, APR 26.99%, due the 18th.

```jsonc
// read_statement_zip.py output (Statement A, mock)
{ "kind":"zip-pdf", "fields":{
    "apr_pct":22.99, "due_date":"Jul 15, 2026",
    "minimum":45.00, "statement_balance":1780.00, "credit_limit":2500 } }
```

## 2 · Build the canonical ledger from statements

No transactions feed exists, so **spend analysis is limited** — but balances, limits, APRs, due dates, and minimums are all present, which is enough for the debt engine:

```jsonc
{ "id":"cardA", "name":"Bank Card (••4021)", "type":"credit",
  "balance":-1780.00, "limit":2500, "apr":22.99, "due_day":15, "min_payment":45 }
{ "id":"store", "name":"Store Card (••8890)", "type":"credit",
  "balance":-612.00, "limit":1000, "apr":26.99, "due_day":18, "min_payment":25 }
```

## 3 · What's distinctive in the output

- Full **debt‑priority, utilization, interest burn, and payoff scenarios** — all derivable from statements alone.
- **No category budget or write‑back** (nothing to write to); §⑦ becomes *suggested* caps you track manually.
- A prompt to **add a CSV or connect an app** later to unlock spend trends and automatic pending detection.

## 4 · Takeaway

This is the **zero‑app OCR/vision** archetype. It proves the pipeline degrades gracefully: even with just PDFs and a screenshot, you get a real debt‑payoff Command Center. See [`docs/DATA_SOURCES.md`](../docs/DATA_SOURCES.md) for the statement/vision details.
