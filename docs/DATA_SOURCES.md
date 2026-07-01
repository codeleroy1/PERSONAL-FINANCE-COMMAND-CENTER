# Data sources — how transactions & balances are actually read

The whole point of this project: **read money data from wherever it lives, however it's shaped.** Below is every supported input, what it yields, and the specific landmine that makes naïve parsing fail. All examples use **mock** values.

---

## The things we always need

1. **Balances** (and limits/APRs for credit) → drive utilization, interest, avalanche order.
2. **Transactions** → drive spend analysis, category caps, trend deltas.
3. **Targets** (optional) → the budget we write back.
4. **Pending** → spent‑but‑unposted activity (e.g., YNAB *uncleared*, card‑app "Pending") so the projected numbers stay honest — see [`PENDING_AND_TIMING.md`](PENDING_AND_TIMING.md).

Everything below is a route to one or more of these.

---

## API / MCP platforms

### YNAB
- **Balances:** `get_budget` returns accounts; **credit balances are negative** (`-$5,200.00`).
- **Categories/targets:** `list_categories`, `update_category`. Category **IDs ≠ names** — resolve.
- **Gotcha — transfers:** a card *payment* shows as a transfer, not spend. Excluding it matters or your "Eating Out" totals get polluted and your paydown gets undercounted.

### Truthifi / Empower (aggregators)
- **Balances:** cross‑account snapshot, holdings, net worth.
- **Gotcha — freshness:** aggregators lag intraday. Use them for the **snapshot**, defer to the budgeting app for **today's** working balance.

### Rocket Money / Copilot / Monarch
- **Transactions + subscriptions** via CSV export (see below).
- **Gotcha — sign convention:** some export outflow as positive. Normalize so **outflow is negative** before any math.

---

## CSV exports (all vendors)

Run `scripts/normalize_csv.py` first. Two recurring landmines:

1. **Encoding:** exports are frequently `ISO‑8859‑1` (Latin‑1) with a **UTF‑8 BOM** on the first header cell — e.g. the first column reads `ï»¿"Account"`. Read as `ISO‑8859‑1`, strip the BOM, re‑emit UTF‑8.
2. **Column names differ per vendor:** `Payee` vs `Merchant` vs `Name`; `Amount` vs `Outflow`/`Inflow`. The normalizer maps them to canonical (`date`, `payee`, `amount`, `category`, `account`).

```
# mock, post‑normalization
date,payee,amount,category,account,source
2026-07-02,Corner Market,-42.18,Groceries,Checking,copilot
2026-07-03,Employer Payroll,3467.04,Income,Checking,copilot
```

---

## Bank & card statements

### The ZIP‑disguised PDF ⚠️
Some statements download with a `.pdf` extension but are actually **ZIP archives**:

```
$ unzip -l july_statement.pdf
  1.jpeg  2.jpeg  3.jpeg      # rendered pages
  1.txt   2.txt   3.txt       # OCR text per page
  manifest.json               # page map
```

Standard PDF libraries **fail silently** on these. Use `scripts/read_statement_zip.py`, which:
1. Confirms the ZIP signature.
2. Reads the `*.txt` pages for **APR, payment due date, minimum payment, statement/new balance, credit limit**.
3. Leaves the `*.jpeg` pages available for a **vision** pass when text is thin.

What a statement uniquely provides (that budgeting apps often don't): **APR**, **due date**, **minimum payment**, and the **statement** balance (vs current balance — reconcile to the statement to avoid phantom adjustments).

### Real PDFs
Extract text; if a page is scanned/image‑only, rasterize and read with vision.

---

## App screenshots (the universal fallback)

When a vendor offers **no export at all**, screenshot the account screen and read it with vision. Capture **balance, limit, due date, APR** wherever visible. This keeps the pipeline working for cards and banks with no API and no CSV.

---

## Reconciling multiple sources

When more than one route describes the same account, see `docs/RECONCILIATION.md`. Short version: **budgeting app** wins for today's balance/spend, **statement** wins for APR/due/minimum, **aggregator** wins for the multi‑account snapshot, and disagreements become **drift flags** rather than silent averages.

---

## Redaction checklist

Before making a fork public:

- [ ] No real balances, limits, or APRs committed (use mock like `examples/`).
- [ ] Account numbers redacted to the last 4 (`••••7250`) or removed.
- [ ] `data/`, `statements/`, `*.csv`, and rendered dashboards are `.gitignore`d.
- [ ] No employer, landlord, or personal names in committed files.
- [ ] Screenshots stripped of usernames/emails/support chat.
