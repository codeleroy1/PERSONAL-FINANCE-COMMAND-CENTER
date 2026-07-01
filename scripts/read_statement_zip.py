#!/usr/bin/env python3
"""
read_statement_zip.py — crack "PDF" statements that are actually ZIP archives.

Some bank/card statements download with a `.pdf` extension but are ZIP archives
containing per-page images (`N.jpeg`), per-page OCR text (`N.txt`), and a
`manifest.json`. Standard PDF libraries FAIL SILENTLY on these files.

This utility:
  1. Detects whether a file is a real PDF or a ZIP-in-disguise.
  2. If ZIP: extracts the OCR text and scans it for the fields the pipeline
     needs — APR, payment due date, minimum payment, statement balance, credit
     limit — and lists the page images for an optional vision pass.

Usage:
    python read_statement_zip.py path/to/statement.pdf
    python read_statement_zip.py statements/*.pdf --json

All output here is derived from the file you pass in; nothing is uploaded.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from dataclasses import dataclass, asdict, field
from pathlib import Path

PDF_MAGIC = b"%PDF-"
ZIP_MAGIC = b"PK\x03\x04"

# Regexes are intentionally forgiving — statement wording varies by issuer.
PATTERNS = {
    "due_date": re.compile(r"(?:payment due date|due date)\D{0,15}([A-Z][a-z]{2,8}\.?\s*\d{1,2},?\s*\d{2,4}|\d{1,2}/\d{1,2}/\d{2,4})", re.I),
    "minimum": re.compile(r"minimum payment(?:\s*due)?\D{0,15}\$?\s*([\d,]+\.\d{2})", re.I),
    "statement_balance": re.compile(r"(?:new balance|statement balance)\D{0,15}\$?\s*([\d,]+\.\d{2})", re.I),
    "credit_limit": re.compile(r"credit limit\D{0,15}\$?\s*([\d,]+(?:\.\d{2})?)", re.I),
    "over_limit": re.compile(r"over(?:\s|-)?(?:the\s)?credit limit\D{0,15}\$?\s*([\d,]+\.\d{2})", re.I),
}
_PCT = re.compile(r"(\d{1,2}\.\d{2,3})\s*%")
_PROMO_DATE = re.compile(r"(\d{1,2}/\d{1,2}/\d{2,4})")


def _find_apr(text: str) -> tuple[float | None, list[float], str | None]:
    """Pick the *purchase* APR, not a stray cash-back/penalty/cash-advance rate.

    A naive "first percentage in the document" grabs the wrong number constantly
    (rewards rates, penalty APRs, cash-advance APRs). Here we score each candidate
    by the words around it, prefer purchase/APR context, and penalize the traps.
    Also detects a 0%-promo purchase line and its expiry date.
    """
    scored: list[tuple[int, float]] = []
    promo_expiry: str | None = None
    for line in text.splitlines():
        low = line.lower()
        for m in _PCT.finditer(line):
            val = float(m.group(1))
            if val > 36:                       # not a consumer APR
                continue
            score = 0
            if "purchase" in low:
                score += 3
            if "annual percentage rate" in low or re.search(r"\bapr\b", low):
                score += 2
            if "penalty" in low:
                score -= 4
            if "cash advance" in low:
                score -= 3
            if "balance transfer" in low:
                score -= 2
            scored.append((score, val))
        if "purchase" in low and "0.00%" in low.replace(" ", ""):
            dm = _PROMO_DATE.search(line)
            if dm:
                promo_expiry = dm.group(1)
    if not scored:
        return None, [], promo_expiry
    # highest context score wins; among ties prefer the higher (non-promo) rate
    scored.sort(key=lambda s: (-s[0], -s[1]))
    best = scored[0][1]
    candidates = sorted({v for _, v in scored})
    return best, candidates, promo_expiry


@dataclass
class StatementRead:
    file: str
    kind: str  # "zip-pdf" | "real-pdf" | "unknown"
    pages_text: int = 0
    pages_image: int = 0
    image_pages: list[str] = field(default_factory=list)
    fields: dict = field(default_factory=dict)
    note: str = ""


def detect_kind(path: Path) -> str:
    with path.open("rb") as fh:
        head = fh.read(8)
    if head.startswith(ZIP_MAGIC):
        return "zip-pdf"
    if head.startswith(PDF_MAGIC):
        return "real-pdf"
    return "unknown"


def _money(s: str) -> float:
    return float(s.replace(",", ""))


def scan_text(text: str) -> dict:
    """Pull the canonical statement fields out of raw OCR text."""
    out: dict = {}
    apr, apr_candidates, promo_expiry = _find_apr(text)
    if apr is not None:
        out["apr_pct"] = apr
    if len(apr_candidates) > 1:
        out["apr_candidates"] = apr_candidates      # let a vision pass disambiguate
    if promo_expiry:
        out["promo_apr_until"] = promo_expiry
    m = PATTERNS["due_date"].search(text)
    if m:
        out["due_date"] = m.group(1).strip()
    for key in ("minimum", "statement_balance", "credit_limit", "over_limit"):
        m = PATTERNS[key].search(text)
        if m:
            out[key] = _money(m.group(1))
    return out


def read_zip_pdf(path: Path) -> StatementRead:
    res = StatementRead(file=str(path), kind="zip-pdf")
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        txts = sorted(n for n in names if n.lower().endswith(".txt"))
        imgs = sorted(n for n in names if n.lower().endswith((".jpeg", ".jpg", ".png")))
        res.pages_text = len(txts)
        res.pages_image = len(imgs)
        res.image_pages = imgs
        blob = "\n".join(z.read(n).decode("utf-8", "ignore") for n in txts)
    res.fields = scan_text(blob)
    if not res.fields:
        res.note = ("No fields matched in OCR text — statement layout may be "
                    "image-heavy. Run a vision pass on image_pages.")
    return res


def read_statement(path: Path) -> StatementRead:
    kind = detect_kind(path)
    if kind == "zip-pdf":
        return read_zip_pdf(path)
    if kind == "real-pdf":
        return StatementRead(
            file=str(path), kind="real-pdf",
            note=("Genuine PDF — extract text with your PDF tool of choice; "
                  "if scanned/image-only, rasterize pages and read with vision."),
        )
    return StatementRead(file=str(path), kind="unknown",
                         note="Unrecognized header — inspect the file manually.")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("paths", nargs="+", help="statement file(s)")
    ap.add_argument("--json", action="store_true", help="emit JSON")
    args = ap.parse_args(argv)

    results = [read_statement(Path(p)) for p in args.paths]

    if args.json:
        print(json.dumps([asdict(r) for r in results], indent=2))
        return 0

    for r in results:
        print(f"\n=== {r.file}  [{r.kind}]")
        if r.pages_text or r.pages_image:
            print(f"    pages: {r.pages_text} text · {r.pages_image} image")
        for k, v in r.fields.items():
            print(f"    {k:18} {v}")
        if r.note:
            print(f"    note: {r.note}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
