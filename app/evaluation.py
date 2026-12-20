import json
from pathlib import Path
from .invoice_extractor import extract_invoice
from .invoice_validator import validate_invoice

CORE=['supplier','invoice_number','invoice_date','due_date','currency','trn','subtotal','tax_total','grand_total']

def evaluate(dataset_dir):
    refs=json.loads((Path(dataset_dir)/'reference.json').read_text())
    total=correct=0; seeded=flagged=0; failures=[]
    for rec in refs:
        inv=extract_invoice(Path(dataset_dir)/rec['file'])
        for f in CORE:
            total+=1; correct += getattr(inv,f)==rec['reference'].get(f)
        findings=validate_invoice(inv)
        if rec.get('seeded_inconsistent_total'):
            seeded+=1
            hit=any(x.code in {'LINE_TOTAL_MISMATCH','SUBTOTAL_MISMATCH','GRAND_TOTAL_MISMATCH'} for x in findings)
            flagged += hit
            if not hit: failures.append({'file':rec['file'],'issue':'missed seeded inconsistency'})
    return {'documents':len(refs),'core_field_exact_match': round(correct/total,4) if total else 0,'seeded_inconsistent_totals':seeded,'seeded_inconsistent_totals_flagged':flagged,'failures':failures}
