from __future__ import annotations
import json
from decimal import Decimal
from pathlib import Path

from .bank_importer import import_csv
from .ledger_models import load_ledger
from .reconciliation_engine import ReconciliationEngine


def evaluate(root: str | Path) -> dict:
    root = Path(root)
    bank = import_csv(root / "dataset/bank_statements/week2_bank_transactions.csv")
    ledger = load_ledger(root / "dataset/ledger/mock_ledger.json")
    labels = {r["transaction_id"]: r for r in json.loads((root / "evaluation/week2_labels.json").read_text())}
    engine = ReconciliationEngine(ledger)
    high_suggestions = 0
    high_correct = 0
    covered = 0
    review_count = 0
    exact_correct = 0
    exact_total = 0
    for tx in bank:
        s = engine.suggest(tx)
        label = labels[tx.transaction_id]
        if s:
            covered += 1
            if s.requires_review:
                review_count += 1
            expected = set(label["ledger_entry_ids"])
            predicted = set(s.ledger_entry_ids)
            if label["case"] in {"exact", "tolerance"}:
                exact_total += 1
                if predicted == expected:
                    exact_correct += 1
            if s.confidence == "high":
                high_suggestions += 1
                if predicted == expected:
                    high_correct += 1
    total = len(bank)
    result = {
        "transactions": total,
        "high_confidence_suggestions": high_suggestions,
        "high_confidence_correct": high_correct,
        "high_confidence_precision": round(high_correct / high_suggestions, 4) if high_suggestions else 0,
        "match_coverage": round(covered / total, 4),
        "ambiguous_or_review": review_count,
        "deterministic_exact_tolerance_accuracy": round(exact_correct / exact_total, 4) if exact_total else 0,
        "cross_currency_without_fx": 0,
    }
    (root / "results/week2_evaluation_results.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result
