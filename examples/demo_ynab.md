# Demo — end‑to‑end with YNAB

A concrete walkthrough of the whole pipeline using **YNAB** as the source: the prompt you send, the tool calls the engine makes, the raw responses it gets back, how those normalize into the canonical ledger (including **pending** via YNAB's *uncleared* status), and the dashboard that comes out.

> All data below is **mock** (persona "Alex Morgan"). Real YNAB responses have the same shape.

---

## 0 · What you send

```text
Generate July's Command Center from my YNAB budget.
Pay is semi‑monthly (6th & 21st; weekend → Friday before, Monday → Friday/Saturday before).
Caps: Eating Out ≤ $400, Ride Shares ≤ $150.
```

The engine (running `prompts/SYSTEM_PROMPT.md`) recognizes YNAB is connected and begins ingestion.

---

## 1 · Ingest — the calls it makes

| Step | YNAB tool | Why |
|---|---|---|
| balances & limits | `get_budget` | accounts + on‑budget balances (credit = negative) |
| category tree | `list_categories` | resolve category **IDs → names**, read targets |
| recent activity | `list_category_transactions` / `list_transactions` | spend + **cleared/uncleared** status |

### Raw `get_budget` (excerpt, mock)

```jsonc
{
  "accounts_by_type": {
    "checking": [{ "name": "Everyday Checking (••1234)", "balance": "$2,412.55" }],
    "savings":  [{ "name": "Savings (••5678)",           "balance": "$0.00" }],
    "creditCard": [
      { "name": "Apex Platinum (••7250)",  "balance": "-$5,203.11" },
      { "name": "Cobalt Flex (••9971)",    "balance": "-$3,110.00" },
      { "name": "Meridian CU (••4762)",    "balance": "-$1,850.40" },
      { "name": "Zephyr 0% (••0708)",      "balance": "-$2,385.00" }
    ]
  }
}
```

> YNAB often doesn't expose **credit limits or APRs** — those get enriched from a statement or a card‑app screenshot (see the [statement adapter](../prompts/adapters/README.md)). Here: Apex $6,000/28.99%, Cobalt $3,300/27.24%, Meridian $2,000/8.99%, Zephyr $2,300/0% until 2027‑01‑07.

### Raw transactions (excerpt, mock) — note `cleared`

```jsonc
[
  { "date": "2026-06-30", "payee_name": "Corner Market",  "amount": -42180, "category_name": "Groceries",   "cleared": "cleared" },
  { "date": "2026-07-01", "payee_name": "RideCo",         "amount": -23400, "category_name": "Ride Shares", "cleared": "uncleared" },
  { "date": "2026-06-30", "payee_name": "Dine Downtown",  "amount": -61750, "category_name": "Eating Out",  "cleared": "uncleared" },
  { "date": "2026-07-01", "payee_name": "Streamflix",     "amount": -15990, "category_name": "Subscriptions","cleared": "uncleared" }
]
```

> YNAB amounts are **milliunits** (`-42180` = −$42.18). And **`cleared: "uncleared"` is YNAB's built‑in pending signal** — that's the hook the pipeline uses.

---

## 2 · Normalize → canonical ledger

Milliunits ÷ 1000, IDs resolved, transfers excluded from spend, and **uncleared → `pending`**:

```jsonc
// Accounts (enriched with limit/APR from statement)
{ "id":"apex", "name":"Apex Platinum (••7250)", "type":"credit",
  "balance":-5203.11, "limit":6000, "apr":28.99, "due_day":13, "min_payment":150 }

// Transactions (cleared only)
{ "date":"2026-06-30", "payee":"Corner Market", "amount":-42.18,
  "category":"Groceries", "account_id":"chk", "source":"ynab", "status":"cleared" }

// Pending (from uncleared) — retained across refreshes, matched & dropped when it posts
{ "date":"2026-07-01", "payee":"RideCo",   "amount":-23.40, "account_id":"apex",   "expected_post":"2026-07-02" }
{ "date":"2026-06-30", "payee":"Dine Downtown","amount":-61.75, "account_id":"cobalt","expected_post":"2026-07-02" }
{ "date":"2026-07-01", "payee":"Streamflix","amount":-15.99, "account_id":"cobalt","expected_post":"2026-07-03" }
```

Full example: [`mock_ledger.json`](mock_ledger.json).

---

## 3 · Reconcile & derive

- **Precedence:** YNAB owns today's balance/spend; the statement owns APR/due/minimum; the aggregator (if present) owns the cross‑account snapshot. (An aggregator/YNAB gap on Apex of $12.67 → **drift flag**, YNAB kept.)
- **Pending:** ~$101.14 in flight →
  - Checking **reported** $2,412.55 → **projected** ~$2,311.41
  - Total debt **reported** $12,548.51 → **projected** ~$12,649.65
- **Derived:** overall utilization 92%, Zephyr **over limit**, avalanche order Apex → Cobalt → Meridian → Zephyr, pay dates **Fri Jul 3** (6th = Mon → Fri before) & **Tue Jul 21**.

---

## 4 · Output

A single self‑contained HTML dashboard — **[`sample_dashboard.html`](sample_dashboard.html)** — with the ⏳ pending callout, reported‑vs‑projected cells, the check‑by‑check plan across the two pay dates, and the disclaimer footer.

![Dashboard hero](../assets/dashboard_hero.png)
![Pending callout](../assets/dashboard_pending.png)

---

## 5 · Optional write‑back

With your go‑ahead, the engine writes the **§⑦ budget targets** back to YNAB via `update_category` (`budget_id`, `category_id`, `month=2026-07-01`, `budgeted` float). It never moves money or pays a bill — those stay your call.

---

## Why YNAB is a clean fit for this pipeline

- **Uncleared status** gives pending for free — no guessing what's in flight.
- **Category targets** make the write‑back loop meaningful (the dashboard proposes, YNAB stores).
- **Milliunits + explicit account types** are trivial to normalize.

The exact same flow works with Rocket Money / Copilot / Monarch CSVs or a folder of statements — see [`prompts/adapters/README.md`](../prompts/adapters/README.md).
