from pathlib import Path
from decimal import Decimal
import pytest

from app.bank_importer import import_csv, import_pdf
from app.ledger_models import load_ledger
from app.reconciliation_engine import ReconciliationEngine
from app.review_workflow import ReviewWorkflow
from app.week2_evaluation import evaluate

ROOT=Path(__file__).resolve().parents[1]

def test_imports_csv_and_pdf():
    assert len(import_csv(ROOT/'dataset/bank_statements/week2_bank_transactions.csv')) == 110
    assert len(import_pdf(ROOT/'dataset/bank_statements/week2_bank_statement_sample.pdf')) == 12

def test_high_confidence_precision_target():
    r=evaluate(ROOT)
    assert r['transactions'] >= 100
    assert r['high_confidence_precision'] >= 0.95

def test_exact_match():
    tx=import_csv(ROOT/'dataset/bank_statements/week2_bank_transactions.csv')[0]
    eng=ReconciliationEngine(load_ledger(ROOT/'dataset/ledger/mock_ledger.json'))
    s=eng.suggest(tx)
    assert s and s.match_type == 'exact' and s.confidence == 'high'

def test_cross_currency_blocked_without_fx():
    rows=import_csv(ROOT/'dataset/bank_statements/week2_bank_transactions.csv')
    tx=next(x for x in rows if x.transaction_id=='BTX102')
    eng=ReconciliationEngine(load_ledger(ROOT/'dataset/ledger/mock_ledger.json'))
    assert eng.suggest(tx) is None

def test_ambiguous_requires_review():
    rows=import_csv(ROOT/'dataset/bank_statements/week2_bank_transactions.csv')
    tx=next(x for x in rows if x.transaction_id=='BTX098')
    eng=ReconciliationEngine(load_ledger(ROOT/'dataset/ledger/mock_ledger.json'))
    s=eng.suggest(tx)
    assert s and s.requires_review and s.confidence == 'review'

def test_split_match_requires_review():
    rows=import_csv(ROOT/'dataset/bank_statements/week2_bank_transactions.csv')
    tx=next(x for x in rows if x.transaction_id=='BTX086')
    eng=ReconciliationEngine(load_ledger(ROOT/'dataset/ledger/mock_ledger.json'))
    s=eng.suggest(tx)
    assert s and s.match_type == 'one_to_many' and len(s.ledger_entry_ids)==2 and s.requires_review

def test_double_matching_prevented_and_reversal_releases():
    rows=import_csv(ROOT/'dataset/bank_statements/week2_bank_transactions.csv')
    eng=ReconciliationEngine(load_ledger(ROOT/'dataset/ledger/mock_ledger.json'))
    wf=ReviewWorkflow(eng)
    s=eng.suggest(rows[0]); rec=wf.approve(s)
    with pytest.raises(ValueError): wf.approve(s)
    wf.reverse(rec.reconciliation_id)
    assert eng.suggest(rows[0]) is not None

def test_amounts_use_decimal():
    tx=import_csv(ROOT/'dataset/bank_statements/week2_bank_transactions.csv')[0]
    assert isinstance(tx.amount, Decimal)
