from __future__ import annotations

from datetime import datetime, timezone
import uuid

from .reconciliation_engine import ReconciliationEngine
from .reconciliation_models import MatchSuggestion, ReconciliationRecord


class ReviewWorkflow:
    def __init__(self, engine: ReconciliationEngine):
        self.engine = engine
        self.records: dict[str, ReconciliationRecord] = {}

    def approve(self, suggestion: MatchSuggestion, actor: str = "accountant") -> ReconciliationRecord:
        self.engine.mark_approved(suggestion.bank_transaction_id, suggestion.ledger_entry_ids)
        rid = "REC-" + uuid.uuid4().hex[:10]
        event = {"action": "approved", "actor": actor, "timestamp": datetime.now(timezone.utc).isoformat()}
        rec = ReconciliationRecord(rid, suggestion.bank_transaction_id, suggestion.ledger_entry_ids, "approved", suggestion.match_type,
                                   suggestion.rationale, actor, [event])
        self.records[rid] = rec
        return rec

    def reject(self, suggestion: MatchSuggestion, actor: str = "accountant") -> ReconciliationRecord:
        rid = "REC-" + uuid.uuid4().hex[:10]
        event = {"action": "rejected", "actor": actor, "timestamp": datetime.now(timezone.utc).isoformat()}
        rec = ReconciliationRecord(rid, suggestion.bank_transaction_id, suggestion.ledger_entry_ids, "rejected", suggestion.match_type,
                                   suggestion.rationale, actor, [event])
        self.records[rid] = rec
        return rec

    def reverse(self, reconciliation_id: str, actor: str = "accountant") -> ReconciliationRecord:
        rec = self.records[reconciliation_id]
        if rec.status != "approved":
            raise ValueError("only approved reconciliations can be reversed")
        self.engine.release(rec.bank_transaction_id, rec.ledger_entry_ids)
        rec.status = "reversed"
        rec.audit.append({"action": "reversed", "actor": actor, "timestamp": datetime.now(timezone.utc).isoformat()})
        return rec
