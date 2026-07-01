# Demo — Copilot Money (CSV export, invest‑while‑paying‑down)

**Persona:** Marcus Bell · **Sources:** a **Copilot Money CSV** + one card **screenshot** · **Twist:** clean modern data, but Copilot's **sign convention** needs normalizing, and Marcus is investing *alongside* a small debt — so the strategy balances both.

> All data is **mock**. Copilot exports from the app → *Account → Export Transactions*.

---

## 0 · What you send

```text
Here's my Copilot export and a screenshot of my card. Build my Command Center.
Pay is biweekly (anchor: last deposit was Jun 26). Keep investing $400/mo; the rest to debt.
```

## 1 · Ingest — normalize the sign convention

```
# raw Copilot header (mock)
date, name, amount, category, account

2026-06-30, Whole Foods,   -88.40, Groceries,   Checking
2026-06-29, Brokerage ACH, -400.00, Transfers,  Checking      # investing contribution
2026-06-26, Employer,      2985.00, Income,      Checking
```

The normalizer maps `name → payee` and keeps `amount` as‑is, but **flags `Transfers`** so the $400 brokerage ACH is treated as **investing**, not spend, and not debt paydown. The card **screenshot** supplies the balance/limit/APR Copilot doesn't export (read via vision).

## 2 · Biweekly cadence from an anchor

No fixed calendar day — Copilot users are usually **biweekly**. Given the anchor (last deposit Jun 26), the engine projects **Jul 10 & Jul 24**, and notes the occasional **3‑paycheck month** that biweekly creates (a natural debt‑crush window).

## 3 · What's distinctive in the output

- A **split allocation**: the plan protects the $400/mo investing contribution *and* routes surplus to the single card. It shows the trade‑off explicitly (§⑧) — *"pausing investing for 2 months clears the card ~6 weeks sooner; keeping it costs ~$40 interest."*
- **Investment context** from the screenshot/aggregator appears in net‑worth, but day‑to‑day spend still comes from Copilot.

## 4 · Takeaway

Copilot is the **clean‑CSV + invest‑alongside** archetype. The signature work is **sign/transfer normalization** and **honoring a competing goal** (investing) instead of forcing everything to debt. See [`docs/RECONCILIATION.md`](../docs/RECONCILIATION.md) for how the screenshot's APR wins over any assumed value.
