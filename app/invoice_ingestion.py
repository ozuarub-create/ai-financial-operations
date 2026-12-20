from pathlib import Path
from .invoice_extractor import extract_invoice
from .invoice_validator import validate_invoice
from .supplier_mapper import suggest_supplier
from .account_mapper import suggest_account

def ingest(path):
    inv=extract_invoice(path)
    findings=validate_invoice(inv)
    supplier=suggest_supplier(inv.supplier,inv.trn)
    accounts=[suggest_account(x.description) for x in inv.line_items]
    if any(f.severity=='error' for f in findings) or supplier['confidence']<0.8:
        inv.approval_status='needs_review'
    return {'invoice':inv.model_dump(),'findings':[f.model_dump() for f in findings],'supplier_suggestion':supplier,'account_suggestions':accounts,'original_file':str(Path(path).resolve())}
