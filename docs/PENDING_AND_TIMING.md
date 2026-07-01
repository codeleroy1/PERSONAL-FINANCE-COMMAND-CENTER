# Pending transactions & the timing lag

The single most common way a finance dashboard misleads you: it shows **as‑reported** balances as if they were **live**. They aren't. Every source trails real life, and money you've already spent can be invisible for hours or days. This document is how Finance Command Center handles that gap honestly.

---

## Why balances lag

| Moment | What's true | What your sources show |
|---|---|---|
| You tap your card at lunch | −$14 happened | Nothing yet |
| That night | −$14 is real | Card app: "pending". YNAB: unentered or **uncleared**. Aggregator: not synced |
| 1–3 days later | −$14 settles | Everything finally agrees |

So on any given refresh, some transactions are **in flight** — spent but not yet in the balance the dashboard reads. If you ignore them, you'll think you have more room than you do.

## The `pending` concept

The canonical ledger carries a fourth table alongside Accounts / Transactions / Targets:

```jsonc
Pending = { date, payee, amount /* neg = outflow */, account_id, expected_post, note? }
```

A pending item is anything **spent but not yet reflected** in the source you treat as the balance of record. Great signals for "this is pending":

- **YNAB:** transactions marked **uncleared** (YNAB literally distinguishes cleared / uncleared / reconciled — uncleared ≈ pending).
- **Card/bank apps:** the "Pending" section.
- **You:** a receipt in your pocket that hasn't shown up anywhere yet — log it manually so it isn't lost.

## Reported vs. projected

The dashboard shows **both**, side by side, and never blends them silently:

- **Reported** — exactly what the source says right now. Use this to reconcile against statements.
- **Projected** — reported **± pending**. Use this to decide what you can actually spend or pay today.

```
Checking reported   $2,412.55
  − pending outflows   $101.14   (RideCo, Dine Downtown, Streamflix — uncleared)
Checking projected  ~$2,311.41
```

For credit cards it runs the other way: pending charges **increase** the projected balance, so a card that looks fine on reported utilization may be tighter once pending posts.

## Retention across refreshes (the important part)

Because the dashboard is regenerated on a cadence, pending items must **survive between refreshes** and then **retire cleanly**:

1. **Carry forward.** On each new refresh, re‑include still‑unposted pending items from last time.
2. **Match, don't duplicate.** When a pending item finally appears in the source (cleared in YNAB, posted on a statement), **match** it to the pending entry and **drop the pending copy** — do not let it count twice.
3. **Age out.** If something's been pending far longer than expected (e.g., a hold that fell off), flag it for you to confirm rather than silently deleting.

This is the same discipline as YNAB's "match the imported transaction" step — the pipeline just makes it explicit so the projected numbers stay trustworthy.

## What the dashboard renders

- A **⏳ Pending callout** listing in‑flight items and the total.
- **Reported vs projected** cells for cash and total debt.
- A line in the **disclaimer footer** reminding you that reported balances lag and to confirm live before paying.

## Disclaimer (also shown in‑product)

![Disclaimer footer](../assets/dashboard_disclaimer.png)

> Balances are **as‑reported** and trail reality by hours‑to‑days. Pending/uncleared transactions may not be reflected. "Projected" folds pending in; "reported" doesn't. **Confirm the live balance in your bank/card app before making any payment.** This is a planning snapshot, not a live account, and not financial advice.
