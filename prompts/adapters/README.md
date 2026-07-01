# Adapters — per‑vendor normalization notes

Every source maps to the **canonical ledger** (`Accounts`, `Transactions`, `Targets`). Adapters are *instructions*, not code: to add a vendor, add a row here. Nothing downstream changes.

Canonical target shapes:

```jsonc
Account     = { id, name, type, balance, limit?, apr?, promo_apr_until?, due_day?, min_payment? }
Transaction = { date, payee, amount /* neg = outflow */, category, account_id, source }
Target      = { category, amount, period }
```

---

## Budgeting platforms

### YNAB
- **Access:** MCP / REST / CSV.
- **Balances & limits:** `get_budget` → accounts (credit balances are negative). Limits may not be in the API — enrich from statements/screenshots.
- **Categories:** `list_categories`; **resolve IDs → names**.
- **Transactions:** exclude **transfers** (card payments) from spend; treat them as debt paydown.
- **Pending:** YNAB's **`cleared: "uncleared"`** status *is* the pending signal — route uncleared transactions into the canonical `Pending` table (retain across refreshes; match & drop when they clear).
- **Milliunits:** amounts are in milliunits (`-42180` = −$42.18) — divide by 1000.
- **Write‑back:** `update_category` (needs `budget_id`, `category_id`, `month` `YYYY-MM-01`, `budgeted` float). Linked transfers are **not** supported via `create_transaction` — enter manually or use confirmed transfer‑payee IDs.
- **CSV quirks:** the transactions export is often `ISO‑8859‑1` + BOM; the summary export aggregates by category (faster for trend math).

### Rocket Money
- **Access:** CSV export (no broad public API).
- **Reads:** transactions, recurring/subscriptions, balances where present.
- **Map:** `Date → date`, `Name/Description → payee`, `Amount → amount` (sign convention varies — verify inflow vs outflow), `Category → category`.
- **Strength:** subscription detection; feed it into the subscription/overhead section.

### Copilot Money
- **Access:** CSV export.
- **Map:** `date`, `name → payee`, `amount`, `category`, `account`.
- **Note:** amounts may be positive‑for‑spend; normalize so **outflow is negative**.

### Monarch Money
- **Access:** CSV export.
- **Map:** `Date`, `Merchant → payee`, `Amount`, `Category`, `Account`.
- **Note:** splits/transfers tagged in a `Type`/`Tags` column — exclude transfers from spend.

---

## Net‑worth aggregators

### Truthifi
- **Access:** MCP.
- **Reads:** multi‑account balances, holdings, composition, findings.
- **Role:** **snapshot source of truth** for the cross‑account picture; defer to the budgeting app for *today's* working balance/spend.

### Empower / Personal Capital
- **Access:** CSV / manual snapshot.
- **Reads:** net worth, investment holdings.
- **Role:** same as Truthifi — snapshot, not day‑to‑day spend.

---

## Statements & images

### Bank/card statements — the ZIP‑disguised PDF
- Some "`.pdf`" statements are actually **ZIP archives** of `1.jpeg…N.jpeg` + `1.txt…N.txt` + `manifest.json`.
- **Do not** run PDF tools first — they fail silently. Run `scripts/read_statement_zip.py`.
- Read the `.txt` for **APR, payment due date, minimum payment, statement/new balance, credit limit**. Fall back to vision on the `.jpeg` pages if text is thin.

### Real PDFs
- Extract text; if scanned/image‑only, rasterize pages and read with vision.

### App screenshots (any card/bank app)
- Read figures directly with vision. Capture **balance, limit, due date, APR** wherever visible.
- This is the universal fallback when a vendor offers **no export at all**.

---

## Adding a new vendor

1. Add a row here with: access mode, what it reads, and the column/field map to canonical.
2. If the export is exotic (weird encoding, nested archive, image‑only), add a helper in `scripts/`.
3. That's it — reconciliation, strategy, and rendering are vendor‑independent.
