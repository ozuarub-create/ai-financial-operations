from __future__ import annotations

import itertools
import re
from datetime import date
from decimal import Decimal
from difflib import SequenceMatcher

from .reconciliation_models import BankTransaction, LedgerEntry, MatchSuggestion


def _norm(text: str | None) -> str:
    return re.sub(r"[^a-z0-9]", "", (text or "").lower())


def _days(a: str, b: str) -> int:
    return abs((date.fromisoformat(a) - date.fromisoformat(b)).days)


def _desc_score(a: str, b: str) -> Decimal:
    return Decimal(str(round(SequenceMatcher(None, _norm(a), _norm(b)).ratio(), 4)))


class ReconciliationEngine:
    def __init__(self, ledger: list[LedgerEntry], date_tolerance_days: int = 3, fx_rates: dict[tuple[str, str], Decimal] | None = None):
        self.ledger = ledger
        self.date_tolerance_days = date_tolerance_days
        self.fx_rates = fx_rates or {}
        self._approved_ledger_ids: set[str] = set()
        self._approved_bank_ids: set[str] = set()

    def _eligible(self, tx: BankTransaction, le: LedgerEntry) -> bool:
        if le.entry_id in self._approved_ledger_ids:
            return False
        if tx.currency == le.currency:
            return True
        return (tx.currency, le.currency) in self.fx_rates

    def suggest(self, tx: BankTransaction) -> MatchSuggestion | None:
        if tx.transaction_id in self._approved_bank_ids:
            return None
        exact: list[LedgerEntry] = []
        tolerant: list[LedgerEntry] = []
        for le in self.ledger:
            if not self._eligible(tx, le):
                continue
            if tx.currency != le.currency:
                # Explicit FX data is allowed, but this prototype does not auto-convert for high confidence.
                continue
            same_amount = tx.amount == le.amount
            ref_match = bool(_norm(tx.reference)) and _norm(tx.reference) == _norm(le.reference)
            day_gap = _days(tx.transaction_date, le.entry_date)
            if same_amount and ref_match and day_gap == 0:
                exact.append(le)
            elif same_amount and day_gap <= self.date_tolerance_days and (ref_match or _desc_score(tx.description, le.description) >= Decimal("0.55")):
                tolerant.append(le)

        if len(exact) == 1:
            le = exact[0]
            return MatchSuggestion(tx.transaction_id, [le.entry_id], "exact", "high", Decimal("1.00"),
                                   "Exact currency, amount, date and normalized reference match.",
                                   [tx.source_locator or "bank", le.source_record or le.entry_id])
        if len(exact) > 1:
            return MatchSuggestion(tx.transaction_id, [e.entry_id for e in exact], "ambiguous_exact", "review", Decimal("0.70"),
                                   "Multiple ledger entries satisfy the exact matching rules.", requires_review=True)

        if len(tolerant) == 1:
            le = tolerant[0]
            return MatchSuggestion(tx.transaction_id, [le.entry_id], "tolerance", "medium", Decimal("0.85"),
                                   f"Amount/currency match within {self.date_tolerance_days}-day tolerance with supporting reference/description.",
                                   [tx.source_locator or "bank", le.source_record or le.entry_id])
        if len(tolerant) > 1:
            ranked = sorted(tolerant, key=lambda le: (_desc_score(tx.description, le.description), -_days(tx.transaction_date, le.entry_date)), reverse=True)
            top = ranked[0]
            second = ranked[1]
            if _desc_score(tx.description, top.description) - _desc_score(tx.description, second.description) >= Decimal("0.20"):
                return MatchSuggestion(tx.transaction_id, [top.entry_id], "ranked_tolerance", "medium", Decimal("0.80"),
                                       "Deterministic candidates tied on accounting constraints; description similarity ranked the best candidate.",
                                       [tx.source_locator or "bank", top.source_record or top.entry_id], requires_review=True)
            return MatchSuggestion(tx.transaction_id, [e.entry_id for e in ranked], "ambiguous", "review", Decimal("0.50"),
                                   "Multiple candidates remain plausible; accountant review required.", requires_review=True)

        # One bank transaction to multiple ledger entries (up to 3 entries).
        candidates = [le for le in self.ledger if self._eligible(tx, le) and tx.currency == le.currency and _days(tx.transaction_date, le.entry_date) <= self.date_tolerance_days]
        for size in (2, 3):
            combos = []
            for group in itertools.combinations(candidates, size):
                if sum((x.amount for x in group), Decimal("0")) == tx.amount:
                    combos.append(group)
            if len(combos) == 1:
                group = combos[0]
                return MatchSuggestion(tx.transaction_id, [x.entry_id for x in group], "one_to_many", "medium", Decimal("0.82"),
                                       f"Bank amount equals the sum of {size} ledger entries in the same currency within date tolerance.",
                                       [tx.source_locator or "bank"] + [x.source_record or x.entry_id for x in group], requires_review=True)
            if len(combos) > 1:
                ids = sorted({x.entry_id for g in combos for x in g})
                return MatchSuggestion(tx.transaction_id, ids, "ambiguous_split", "review", Decimal("0.45"),
                                       "More than one split combination balances; accountant review required.", requires_review=True)
        return None

    def mark_approved(self, bank_id: str, ledger_ids: list[str]):
        if bank_id in self._approved_bank_ids:
            raise ValueError("bank transaction already approved")
        if any(x in self._approved_ledger_ids for x in ledger_ids):
            raise ValueError("ledger entry already matched")
        self._approved_bank_ids.add(bank_id)
        self._approved_ledger_ids.update(ledger_ids)

    def release(self, bank_id: str, ledger_ids: list[str]):
        self._approved_bank_ids.discard(bank_id)
        for lid in ledger_ids:
            self._approved_ledger_ids.discard(lid)
