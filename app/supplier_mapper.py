SUPPLIERS=[
 {'supplier_id':'SUP-001','name':'Gulf Office Supplies LLC','trn':'100000000001'},
 {'supplier_id':'SUP-002','name':'Desert Tech Services LLC','trn':'100000000002'},
 {'supplier_id':'SUP-003','name':'Emirates Facility Solutions LLC','trn':'100000000003'},
]

def suggest_supplier(name=None,trn=None):
    for s in SUPPLIERS:
        if trn and s['trn']==trn: return {**s,'confidence':1.0}
        if name and s['name'].lower()==name.lower(): return {**s,'confidence':0.98}
    return {'supplier_id':None,'name':name,'trn':trn,'confidence':0.0}
