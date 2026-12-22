from __future__ import annotations

import csv
import io
import re
from decimal import Decimal
from pathlib import Path
from pypdf import PdfReader

from .reconciliation_models import BankTransaction


def _decimal(value: str) -> Decimal:
    value = (value or "").replace(",", "").strip()
    return Decimal(value)


def import_csv(path: str | Path) -> list[BankTransaction]:
    path = Path(path)
    rows: list[BankTransaction] = []
    with path.open(newline="", encoding="utf-8") as f:
        for row_no, row in enumerate(csv.DictReader(f), start=2):
            rows.append(BankTransaction(
                transaction_id=row["transaction_id"].strip(),
                transaction_date=row["date"].strip(),
                amount=_decimal(row["amount"]),
                currency=row["currency"].strip().upper(),
                description=row.get("description", "").strip(),
                reference=(row.get("reference") or "").strip() or None,
                source_file=path.name,
                source_locator=f"row:{row_no}",
            ))
    return rows


def import_pdf(path: str | Path) -> list[BankTransaction]:
    path = Path(path)
    reader = PdfReader(str(path))
    out: list[BankTransaction] = []
    # Synthetic layout: TXN|DATE|AMOUNT|CCY|REFERENCE|DESCRIPTION
    pattern = re.compile(r"^(BTX\d+)\|(\d{4}-\d{2}-\d{2})\|(-?\d+(?:\.\d{2})?)\|([A-Z]{3})\|([^|]*)\|(.*)$")
    for page_no, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        for line_no, raw in enumerate(text.splitlines(), start=1):
            m = pattern.match(raw.strip())
            if not m:
                continue
            txid, date, amount, ccy, ref, desc = m.groups()
            out.append(BankTransaction(
                transaction_id=txid,
                transaction_date=date,
                amount=Decimal(amount),
                currency=ccy,
                description=desc.strip(),
                reference=ref.strip() or None,
                source_file=path.name,
                source_locator=f"page:{page_no}:line:{line_no}",
            ))
    return out
