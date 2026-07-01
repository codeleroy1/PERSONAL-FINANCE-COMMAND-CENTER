<div align="center">

# 💰 Finance Command Center

### An AI‑orchestrated, **vendor‑agnostic** personal‑finance data pipeline
Turn messy multi‑source financial data — budgeting apps, net‑worth aggregators, PDF statements, and app screenshots — into a single, decision‑ready dashboard.

![Status](https://img.shields.io/badge/status-proof--of--concept-8E44AD)
![AI](https://img.shields.io/badge/orchestrated%20by-LLM%20%2B%20MCP-1A5276)
![Vendors](https://img.shields.io/badge/adapters-YNAB%20%C2%B7%20Rocket%20Money%20%C2%B7%20Truthifi%20%C2%B7%20Copilot%20%C2%B7%20Monarch-27AE60)
![Output](https://img.shields.io/badge/output-single--file%20HTML-D68910)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

<em>All data in this repository is <strong>mock</strong>. See <a href="#-privacy--data-handling">Privacy</a>.</em>

</div>

---

## TL;DR

An LLM (Claude, via [MCP](https://modelcontextprotocol.io) connectors + file tools) acts as the **ETL engine, reconciliation analyst, and strategist** for a personal balance sheet. Point it at *any* mix of financial data sources — a budgeting API, a net‑worth aggregator, a folder of bank statements, even phone screenshots — and it emits a styled **Command Center** dashboard: current state, debt‑payoff strategy, a paycheck‑by‑paycheck spending plan, an accountability scorecard, and a live tracking list.

The interesting part isn't the dashboard. It's that **the AI absorbs the format each vendor happens to export** — clean JSON from one, a BOM‑mangled CSV from another, a PDF that's secretly a ZIP of images from a third — and normalizes them into one canonical ledger without a bespoke parser per source.

```
raw, inconsistent sources ──▶ LLM adapters ──▶ canonical ledger ──▶ reconcile ──▶ strategy ──▶ dashboard
   (API / CSV / PDF / PNG)      (normalize)     (one shape)       (source‑of‑truth)  (avalanche)   (HTML)
```

> **New here?** → **[QUICKSTART.md](QUICKSTART.md)** gets you a dashboard in 5 minutes from whatever data you already have (even one screenshot).

![Dashboard hero](assets/dashboard_hero.png)
<p align="center"><em>Generated Command Center — top strip with month‑over‑month deltas (mock persona).</em></p>

---

## The problem this solves

Everyone's money lives in **more than one place**, and no two tools agree on format:

| You have… | It exports… | The gotcha |
|---|---|---|
| A budgeting app (YNAB) | JSON via API/MCP, or a CSV | Transfers aren't real transactions; category IDs ≠ names |
| A net‑worth aggregator (Truthifi, Empower) | Point‑in‑time balances | Great for snapshots, stale for *today's* spend |
| A “smart” money app (Rocket Money, Copilot, Monarch) | CSV export | Encodings vary; column names differ per vendor |
| Your bank | A “PDF” statement | Sometimes a **ZIP of JPEGs + OCR text** wearing a `.pdf` extension |
| Your card app | Nothing exportable | You screenshot it — now it's an **image** |

Traditionally you'd write (and maintain) a fragile parser for each one. Here, the **LLM is the parser** — resilient to layout drift, and able to read a screenshot when there's no API at all. This repo is the reusable **prompt + pipeline spec + utilities** that make that repeatable.

---

## Architecture

```mermaid
flowchart LR
    subgraph S["① Sources (any subset)"]
      A1["YNAB<br/>API · MCP · CSV"]
      A2["Truthifi<br/>MCP"]
      A3["Rocket Money<br/>CSV"]
      A4["Copilot / Monarch<br/>CSV"]
      A5["Bank statements<br/>PDF · ZIP‑PDF"]
      A6["App screenshots<br/>PNG / JPEG"]
    end

    subgraph I["② Ingestion — LLM as ETL"]
      B1["Vendor adapters<br/>normalize → canonical"]
      B2["ZIP‑PDF cracker"]
      B3["CSV encoding fix"]
      B4["Vision / OCR"]
    end

    subgraph C["③ Canonical ledger"]
      D1["Accounts<br/>balance · limit · APR"]
      D2["Transactions<br/>date · payee · amt · category"]
      D3["Targets<br/>budget / goals"]
    end

    subgraph R["④ Reconciliation — LLM as analyst"]
      E1["Source‑of‑truth precedence"]
      E2["Dedup across sources"]
      E3["Drift flags"]
    end

    subgraph M["⑤ Intelligence — LLM as strategist"]
      F1["Utilization · interest burn"]
      F2["Modified avalanche"]
      F3["Pay‑cadence allocation"]
      F4["Score‑impact timeline"]
    end

    subgraph O["⑥ Output"]
      G1["Command Center<br/>single‑file HTML"]
      G2["Write‑back<br/>budget targets (opt)"]
    end

    S --> I --> C --> R --> M --> O
```

> Prefer text? See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the same flow with an ASCII diagram and the full data‑flow contract.

<p align="center"><img src="assets/pipeline.png" alt="Pipeline diagram" width="620"></p>

---

## How it works (the five layers)

1. **Ingestion (LLM as ETL).** Each source hits a small **adapter** that maps its native shape into the canonical ledger. Adapters are *prompted instructions*, not code — so a new vendor is a paragraph, not a parser. Structural landmines (ZIP‑disguised PDFs, `ISO‑8859‑1` CSVs with a BOM, image‑only statements) are handled by the utilities in [`scripts/`](scripts/) and the vision fallback.
2. **Canonical ledger.** Everything collapses to three tables: **Accounts**, **Transactions**, **Targets**. One shape, regardless of origin. See [`docs/DATA_SOURCES.md`](docs/DATA_SOURCES.md).
3. **Reconciliation (LLM as analyst).** When two sources describe the same account, a **precedence table** decides the source of truth (e.g., *budgeting app wins for today's balance, statement wins for APR & due date, aggregator wins for the multi‑account snapshot*). Overlaps are de‑duplicated; disagreements are surfaced as **drift flags**, not silently averaged. See [`docs/RECONCILIATION.md`](docs/RECONCILIATION.md).
4. **Intelligence (LLM as strategist).** From the reconciled ledger it derives utilization, monthly interest burn, the **modified‑avalanche** payoff order (highest APR first, but 0%‑promo balances get minimum‑only treatment), a paycheck‑by‑paycheck allocation against the user's real pay cadence, and a credit‑score‑impact timeline.
5. **Presentation.** A single, self‑contained **HTML dashboard** — no build step, opens in any browser — regenerated each cycle from [`templates/dashboard_template.html`](templates/dashboard_template.html). Optionally writes budget targets back to the source app.

---

## Supported sources & adapters

Adapters are vendor‑agnostic by design. **Any one, or any combination**, works.

| Source | Access mode | Reads | Write‑back | Adapter |
|---|---|---|---|---|
| **YNAB** | MCP / REST / CSV | balances, categories, transactions, **uncleared→pending** | ✅ targets | [adapters](prompts/adapters/README.md) |
| **Truthifi** | MCP | multi‑account balances, holdings | — | aggregator |
| **Rocket Money** | CSV export | transactions, subscriptions | — | csv |
| **Copilot Money** | CSV export | transactions, balances | — | csv |
| **Monarch Money** | CSV export | transactions, balances | — | csv |
| **Empower / Personal Capital** | CSV / snapshot | net worth, holdings | — | aggregator |
| **Bank & card statements** | PDF · ZIP‑PDF · image | APR, due date, minimum, statement balance | — | statement |
| **App screenshots** | PNG / JPEG | any on‑screen figure | — | vision |

> The adapter list is open‑ended. Adding **“Mint‑successor X”** or a new bank is a short adapter note plus (if the export is exotic) a helper in `scripts/`.

---

## Repository layout

```
finance-command-center/
├── README.md                      ← you are here
├── QUICKSTART.md                  ← ⭐ 5-minute first run + decision guide
├── PUSH_TO_GITHUB.md              ← how to publish this repo
├── setup_github.sh                ← one-command publish helper
├── LICENSE
├── .gitignore                     ← keeps real financial data OUT of git
├── assets/                        ← screenshots + pipeline diagram (mock)
├── prompts/
│   ├── SYSTEM_PROMPT.md           ← ⭐ the master orchestration prompt
│   ├── DASHBOARD_SPEC.md          ← the section‑by‑section output contract
│   └── adapters/README.md         ← per‑vendor normalization notes
├── docs/
│   ├── ARCHITECTURE.md            ← pipeline + data‑flow contract
│   ├── DATA_SOURCES.md            ← every source, quirk, and how it's read
│   ├── RECONCILIATION.md          ← source‑of‑truth precedence + dedup
│   ├── PENDING_AND_TIMING.md      ← pending transactions & the lag problem
│   └── INCOME_GROWTH.md           ← why raising income beats cutting spend
├── scripts/
│   ├── read_statement_zip.py      ← cracks "PDF" statements that are ZIP archives
│   └── normalize_csv.py           ← fixes encoding/BOM, maps vendor columns → canonical
├── templates/
│   └── dashboard_template.html    ← tokenized, styled shell (no personal data)
└── examples/
    ├── demo_ynab.md               ← YNAB end‑to‑end (raw → dashboard)
    ├── demo_rocket_money.md       ← Rocket Money CSV, subscription cleanup
    ├── demo_copilot.md            ← Copilot CSV, invest‑while‑paying‑down
    ├── demo_truthifi_statements.md← aggregator + statements, net‑worth view
    ├── demo_statements_only.md    ← zero‑app OCR/vision fallback
    ├── demo_variable_income.md    ← irregular income + income‑growth target
    ├── mock_ledger.json           ← canonical ledger, mock persona (with pending)
    ├── mock_transactions.csv      ← sample export for the normalizer
    └── sample_dashboard.html      ← full rendered example (mock data)
```

---

## Quick start

**Viewing this on GitHub?** The fastest path is in **[QUICKSTART.md](QUICKSTART.md)** — it walks you from this repo page to an open dashboard. The short version:

1. **Get the engine from GitHub** — copy the **Raw** contents of [`prompts/SYSTEM_PROMPT.md`](prompts/SYSTEM_PROMPT.md), **or** grab the repo via the green **`< > Code` → Download ZIP** (or `git clone`).
2. **Load the prompt** — paste it into an AI session with file access (e.g. [Claude](https://claude.ai)) and any connectors you use.
3. **Drop in whatever you have** — a YNAB/Truthifi MCP connector, a Rocket Money/Copilot CSV, a folder of statements, or a screenshot. **One source is enough.**
4. **Run it.** The model ingests → reconciles → strategizes → writes `sample_dashboard.html`.
5. **Open the HTML.** Double‑click it — everything is inline, no server needed. *(Optional)* approve **write‑back** of the proposed budget targets to your source app.

```text
You: Generate this month's Command Center from my connected accounts.
AI:  Pulling balances (YNAB) … reconciling with statement APRs …
     2 pay dates detected (semi‑monthly) … avalanche order set …
     → sample_dashboard.html written.  Cap utilization 96% → ~74% on plan.
```

See [`examples/sample_dashboard.html`](examples/sample_dashboard.html) for the output shape (mock persona “Alex Morgan”), and **[Examples](#-examples)** below for more scenarios.

---

## What the dashboard contains

A generated Command Center has **11 sections** (full spec in [`prompts/DASHBOARD_SPEC.md`](prompts/DASHBOARD_SPEC.md)):

1. **At‑a‑glance** hero strip with month‑over‑month deltas
2. **Current state** — cash, debt, interest burn, **reported vs projected** + a ⏳ pending callout
3. **Debt priority** — avalanche‑ranked cards
4. **Anticipated statement balances** — due dates, minimums
5. **Check‑by‑check plan** — allocation across the real pay cadence
6. **Income summary** — pay‑date rules + calendar
7. **Strategy** — modified avalanche + 3 payoff scenarios
8. **Fast‑tracking** — accelerators + credit‑score timeline
9. **Budget targets** — per‑category, ready to write back
10. **Payday cadence** — the recurring monthly rhythm
11. **Accountability scorecard + active tracking** — MoM results, and a live confirm/watch list

…plus a **disclaimer footer** (snapshot‑not‑live, balances lag, pending, not‑advice).

| Debt priority (avalanche) | Pending — reported vs projected |
|---|---|
| ![Debt priority](assets/dashboard_debt.png) | ![Pending](assets/dashboard_pending.png) |

| Check‑by‑check plan | Accountability scorecard |
|---|---|
| ![Checks](assets/dashboard_checks.png) | ![Scorecard](assets/dashboard_scorecard.png) |

<details><summary>See the full generated dashboard (one image)</summary>

![Full dashboard](assets/dashboard_full.png)

</details>

---

## Intended use — a refresh, not a feed

Finance Command Center is a **point‑in‑time snapshot** you **regenerate**, not a live app:

- **Regular cadence** — run it each **payday** or at **month‑end** to reset targets and log the scorecard. §⑩/§⑪ of the dashboard even carry the routine forward month to month.
- **Ad‑hoc** — run it any time you want a fresh *"where do I stand right now?"* read.

Every run reads your sources **as of that moment** and stamps the time. It does not update itself, and **balances lag reality** — see disclaimers below.

---

## 🧭 Examples

Six worked, **mock** scenarios — each a different persona, source mix, and the quirk that vendor introduces. They double as copy‑paste starting points.

| Demo | Persona | Sources | What it shows |
|---|---|---|---|
| **[YNAB](examples/demo_ynab.md)** | Alex Morgan | YNAB (MCP) + statement + screenshot | budgeting API, milliunits, **uncleared → pending**, write‑back |
| **[Rocket Money](examples/demo_rocket_money.md)** | Priya Nair | Rocket Money CSV | no‑API CSV path, **subscription cleanup** → freed cash to debt |
| **[Copilot Money](examples/demo_copilot.md)** | Marcus Bell | Copilot CSV + screenshot | **sign/transfer normalization**, invest‑while‑paying‑down, biweekly anchor |
| **[Aggregator + statements](examples/demo_truthifi_statements.md)** | Okafor household | Truthifi (MCP) + statements | **net‑worth + holdings**, APR enrichment, snapshot‑vs‑statement drift |
| **[Statements only](examples/demo_statements_only.md)** | Rosa Delgado | PDF / ZIP‑PDF + screenshot | **zero‑app OCR/vision** fallback — works with no budgeting app at all |
| **[Variable income](examples/demo_variable_income.md)** | Devon Cross | YNAB + Copilot CSV | **irregular income**: floor budgeting, percent bands, tax reserve, **income‑growth target** |

> Mix and match — the pipeline is vendor‑agnostic, so any combination of the above works. Fixed **and** variable income are both first‑class (see the variable‑income demo and [`docs/INCOME_GROWTH.md`](docs/INCOME_GROWTH.md)).

---

## Why this is an interesting proof of concept

- **The AI is the integration layer.** No per‑vendor SDK zoo — resilient normalization from a prompt, degrading gracefully to **OCR when there's no API at all**.
- **Reconciliation is explicit, not magic.** A documented precedence model means disagreements between sources become visible *drift flags*, not hidden averages.
- **Deterministic where it counts.** Money math (utilization, interest, allocation) is spelled out as formulas; the LLM orchestrates, it doesn't freehand the arithmetic.
- **Reproducible.** Same prompt + same sources → same dashboard, every cycle. It regenerates from a template instead of being rebuilt.

---

## 🔒 Privacy, disclaimers & data handling

**Privacy**
- **This repo ships only mock data.** The persona, balances, and accounts in `examples/` are invented.
- `.gitignore` excludes `data/`, `statements/`, `*.csv`, and rendered dashboards so **real financial data never lands in git**.
- Statements and screenshots are read **locally**; nothing is uploaded beyond your chosen LLM session.
- Before making a fork public, run the redaction checklist in [`docs/DATA_SOURCES.md`](docs/DATA_SOURCES.md#redaction-checklist).

**Read the numbers correctly**
- **Snapshot, not live.** Output is generated *as of* its timestamp and does not update itself — regenerate to refresh.
- **Balances lag reality.** Figures are *as‑reported* and trail real life by hours‑to‑days. **Pending/uncleared** transactions may not be reflected; the dashboard shows **reported vs projected** so you're not misled. Confirm the live balance in your bank/card app before paying. Details: [`docs/PENDING_AND_TIMING.md`](docs/PENDING_AND_TIMING.md).
- **It proposes, you execute.** The engine never moves money — payments and transfers are yours to make.

**Not financial advice.** This is a planning proof‑of‑concept that surfaces the mechanics and the math so *you* decide. It is not investment, tax, or credit advice.

---

## Roadmap

- [x] Pending/uncleared handling + reported‑vs‑projected balances
- [x] Faithful screenshots + pipeline diagram in docs
- [x] Beginner quickstart with a source decision‑guide
- [ ] Adapter notes for Monarch, Empower, and Mint‑successors fleshed out with sample column maps
- [ ] `scripts/` helper to auto‑detect vendor from a CSV header signature
- [ ] Optional deterministic “metrics core” (Python) the LLM calls instead of computing inline
- [ ] Multi‑currency support in the canonical ledger
- [ ] Scheduled regeneration via CI on the 1st of each month

---

## License

MIT — see [`LICENSE`](LICENSE). Built as a portfolio proof‑of‑concept for **LLM‑orchestrated data pipelines**.
