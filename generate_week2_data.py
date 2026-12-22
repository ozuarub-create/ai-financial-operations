from __future__ import annotations
import csv, json
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

root=Path(__file__).parent
bank=[]; ledger=[]; labels=[]

def add_ledger(i,date,amount,ccy,etype,cparty,ref,desc):
    eid=f"LE{i:03d}"
    ledger.append({"entry_id":eid,"entry_date":date,"amount":f"{amount:.2f}","currency":ccy,"entry_type":etype,"counterparty":cparty,"reference":ref,"description":desc,"source_record":f"mock_ledger.json:{eid}"})
    return eid

def add_tx(i,date,amount,ccy,desc,ref,case,ids):
    tid=f"BTX{i:03d}"
    bank.append({"transaction_id":tid,"date":date,"amount":f"{amount:.2f}","currency":ccy,"description":desc,"reference":ref})
    labels.append({"transaction_id":tid,"case":case,"ledger_entry_ids":ids})

# 70 exact high-confidence
for i in range(1,71):
    amt=100+i*7.25
    date=f"2026-11-{(i%27)+1:02d}"
    ref=f"INV-{1000+i}"
    eid=add_ledger(i,date,amt,"AED","payment",f"Supplier {i%8}",ref,f"Settlement {ref}")
    add_tx(i,date,amt,"AED",f"Payment to Supplier {i%8} for {ref}",ref,"exact",[eid])
# 15 tolerance matches
for i in range(71,86):
    amt=220+i*3.5
    day=(i%24)+1
    ldate=f"2026-11-{day:02d}"
    bdate=f"2026-11-{day+2:02d}"
    ref=f"RCPT-{2000+i}"
    eid=add_ledger(i,ldate,amt,"AED","receipt",f"Customer {i%5}",ref,f"Customer receipt {ref}")
    add_tx(i,bdate,amt,"AED",f"Receipt from Customer {i%5} {ref}",ref,"tolerance",[eid])
# 8 split one-to-many
li=86
for txi in range(86,94):
    day=(txi%20)+1
    a1=100+txi
    a2=50+txi/2
    e1=add_ledger(li,f"2026-11-{day:02d}",a1,"AED","payment",f"Split Supplier {txi}",f"SPL-{txi}-A",f"Split invoice A {txi}"); li+=1
    e2=add_ledger(li,f"2026-11-{day:02d}",a2,"AED","payment",f"Split Supplier {txi}",f"SPL-{txi}-B",f"Split invoice B {txi}"); li+=1
    add_tx(txi,f"2026-11-{day+1:02d}",a1+a2,"AED",f"Combined settlement supplier {txi}",f"BATCH-{txi}","split",[e1,e2])
# 4 unmatched
for i in range(94,98):
    add_tx(i,"2026-11-28",999+i,"AED",f"Unidentified bank item {i}",f"UNM-{i}","unmatched",[])
# 4 ambiguous: two exact candidates each
for i in range(98,102):
    amt=500+i
    date="2026-11-29"
    ref=f"AMB-{i}"
    e1=add_ledger(li,date,amt,"AED","payment","Ambiguous Vendor",ref,f"Ambiguous payment option A {i}"); li+=1
    e2=add_ledger(li,date,amt,"AED","payment","Ambiguous Vendor",ref,f"Ambiguous payment option B {i}"); li+=1
    add_tx(i,date,amt,"AED",f"Ambiguous vendor payment {i}",ref,"ambiguous",[e1,e2])
# 4 cross currency, intentionally unmatched without FX
for i in range(102,106):
    amt=300+i
    ref=f"FX-{i}"
    _=add_ledger(li,"2026-11-30",amt,"USD","payment","FX Vendor",ref,f"USD payment {i}"); li+=1
    add_tx(i,"2026-11-30",amt,"AED",f"AED bank transaction for USD ledger {i}",ref,"cross_currency_blocked",[])
# 5 duplicates / double-match stress: only first of pair should map to same ledger; labels second as review/unmatched
for i in range(106,111):
    amt=800+i
    ref=f"DUP-{i}"
    e=add_ledger(li,"2026-11-30",amt,"AED","payment","Duplicate Test Vendor",ref,f"Duplicate stress {i}"); li+=1
    add_tx(i,"2026-11-30",amt,"AED",f"Duplicate stress transaction {i}",ref,"exact",[e])

# CSV
csv_path=root/'dataset/bank_statements/week2_bank_transactions.csv'
with csv_path.open('w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=['transaction_id','date','amount','currency','description','reference']); w.writeheader(); w.writerows(bank)
(root/'dataset/ledger/mock_ledger.json').write_text(json.dumps(ledger,indent=2),encoding='utf-8')
(root/'evaluation/week2_labels.json').write_text(json.dumps(labels,indent=2),encoding='utf-8')
# PDF layout of first 12 transactions
pdf=root/'dataset/bank_statements/week2_bank_statement_sample.pdf'
c=canvas.Canvas(str(pdf),pagesize=A4); y=800
c.setFont('Helvetica-Bold',11); c.drawString(50,y,'Synthetic Bank Statement - Week 2'); y-=25
c.setFont('Helvetica',8)
for r in bank[:12]:
    line=f"{r['transaction_id']}|{r['date']}|{r['amount']}|{r['currency']}|{r['reference']}|{r['description']}"
    c.drawString(40,y,line[:150]); y-=18
c.save()
print(len(bank),len(ledger),csv_path,pdf)
