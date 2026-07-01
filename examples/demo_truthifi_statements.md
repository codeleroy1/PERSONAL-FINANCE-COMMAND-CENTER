# Demo — Truthifi aggregator + statements (net‑worth household view)

**Persona:** the Okafor household (Dana & Sam) · **Sources:** **Truthifi (MCP)** for the cross‑account snapshot + **two statements** for rate detail · **Twist:** the focus is **net worth and holdings**, not paycheck micro‑budgeting — and the aggregator's balances get *reconciled* against a statement.

> All data is **mock**. Truthifi connects via MCP; statements are the ZIP‑PDF/PDF files.

---

## 0 · What you send

```text
Use my Truthifi accounts plus these two statements. I want a net‑worth + debt view for the household.
```

## 1 · Ingest — aggregator snapshot + statement rate detail

Truthifi (MCP) returns the **multi‑account snapshot** — checking, savings, a brokerage, a mortgage, and one card:

```jsonc
// Truthifi get_accounts (excerpt, mock)
[
  { "name":"Joint Checking",  "type":"checking",   "balance": 6120.00 },
  { "name":"Brokerage",       "type":"investment", "balance": 48250.00 },
  { "name":"Mortgage",        "type":"loan",        "balance": -284100.00 },
  { "name":"Rewards Visa",    "type":"credit",      "balance": -4310.00 }
]
```

Truthifi also gives **holdings/composition**; the **statement** supplies the Visa's APR (24.24%), due date, and minimum — which Truthifi doesn't.

## 2 · Reconcile — snapshot vs statement

The aggregator showed the Visa at **$4,310** while the statement's balance was **$4,268** (pending charges). Per the precedence table, the **statement** owns APR/due/min; the **aggregator** owns the cross‑account snapshot; the ~$42 gap is a **drift flag** (pending). See [`docs/RECONCILIATION.md`](../docs/RECONCILIATION.md).

## 3 · What's distinctive in the output

- A **net‑worth** hero (assets − liabilities) and a **composition** note from holdings — this run leads with balance‑sheet, not paychecks.
- Debt strategy still runs (avalanche on the one card), but the mortgage is **information, not a target** (long‑horizon, low‑rate).
- No category write‑back (no budgeting app connected) — targets are advisory.

## 4 · Takeaway

The **aggregator + statements** archetype is for the **net‑worth / household** view: Truthifi paints the whole balance sheet fast, statements sharpen the revolving‑debt detail, and reconciliation keeps the two honest.
