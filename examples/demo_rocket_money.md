# Demo — Rocket Money (CSV export, subscription cleanup)

**Persona:** Priya Nair · **Sources:** a single **Rocket Money CSV export** · **Twist:** no public API, and the killer feature is *recurring/subscription detection* — so this run is a subscription‑cut scenario.

> All data is **mock**. Rocket Money exports transactions from the web app → *Settings → Export*.

---

## 0 · What you send

```text
Here's my Rocket Money export. Build my Command Center and find subscriptions I can cut.
Pay is monthly on the 1st. Cap Eating Out at $250.
```

## 1 · Ingest — the CSV quirks

Rocket Money has **no API**, so everything comes from the CSV. Run it through the normalizer first (`scripts/normalize_csv.py`) — it auto‑detects the vendor and maps the columns:

```
# raw Rocket Money header (mock)
Date, Name, Amount, Category, Account Name

2026-06-28, Streamflix,        -15.99, Entertainment, Everyday Checking
2026-06-27, CloudStore 200GB,   -2.99, Software,       Rewards Card
2026-06-26, GymPass Premium,   -49.00, Health,         Rewards Card
2026-06-25, Meal Kit Co,       -71.94, Food,           Rewards Card
2026-06-01, Employer,         3120.00, Income,         Everyday Checking
```

`Name → payee`, `Amount` already signed (negative = spend), `Account Name → account`. The engine tags **recurring** items (Rocket's strength) into the **subscriptions** view.

## 2 · What's distinctive in the output

- A **subscription roll‑up**: 9 recurring charges = **$214/mo**. Three flagged as cut candidates (unused GymPass, duplicate cloud storage, a trial that converted) = **$68/mo freed** → routed straight to the highest‑APR card.
- **No write‑back** (Rocket has no API) — the §⑦ budget targets are presented for you to enter in Rocket manually.
- Balances come from the CSV's most‑recent per‑account rows; APR/limits are **assumed** (marked `assumed:`) unless you add a statement or screenshot.

## 3 · Takeaway

Rocket Money is the **CSV‑only, subscription‑heavy** archetype: the pipeline leans on Rocket's recurring detection and skips write‑back. Add one card **statement** to upgrade the assumed APRs to real ones. See the [statement adapter](../prompts/adapters/README.md).
