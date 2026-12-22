from __future__ import annotations

from dataclasses import asdict, dataclass, field
from decimal import Decimal
from typing import Literal

MatchStatus = Literal["unmatched", "suggested", "approved", "rejected", "reversed", "review"]

@dataclass(frozen=True)
class BankTransaction:
    transaction_id: str
    transaction_date: str
    amount: Decimal
    currency: str
    description: str
    reference: str | None = None
    source_file: str | None = None
    source_locator: str | None = None

@dataclass(frozen=True)
class LedgerEntry:
    entry_id: str
    entry_date: str
    amount: Decimal
    currency: str
    entry_type: str
    counterparty: str
    reference: str | None = None
    description: str = ""
    source_record: str | None = None

@dataclass
class MatchSuggestion:
    bank_transaction_id: str
    ledger_entry_ids: list[str]
    match_type: str
    confidence: str
    score: Decimal
    rationale: str
    evidence: list[str] = field(default_factory=list)
    requires_review: bool = False

    def to_dict(self):
        d = asdict(self)
        d["score"] = str(self.score)
        return d

@dataclass
class ReconciliationRecord:
    reconciliation_id: str
    bank_transaction_id: str
    ledger_entry_ids: list[str]
    status: MatchStatus
    match_type: str
    rationale: str
    actor: str
    audit: list[dict] = field(default_factory=list)
