from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from .invoice_models import InvoiceRecord, ValidationFinding

Q = Decimal('0.01')

def dec(v):
    if v in (None, ''): return None
    try: return Decimal(str(v))
    except InvalidOperation: return None

def validate_invoice(inv: InvoiceRecord):
    findings=[]
    line_sum=Decimal('0.00')
    calculable=True
    for i, line in enumerate(inv.line_items, start=1):
        q,u,d,t,a = map(dec,[line.quantity,line.unit_price,line.discount,line.tax,line.amount])
        if q is not None and u is not None:
            expected=q*u-(d or Decimal('0'))+(t or Decimal('0'))
            expected=expected.quantize(Q, rounding=ROUND_HALF_UP)
            if a is not None and a.quantize(Q) != expected:
                findings.append(ValidationFinding(code='LINE_TOTAL_MISMATCH',severity='error',field=f'line_items[{i}].amount',message=f'Expected {expected} but found {a.quantize(Q)}'))
            line_sum += (a if a is not None else expected)
        elif a is not None:
            line_sum += a
        else:
            calculable=False
    subtotal=dec(inv.subtotal); tax=dec(inv.tax_total); total=dec(inv.grand_total)
    if subtotal is not None and line_sum.quantize(Q) != subtotal.quantize(Q):
        findings.append(ValidationFinding(code='SUBTOTAL_MISMATCH',severity='error',field='subtotal',message=f'Line sum {line_sum.quantize(Q)} != subtotal {subtotal.quantize(Q)}'))
    if subtotal is not None and total is not None:
        expected=(subtotal+(tax or Decimal('0'))).quantize(Q, rounding=ROUND_HALF_UP)
        if total.quantize(Q) != expected:
            findings.append(ValidationFinding(code='GRAND_TOTAL_MISMATCH',severity='error',field='grand_total',message=f'Expected {expected} but found {total.quantize(Q)}'))
    for field in ['supplier','invoice_number','invoice_date','currency','grand_total']:
        if getattr(inv,field) in (None,''):
            findings.append(ValidationFinding(code='MISSING_FIELD',severity='warning',field=field,message=f'{field} is missing'))
    if not calculable:
        findings.append(ValidationFinding(code='INCOMPLETE_LINE_DATA',severity='warning',message='One or more line items could not be fully recalculated'))
    return findings
