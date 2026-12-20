
def duplicate_key(inv):
    return ((inv.supplier or '').strip().lower(), (inv.invoice_number or '').strip().lower(), (inv.currency or '').upper(), str(inv.grand_total or ''))

def find_duplicates(invoices):
    seen={}; out=[]
    for idx,inv in enumerate(invoices):
        k=duplicate_key(inv)
        if k in seen: out.append((seen[k],idx,k))
        else: seen[k]=idx
    return out
