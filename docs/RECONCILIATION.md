# Reconciliation — one truth per fact

Multiple sources will describe the same account. A budgeting app, an aggregator, and a statement might each report a "Capital card" balance, and they'll rarely match to the penny (pending charges, sync lag, statement‑vs‑current timing). Reconciliation decides **which source owns which fact**, de‑duplicates overlaps, and makes disagreements **visible** instead of averaging them into a wrong number.

---

## Precedence table

| Fact | Winner | Why |
|---|---|---|
| Today's working **balance** & spend | Budgeting platform (YNAB / Rocket / Copilot / Monarch) | Closest to live, categorized activity |
| Multi‑account **snapshot** / net worth | Aggregator (Truthifi / Empower) | Sees every linked institution at once |
| **APR** | Statement (then card‑app screenshot) | The only authoritative rate source |
| **Due date** & **minimum payment** | Statement | Contractual, per cycle |
| **Statement balance** | Statement | Reconcile the ledger to this, not to current |
| **Credit limit** | Statement / card app | Often absent from budgeting APIs |
| Budget **targets** / category tree | Budgeting platform | It owns the structure |
| **Historical trend** | CSV exports | Longest clean history |

If a higher‑precedence source is missing for a given fact, fall to the next available one and tag the value `source: <fallback>`.

---

## De‑duplication

The same transaction can appear in two feeds (e.g., aggregator + budgeting app). Treat rows as duplicates when **date + absolute amount + normalized payee** match within a small window (±1 day for post/settle lag). Keep the higher‑precedence copy; drop the rest.

---

## Drift flags (never average)

When two sources disagree beyond a rounding margin on the same fact, **do not average**. Emit a drift flag the dashboard can show, e.g.:

```
⚠ DRIFT — Capital card balance: budgeting app $5,203.11 vs aggregator $5,190.44
          (Δ $12.67, likely pending). Using budgeting app; verify at next sync.
```

Drift is *information*, not an error to hide — pending charges, missed syncs, and statement timing all show up here first.

---

## Statement vs current balance

A classic source of phantom adjustments: forcing the ledger to a card's **current** balance when the **statement** balance is what's due. Rule: **reconcile to the statement balance**; the gap to current is just pending activity and closes on its own. This keeps the budgeting app honest and avoids fake reconciliation entries.

---

## Worked example (mock)

Three routes report the "Apex Platinum" card:

| Source | Balance | APR | Due | Min |
|---|---|---|---|---|
| Budgeting app (MCP) | $5,203.11 | — | — | — |
| Aggregator | $5,190.44 | — | — | — |
| Statement (ZIP‑PDF) | $5,180.00 (stmt) | 28.99% | 13th | $150 |

**Reconciled account:** balance `$5,203.11` (budgeting app), statement balance `$5,180.00`, APR `28.99%` (statement), due `13th`, min `$150`, plus a **drift flag** on the $12.67 budgeting‑vs‑aggregator gap.
