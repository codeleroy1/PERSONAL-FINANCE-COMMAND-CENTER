# Demo — variable / irregular income (freelance + gig)

**Persona:** Devon Cross — freelance designer + weekend DJ · **Sources:** **YNAB (MCP)** + a **Copilot CSV** for the gig account · **Twist:** income is **irregular** — no fixed paycheck, deposits land unpredictably and vary 2–3× month to month. This scenario shows **floor‑based budgeting**, **percent‑to‑debt**, a **surplus sweep**, and an **income‑growth target**.

> All data is **mock**. This is the archetype for anyone whose pay isn't a steady salary: freelancers, contractors, commission, tips, gig, creators.

---

## 0 · What you send

```text
My income is irregular — freelance invoices + DJ gigs. Build my Command Center around that.
Trailing deposits: Apr $5,900, May $3,200, Jun $7,450. I want to keep improving; help me set an income target.
```

## 1 · The problem with variable income

Fixed‑paycheck logic breaks here — there's no "6th & 21st." Budgeting to your **best** month overspends; budgeting to your **average** still busts in a lean month. The fix is to budget to a **floor** and treat everything above it as **surplus to deploy**.

## 2 · How the engine models it

- **Income floor** — a conservative baseline from your trailing months. Here: min of last 3 = **$3,200**; the engine uses a slightly padded **$3,000 floor** to be safe.
- **Percent‑to‑debt bands** instead of fixed dollars — because you can't promise a fixed payment:

  | When a deposit lands | Essentials | Debt (Priority 1) | Buffer/taxes |
  |---|---|---|---|
  | up to the floor ($3,000) | fund fixed bills first | minimums only | set aside taxes (~25–30%) |
  | surplus above the floor | — | **60%** | **40%** (income smoothing + taxes) |

- **Income‑smoothing buffer** — surplus months top up a buffer that covers lean months, so the plan survives a $3,200 month without missing minimums.
- **Confirmed vs projected income calendar** — deposits are shown as **confirmed** (already landed) or **projected** (invoiced/booked but not paid), never counted as spendable until they clear (ties into [pending](../docs/PENDING_AND_TIMING.md)).
- **Taxes** — because no employer withholds, a fixed % of every deposit is reserved. This is called out explicitly so it isn't mistaken for spendable cash.

## 3 · Income‑growth target (the highest‑leverage move)

Devon asked to "keep improving," so the dashboard adds an **income‑target panel** modeling what a higher floor does. Cutting spend has a floor; **income doesn't** — that's why raising it is the strongest accelerator:

- **Raise the floor $3,000 → $4,000** (one recurring retainer client, or a DJ rate bump): with 60% of surplus to debt, payoff moves up ~**2 months** and utilization crosses the next score band ~**1 cycle** sooner.
- **Convert one‑off → recurring**: a single $1,200 gig is nice; a **$600/mo retainer** is transformative — it *raises the floor itself*, shrinking the risky "lean month" tail.
- **Why it compounds**: more income → faster utilization drop → better score → cheaper credit and higher limits → lower utilization again. Spending cuts save linearly; income gains compound.

See [`docs/INCOME_GROWTH.md`](../docs/INCOME_GROWTH.md) for the full reasoning and the spend‑cut‑vs‑income‑raise comparison.

## 4 · What's distinctive in the output

- The **income summary (§⑤)** shows a **floor + trailing average + confirmed/projected calendar**, not fixed pay dates.
- The **check‑by‑check plan (§④)** becomes a **per‑deposit rule** ("when a deposit lands, do this"), with percent bands instead of fixed line items.
- An **income‑target panel** in fast‑tracking (§⑧) quantifies the benefit of raising the floor.
- A visible **tax reserve** and **income‑smoothing buffer** so a lean month doesn't break the plan.

## 5 · Takeaway

Variable income isn't a limitation — it just needs **floor budgeting + percent bands + a buffer**, plus an explicit **income‑growth target** because for irregular earners, *lifting the floor* is usually worth more than any spending cut.
