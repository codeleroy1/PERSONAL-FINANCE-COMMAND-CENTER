# Architecture

Finance Command Center is a **six‑layer pipeline** where a large language model plays three of the roles a data team normally staffs: the **ETL engineer** (ingestion), the **analyst** (reconciliation), and the **strategist** (intelligence). The remaining layers — canonical modeling and presentation — are fixed contracts the LLM fills.

```
┌─────────────────────────────────────────────────────────────────────────┐
│ ① SOURCES (any subset)                                                    │
│   YNAB · Truthifi · Rocket Money · Copilot · Monarch · Empower            │
│   bank/card statements (PDF · ZIP‑PDF · image) · app screenshots (PNG)    │
└───────────────┬───────────────────────────────────────────────────────────┘
                │  raw, inconsistent
                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ ② INGESTION — LLM as ETL                                                  │
│   vendor adapters (normalize)   ZIP‑PDF cracker   CSV encoding fix   OCR  │
└───────────────┬───────────────────────────────────────────────────────────┘
                │  normalized rows (+ per‑field source tag)
                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ ③ CANONICAL LEDGER                                                        │
│   Accounts { balance, limit, apr, due_day, min }                          │
│   Transactions { date, payee, amount, category }                          │
│   Targets { category, amount, period }                                    │
│   Pending { spent-but-not-yet-reflected — retained across refreshes }     │
└───────────────┬───────────────────────────────────────────────────────────┘
                │  one shape
                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ ④ RECONCILIATION — LLM as analyst                                         │
│   source‑of‑truth precedence · cross‑source dedup · drift flags           │
└───────────────┬───────────────────────────────────────────────────────────┘
                │  one truth per fact
                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ ⑤ INTELLIGENCE — LLM as strategist                                        │
│   utilization · interest burn · modified avalanche · pay‑cadence alloc    │
│   payoff scenarios · credit‑score‑impact timeline                         │
└───────────────┬───────────────────────────────────────────────────────────┘
                │  decisions + numbers
                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ ⑥ OUTPUT                                                                  │
│   single‑file HTML dashboard  ·  optional budget‑target write‑back        │
└─────────────────────────────────────────────────────────────────────────┘
```

## Data‑flow contract

| Stage | Input | Output | Owner |
|---|---|---|---|
| Ingest | native vendor export/API/image | canonical rows + `source` tag | LLM + `scripts/` |
| Model | canonical rows | `Accounts` / `Transactions` / `Targets` | fixed schema |
| Reconcile | multi‑source facts | single value per fact + drift flags | LLM (precedence table) |
| Derive | reconciled ledger | utilization, interest, avalanche order, pay dates | deterministic formulas |
| Strategize | derived metrics + cadence | check‑by‑check plan, scenarios, timeline | LLM |
| Render | plan + template | `sample_dashboard.html` | fixed template |
| Write‑back | `Targets` | updated budget (opt‑in) | LLM via platform API |

## Design principles

- **The AI is the integration layer.** New vendor = a paragraph, not a parser. Falls back to OCR when there's no API.
- **Explicit reconciliation.** Precedence and drift flags are documented, so source disagreements are visible, not averaged away.
- **Deterministic money math.** Utilization, interest, and allocation are formulas; the model orchestrates rather than freehands arithmetic.
- **Reproducible output.** Regenerated from a template every cycle; the scorecard rolls forward.
- **Human‑in‑the‑loop for money movement.** The system proposes; the person executes payments/transfers.
