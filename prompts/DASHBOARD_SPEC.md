# DASHBOARD SPEC — the 11‑section output contract

The generated dashboard is a **single self‑contained HTML file**. It renders on a light background, uses tabular numbers, and keeps a consistent visual language across regenerations. Every section below is required; omit a section only if the underlying data source is entirely absent (and say so inline).

> Design tokens (colors, type scale, component classes) live in `templates/dashboard_template.html`. Reuse them; don't invent a new theme each month.

---

## Global elements

- **Title + subtitle:** `💰 {Name} — {Month Year} Finance Command Center` / a one‑line provenance string listing the active data sources and the generation date.
- **Delta chips:** small `▲/▼` badges showing month‑over‑month change. Green = good direction (debt ▼, savings ▲), red = bad. Direction is judged by *goal*, not raw sign.

---

## ① At‑a‑glance hero

Four large cells: **Total debt**, **This month's debt target**, **Overall utilization**, **Income this month** — each with a MoM delta chip and a one‑line sub‑caption.

## ② Current state

Cash (checking), savings, total revolving debt, and **monthly interest burn**. Delta chips where a prior month exists. A short honesty note if debt grew.

**Reported vs projected + pending.** Show both a **reported** figure (source as‑is) and a **projected** figure (reported ± pending) for cash and total debt. Directly above or below, render a **⏳ Pending callout** listing spent‑but‑unposted items (e.g., YNAB uncleared) and the total in flight. Never blend reported and projected silently.

## ③ Debt priority

One card per credit line, ranked by the **modified‑avalanche** order (highest APR first; 0%‑promo forced to minimum‑only). Each card shows balance, APR, utilization bar, due date, monthly interest, and the one‑line strategy. Any **over‑limit** card is flagged red.

## ④ Anticipated statement balances

Per card: projected statement balance, interest add, notable subscriptions landing on it, minimum due, and due date. This is the "what will actually post" view.

## ⑤ Check‑by‑check plan

One panel **per pay date** in the month. Each panel: starting cash, out‑of‑checking line items (rent, bills, minimums, living), on‑card items, savings transfer, and the **extra‑to‑debt** figure. End with the resulting Priority‑1 balance.

## ⑥ Income summary

The **pay‑rule box** (semi‑monthly/biweekly + weekend/Monday shift rules), per‑paycheck net, monthly net, annual, side‑income line, and a **paycheck calendar** with the resolved dates for the month.

**Variable‑income mode.** If income is irregular (freelance, gig, commission, tips), replace fixed pay dates with an **income floor**, a **trailing average**, and a **confirmed vs projected** deposit calendar. Show the **tax reserve** and **income‑smoothing buffer**; §⑤ becomes a per‑deposit rule with percentage bands rather than fixed line items.

## ⑦ Strategy — modified avalanche + scenarios

Left: why each card sits where it does in the order. Right: **three payoff scenarios** (minimums / steady / stretch), each with a rough debt‑free date and required discipline.

## ⑧ Fast‑tracking + credit‑score timeline

Left: **accelerators the user controls** (side income, subscription cuts, spend caps, bonuses) **plus an income‑target panel** — quantify what a concrete +$X/month (raise, retainer, rate increase, or a higher variable‑income *floor*) does to the payoff timeline and utilization band, and note why income compounds where spending cuts stay linear (`docs/INCOME_GROWTH.md`). Right: a **utilization → score** timeline (Now → +1 cycle → +N cycles), tied to milestones (over‑limit cured, cards cleared).

## ⑨ Budget targets

A full category table: 3‑month average, this‑month target, type (fixed/cap/target/savings), which check funds it, and a setup instruction. Hard‑cap the known leak categories. Ends with **Total assigned = income** (Ready‑to‑Assign = 0). This table is the write‑back payload.

## ⑩ Payday cadence — the monthly rhythm

The recurring ritual: the payday routine (per check), a weekly cap‑check habit, a mid‑month due‑date sweep, and the month‑end **close + regenerate** step. Include a horizontal **rhythm strip** of the month's key dates.

## ⑪ Accountability scorecard + active tracking

- **Scorecard:** a MoM table — metric, last month, now, target, result pill, owner note — plus an explicit "did last month's plan execute? yes/no + root cause."
- **Active tracking:** a tappable **confirm / watch** list for things that must be verified or monitored (autopays fired, over‑limit cured, subscription moves, disputes/chargebacks, side‑income pipeline, promo‑APR expiry deadline). Each item carries a status pill: `Confirm` · `Track` · `Watch` · `Scheduled` · `Done`.

---

## Footer — required disclaimers

Every dashboard ends with a footer block covering: **snapshot not live** (with the `as of` timestamp), **balances lag reality / confirm before paying**, **pending retained by the user**, and **not financial advice**. See `docs/PENDING_AND_TIMING.md` and the system prompt's disclaimer list.

## Interaction

- Checklists and the tracker use inline JS toggles with **in‑memory state only**.
- No external fonts, scripts, or images. No `localStorage`. No build step.
