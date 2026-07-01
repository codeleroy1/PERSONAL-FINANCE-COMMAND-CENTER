# Quickstart — from GitHub to your first dashboard

You're looking at this repo on GitHub. Here's the **whole path** from here to a finished dashboard. There's **no install and no build step** — the "app" is a prompt you hand to an AI assistant. Downloading code is optional (only needed for the two helper scripts).

**You'll end up with:** a single `sample_dashboard.html` file you double‑click to open — your current‑status Command Center.

```
GitHub repo ──▶ grab the prompt ──▶ paste into an AI chat ──▶ hand over your data ──▶ open the HTML
   (here)        (30 sec)            (Claude, file access)      (1 source is enough)     (done)
```

---

## Step 1 · Get what you need from GitHub

Pick the lightest option that fits you:

**A. Just the prompt — fastest, nothing to download.**
Open [`prompts/SYSTEM_PROMPT.md`](prompts/SYSTEM_PROMPT.md), click **Raw** (top‑right of the file view), and **select‑all → copy**. That single file *is* the engine.

**B. Download the whole repo as a ZIP — recommended for most people.**
On the repo's main page click the green **`< > Code`** button → **Download ZIP** → unzip it. You now have the prompt, the styled template, the mock example, and the optional scripts in one folder.

**C. Clone it — if you're a developer.**
```bash
git clone https://github.com/<YOUR_USERNAME>/finance-command-center.git
cd finance-command-center
```

> Not sure? Use **B**. You never have to run any code unless you want the statement/CSV helpers in Step 6.

## Step 2 · Open an AI assistant that can read files

Use **[Claude](https://claude.ai)** (web or desktop) — it supports file uploads and connectors, which this system is built around. Start a new chat, then **paste in the entire `SYSTEM_PROMPT.md`** you copied in Step 1. That prompt turns the assistant into the Finance Command Center engine. No API key, no setup.

## Step 3 · Decide which data you'll feed it

**One source is enough to start.** More sources = a richer, reconciled picture, but the pipeline works with whatever you give it.

```
        ┌─ I use a budgeting app ────────────► YNAB / Rocket Money / Copilot / Monarch
        │       (connect it, or export a CSV and upload it)
        │
YOU  ───┼─ I use a net‑worth app ───────────► Truthifi / Empower
        │       (connect it, or paste a snapshot)
        │
        ├─ I only have bank/card statements ─► upload the PDF(s)
        │
        └─ I have nothing exportable ────────► screenshot the account screen and upload it
```

## Step 4 · Hand over your data and ask

In the same chat, attach your CSV / statements / screenshots (or make sure your connector is on), then ask plainly:

```text
Generate this month's Command Center from my YNAB budget.
```
or
```text
Here are my three card statements and a screenshot of my checking. Build my dashboard.
```

## Step 5 · Answer the two questions it asks

- **Pay schedule?** e.g. *"semi‑monthly, the 6th & 21st; weekend → the Friday before,"* **or** *"my income is irregular"* — it switches to **floor budgeting** with percent‑to‑debt bands and a tax reserve (see the [variable‑income demo](examples/demo_variable_income.md)).
- **Any spend caps to enforce?** e.g. *"Eating Out ≤ $400, Ride Shares ≤ $150."*  *(Want to grow income too? Ask for an **income‑target** — it'll model what +$X/mo does to your payoff.)*

Everything else it reads from your data.

## Step 6 · Open your dashboard

You'll get **`sample_dashboard.html`**. **Download it and double‑click — it opens in any browser, no server needed.** It's one self‑contained file you can save, re‑open, or drop into a private repo.

> **Want to see the finished shape before you start?** Open [`examples/sample_dashboard.html`](examples/sample_dashboard.html) (mock persona), skim the screenshots in the [README](README.md), or read the full [YNAB walkthrough](examples/demo_ynab.md).

---

## Optional · the Python helpers (only if you cloned/downloaded)

Two small utilities in [`scripts/`](scripts/) handle the ugliest inputs. You only need them for exotic files; the AI can also read most sources directly.

```bash
# requires Python 3 (no external packages)
python scripts/read_statement_zip.py path/to/statement.pdf   # cracks "PDFs" that are really ZIP archives
python scripts/normalize_csv.py export.csv                   # fixes encoding/BOM, maps columns → canonical
```

---

## How often should I run this?

It's a **snapshot, not a live feed** — it reads your sources *as of the moment you run it* and stamps the time. Two natural rhythms:

- **Regular refresh** — each **payday** or at **month‑end**, to reset targets and log the scorecard. This is the intended cadence; §⑨–⑪ of the dashboard carry the routine forward.
- **Ad‑hoc refresh** — any time you want a **current status read** (*"where do I actually stand right now?"*). Just paste the prompt and your latest data again; it regenerates in seconds.

## Two things every first‑timer should know

1. **Balances lag.** The numbers are *as‑reported* by your apps and trail real life by hours‑to‑days. Anything you've spent that hasn't posted yet is **pending** — the dashboard shows a **reported** and a **projected** figure so you're not fooled by either. Always confirm the live balance in your bank app before paying. (Details: [`docs/PENDING_AND_TIMING.md`](docs/PENDING_AND_TIMING.md).)
2. **It proposes, you execute.** The engine never moves money. It hands you a plan and a checklist; the payments are yours to make.

## Not financial advice

This is a planning tool that shows you the mechanics and the math. It isn't investment, tax, or credit advice — verify every number against your source of record before acting.

---

Ready for the deep version? The **[YNAB demo](examples/demo_ynab.md)** walks the whole pipeline end‑to‑end: raw API responses → canonical ledger → dashboard. For other tools and scenarios — Rocket Money, Copilot, aggregator + statements, statements‑only, and **variable income** — see the **Examples** table in the [README](README.md#-examples).
