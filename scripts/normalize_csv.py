#!/usr/bin/env python3
"""
normalize_csv.py — turn any budgeting-app CSV export into the canonical ledger.

Handles the two recurring landmines in personal-finance CSV exports:
  1. Encoding: many exports are ISO-8859-1 (Latin-1) with a UTF-8 BOM on the
     first header cell (e.g. `ï»¿"Account"`). We detect/strip and re-emit UTF-8.
  2. Column drift: `Payee` vs `Merchant` vs `Name`; `Amount` vs `Outflow`/`Inflow`.
     A per-vendor alias map collapses these to canonical columns:
        date, payee, amount (negative = outflow), category, account, source

Supports YNAB, Rocket Money, Copilot, Monarch out of the box, plus a generic
fallback that guesses columns by fuzzy header match.

Usage:
    python normalize_csv.py export.csv --vendor copilot
    python normalize_csv.py export.csv                 # auto-detect vendor
    python normalize_csv.py export.csv --out canonical.csv
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
from pathlib import Path

CANONICAL = ["date", "payee", "amount", "category", "account", "source"]

# alias -> canonical.  amount handling is special (outflow/inflow split).
ALIASES = {
    "date": {"date", "posted", "transaction date", "date posted"},
    "payee": {"payee", "merchant", "name", "description", "original name"},
    "category": {"category", "category group/category", "categories"},
    "account": {"account", "account name", "card"},
    "amount": {"amount"},
    "outflow": {"outflow", "debit", "withdrawal", "spent"},
    "inflow": {"inflow", "credit", "deposit", "received"},
}

VENDOR_HINTS = {
    "ynab": {"category group/category", "outflow", "inflow", "cleared"},
    "rocket": {"name", "amount", "category", "account name"},
    "copilot": {"name", "amount", "category", "account"},
    "monarch": {"merchant", "category", "account", "amount"},
}


def _clean(h: str) -> str:
    # strip the Unicode BOM char AND the raw bytes read as Latin-1 ("ï»¿")
    return (h.replace("\ufeff", "").replace("ï»¿", "")
             .strip().strip('"').strip().lower())


def read_rows(path: Path) -> tuple[list[str], list[dict]]:
    """Read a CSV that may be Latin-1 and/or carry a UTF-8 BOM; return (headers, rows).

    Real-world exports sometimes glue a UTF-8 BOM onto an otherwise Latin-1 file.
    Stripping the BOM at the BYTE level first makes decode order irrelevant, so a
    stray accented byte can no longer knock us onto a fallback that keeps the BOM.
    """
    raw = path.read_bytes()
    if raw[:3] == b"\xef\xbb\xbf":          # UTF-8 BOM — remove before decoding
        raw = raw[3:]
    for enc in ("utf-8", "iso-8859-1"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:  # pragma: no cover
        text = raw.decode("iso-8859-1", "ignore")
    reader = csv.DictReader(io.StringIO(text))
    headers = [_clean(h) for h in (reader.fieldnames or [])]
    rows = []
    for r in reader:
        rows.append({_clean(k): (v or "").strip() for k, v in r.items()})
    return headers, rows


def detect_vendor(headers: set[str]) -> str:
    best, score = "generic", 0
    for vendor, hint in VENDOR_HINTS.items():
        overlap = len(hint & headers)
        if overlap > score:
            best, score = vendor, overlap
    return best


def _find(headers: list[str], canonical: str) -> str | None:
    wanted = ALIASES.get(canonical, {canonical})
    for h in headers:
        if h in wanted:
            return h
    # fuzzy: header contains the canonical token
    for h in headers:
        if canonical in h:
            return h
    return None


def _money(s: str) -> float:
    s = s.replace("$", "").replace(",", "").strip()
    if not s or s in {"-", "—"}:
        return 0.0
    neg = s.startswith("(") and s.endswith(")")
    s = s.strip("()")
    val = float(s)
    return -val if neg else val


def to_canonical(headers: list[str], rows: list[dict], source: str) -> list[dict]:
    col_date = _find(headers, "date")
    col_payee = _find(headers, "payee")
    col_cat = _find(headers, "category")
    col_acct = _find(headers, "account")
    col_amount = _find(headers, "amount")
    col_out = _find(headers, "outflow")
    col_in = _find(headers, "inflow")

    out: list[dict] = []
    for r in rows:
        if col_amount:                       # single signed column
            amt = _money(r.get(col_amount, "0"))
        else:                                # outflow/inflow split (YNAB-style)
            amt = _money(r.get(col_in, "0")) - _money(r.get(col_out, "0"))
        out.append({
            "date": r.get(col_date, ""),
            "payee": r.get(col_payee, ""),
            "amount": round(amt, 2),         # negative = outflow (canonical)
            "category": r.get(col_cat, ""),
            "account": r.get(col_acct, ""),
            "source": source,
        })
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("path")
    ap.add_argument("--vendor", default=None,
                    help="ynab|rocket|copilot|monarch|generic (default: auto)")
    ap.add_argument("--out", default=None, help="write canonical CSV here")
    args = ap.parse_args(argv)

    headers, rows = read_rows(Path(args.path))
    vendor = args.vendor or detect_vendor(set(headers))
    canonical = to_canonical(headers, rows, source=vendor)

    sys.stderr.write(
        f"[normalize_csv] vendor={vendor} rows={len(canonical)} "
        f"headers={headers}\n"
    )

    sink = open(args.out, "w", newline="") if args.out else sys.stdout
    writer = csv.DictWriter(sink, fieldnames=CANONICAL)
    writer.writeheader()
    writer.writerows(canonical)
    if args.out:
        sink.close()
        sys.stderr.write(f"[normalize_csv] wrote {args.out}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
