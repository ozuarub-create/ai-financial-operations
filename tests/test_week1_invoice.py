from app.invoice_extractor import extract_invoice
from app.invoice_validator import validate_invoice
from app.supplier_mapper import suggest_supplier
from app.account_mapper import suggest_account
from app.duplicate_detector import find_duplicates
from app.evaluation import evaluate

def test_extraction():
    x=extract_invoice('dataset/development/invoice_001.txt')
    assert x.supplier and x.invoice_number and x.currency=='AED'

def test_decimal_validation_flags_seeded_error():
    x=extract_invoice('dataset/development/invoice_010.txt')
    assert any(f.code=='GRAND_TOTAL_MISMATCH' for f in validate_invoice(x))

def test_supplier_mapping():
    assert suggest_supplier('Gulf Office Supplies LLC')['supplier_id']=='SUP-001'

def test_account_mapping():
    assert suggest_account('printer paper')['account']=='6100 Office Supplies'

def test_duplicate_detection():
    a=extract_invoice('dataset/development/invoice_001.txt')
    b=extract_invoice('dataset/development/invoice_040.txt')
    assert find_duplicates([a,b])

def test_evaluation_targets():
    d=evaluate('dataset/development')
    h=evaluate('dataset/held_out')
    assert d['documents']==40 and h['documents']==10
    assert d['core_field_exact_match']>=0.90
    assert h['core_field_exact_match']>=0.90
    assert d['seeded_inconsistent_totals_flagged']==d['seeded_inconsistent_totals']
