from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

from .reconciliation_models import LedgerEntry


def load_ledger(path: str | Path) -> list[LedgerEntry]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return [LedgerEntry(
        entry_id=r["entry_id"], entry_date=r["entry_date"], amount=Decimal(r["amount"]),
        currency=r["currency"], entry_type=r["entry_type"], counterparty=r["counterparty"],
        reference=r.get("reference"), description=r.get("description", ""), source_record=r.get("source_record")
    ) for r in data]
