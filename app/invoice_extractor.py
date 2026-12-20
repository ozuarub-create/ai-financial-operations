import json, re
from pathlib import Path
from .invoice_models import InvoiceRecord, LineItem, EvidenceRef

def _extract_from_text(text, doc):
    def grab(label):
        m=re.search(rf'^{re.escape(label)}\s*:\s*(.+)$',text,re.M|re.I)
        return m.group(1).strip() if m else None
    items=[]
    for m in re.finditer(r'^ITEM\|(.*?)\|(.*?)\|(.*?)\|(.*?)\|(.*?)\|(.*?)$',text,re.M):
        desc,q,u,d,t,a=[x.strip() for x in m.groups()]
        items.append(LineItem(description=desc,quantity=q or None,unit_price=u or None,discount=d or None,tax=t or None,amount=a or None,evidence=[EvidenceRef(document=doc,page=1,field='line_item',quote=m.group(0))]))
    return InvoiceRecord(
      supplier=grab('Supplier'), invoice_number=grab('Invoice Number'), invoice_date=grab('Invoice Date'), due_date=grab('Due Date'), currency=grab('Currency'), trn=grab('TRN'), subtotal=grab('Subtotal'), tax_total=grab('Tax Total'), grand_total=grab('Grand Total'), line_items=items,
      evidence=[EvidenceRef(document=doc,page=1,quote='Synthetic invoice text extraction')]
    )

def extract_invoice(path):
    p=Path(path)
    if p.suffix.lower()=='.json': return InvoiceRecord.model_validate_json(p.read_text())
    if p.suffix.lower()=='.txt': return _extract_from_text(p.read_text(),p.name)
    raise ValueError('Unsupported or unreadable file type in standalone demo')
